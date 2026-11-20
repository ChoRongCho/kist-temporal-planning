"""Event-driven Boolean actions with conditional cleanup and restart, not resume.

Planner states contain observed facts/goals/running actions only. Future exogenous
realizations live exclusively in World; rollouts cannot inspect the event tape.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import random
from typing import Callable, Optional, Tuple

EPS = 1e-9
Literal = Tuple[str, bool]


def holds(facts, conditions):
    return all((name in facts) == value for name, value in conditions)


def assign(facts, effects):
    result = set(facts)
    for name, value in effects:
        if value:
            result.add(name)
        else:
            result.discard(name)
    return frozenset(result)


@dataclass(frozen=True)
class Outcome:
    probability: float
    effects: tuple = ()


@dataclass(frozen=True)
class Case:
    when: tuple
    outcomes: tuple


@dataclass(frozen=True)
class Group:
    cases: tuple

    def case(self, facts):
        matches = [(i, c) for i, c in enumerate(self.cases) if holds(facts, c.when)]
        if len(matches) != 1:
            raise ValueError('Probability guards must match exactly one case')
        return matches[0]


@dataclass(frozen=True)
class Cleanup:
    conditions: tuple = ()
    duration: float = 0
    effects: tuple = ()
    invariants: tuple = ()


@dataclass(frozen=True)
class Action:
    name: str
    duration: float
    start: tuple = ()
    overall: tuple = ()
    end: tuple = ()
    start_effects: tuple = ()
    end_effects: tuple = ()
    start_groups: tuple = ()
    end_groups: tuple = ()
    resources: tuple = ()
    cleanup: Optional[Cleanup] = None
    earliest: float = 0
    latest_end: float = math.inf


@dataclass(frozen=True)
class Goal:
    name: str
    conditions: tuple
    deadline: float


@dataclass(frozen=True)
class Running:
    action: str
    started: float
    due: float
    phase: str = 'execute'


@dataclass(frozen=True)
class State:
    time: float
    facts: frozenset
    running: tuple
    goals: tuple
    failure: str = ''
    revision: int = 0


@dataclass(frozen=True)
class Decision:
    kind: str
    action: str = ''

    @property
    def label(self):
        return self.kind + (':' + self.action if self.action else '')


@dataclass(frozen=True)
class OutcomeRecord:
    action: str
    phase: str
    group: int
    case: int
    index: int
    size: int


@dataclass(frozen=True)
class Transition:
    state: State
    outcomes: tuple = ()
    events: tuple = ()


class Model:
    def __init__(self, actions, initial, goals, deadline, *, safety=(), tick=1.0,
                 finish_at_deadline=False):
        self.actions = {a.name: a for a in actions}
        if len(self.actions) != len(actions):
            raise ValueError('Duplicate action names')
        self.deadline = float(deadline)
        self.safety = tuple(safety)
        self.tick = float(tick)
        self.finish_at_deadline = finish_at_deadline
        self.initial = self.validate(State(0.0, frozenset(initial), (), tuple(goals)))

    def validate(self, state):
        if state.failure:
            return state
        reason = ''
        if not holds(state.facts, self.safety):
            reason = 'safety_violation'
        for run in state.running:
            a = self.actions[run.action]
            conditions = a.overall if run.phase == 'execute' else a.cleanup.invariants
            if not holds(state.facts, conditions):
                reason = 'invariant_violation:' + a.name
                break
        if state.time > self.deadline + EPS:
            reason = 'deadline_exceeded'
        for goal in state.goals:
            if state.time >= goal.deadline - EPS and not holds(state.facts, goal.conditions):
                reason = 'goal_deadline:' + goal.name
        return replace(state, failure=reason) if reason else state

    def achieved(self, state):
        return all(holds(state.facts, g.conditions) for g in state.goals)

    def success(self, state):
        return (not state.failure and not state.running and self.achieved(state)
                and (not self.finish_at_deadline or state.time >= self.deadline - EPS))

    def terminal(self, state):
        return bool(state.failure) or self.success(state) or state.time >= self.deadline - EPS

    def value(self, state):
        if state.failure:
            return 0.0
        if self.success(state):
            return 1.0
        if state.time >= self.deadline - EPS:
            return 0.0
        # A bounded rollout cutoff estimate, not PTRPG or a probability guarantee.
        literals = [c for goal in state.goals for c in goal.conditions]
        progress = sum(holds(state.facts, (c,)) for c in literals) / max(1, len(literals))
        return 0.4 * progress

    def legal(self, state):
        if self.terminal(state):
            return []
        choices = []
        occupied = {r for run in state.running for r in self.actions[run.action].resources}
        active = {run.action for run in state.running}
        for a in self.actions.values():
            if (a.name not in active and not occupied.intersection(a.resources)
                    and state.time >= a.earliest - EPS
                    and state.time + a.duration <= min(self.deadline, a.latest_end) + EPS
                    and holds(state.facts, a.start)):
                after = assign(state.facts, a.start_effects)
                # Start conditions may establish this action's own invariant.
                if holds(after, a.overall) and self._preserves_running(state, after):
                    choices.append(Decision('start', a.name))
        for run in state.running:
            a = self.actions[run.action]
            if run.phase == 'execute' and a.cleanup and holds(state.facts, a.cleanup.conditions):
                if state.time + a.cleanup.duration <= self.deadline + EPS:
                    choices.append(Decision('interrupt', a.name))
        choices.append(Decision('wait'))
        return choices

    def _preserves_running(self, state, facts):
        return holds(facts, self.safety) and all(holds(facts,
            self.actions[r.action].overall if r.phase == 'execute'
            else self.actions[r.action].cleanup.invariants) for r in state.running)

    def next_time(self, state):
        candidates = [self.deadline, state.time + self.tick]
        candidates += [r.due for r in state.running if r.due > state.time + EPS]
        candidates += [g.deadline for g in state.goals if g.deadline > state.time + EPS]
        candidates += [a.earliest for a in self.actions.values() if a.earliest > state.time + EPS]
        return min(x for x in candidates if x > state.time + EPS)

    def _effects(self, facts, action, phase, rng, picker=None):
        deterministic = action.start_effects if phase == 'start' else action.end_effects
        groups = action.start_groups if phase == 'start' else action.end_groups
        changes = dict(deterministic)
        records = []
        for i, group in enumerate(groups):
            case_index, case = group.case(facts)
            if picker is None:
                draw, index = rng.random(), len(case.outcomes) - 1
                for j, outcome in enumerate(case.outcomes):
                    draw -= outcome.probability
                    if draw < 0:
                        index = j
                        break
            else:
                index = picker(action.name, phase, i, case_index, case.outcomes)
            for key, value in case.outcomes[index].effects:
                if key in changes and changes[key] != value:
                    raise ValueError('Conflicting deterministic/independent effects: ' + key)
                changes[key] = value
            records.append(OutcomeRecord(action.name, phase, i, case_index, index, len(case.outcomes)))
        return assign(facts, changes.items()), tuple(records)

    def step(self, state, choice, rng, picker=None):
        if choice not in self.legal(state):
            raise ValueError('Illegal decision: ' + choice.label)
        if choice.kind == 'wait':
            return self.advance(state, self.next_time(state), rng, picker)
        a = self.actions[choice.action]
        if choice.kind == 'start':
            facts, outcomes = self._effects(state.facts, a, 'start', rng, picker)
            run = Running(a.name, state.time, state.time + a.duration)
            state = self.validate(replace(state, facts=facts, running=state.running + (run,)))
            if a.duration <= EPS and not state.failure:
                end = self.advance(state, state.time, rng, picker)
                return Transition(end.state, outcomes + end.outcomes)
            return Transition(state, outcomes)
        runs = tuple(replace(r, due=state.time + a.cleanup.duration, phase='cleanup')
                     if r.action == a.name else r for r in state.running)
        state = self.validate(replace(state, running=runs))
        if a.cleanup.duration <= EPS and not state.failure:
            return self.advance(state, state.time, rng, picker)
        return Transition(state)

    def advance(self, state, target, rng, picker=None):
        if target < state.time - EPS or target > self.deadline + EPS:
            raise ValueError('Invalid time advancement')
        records = []
        while not state.failure:
            boundaries = [r.due for r in state.running if r.due <= target + EPS]
            boundaries += [g.deadline for g in state.goals
                           if state.time + EPS < g.deadline <= target + EPS]
            if not boundaries:
                break
            at = min(boundaries)
            batch = sorted((r for r in state.running if abs(r.due - at) <= EPS),
                           key=lambda r: r.action)
            before = state.facts
            for run in batch:
                a = self.actions[run.action]
                if run.phase == 'execute' and not holds(before, a.end):
                    return Transition(replace(state, time=at, failure='end_condition:' + a.name), tuple(records))
            # Conditions at the boundary are read before any simultaneous end.
            # Validate remaining invariants/deadlines after all due ends complete.
            facts = before
            for run in batch:
                a = self.actions[run.action]
                if run.phase == 'cleanup':
                    facts = assign(facts, a.cleanup.effects)
                else:
                    facts, observed = self._effects(facts, a, 'end', rng, picker)
                    records.extend(observed)
            state = self.validate(replace(state, time=at, facts=facts,
                running=tuple(r for r in state.running if r not in batch)))
            if at >= target - EPS:
                return Transition(state, tuple(records))
        if not state.failure:
            state = self.validate(replace(state, time=target))
        return Transition(state, tuple(records))


@dataclass(frozen=True)
class Event:
    time: float
    name: str
    effects: tuple = ()
    goals: tuple = ()


class World:
    """Actual execution; the event tape is never passed to a planner."""
    def __init__(self, model, events=(), seed=0):
        self.model = model
        self.state = model.initial
        self._events = tuple(sorted(events, key=lambda e: (e.time, e.name)))
        self._cursor = 0
        self._rng = random.Random(seed)
        self._deliver()  # Events at time zero are observed before the first decision.

    def _deliver(self):
        delivered = []
        while self._cursor < len(self._events) and self._events[self._cursor].time <= self.state.time + EPS:
            event = self._events[self._cursor]
            self._cursor += 1
            names = {g.name for g in self.state.goals}
            if any(g.name in names for g in event.goals):
                raise ValueError('Event adds an existing goal name')
            self.state = self.model.validate(replace(self.state,
                facts=assign(self.state.facts, event.effects), goals=self.state.goals + event.goals,
                revision=self.state.revision + 1))
            delivered.append(event.name)
        return tuple(delivered)

    def apply(self, choice):
        if choice not in self.model.legal(self.state):
            raise ValueError('Illegal execution decision: ' + choice.label)
        if choice.kind != 'wait':
            result = self.model.step(self.state, choice, self._rng)
            self.state = result.state
            return result
        target = self.model.next_time(self.state)
        # Wake immediately for an external event, without revealing its time in rollouts.
        if self._cursor < len(self._events):
            target = min(target, self._events[self._cursor].time)
        result = self.model.advance(self.state, target, self._rng)
        self.state = result.state
        events = self._deliver()
        return Transition(self.state, result.outcomes, events)
