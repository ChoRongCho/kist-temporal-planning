"""RAE actor with finite operational methods and UCT method-refinement rollouts.

Supported operational constructs: task, start, interrupt, wait, wait_for, check.
The goal-success utility and temporal cleanup semantics are explicit adaptations.
"""
import json
import math
import random
from collections import defaultdict
from dataclasses import dataclass
from baseline_runtime.budget import Budget
from baseline_runtime.input import fields, literals
from baseline_runtime.model import Decision, holds


@dataclass(frozen=True)
class Method:
    name: str
    task: str
    when: tuple
    body: tuple


class RAEUPOMPlanner:
    name = 'RAE-UPOM-temporal-adaptation'

    def __init__(self, model, *, seed=0, search_time=.1, iterations=300, depth=30,
                 exploration=1.41421356237, methods=(), root_task='mission', **_):
        if not math.isfinite(exploration) or exploration < 0:
            raise ValueError('exploration must be finite/nonnegative')
        self.model, self.rng = model, random.Random(seed)
        self.search_time, self.iterations, self.depth = search_time, iterations, depth
        self.exploration, self.root_task = exploration, root_task
        self.methods = []
        for m in methods:
            fields(m, {'name', 'task', 'when', 'body'}, {'name', 'task', 'body'})
            for step in m['body']:
                if not isinstance(step, dict) or len(step) != 1 or not set(step) <= {'task', 'start', 'interrupt', 'wait', 'wait_for', 'check'}:
                    raise ValueError('Unsupported operational method instruction')
                kind, value = next(iter(step.items()))
                if kind in {'start', 'interrupt', 'wait_for'} and value not in model.actions:
                    raise ValueError('Method refers to unknown action: ' + value)
                if kind == 'check':
                    literals(value)
            self.methods.append(Method(m['name'], m['task'], literals(m.get('when', [])), tuple(m['body'])))
        if len({m.name for m in self.methods}) != len(self.methods):
            raise ValueError('Duplicate method names')
        self.agenda = ()
        self.blocked = set()
        self.last_method = None
        self.table = {}
        self.stats = {}
        self.retries = 0

    def task_conditions(self, task, state):
        if task.startswith('goal:'):
            return next(g.conditions for g in state.goals if g.name == task[5:])
        if task.startswith('fact:'):
            return ((task[6:], task[5] == '+'),)
        return None

    def applicable(self, task, state):
        explicit = [m for m in self.methods if m.task == task]
        if explicit:
            methods = explicit
        elif task == self.root_task:
            body = tuple({'task': 'goal:' + g.name} for g in state.goals)
            methods = [Method('auto:mission', task, (), body or ({'wait': True},))]
        else:
            target = self.task_conditions(task, state)
            methods = []
            if target is None:
                return []
            missing = [x for x in target if not holds(state.facts, (x,))]
            for a in self.model.actions.values():
                effects = set(a.start_effects + a.end_effects)
                for group in a.start_groups + a.end_groups:
                    for case in group.cases:
                        for o in case.outcomes:
                            if o.probability > 0:
                                effects.update(o.effects)
                if not any(x in effects for x in missing):
                    continue
                prereqs = tuple({'task': 'fact:' + ('+' if value else '-') + name}
                                for name, value in a.start if not holds(state.facts, ((name, value),)))
                body = prereqs + ({'start': a.name}, {'wait_for': a.name}, {'check':
                    [{'atom': name.split(' '), 'value': value} for name, value in target]})
                methods.append(Method('auto:' + task + ':' + a.name, task, (), body))
        return [m for m in methods if holds(state.facts, m.when) and (state, m.name) not in self.blocked]

    def _key(self, state, program):
        return state, json.dumps(program, sort_keys=True)

    def simulate(self, state, program, remaining):
        if remaining <= 0 or self.model.terminal(state):
            return self.model.value(state)
        if not program:
            # Continue acting for newly observed goals / whole-episode evaluation.
            program = ({'task': self.root_task},) if not self.model.achieved(state) else ({'wait': True},)
        step, rest = program[0], program[1:]
        kind, value = next(iter(step.items()))
        if kind == 'task':
            goal = self.task_conditions(value, state)
            if goal is not None and holds(state.facts, goal):
                return self.simulate(state, rest, remaining - 1)
            methods = self.applicable(value, state)
            if not methods:
                return 0.0
            key = self._key(state, program)
            entries = self.table.setdefault(key, {})
            untried = [m for m in methods if m.name not in entries]
            if untried:
                method = self.rng.choice(untried)
            else:
                total = sum(n for n, _ in entries.values())
                method = max(methods, key=lambda m: entries[m.name][1] / entries[m.name][0] +
                    self.exploration * math.sqrt(math.log(max(1, total)) / entries[m.name][0]))
            result = self.simulate(state, method.body + rest, remaining - 1)
            n, q = entries.get(method.name, (0, 0.0))
            entries[method.name] = n + 1, q + result
            return result
        if kind == 'check':
            return self.simulate(state, rest, remaining - 1) if holds(state.facts, literals(value)) else 0.0
        if kind == 'wait_for':
            if not any(r.action == value for r in state.running):
                return self.simulate(state, rest, remaining - 1)
            choice, following = Decision('wait'), program
        else:
            choice = Decision('wait') if kind == 'wait' else Decision(kind, value)
            following = rest
        if choice not in self.model.legal(state):
            return 0.0
        successor = self.model.step(state, choice, self.rng).state
        return self.simulate(successor, following, remaining - 1)

    def choose(self, state):
        budget = Budget(self.search_time, self.iterations)
        self.table = {}
        if not self.agenda:
            self.agenda = ({'task': self.root_task},)
        refinements = 0
        for _ in range(self.depth * 4):
            if not self.agenda:
                if self.model.achieved(state):
                    choice = Decision('wait')
                    break
                self.agenda = ({'task': self.root_task},)
            step, rest = self.agenda[0], self.agenda[1:]
            kind, value = next(iter(step.items()))
            if kind == 'task':
                target = self.task_conditions(value, state)
                if target is not None and holds(state.facts, target):
                    self.agenda = rest
                    continue
                methods = self.applicable(value, state)
                if not methods:
                    choice = Decision('wait')
                    break
                if len(methods) > 1:
                    while budget.take():
                        self.simulate(state, self.agenda, self.depth)
                entries = self.table.get(self._key(state, self.agenda), {})
                method = max(methods, key=lambda m: (entries[m.name][1] / entries[m.name][0]
                             if m.name in entries else -1))
                self.last_method = method.name
                self.agenda = method.body + rest
                refinements += 1
                continue
            if kind == 'check':
                if holds(state.facts, literals(value)):
                    self.agenda = rest
                    continue
                self._retry(state)
                continue
            if kind == 'wait_for':
                if not any(r.action == value for r in state.running):
                    self.agenda = rest
                    continue
                choice = Decision('wait')
            else:
                choice = Decision('wait') if kind == 'wait' else Decision(kind, value)
                if choice not in self.model.legal(state):
                    self._retry(state)
                    continue
                self.agenda = rest
            break
        else:
            choice = Decision('wait')
        self.stats = {'iterations': budget.used, 'refinements': refinements, 'retries': self.retries,
                      'last_method': self.last_method, 'method_contexts': len(self.table)}
        return choice

    def _retry(self, state):
        if self.last_method:
            self.blocked.add((state, self.last_method))
        self.retries += 1
        self.agenda = ({'task': self.root_task},)

    def observe(self, before, decision, transition):
        if transition.events:
            self.agenda = ()  # New task/event: refine from the observed context.
            self.blocked.clear()
