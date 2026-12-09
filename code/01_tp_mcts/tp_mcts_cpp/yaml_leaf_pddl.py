"""Keep physical PDDL action schemas when determinizing propositional MDP actions."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from .leaf_pddl import sec
from .yaml_grounding import atom, parse, substitute


def conjunction(terms):
    return '(and' + ''.join(' ' + term for term in terms) + ')'


def signed(term):
    parts = parse(term)
    return (parts[1], False) if parts[0] == 'not' else (parts, True)


def expression(node):
    return '(' + ' '.join(map(expression, node)) + ')' if isinstance(node, list) else node


def static_effects(terms, binding, data):
    resolved = []
    for term in terms:
        node = parse(term)
        if node[0] == 'when':
            guard = substitute(node[1], binding)
            positive = guard[0] != 'not'
            literal = guard if positive else guard[1]
            if literal[0] not in data['domain']['predicates'] or literal[0] in data['dynamic_predicates']:
                return None
            if (atom(literal) in data['public']) != positive:
                continue
            term = expression(node[2])
        resolved.append(term)
    return tuple(resolved)


def phases(schema, outcome):
    """PDDL effects for one occurrence of the selected physical outcome."""
    start = list(schema['effects'].get('at_start', ()))
    end = list(schema['effects'].get('at_end', ()))
    if outcome.get('delayed_effects') or outcome.get('parameters') or outcome.get('finish_at_start'):
        return None
    if schema.get('transition', {}).get('timing') == 'at_start':
        start.extend(outcome.get('effects', ()))
        end.extend(outcome.get('completion_effects', ()))
    else:
        if outcome.get('restore_start'):
            # Restore only the writes made by this occurrence. A rollback
            # depending on an unknown prior fact needs the grounded case split.
            known = {}
            for term in schema['conditions'].get('at_start', ()):
                fact, _ = signed(term)
                if all(isinstance(x, str) for x in fact):
                    known[tuple(fact)] = term
            end = []
            for term in start:
                fact, _ = signed(term)
                if not all(isinstance(x, str) for x in fact):
                    return None
                original = known.get(tuple(fact))
                if original is None:
                    return None
                end.append(original)
        end.extend(outcome.get('effects', ()))
    return start, end


class YamlLeafPddl:
    def __init__(self, source):
        self.source = source
        self.data = d = source.data
        self.schemas = d['domain']['actions']
        self.available = not (source.bounded or d['deadlines'] or d['numeric'] or
                              any(a['automatic'] for a in d['grounded']))
        self.choices = []
        self.draws = defaultdict(list)
        self._last_order_key = None
        self._last_order = None
        if not self.available:
            return
        for a in d['grounded']:
            schema = self.schemas[a['name'].split()[0]]
            declared = schema.get('transition', {}).get('outcomes', [{}])
            outcomes = [o for o in declared if Fraction(str(o.get('probability', 1))) > 0]
            # A quantified alternative may produce different ground effects.
            if (any(o.get('parameters') for o in outcomes) or
                    len(outcomes) != sum(o['probability'] > 0 for o in a['outcomes'])):
                self.available = False
                return
            self.choices.append(outcomes)
        for i, meta in enumerate(source.metadata):
            j = meta.get('source')
            if j is None or meta.get('kind') == 'hold':
                continue
            draw = 'instant' if d['grounded'][j]['transition_at_start'] else 'end'
            if meta.get('stage') == draw:
                self.draws[j].append(i)

    def graph_order(self, scenario):
        """Use the deterministic grounder's fact traversal and equal-time achiever order."""
        if not self.available:
            return None
        # The prefix cannot change the grounding of a sampled future. Reuse the
        # last grounding for repeated evaluations without a growing scenario cache.
        key = tuple(tuple(tuple(group) for group in action) for action in scenario)
        if key == self._last_order_key:
            return self._last_order
        projection = self.project(scenario, {'pddl_prefix': []})
        order = None
        if projection is not None:
            from .finite_input import FiniteInput
            with TemporaryDirectory() as tmp:
                dom, prob = Path(tmp)/'domain.pddl', Path(tmp)/'problem.pddl'
                dom.write_text(projection[0])
                prob.write_text(projection[1])
                physical = FiniteInput(dom, prob)
            symbols = physical.fluent_symbols()
            names = [tuple(name[1:-1].split()) for name in self.source.fact_names]
            ids = sorted(range(len(names)), key=lambda i: (names[i] not in symbols, symbols.get(names[i], names[i])))
            operators = {}
            for i, op in enumerate(physical.physical.actions):
                schema = op.schema if op.schema in self.schemas else op.schema.rsplit('-outcome-', 1)[0]
                operators[' '.join((schema, *op.arguments))] = i
            order = ({f: rank for rank, f in enumerate(ids)}, operators)
        self._last_order_key, self._last_order = key, order
        return order

    def project(self, scenario, request):
        if not self.available:
            return None
        data = self.data
        choice = {}
        groups = defaultdict(lambda: defaultdict(list))
        for j, action in enumerate(data['grounded']):
            indices = {value for i in self.draws[j] for group in scenario[i] for value in group}
            if not indices and len(self.choices[j]) == 1:
                indices = {0}
            if len(indices) != 1:
                return None  # Outcome depends on a guard in this particular scenario.
            k, = indices
            if k < 0:
                return None
            choice[j] = k
            schema_name, *args = action['name'].split()
            schema = self.schemas[schema_name]
            effect = phases(schema, self.choices[j][k])
            if effect is None:
                return None
            binding = dict(zip(schema['parameters'], args))
            effects = tuple(static_effects(terms, binding, data) for terms in effect)
            if None in effects:
                return None
            groups[schema_name][effects].append(j)

        decl = data['domain']['predicates']
        predicates = ['(' + ' '.join([p, *params]) + ')' for p, params in decl.items()]
        initial = list(data['problem']['initial_state']['facts'])
        initial.extend(f"(at {sec(Fraction(str(t['time'])))} {t['effect']})"
                       for t in data['problem'].get('timed_initial_literals', ()))
        times = sorted({at for at, _ in data['tils']})
        names, definitions = {}, []
        for schema_name, schema in self.schemas.items():
            by_outcome = groups[schema_name]
            for k, (effect, groundings) in enumerate(by_outcome.items()):
                name = schema_name if len(by_outcome) == 1 else f'{schema_name}-outcome-{k}'
                pre = [f'({stage} {term})' for stage, key in
                       [('at start', 'at_start'), ('over all', 'over_all'), ('at end', 'at_end')]
                       for term in schema['conditions'].get(key, ())]
                params = ' '.join(schema['parameters'])
                if len(by_outcome) > 1:
                    binding = 'forecast-binding-' + name
                    if binding in decl or name in self.schemas:
                        return None
                    predicates.append(f'({binding} {params})')
                    pre.append(f'(at start ({binding} {params}))')
                for j in groundings:
                    args = data['grounded'][j]['name'].split()[1:]
                    names[j] = '(' + ' '.join([name, *args]) + ')'
                    if len(by_outcome) > 1:
                        initial.append('(' + ' '.join([binding, *args]) + ')')
                effects = [f'({stage} {term})' for stage, terms in zip(('at start', 'at end'), effect)
                           for term in terms]
                definitions.append(f'(:durative-action {name} :parameters ({params}) '
                                   f':duration (= ?duration {schema["duration"]}) '
                                   f':condition {conjunction(pre)} :effect {conjunction(effects)})')

        rows, expected = [], []
        for i, at, realized in request['pddl_prefix']:
            meta = self.source.metadata[i]
            at = Fraction(at)
            if meta.get('kind') == 'calendar':
                expected.append((f'TIL {times.index(at)}', at))
                continue
            j = meta['source']
            if any(outcome != choice[j] for _, outcome in realized):
                return None  # The observed past needs its own occurrence in the PDDL.
            stage = meta['stage']
            if meta.get('kind') == 'hold' and stage == 'start':
                continue
            stage = 'start' if stage == 'instant' else stage
            label = names[j]
            if stage == 'start':
                duration = data['grounded'][j]['duration']
                rows.append(f'{sec(at)}: {label} [{sec(duration)}]\n')
            expected.append((f'{label} {stage}', at))
        domain = ('(define (domain forecast) (:requirements :strips :durative-actions '
                  ':negative-preconditions :timed-initial-literals) (:predicates ' +
                  ' '.join(predicates) + ')\n' + '\n'.join(definitions) + ')\n')
        problem = ('(define (problem leaf) (:domain forecast) (:objects ' +
                   ' '.join(data['problem']['objects']) + ') (:init ' + ' '.join(initial) +
                   ') (:goal ' + conjunction(data['problem']['goal']) + ') (:metric minimize (total-time)))\n')
        return domain, problem, ''.join(rows), expected
