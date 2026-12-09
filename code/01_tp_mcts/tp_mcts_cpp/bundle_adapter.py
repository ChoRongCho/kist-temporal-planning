"""Read exported paper benchmarks, without importing a benchmark generator.

The PDDL supplies all deterministic semantics. extensions-2 supplies the allowed
groundings and additional stochastic effects. Original symbol names and action
order are restored so native IDs and seeded random streams remain comparable.
"""
import itertools
import json
import math
import re
from pathlib import Path

from .pddl_adapter import InputError, conjunction, literal, sexpr, timed, typed


def fields(value, allowed, required=()):
    if not isinstance(value, dict) or set(value) - set(allowed) or set(required) - set(value):
        raise InputError(f"Invalid fields; expected {sorted(allowed)}, required {sorted(required)}")


def read_config(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise InputError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    config = json.loads(Path(path).read_text(), object_pairs_hook=pairs)
    fields(config, {'format', 'deadline', 'groundings', 'actions', 'symbols', 'experiment'},
           {'format', 'deadline', 'groundings'})
    if config['format'] != 'tp-mcts-extensions-2':
        raise InputError('C++ bundle input requires tp-mcts-extensions-2')
    if type(config['deadline']) is not int or config['deadline'] <= 0:
        raise InputError('Bundle deadline must be a positive integer')
    return config


def sections(path, header, allowed):
    root = sexpr(path)
    if len(root) < 2 or root[0] != 'define' or len(root[1]) != 2 or root[1][0] != header:
        raise InputError(f'Expected (define ({header} name) ...)')
    result, actions = {}, {}
    for section in root[2:]:
        if not section or section[0] not in allowed:
            raise InputError(f'Unsupported PDDL section: {section}')
        if section[0] in (':action', ':durative-action'):
            if section[1] in actions:
                raise InputError(f'Duplicate action template: {section[1]}')
            actions[section[1]] = section
        else:
            if section[0] in result:
                raise InputError(f'Duplicate section: {section[0]}')
            result[section[0]] = section[1:]
    return root[1][1], result, actions


class Bundle:
    def __init__(self, domain, problem, config, max_groundings=200000):
        self.config = read_config(config)
        self.domain, ds, templates = sections(domain, 'domain',
            {':requirements', ':types', ':constants', ':predicates', ':action', ':durative-action'})
        self.templates = templates
        self.name, ps, _ = sections(problem, 'problem', {':domain', ':objects', ':init', ':goal'})
        if ps.get(':domain') != [self.domain]:
            raise InputError('Problem domain does not match domain.pddl')
        supported = {':strips', ':typing', ':equality', ':negative-preconditions', ':durative-actions'}
        if set(ds.get(':requirements', [])) - supported:
            raise InputError('Unsupported bundle PDDL requirements')
        self.types = dict(typed(ds.get(':types', [])))
        if any(parent != 'object' for parent in self.types.values()):
            raise InputError('Bundle reader does not support type inheritance')
        self.types.setdefault('object', None)
        self.objects = dict(typed(ds.get(':constants', []) + ps.get(':objects', [])))
        if set(self.objects.values()) - set(self.types):
            raise InputError('Object has unknown type')
        self.predicates = {}
        for declaration in ds.get(':predicates', []):
            if declaration[0] in self.predicates or declaration[0] == '=':
                raise InputError('Duplicate/reserved predicate')
            parameters = dict(typed(declaration[1:]))
            if set(parameters.values()) - set(self.types):
                raise InputError('Unknown predicate parameter type')
            self.predicates[declaration[0]] = parameters
        self.initial = [literal(item) for item in ps.get(':init', [])]
        if len(ps.get(':goal', [])) != 1:
            raise InputError('Expected one goal expression')
        self.goals = []
        for item in conjunction(ps[':goal'][0]):
            atom, value = literal(item)
            if not value:
                raise InputError('Bundle requires positive goals')
            self.goals.append(atom)
        if not self.goals:
            raise InputError('Bundle needs a goal')
        symbols = self.config.get('symbols', {})
        fields(symbols, {'types', 'objects', 'fluents', 'templates', 'actions'})
        self.original = {}
        for category, mapping in symbols.items():
            if not isinstance(mapping, dict) or any(not isinstance(v, str) for v in mapping.values()):
                raise InputError('Symbol mapping must contain strings')
            if len(set(mapping.values())) != len(mapping):
                raise InputError('Symbol mapping must be one-to-one')
            self.original[category] = {value: name for name, value in mapping.items()}
        entries = self.config['groundings']
        if not isinstance(entries, list) or len(entries) > max_groundings:
            raise InputError('Invalid or excessive bundle groundings')
        self.actions = {}
        for entry in entries:
            fields(entry, {'action', 'arguments', 'name'}, {'action', 'arguments', 'name'})
            if entry['action'] not in templates or entry['name'] in self.actions:
                raise InputError('Unknown template or duplicate grounding name')
            node = templates[entry['action']]
            durative = node[0] == ':durative-action'
            required = {':parameters', ':effect', ':duration', ':condition'} if durative else {
                ':parameters', ':effect', ':precondition'}
            action_fields = dict(zip(node[2::2], node[3::2]))
            if len(node[2:]) % 2 or len(action_fields) != len(node[2::2]) or set(action_fields) != required:
                raise InputError(f'Invalid fields in action {node[1]}')
            params = dict(typed(action_fields[':parameters']))
            args = entry['arguments']
            if not isinstance(args, list) or len(args) != len(params) or any(
                obj not in self.objects or (typ != 'object' and self.objects[obj] != typ)
                for obj, typ in zip(args, params.values())):
                raise InputError('Invalid grounding arguments/types')
            binding = dict(zip(params, args))
            def ground(stages):
                return {stage: [(tuple(binding.get(x, x) for x in fact), value)
                                for fact, value in terms] for stage, terms in stages.items()}
            conditions = timed(action_fields[':condition']) if durative else {
                'start': [literal(item) for item in conjunction(action_fields[':precondition'])]}
            effects = timed(action_fields[':effect'], effect=True) if durative else {
                'end': [literal(item) for item in conjunction(action_fields[':effect'])]}
            conditions, effects = ground(conditions), ground(effects)
            for stage, terms in conditions.items():
                kept = []
                for fact, value in terms:
                    if fact[0] == '=':
                        if len(fact) != 3 or any(obj not in self.objects for obj in fact[1:]):
                            raise InputError('Invalid equality')
                        if (fact[1] == fact[2]) != value:
                            raise InputError('Explicit grounding violates equality')
                    else:
                        kept.append((fact, value))
                conditions[stage] = kept
            duration = None
            if durative:
                expr = action_fields[':duration']
                if len(expr) != 3 or expr[:2] != ['=', '?duration'] or not re.fullmatch(r'[1-9][0-9]*', expr[2]):
                    raise InputError('Bundle requires fixed positive integer durations')
                duration = int(expr[2])
            self.actions[entry['name']] = dict(kind='durative' if durative else 'instantaneous',
                schema=entry['action'], arguments=args, duration=duration, conditions=conditions, effects=effects)
        overrides = self.config.get('actions', {})
        if not isinstance(overrides, dict) or set(overrides) - set(self.actions):
            raise InputError('Probability override refers to an unknown grounding')
        for override in overrides.values():
            fields(override, {'probabilistic_effects'}, {'probabilistic_effects'})
        self.grounding_candidates = len(entries)

    def restore(self, category, name):
        return self.original.get(category, {}).get(name, name)

    def to_tp_mcts(self, deadline=None):
        from .model_compiler import load_model_compiler
        up, _ = load_model_compiler()
        s = up.shortcuts
        problem = up.model.Problem(self.name)
        types = {name: s.UserType(self.restore('types', name)) for name in self.types}
        objects = {name: up.model.Object(self.restore('objects', name), types[typ])
                   for name, typ in self.objects.items()}
        problem.add_objects(objects.values())
        fluents = {}
        for name, params in self.predicates.items():
            fluents[name] = s.Fluent(self.restore('fluents', name), s.BoolType(),
                                    **{p.lstrip('?'): types[t] for p, t in params.items()})
            problem.add_fluent(fluents[name], default_initial_value=False)

        def atom(tokens):
            if tokens[0] not in fluents or len(tokens) - 1 != len(self.predicates[tokens[0]]):
                raise InputError(f'Unknown predicate or arity: {tokens}')
            for obj, typ in zip(tokens[1:], self.predicates[tokens[0]].values()):
                if obj not in objects or typ != 'object' and self.objects[obj] != typ:
                    raise InputError(f'Unknown/mistyped object: {tokens}')
            return fluents[tokens[0]](*(objects[obj] for obj in tokens[1:]))

        seen = set()
        for tokens, value in self.initial:
            fluent = atom(tokens)
            if fluent in seen:
                raise InputError('Duplicate initial assignment')
            seen.add(fluent)
            problem.set_initial_value(fluent, value)
        timings = dict(start=s.StartPreconditionTiming, overall=s.OverallPreconditionTiming,
                       end=s.EndPreconditionTiming)
        for name, definition in self.actions.items():
            durative = definition['kind'] == 'durative'
            action = (up.model.DurativeAction if durative else up.model.InstantaneousAction)(self.restore('actions', name))
            if durative:
                action.set_fixed_duration(definition['duration'])
            for phase, terms in definition['conditions'].items():
                for tokens, value in terms:
                    if durative:
                        action.add_precondition(timings[phase](), atom(tokens), value)
                    else:
                        action.add_precondition(atom(tokens), value)
            for phase, terms in definition['effects'].items():
                method = action.add_start_effect if phase == 'start' else action.add_effect
                for tokens, value in terms:
                    method(atom(tokens), value)
            for group in self.config.get('actions', {}).get(name, {}).get('probabilistic_effects', []):
                self.add_probability(action, group, atom)
            problem.add_action(action)
        for tokens in self.goals:
            problem.add_goal(atom(tokens))
        actual_deadline = self.config['deadline'] if deadline is None else deadline
        problem.set_deadline(s.Timing(delay=actual_deadline, timepoint=s.Timepoint(s.TimepointKind.START)))
        return problem

    @staticmethod
    def add_probability(action, group, atom):
        fields(group, {'fluents', 'cases'}, {'fluents', 'cases'})
        declared = [atom(tokens) for tokens in group['fluents']]
        if not declared or not group['cases']:
            raise InputError('Probability group needs fluents and cases')
        def assignment(item):
            fields(item, {'atom', 'value'}, {'atom', 'value'})
            if type(item['value']) is not bool:
                raise InputError('Probability literals must be Boolean')
            return atom(item['atom']), item['value']
        cases = []
        for case in group['cases']:
            fields(case, {'when', 'outcomes'}, {'when', 'outcomes'})
            guard = [assignment(item) for item in case['when']]
            if len({f for f, _ in guard}) != len(guard):
                raise InputError('Duplicate probability guard')
            outcomes = {}
            for outcome in case['outcomes']:
                fields(outcome, {'probability', 'effects'}, {'probability', 'effects'})
                p = outcome['probability']
                if type(p) not in (int, float) or not math.isfinite(p) or not 0 <= p <= 1 or p in outcomes:
                    raise InputError('Invalid/duplicate probability (upstream uses probability keys)')
                effects = [assignment(item) for item in outcome['effects']]
                # Upstream Machine Shop callbacks can write additional known
                # facts beyond pe.fluents. Preserve that declaration verbatim:
                # the original mutex compiler uses it, too.
                if len(dict(effects)) != len(effects):
                    raise InputError('Duplicate probability effect')
                outcomes[p] = dict(effects)
            if not math.isclose(sum(outcomes), 1, rel_tol=0, abs_tol=1e-9):
                raise InputError('Probabilities must sum to one')
            cases.append((guard, outcomes))
        variables = sorted({f for guard, _ in cases for f, _ in guard}, key=str)
        if len(variables) > 16:
            raise InputError('Probability validation limit exceeded (16 guard facts)')
        for bits in itertools.product((False, True), repeat=len(variables)):
            values = dict(zip(variables, bits))
            if sum(all(values[f] == v for f, v in guard) for guard, _ in cases) != 1:
                raise InputError('Probability cases must be exclusive and exhaustive')
        def probability_function(state, actual_params, rules=cases):
            for guard, outcomes in rules:
                if all((f in state.predicates) == v for f, v in guard):
                    return {p: changes.copy() for p, changes in outcomes.items()}
            raise InputError('No matching probability case')
        action.add_probabilistic_effect(declared, probability_function)
