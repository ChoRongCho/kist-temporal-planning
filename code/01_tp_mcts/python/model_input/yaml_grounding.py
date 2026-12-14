"""temporal YAML을 읽고 객체를 대입해 action과 fact를 ground한다."""
from fractions import Fraction
from itertools import product
from math import lcm, isfinite
from pathlib import Path
import json
import re


def parse(text):
    tokens = re.findall(r'\(|\)|[^\s()]+', str(text))
    stack, roots = [], []
    for token in tokens:
        if token == '(':
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ')':
            if not stack:
                raise ValueError(f'Unbalanced expression: {text}')
            stack.pop()
        else:
            (stack[-1] if stack else roots).append(token)
    if stack or len(roots) != 1:
        raise ValueError(f'Invalid expression: {text}')
    return roots[0]


def atom(node):
    return '(' + ' '.join(node) + ')'


def substitute(node, binding):
    return [substitute(x, binding) for x in node] if isinstance(node, list) else binding.get(node, node)


# 타입을 만족하는 객체를 대입한 뒤 불변 전제조건과 불변 수치로 가능한 바인딩을 걸러낸다.
def compile_yaml(domain_path, problem_path, *, normalized=False):
    try:
        import yaml
    except ModuleNotFoundError as error:
        raise ValueError(
            '현재 Python에 PyYAML이 없습니다.\n'
            'Docker에서는 컨테이너를 exit한 뒤 호스트에서 ./run_docker.sh --rebuild 로 다시 들어오세요.\n'
            'PyYAML은 루트 requirements.txt에 포함되어 있습니다.\n'
            '호스트 Python을 사용한다면 해당 환경에서 python3 -m pip install "PyYAML>=6,<7" 을 실행하세요.'
        ) from error
    domain = yaml.safe_load(Path(domain_path).read_text())
    problem = yaml.safe_load(Path(problem_path).read_text())
    fully_observed = domain['format'] == 'temporal-mdp-v1'
    extended_po = domain.get('name') in ('butler-po', 'barman-po', 'cafe-po') or bool(
        problem.get('goal_deadlines') or problem.get('reward_milestones'))
    extended_protocol = fully_observed or extended_po
    expected_format = 'temporal-mdp-v1' if fully_observed else 'temporal-po-v1'
    if domain['format'] != expected_format or problem['format'] != expected_format:
        raise ValueError('Expected matching temporal-po-v1 or temporal-mdp-v1 YAML')
    if problem['domain'] != domain['name'] or domain['name'] not in (
            ('tomato-fo', 'butler-fo', 'barman-fo', 'cafe-fo') if fully_observed else ('tomato-po', 'butler-po', 'barman-po', 'cafe-po', 'machine-shop-po', 'prob-match-cellar-po')):
        raise ValueError('Unsupported temporal domain or mismatched problem')
    if fully_observed:
        if domain.get('observability') != 'full' or 'initial_belief' in problem:
            raise ValueError('MDP inputs require full observability and no initial belief')
        if set(problem['initial_state']) - {'facts', 'numeric_values'}:
            raise ValueError('MDP initial state contains no public/hidden split')
    if domain['transition_model'] not in ('deterministic', 'categorical') or domain['time_unit'] != 'second':
        raise ValueError('Expected deterministic/categorical transitions in seconds')
    failure_penalty = float(Fraction(str(domain['reward_model']['failure_penalty'])))
    if not isfinite(failure_penalty) or failure_penalty > 0:
        raise ValueError('failure_penalty must be finite and nonpositive')
    semantics = domain['execution_semantics']
    if semantics['endpoint_policy'] != 'finish_then_start' or semantics['independent_events'] != 'simultaneous':
        raise ValueError('Unsupported endpoint semantics')
    if 'dependent_event_separation' in semantics:
        raise ValueError('dependent_event_separation was removed; finish_then_start adds no time gap')
    public = {atom(parse(x)) for x in problem['initial_state']['facts' if fully_observed else 'public_facts']}
    private = set() if fully_observed else {atom(parse(x)) for x in problem['initial_state']['hidden_facts']}
    if public & private:
        raise ValueError('Public and hidden facts overlap')
    objects = problem['objects']
    category_names = domain.get('categories', ('tomato', 'stem', 'location', 'basket', 'box', 'hive'))
    if any(domain['predicates'].get(c) is None or len(domain['predicates'][c]) != 1 for c in category_names):
        raise ValueError('Categories must be declared unary predicates')
    categories = {name: [o for o in objects if f'({name} {o})' in public] for name in category_names}
    groups, populations = [], []
    hidden_footprint = set()
    templates = [] if fully_observed else list(problem['initial_belief'].get('independent_groups', []))
    for population in ([] if fully_observed else problem['initial_belief'].get('population_groups', [])):
        classes = population['classes']
        counts = [c['count'] for c in classes]
        if not classes or any(type(n) is not int or n < 0 for n in counts) or sum(counts) != len(population['objects']):
            raise ValueError('Population class counts must be nonnegative integers summing to the object count')
        if not population['objects'] or len(set(population['objects'])) != len(population['objects']):
            raise ValueError('Population objects must be nonempty and unique')
        templates.append({**population, '_counts': counts, 'alternatives': [
            {'probability': Fraction(1, len(classes)), 'true_fluents': c['true_fluents']} for c in classes]})
    for template in templates:
        if sum(Fraction(str(a['probability'])) for a in template['alternatives']) != 1:
            raise ValueError('Prior probabilities must sum to 1')
        start_group, actual_counts = len(groups), [0]*len(template['alternatives'])
        for obj in template['objects']:
            if obj not in objects:
                raise ValueError('Unknown prior object')
            binding = {template['parameter']: obj}
            fluents = [atom(substitute(parse(x), binding)) for x in template['fluents']]
            choices = [(Fraction(str(a['probability'])),
                        [atom(substitute(parse(x), binding)) for x in a['true_fluents']])
                       for a in template['alternatives']]
            if hidden_footprint.intersection(fluents) or public.intersection(fluents):
                raise ValueError('Prior footprint overlaps another group or public truth')
            if any(p <= 0 or not set(truth) <= set(fluents) for p, truth in choices):
                raise ValueError('Invalid prior alternative')
            if private.intersection(fluents) not in [set(truth) for _, truth in choices]:
                raise ValueError('Environment truth lies outside initial prior support')
            if len({frozenset(t) for _, t in choices}) != len(choices):
                raise ValueError('Prior alternatives must be distinct')
            actual_counts[[set(t) for _, t in choices].index(private.intersection(fluents))] += 1
            hidden_footprint.update(fluents)
            groups.append((fluents, choices))
        if '_counts' in template:
            if actual_counts != template['_counts']:
                raise ValueError('Environment truth violates declared population class counts')
            populations.append((list(range(start_group, len(groups))), template['_counts']))
    if not private <= hidden_footprint:
        raise ValueError('Hidden facts lack an initial belief model')

    def written_head(effect):
        if effect[0] == 'when':
            return written_head(effect[2])
        return effect[1][0] if effect[0] in ('not', 'increase', 'decrease') else effect[0]
    changed = {written_head(parse(e)) for action in domain['actions'].values()
               for effects in action['effects'].values() for e in effects}
    changed.update(written_head(parse(e)) for action in domain['actions'].values()
                   for o in action.get('transition', {}).get('outcomes', []) for e in o.get('effects', []))
    changed.update(written_head(parse(e)) for action in domain['actions'].values()
                   for o in action.get('transition', {}).get('outcomes', []) for e in o.get('completion_effects', []))
    changed.update(written_head(parse(e)) for action in domain['actions'].values()
                   for o in action.get('transition', {}).get('outcomes', [])
                   for future in o.get('delayed_effects', []) for e in future['effects'])
    # TIL만 값을 바꾸는 fact도 동적이다.
    # 저녁 준비 조건이 처음에 거짓이어도 TIL로 참이 될 수 있으므로 관련 action을 남긴다.
    changed.update(written_head(parse(event['effect'])) for event in problem['timed_initial_literals'])
    hidden_heads = {parse(f)[0] for f in hidden_footprint}
    def static_condition(expression):
        if expression[0] == 'not':
            return not static_condition(expression[1])
        if expression[0] == 'and':
            return all(static_condition(e) for e in expression[1:])
        if expression[0] == 'or':
            return any(static_condition(e) for e in expression[1:])
        if expression[0] == '=':
            if len(expression) != 3 or any(x not in objects for x in expression[1:]):
                raise ValueError('Outcome object equality requires bound objects')
            return expression[1] == expression[2]
        if expression[0] not in domain['predicates'] or expression[0] in changed | hidden_heads:
            raise ValueError('Outcome binding filters must use immutable public propositions')
        return atom(expression) in public
    numeric_initial = {atom(parse(k)): Fraction(str(v))
                       for k, v in problem['initial_state']['numeric_values'].items()}

    def fixed_duration(value, binding):
        if not isinstance(value, str) or not value.lstrip().startswith('('):
            return Fraction(str(value))
        expression = substitute(parse(value), binding)
        # 공개된 불변 수치로 duration을 정한다. 실행 중 달라지는 값이나 숨겨진 실제 상태는 여기서 고정하지 않는다.
        if expression[0] not in domain['numeric_fluents'] or expression[0] in changed:
            raise ValueError('Duration expressions require an immutable public numeric fluent')
        key = atom(expression)
        if key not in numeric_initial:
            raise ValueError(f'Uninitialized duration parameter: {key}')
        return numeric_initial[key]

    grounded = []
    for name, action in domain['actions'].items():
        automatic = action.get('automatic', False)
        if not isinstance(automatic, bool):
            raise ValueError('automatic must be Boolean')
        candidates = []
        conditions = [parse(x) for x in action['conditions'].get('at_start', [])]
        for parameter in action['parameters']:
            sets = [set(categories[c[0]]) for c in conditions
                    if isinstance(c, list) and len(c) == 2 and c[1] == parameter and c[0] in categories]
            if not sets:
                raise ValueError(f'No public category guard for {name}:{parameter}')
            candidates.append([o for o in objects if all(o in s for s in sets)])
        for values in product(*candidates):
            binding = dict(zip(action['parameters'], values))
            start = [substitute(c, binding) for c in conditions]
            # 공개된 불변 fact만 바인딩 필터에 사용한다.
            if any(c[0] in domain['predicates'] and c[0] not in changed | hidden_heads
                   and atom(c) not in public for c in start):
                continue
            condition = {phase: [substitute(parse(c), binding) for c in action['conditions'].get(phase, [])]
                         for phase in ('at_start', 'over_all', 'at_end')}
            effects = {phase: [substitute(parse(e), binding) for e in action['effects'].get(phase, [])]
                       for phase in ('at_start', 'at_end')}
            duration = fixed_duration(action['duration'], binding)
            if duration <= 0:
                raise ValueError('Nonpositive action duration')
            observations = []
            observation_blocks = action.get('observation', [])
            if isinstance(observation_blocks, dict):
                observation_blocks = [observation_blocks]
            for obs in observation_blocks:
                if obs['timing'] != 'at_end' or obs['model'] != 'exact_boolean_values':
                    raise ValueError('Unsupported observation model')
                quantified = obs.get('quantified_parameters', {})
                names = list(quantified)
                for qvalues in product(*(categories[quantified[q]] for q in names)):
                    full = {**binding, **dict(zip(names, qvalues))}
                    filter_ = substitute(parse(obs['filter']), full) if 'filter' in obs else 'true'
                    for expression in obs['fluents']:
                        observations.append((filter_, substitute(parse(expression), full)))
            reward = action.get('reward', {})
            if reward and reward.get('timing') != 'at_end':
                raise ValueError('Reward must occur at_end')
            default_reward = reward.get('value', domain['reward_model']['default'])
            if domain['transition_model'] == 'categorical' and 'transition' not in action:
                raise ValueError(f'Categorical domain requires an explicit transition distribution: {name}')
            transition = action.get('transition', {'timing': 'at_end', 'outcomes': [
                {'name': 'completed', 'probability': 1, 'effects': []}]})
            at_start = transition.get('timing') == 'at_start'
            if transition.get('timing') not in ('at_start', 'at_end') or not transition.get('outcomes'):
                raise ValueError('Transition outcomes must be specified at_start/at_end')
            if at_start and not extended_protocol:
                raise ValueError('Start-time stochastic transitions require the extended temporal protocol')
            if at_start and not transition.get('observe_outcome', False):
                raise ValueError('Start-time outcomes must be observed before selecting another action')
            if sum(Fraction(str(o['probability'])) for o in transition['outcomes']) != 1:
                raise ValueError(f'Transition probabilities must sum to 1: {name}')
            outcomes = []
            for outcome in transition['outcomes']:
                probability = Fraction(str(outcome['probability']))
                if probability < 0:
                    raise ValueError('Negative transition probability')
                parameters = outcome.get('parameters', {})
                if set(parameters) & set(binding):
                    raise ValueError('Outcome parameters shadow action parameters')
                if any(c not in categories for c in parameters.values()):
                    raise ValueError('Unknown outcome category')
                choices = []
                for random_values in product(*(categories[c] for c in parameters.values())):
                    full = {**binding, **dict(zip(parameters, random_values))}
                    if all(static_condition(substitute(parse(c), full)) for c in outcome.get('where', [])):
                        choices.append((full, random_values))
                if not choices and probability > 0:
                    raise ValueError('Positive outcome has no valid bindings')
                for full, random_values in choices:
                    effects_ = [substitute(parse(e), full) for e in outcome.get('effects', [])]
                    completion = [substitute(parse(e), full) for e in outcome.get('completion_effects', [])]
                    delayed = [(Fraction(str(f['after'])), [substitute(parse(e), full) for e in f['effects']])
                               for f in outcome.get('delayed_effects', [])]
                    if any(delay <= 0 for delay, _ in delayed):
                        raise ValueError('Delayed effects require a positive delay')
                    if at_start and (outcome.get('restore_start') or delayed):
                        raise ValueError('Start outcomes use explicit effects/completion_effects, not rollback or delays')
                    if completion and not at_start:
                        raise ValueError('completion_effects require a start-time outcome')
                    finish_at_start = outcome.get('finish_at_start', False)
                    if not isinstance(finish_at_start, bool):
                        raise ValueError('finish_at_start must be Boolean')
                    if finish_at_start and not at_start:
                        raise ValueError('finish_at_start requires a start-time outcome')
                    outcomes.append({'name': outcome['name'] + (' ' + ' '.join(random_values) if random_values else ''),
                                     'probability': probability / len(choices), 'effects': effects_,
                                     'reward': outcome.get('reward', default_reward),
                                     'restore_start': outcome.get('restore_start', False), 'delayed': delayed,
                                     'completion_effects': completion,
                                     'finish_at_start': finish_at_start})
            if len([o for o in outcomes if o['probability'] > 0]) > 1:
                if domain['transition_model'] == 'deterministic':
                    raise ValueError('Nondegenerate outcomes in deterministic domain')
                if not transition.get('observe_outcome', False) and any(e[0] in ('increase', 'decrease') for o in outcomes for e in o['effects']):
                    raise ValueError('Stochastic numeric effects require a numeric observation/knowledge model; put deterministic changes in common effects')
                if not transition.get('observe_outcome', False) and any(o['restore_start'] or o['delayed'] for o in outcomes):
                    raise ValueError('Rollback/delayed stochastic effects require observed completion outcomes')
            if automatic:
                if at_start or len(outcomes) != 1 or outcomes[0]['probability'] != 1 or outcomes[0]['restore_start']:
                    raise ValueError('Automatic processes require a deterministic end transition without rollback')
                # 자동 과정이 시작할 때 trigger를 소비해야 한 번 준비한 장비가 계속 재시작되는 일을 막을 수 있다.
                if not any(['not', c] in effects['at_start'] for c in condition['at_start']):
                    raise ValueError('Automatic processes must consume a start trigger')
            grounded.append({'name': name + (' ' + ' '.join(values) if values else ''),
                             'duration': duration, 'conditions': condition, 'effects': effects,
                             'observations': observations, 'reward': default_reward, 'outcomes': outcomes,
                             'observe_outcome': transition.get('observe_outcome', False),
                             'transition_at_start': at_start, 'automatic': automatic})

    facts = set(public) | hidden_footprint
    numeric = {atom(parse(k)): Fraction(str(v)) for k, v in problem['initial_state']['numeric_values'].items()}
    def collect(expression):
        if not isinstance(expression, list):
            return
        op = expression[0]
        if op in domain['predicates']:
            if len(expression) - 1 != len(domain['predicates'][op]):
                raise ValueError('Predicate arity mismatch')
            if any(x.startswith('?') or x not in objects for x in expression[1:]):
                raise ValueError('Unbound/unknown object')
            facts.add(atom(expression))
        elif op in domain['numeric_fluents']:
            if atom(expression) not in numeric:
                raise ValueError(f'Uninitialized numeric fluent: {expression}')
        elif op in ('not', 'and', '+', '-', '=', '<', '<=', '>', '>=', 'increase', 'decrease', 'when'):
            for child in expression[1:]:
                collect(child)
        else:
            raise ValueError(f'Unsupported expression: {expression}')
    for action in grounded:
        for terms in [*action['conditions'].values(), *action['effects'].values()]:
            for term in terms:
                collect(term)
        for filter_, observed in action['observations']:
            collect(filter_)
            collect(observed)
        for outcome in action['outcomes']:
            if not isfinite(float(outcome['reward'])):
                raise ValueError('Outcome reward must be finite')
            for e in outcome['effects']:
                collect(e)
            for e in outcome['completion_effects']:
                collect(e)
            for _, effects_ in outcome['delayed']:
                for e in effects_:
                    collect(e)
    tils = [(Fraction(str(e['time'])), parse(e['effect'])) for e in problem['timed_initial_literals']]
    if any(t <= 0 for t, _ in tils):
        raise ValueError('This adapter requires positive calendar event times')
    goals = [parse(g) for g in problem['goal']]
    milestones, deadlines = [], []
    for field, target in [('reward_milestones', milestones), ('goal_deadlines', deadlines)]:
        names = set()
        for item in problem.get(field, []):
            name = item['name']
            if not isinstance(name, str) or not name or name in names:
                raise ValueError(f'{field} requires unique nonempty names')
            names.add(name)
            condition = parse(item['condition'])
            collect(condition)
            value = Fraction(str(item['reward' if field == 'reward_milestones' else 'time']))
            if value <= 0 or not isfinite(float(value)):
                raise ValueError(f'{field} values must be finite and positive')
            target.append((name, value, condition))
    automatic_processes = any(a['automatic'] for a in grounded)
    task_annotations = bool(milestones or deadlines or automatic_processes)
    if task_annotations and not extended_protocol:
        raise ValueError('Task annotations require the extended temporal protocol')
    for _, effect in tils:
        collect(effect)
    for goal in goals:
        collect(goal)
    fact_list = sorted(facts)
    fact_ids = {f: i for i, f in enumerate(fact_list)}
    num_list = sorted(numeric)
    num_ids = {f: i for i, f in enumerate(num_list)}
    scale = lcm(*(t.denominator for t in [*(a['duration'] for a in grounded), *(t for t, _ in tils),
        *(t for _, t, _ in deadlines),
        *(delay for a in grounded for o in a['outcomes'] for delay, _ in o['delayed'])]))
    def ticks(t):
        value = t * scale
        if value.denominator != 1 or abs(value) >= 2**60:
            raise ValueError('Model time exceeds exact native tick range')
        return int(value)
    if normalized:
        return dict(domain=domain, problem=problem, public=public, private=private, dynamic_predicates=changed,
                    numeric=numeric, grounded=grounded, fact_list=fact_list,
                    num_list=num_list, goals=goals, tils=tils, deadlines=deadlines,
                    scale=scale)

    def encode(expression):
        if expression == 'true':
            return 'TRUE'
        if not isinstance(expression, list):
            return 'CONST ' + str(float(Fraction(str(expression))))
        head = expression[0]
        if head in domain['predicates']:
            return 'FACT ' + str(fact_ids[atom(expression)])
        if head in domain['numeric_fluents']:
            return 'NUM ' + str(num_ids[atom(expression)])
        names = {'not': 'NOT', 'and': 'AND', '+': 'ADD', '-': 'SUB', '=': 'EQ', '<': 'LT', '<=': 'LE', '>': 'GT', '>=': 'GE'}
        if head not in names:
            raise ValueError(f'Unsupported expression: {expression}')
        return names[head] + ' ' + str(len(expression)-1) + ' ' + ' '.join(encode(c) for c in expression[1:])
    def effect(expression):
        if expression[0] == 'when':
            return 'WHEN ' + encode(expression[1]) + ' ' + effect(expression[2])
        if expression[0] == 'not':
            return f'CLEAR {fact_ids[atom(expression[1])]}'
        if expression[0] in ('increase', 'decrease'):
            return ('INC' if expression[0] == 'increase' else 'DEC') + f' {num_ids[atom(expression[1])]} ' + encode(expression[2])
        return f'SET {fact_ids[atom(expression)]}'
    def ids(values):
        return str(len(values)) + ' ' + ' '.join(str(fact_ids[v]) for v in values)
    immediate_outcomes = task_annotations or any(o['finish_at_start'] for a in grounded for o in a['outcomes'])
    version = '4' if automatic_processes else ('3' if task_annotations else ('2' if immediate_outcomes else '1'))
    magic = 'TEMPORAL_MDP' + version if fully_observed else ('TEMPORAL_PO' + version if extended_po else 'TOMATO_PO5')
    out = [magic, f'ENVIRONMENT_V1 {json.dumps(domain["name"])} {json.dumps(problem["name"])}',
           f'{scale} {failure_penalty}', str(len(fact_list)),
           *(json.dumps(f) for f in fact_list), str(len(num_list)),
           *(f'{json.dumps(n)} {float(numeric[n])}' for n in num_list), ids(sorted(public)), ids(sorted(private)), str(len(groups))]
    if populations:
        out[2:2] = [f'PRIOR_POPULATIONS_V1 {len(populations)}', *(
            f'{len(gs)} '+ ' '.join(map(str, gs)) + f' {len(cs)} ' + ' '.join(map(str, cs))
            for gs, cs in populations)]
    for fluents, choices in groups:
        out.extend([ids(fluents), str(len(choices))])
        out.extend(f'{float(p)} {ids(truth)}' for p, truth in choices)
    out.append(str(len(grounded)))
    for action in grounded:
        header = f'{json.dumps(action["name"])} {ticks(action["duration"])} {action["reward"]} {int(action["observe_outcome"])}'
        out.append(header + (f' {int(action["transition_at_start"])}' if extended_protocol else '')
                   + (f' {int(action["automatic"])}' if automatic_processes else ''))
        for phase in ('at_start', 'over_all', 'at_end'):
            terms = action['conditions'][phase]
            out.extend([str(len(terms)), *(encode(e) for e in terms)])
        for phase in ('at_start', 'at_end'):
            terms = action['effects'][phase]
            out.extend([str(len(terms)), *(effect(e) for e in terms)])
        out.append(str(len(action['outcomes'])))
        for outcome in action['outcomes']:
            out.append(f'{json.dumps(outcome["name"])} {float(outcome["probability"])} {outcome["reward"]} {int(outcome["restore_start"])}')
            if immediate_outcomes:
                out.append(str(int(outcome['finish_at_start'])))
            out.extend([str(len(outcome['effects'])), *(effect(e) for e in outcome['effects'])])
            out.append(str(len(outcome['delayed'])))
            for delay, effects_ in outcome['delayed']:
                out.extend([f'{ticks(delay)} {len(effects_)}', *(effect(e) for e in effects_)])
            if extended_protocol:
                out.extend([str(len(outcome['completion_effects'])), *(effect(e) for e in outcome['completion_effects'])])
        out.append(str(len(action['observations'])))
        out.extend(encode(f) + ' ' + str(fact_ids[atom(a)]) for f, a in action['observations'])
    out.append(str(len(tils)))
    out.extend(f'{ticks(t)} {effect(e)}' for t, e in sorted(tils, key=lambda x: x[0]))
    out.extend([str(len(goals)), *(encode(g) for g in goals)])
    if task_annotations:
        out.append(str(len(milestones)))
        out.extend(f'{json.dumps(name)} {float(value)} {encode(condition)}'
                   for name, value, condition in milestones)
        out.append(str(len(deadlines)))
        out.extend(f'{json.dumps(name)} {ticks(time)} {encode(condition)}'
                   for name, time, condition in deadlines)
    return '\n'.join(out) + '\n', {'instance': problem['name'], 'domain': domain['name'], 'actions': len(grounded),
                                    'facts': len(fact_list), 'prior_groups': len(groups), 'time_scale': scale,
                                    'prior_populations': len(populations),
                                    'failure_penalty': failure_penalty,
                                    'reward_milestones': len(milestones), 'goal_deadlines': len(deadlines),
                                    'automatic_processes': sum(a['automatic'] for a in grounded),
                                    'stochastic_actions': sum(sum(o['probability'] > 0 for o in a['outcomes']) > 1 for a in grounded)}
