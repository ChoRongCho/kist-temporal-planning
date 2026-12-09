"""One determinization of the grounded MDP at a TP-MCTS leaf.

Signed literals use f for true and ~f for false. Probability groups are
independent; within a group the first matching case is used, as in Model::step.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from random import Random

from .pddl_adapter import InputError


def literals(positive, negative):
    return frozenset(positive) | frozenset(~f for f in negative)


def compatible(a, b):
    return all(~f not in b for f in a)


def subtract(cube, prior):
    """Disjoint cubes for cube AND NOT prior (first-matching-case semantics)."""
    if not compatible(cube, prior):
        yield cube
        return
    for literal in sorted(prior - cube):
        yield cube | {~literal}
        cube = cube | {literal}


@dataclass(frozen=True)
class End:
    pre: frozenset
    effects: frozenset


@dataclass(frozen=True)
class Operator:
    name: str
    start_id: int
    end_id: int
    start: End
    end: End
    invariant: frozenset
    lo: Fraction
    hi: Fraction


class GroundTask:
    def __init__(self, model, source=None):
        self.model = model
        self.actions = model['actions']
        self.n = model['n']
        self.goals = frozenset(model['goals'])
        self.initial = frozenset(model['initial'])
        self.timed = frozenset(model['timed'])
        self.deadline = Fraction(model['deadline']) if model['deadline'] is not None else None
        # FiniteInput also has a planner horizon. Its PDDL task already carries
        # its own timed literals; never add the search setting as a new TIL.
        self.pddl_deadline = None if hasattr(source, 'decode_ids') else self.deadline
        self.gap = Fraction(model['gap'])
        self.stage_pre = {}
        self.invariants = {}
        self.start_outcome_holds = {}
        self.required_ends = set()
        self.ignore = set()
        self.execution_counters = set()
        self.pddl_effects = None
        if hasattr(source, 'decode_ids'):
            # Recover physical PDDL predicates and invariants before start/end splitting.
            keep = {i for i, f in source.decode_ids.items() if f[0] != '@idle' and f[0] != '@calendar-started'}
            self.ignore = set(range(self.n)) - keep
            self.required_ends = {a[1] for i,a in enumerate(self.actions) if a[0] == 1 and i not in self.timed}
            lookup = {f: i for i, f in source.decode_ids.items()}
            self.pddl_effects = {}
            for i, snap in enumerate(source.actions):
                if self.actions[i][0] in (1, 2):
                    stage, name = snap.name.split('_', 1)
                    effects = dict(source.by_name[name].effects[stage])
                    self.pddl_effects[i] = frozenset(
                        lookup[f] if sign else ~lookup[f] for f, sign in effects.items()
                        if lookup[f] in keep)
                if self.actions[i][0] == 1:
                    variant = source.by_name[snap.name.split('_', 1)[1]]
                    def terms(phase):
                        return frozenset(lookup[f] if sign else ~lookup[f]
                                         for f, sign in variant.conditions[phase] if f in lookup)
                    self.invariants[i] = terms('overall')
                    self.stage_pre[i] = terms('start')
                    self.stage_pre[self.actions[i][1]] = terms('end')
        elif hasattr(source, 'invariants'):
            # A durative PDDL operator already pairs start/end and protects its
            # invariants. Do not count the compiler's locks again as work.
            self.ignore = {i for i,name in enumerate(source.fact_names)
                           if name.startswith(('(__idle ', '(__calendar_installed ', '(__execution '))}
            idle_goals = self.goals.intersection(source.idles)
            self.required_ends = {i for i,a in enumerate(self.actions)
                                  if a[0] == 2 and idle_goals.intersection(a[8])}
            by_execution = {}
            for (f, sign), executions in source.invariants.items():
                for ex in executions:
                    by_execution.setdefault(ex, set()).add(f if sign else ~f)
            self.invariants = {i: frozenset(by_execution.get(a[2], ())) for i, a in enumerate(self.actions)}
            # A stochastic start can be represented in the native input as an
            # instant draw followed immediately by one outcome-specific duration.
            starts = {meta['source']: i for i, meta in enumerate(source.metadata)
                      if meta.get('stage') == 'instant' and 'source' in meta}
            for i, a in enumerate(self.actions):
                meta = source.metadata[i]
                if a[5] and meta.get('kind') == 'hold':
                    triggers = [f for f in a[6] if source.fact_names[f].startswith('(__hold_trigger ')]
                    if len(triggers) == 1 and set(a[6]) == set(triggers):
                        self.start_outcome_holds[triggers[0]] = (starts[meta['source']], i)
            from .yaml_grounding import atom
            for i,a in enumerate(self.actions):
                meta=source.metadata[i]
                if a[0] not in (0,1,2) or 'source' not in meta: continue
                conditions=source.data['grounded'][meta['source']]['conditions']
                phase='at_end' if a[0]==2 else 'at_start'
                explicit=set()
                for expr in conditions[phase]:
                    literal=expr[1] if expr[0]=='not' else expr
                    if not all(isinstance(term,str) for term in literal): continue
                    f=source.ids.get(atom(literal))
                    if f is not None: explicit.add(~f if expr[0]=='not' else f)
                invariant = self.invariants.get(i, set())
                if a[0] == 0:
                    for instant, hold in self.start_outcome_holds.values():
                        if instant == i:
                            invariant = self.invariants.get(hold, set())
                            break
                self.stage_pre[i]=literals(a[6],a[7])-(invariant-explicit)
        elif hasattr(source,'snap_labels'):
            # fact_index sorts original fluent expressions lexicographically.
            # Read stage and invariant conditions directly from the source PDDL.
            def key(f):
                fn=source.restore('fluents',f[0])
                args=', '.join(source.restore('objects',x) for x in f[1:])
                return f'{fn}({args})' if args else fn
            facts=[]
            for fn,params in source.predicates.items():
                domains=[[o for o,oty in source.objects.items() if typ=='object' or oty==typ]
                         for typ in params.values()]
                facts.extend((fn,*args) for args in product(*domains))
            tokens={a[2] for a in self.actions if a[0] in (1,2)}
            physical=sorted(set(range(self.n))-tokens)
            if len(physical)!=len(facts): raise InputError('Paper bundle physical fact count disagrees with native model')
            lookup=dict(zip(sorted(facts,key=key),physical))
            self.bundle_facts = lookup
            if {lookup[f] for f,v in source.initial if v}!=self.initial or {lookup[f] for f in source.goals}!=self.goals:
                raise InputError('Paper bundle fact order disagrees with native initial state or goals')
            # A paired end already identifies its own start. A negative guard
            # on another running operation, however, is a real concurrency
            # restriction of the reference problem and needs its start/end writes.
            self.execution_counters = {f for a in self.actions for f in a[7] if f in tokens}
            self.ignore=tokens-self.execution_counters
            schemas={source.restore('actions',name):a for name,a in source.actions.items()}
            for i,label in enumerate(source.snap_labels):
                stage=self.actions[i][0]
                if stage==3: continue
                name=label.split('_',1)[1] if stage in (1,2) else label
                phases=schemas[name]['conditions']
                def terms(phase):
                    return frozenset(lookup[f] if pos else ~lookup[f] for f,pos in phases.get(phase,()))
                running_guards = {~f for f in self.actions[i][7] if f in self.execution_counters}
                self.stage_pre[i]=terms('end' if stage==2 else 'start') | running_guards
                self.invariants[i]=terms('overall')
        self.goals -= self.ignore
        self.initial -= self.ignore
        self.ignore = literals(self.ignore, self.ignore)
        writable = set()
        for action in self.actions:
            writable.update(action[8], action[9])
            for group in action[10]:
                for _, _, outcomes in group:
                    for probability, plus, minus in outcomes:
                        if probability:
                            writable.update(plus, minus)
        static = set(range(self.n)) - writable
        self.impossible = literals(static - self.initial, static & self.initial)

    def signed_state(self, true):
        true = frozenset(true)
        return (true | frozenset(~f for f in range(self.n) if f not in true)) - self.ignore

    def installed_initial_state(self):
        state = set(self.initial)
        for i in sorted(self.timed):
            state.update(self.actions[i][8])
            state.difference_update(self.actions[i][9])
        return state

    def sample(self, seed):
        rng = Random(seed) if seed is not None else None
        scenario = []
        for action in self.actions:
            choices = []
            for group in action[10]:
                rows = []
                for _, _, outcomes in group:
                    positive = [i for i, (p, _, _) in enumerate(outcomes) if p > 0]
                    if len(positive) <= 1:
                        rows.append(positive[0] if positive else -1)
                    else:
                        rows.append(rng.choices(positive, weights=[outcomes[i][0] for i in positive])[0])
                choices.append(rows)
            scenario.append(choices)
        return scenario

    def endpoints(self, i, choices, *, history=False):
        a = self.actions[i]
        pre = self.stage_pre.get(i,literals(a[6], a[7]))
        options = [(pre, set(), set())]
        for g, group in enumerate(a[10]):
            branches, previous = [], []
            for c, (pos, neg, outcomes) in enumerate(group):
                guard = literals(pos, neg)
                if not history or c == choices[g][0]:
                    k = choices[g][1] if history else choices[g][c]
                    _, plus, minus = outcomes[k] if k >= 0 else (1, (), ())
                    cubes = [guard]
                    for old in previous:
                        cubes = [x for cube in cubes for x in subtract(cube, old)]
                    branches.extend((cube, set(plus), set(minus)) for cube in cubes)
                previous.append(guard)
            options = [(p | q, add | add2, delete | delete2)
                       for (p, add, delete), (q, add2, delete2) in product(options, branches)
                       if compatible(p, q)]
        for p, plus, minus in options:
            if p & self.impossible:
                continue
            # Native order: deterministic assignments first, sampled add then delete.
            added = ((set(a[8]) - set(a[9])) | plus) - minus
            deleted = (set(a[9]) - plus) | minus
            yield End(p - self.ignore, literals(added, deleted) - self.ignore)

    def operators(self, scenario):
        result = []
        for i, a in enumerate(self.actions):
            if a[0] not in (0, 1) or i in self.timed:
                continue
            ends = self.endpoints(a[1], scenario[a[1]]) if a[0] == 1 else [End(frozenset(), frozenset())]
            for j, (start, end) in enumerate(product(self.endpoints(i, scenario[i]), ends)):
                result.append(Operator(f'a{i}v{j}', i, a[1], start, end, self.invariants.get(i, frozenset()),
                                       Fraction(a[3]), Fraction(a[4])))
        return result

    def calendar(self, scenario):
        result = []
        for i in sorted(self.timed):
            a = self.actions[i]
            end_id = a[1]
            (end,) = self.endpoints(end_id, scenario[end_id])
            token = a[2]
            result.append((Fraction(a[3]), end_id, End(end.pre-{token}, end.effects-{~token})))
        return result

    def matches_pddl_effects(self, scenario, history):
        """The original PDDL is usable only for a matching past AND sampled future."""
        if self.pddl_effects is None:
            return False
        for i, _, event in history:
            if event.effects != self.pddl_effects.get(i):
                return False
        for i, expected in self.pddl_effects.items():
            if any(e.effects != expected for e in self.endpoints(i, scenario[i])):
                return False
        return True

    def prefix(self, request):
        state = self.installed_initial_state()
        rows = []
        for action, time, choices in request['pddl_prefix']:
            before = self.signed_state(state)
            matches = [e for e in self.endpoints(action, choices, history=True) if e.pre <= before]
            if len(matches) != 1:
                raise InputError(f'A realized endpoint has {len(matches)} matching guards at action {action}')
            event = matches[0]
            state.update(f for f in event.effects if f >= 0)
            state.difference_update(~f for f in event.effects if f < 0)
            rows.append((action, Fraction(time), event))
        if self.signed_state(state) != self.signed_state(request['state']):
            raise InputError('Replayed outcomes do not reproduce the TP-MCTS leaf state')
        return rows
