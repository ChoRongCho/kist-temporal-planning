"""Deterministic temporal model -> explicit NBA -> the existing PDTS search.

This is an adaptation, not the paper's compact ATS representation or IPDTS.
Compilation may be exponential and its time counts against the decision budget.
Virtual clock robots encode absolute transition times without changing PDTS's
request/response or cost functions. The returned path is checked in the original
temporal model; future event realizations never enter the compiler.
"""
from collections import deque
import random
import time
from baseline_runtime.model import Decision
from baseline_common.inputs import stochastic
from .model import Automaton, Configuration, Problem, Robot, Task
from .search import Budget, pdts


def compile_graph(model, root, seconds, max_states, depth, started=None):
    started = time.perf_counter() if started is None else started
    if stochastic(model):
        raise ValueError('Temporal PDTS compilation requires deterministic effects')
    states = [root]
    index = {root: 0}
    queue = deque([(0, 0)])
    edges, accepting, labels, tasks, robots = [], set(), {}, [], []
    clock_types = {}
    rng = random.Random(0)  # Support check guarantees deterministic effects.
    complete, limit = True, ''

    def label_for(decision, at):
        key = (decision, at)
        if key not in labels:
            kind = clock_types.get(at)
            if kind is None:
                kind = 'clock_' + str(len(clock_types))
                clock_types[at] = kind
                robots.append(Robot(kind, kind, (0., 0.), 1., True))
            label = 'edge_' + str(len(labels))
            labels[key] = label
            tasks.append(Task(label, (float(at), 0.), ((kind, 1),)))
        return labels[key]

    while queue:
        if time.perf_counter() - started >= seconds:
            complete, limit = False, 'compilation_time'
            break
        source, level = queue.popleft()
        current = states[source]
        if model.success(current):
            accepting.add('q' + str(source))
            label = label_for(None, current.time)
            edges.append(('q' + str(source), 'q' + str(source), frozenset([label])))
            continue
        if model.terminal(current):
            continue
        if level >= depth:
            complete, limit = False, 'compilation_depth'
            continue
        for choice in model.legal(current):
            if time.perf_counter() - started >= seconds:
                complete, limit = False, 'compilation_time'
                queue.clear()
                break
            after = model.step(current, choice, rng).state
            if after.failure:
                continue
            if after not in index:
                if len(states) >= max_states:
                    complete, limit = False, 'compilation_states'
                    continue
                index[after] = len(states)
                states.append(after)
                queue.append((index[after], level + 1))
            label = label_for(choice, after.time)
            edges.append(('q' + str(source), 'q' + str(index[after]), frozenset([label])))
    # An empty alphabet still needs a well-formed, unreachable task for the solver.
    if not tasks:
        label_for(None, root.time)
    automaton = Automaton('buchi', tuple('q' + str(i) for i in range(len(states))),
                          ('q0',), frozenset(accepting), frozenset(t.proposition for t in tasks), tuple(edges))
    # An unused clock holds the current absolute time when replanning at t > 0.
    robots.append(Robot('current_time', 'current_time', (0., 0.)))
    problem = Problem(tuple(robots), tuple(tasks), automaton)
    config = Configuration(tuple(r.position for r in robots), tuple([0.] * (len(robots)-1) + [root.time]))
    decisions = {label: choice for (choice, _), label in labels.items()}
    return problem, config, decisions, dict(compiled_states=len(states), compiled_edges=len(edges),
                                           compilation_complete=complete, compilation_limit=limit,
                                           compilation_seconds=time.perf_counter()-started)


class PDTSGraphPlanner:
    name = 'PDTS-state-graph-adaptation'
    implementation = ('Deterministic bounded temporal-state compilation + existing paper-based PDTS; '
                      'virtual clocks preserve absolute makespan; compiler cost included; '
                      'events cause PDTS recompilation from observed state; IPDTS is native-JSON only')

    def __init__(self, model, *, search_time=.5, iterations=1000, depth=60, **_):
        self.model, self.search_time, self.iterations, self.depth = model, search_time, iterations, depth
        self.queue, self.expected = [], None
        self.stats = {}

    def choose(self, state):
        if self.queue and state == self.expected and self.queue[0] in self.model.legal(state):
            choice = self.queue.pop(0)
            self.expected = self.model.step(state, choice, random.Random(0)).state
            self.stats = dict(cache_hit=True, expanded=0)
            return choice
        started = time.perf_counter()
        self.queue = []
        problem, config, mapping, statistics = compile_graph(
            self.model, state, self.search_time*.4, self.iterations, self.depth, started)
        budget = Budget(self.search_time, self.iterations, started=started)
        result = pdts(problem, configuration=config, budget=budget)
        choices = []
        if result.plan:
            choices = [mapping[s.proposition] for s in result.plan.steps if mapping[s.proposition] is not None]
            replay = state
            for choice in choices:
                replay = self.model.step(replay, choice, random.Random(0)).state
            if not self.model.success(replay) or abs(result.plan.cost-replay.time) > 1e-8:
                raise RuntimeError('PDTS compilation failed temporal path/makespan verification')
        choice = choices[0] if choices else Decision('wait')
        self.queue = choices[1:]
        self.expected = self.model.step(state, choice, random.Random(0)).state
        self.stats = dict(statistics, pdts=result.statistics, cache_hit=False,
                          plan_length=len(choices), solver_status=result.status,
                          bounded_compilation=True)
        return choice

    def observe(self, before, decision, transition):
        if transition.state != self.expected:
            self.queue = []
