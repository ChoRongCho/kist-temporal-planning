"""HOPS-style single-outcome compilation + temporal best-first replanning.

The original FF executable is replaced by local relaxed-plan guided search over
our common temporal simulator. This is a documented adaptation, not original FF.
"""
import heapq
import itertools
import math
import random
from baseline_runtime.budget import Budget
from baseline_runtime.model import Decision, holds


class HOPSPlanner:
    name = 'HOPS-temporal-adaptation'

    def __init__(self, model, *, seed=0, search_time=.1, iterations=300, depth=30,
                 epsilon=.1, **_):
        if not 0 <= epsilon <= 1:
            raise ValueError('epsilon must be in [0,1]')
        self.model, self.rng = model, random.Random(seed)
        self.search_time, self.iterations, self.depth = search_time, iterations, depth
        self.epsilon = epsilon
        self.counts = {}
        self.compilation = {}
        self.queue = []
        self.expected = None
        self.replans = 0
        self.stats = {}

    def _pick(self, action, phase, group, case, outcomes):
        key = action, phase, group, case
        if key not in self.compilation:
            possible = [i for i, o in enumerate(outcomes) if o.probability > 0]
            counts = self.counts.get(key, [0] * len(outcomes))
            # Dirichlet alpha_i=2: MAP_i=(n_i+1)/(N+K).
            if self.rng.random() < self.epsilon:
                index = self.rng.choice(possible)
            else:
                index = max(possible, key=lambda i: (counts[i] + 1, -i))
            self.compilation[key] = index
        return self.compilation[key]

    def probabilities(self, key, size):
        counts = self.counts.get(key, [0] * size)
        return [(n + 1) / (sum(counts) + size) for n in counts]

    def relaxed_plan(self, state):
        targets = {c for g in state.goals for c in g.conditions}
        names = {n for n, _ in targets}
        for a in self.model.actions.values():
            names.update(n for pairs in (a.start, a.overall, a.end, a.start_effects, a.end_effects)
                         for n, _ in pairs)
        known = {(n, n in state.facts) for n in names}
        known.update(('@running:' + r.action, True) for r in state.running)
        operators = []
        for a in self.model.actions.values():
            def effects(phase):
                deterministic = a.start_effects if phase == 'start' else a.end_effects
                gs = a.start_groups if phase == 'start' else a.end_groups
                result = set(deterministic)
                for i, group in enumerate(gs):
                    ci, case = group.case(state.facts)
                    result.update(case.outcomes[self._pick(a.name, phase, i, ci, case.outcomes)].effects)
                return result
            running = ('@running:' + a.name, True)
            operators.append(('start:' + a.name, set(a.start), effects('start') | {running}))
            operators.append(('end:' + a.name, set(a.end) | {running}, effects('end')))
            if a.cleanup:
                operators.append(('interrupt:' + a.name, set(a.cleanup.conditions) | {running}, set(a.cleanup.effects)))
        achiever = {}
        initial = set(known)
        while not targets.issubset(known):
            added = set()
            for label, pre, eff in operators:
                if pre.issubset(known):
                    for literal in eff - known:
                        if literal not in achiever:
                            achiever[literal] = (label, pre)
                        added.add(literal)
            if not added:
                return math.inf
            known.update(added)
        selected, seen = set(), set()
        def extract(lit):
            if lit in initial or lit in seen:
                return
            seen.add(lit)
            label, pre = achiever[lit]
            selected.add(label)
            for p in pre:
                extract(p)
        for target in targets:
            extract(target)
        return len(selected)

    def choose(self, state):
        self.stats = {'replans': self.replans, 'expanded': 0, 'cache_hit': False}
        if self.queue and state == self.expected and self.queue[0] in self.model.legal(state):
            decision = self.queue.pop(0)
            self.expected = self.model.step(state, decision, self.rng, self._pick).state
            self.stats['cache_hit'] = True
            return decision
        self.queue = []
        self.compilation = {}
        self.replans += 1
        budget = Budget(self.search_time, self.iterations)
        serial = itertools.count()
        initial_h = self.relaxed_plan(state)
        if not math.isfinite(initial_h):
            # A most-likely failure-only compilation can be a dead end even
            # when the real stochastic action is retryable. Do not repeatedly
            # abort that action merely because the relaxed graph is empty.
            legal = self.model.legal(state)
            decision = Decision('wait') if state.running else next(
                (c for c in legal if c.kind == 'start'), Decision('wait'))
            self.expected = self.model.step(state, decision, self.rng, self._pick).state
            self.stats = {'replans': self.replans, 'expanded': 0, 'cache_hit': False,
                          'compiled_dead_end': True, 'plan_length': 0}
            return decision
        queue = [(initial_h, 0, next(serial), state, ())]
        seen = {state}
        best = None
        while queue and budget.take():
            h, level, _, current, path = heapq.heappop(queue)
            if current.failure:
                continue
            if self.model.success(current):
                best = path
                break
            if level >= self.depth:
                continue
            for decision in self.model.legal(current):
                result = self.model.step(current, decision, self.rng, self._pick).state
                if result.failure or result in seen:
                    continue
                seen.add(result)
                plan = path + (decision,)
                estimate = self.relaxed_plan(result)
                score = (estimate, -self.model.value(result), result.time, len(plan))
                if best is None or score < best[0]:
                    best = (score, plan)
                heapq.heappush(queue, (estimate + result.time * .0001, level + 1,
                                      next(serial), result, plan))
        if best and isinstance(best[0], tuple):
            plan = best[1]
        else:
            plan = best or ()
        legal = self.model.legal(state)
        decision = plan[0] if plan else Decision('wait')
        self.queue = list(plan[1:])
        self.expected = self.model.step(state, decision, self.rng, self._pick).state
        self.stats = {'replans': self.replans, 'expanded': budget.used,
                      'cache_hit': False, 'compiled_groups': len(self.compilation), 'plan_length': len(plan)}
        return decision

    def observe(self, before, decision, transition):
        for o in transition.outcomes:
            key = o.action, o.phase, o.group, o.case
            counts = self.counts.setdefault(key, [0] * o.size)
            counts[o.index] += 1
        # Event revision and unexpected outcomes are part of state equality.
        if transition.state != self.expected:
            self.queue = []
