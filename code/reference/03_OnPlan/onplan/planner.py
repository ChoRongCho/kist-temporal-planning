"""Receding-horizon UCT on primitive temporal commands; no future event tape."""
import math
import random
from dataclasses import dataclass, field
from baseline_runtime.budget import Budget
from baseline_runtime.model import Decision


@dataclass
class Edge:
    visits: int = 0
    total: float = 0
    outcomes: dict = field(default_factory=dict)


@dataclass
class Node:
    visits: int = 0
    edges: dict = field(default_factory=dict)


class OnPlanPlanner:
    name = 'OnPlan-UCT-temporal-adaptation'

    def __init__(self, model, *, seed=0, search_time=.1, iterations=300, depth=30,
                 exploration=1.41421356237, **_):
        if not math.isfinite(exploration) or exploration < 0:
            raise ValueError('exploration must be finite/nonnegative')
        self.model, self.rng = model, random.Random(seed)
        self.search_time, self.iterations, self.depth = search_time, iterations, depth
        self.exploration = exploration
        self.stats = {}
        self.root = None

    def rollout(self, state, remaining):
        for _ in range(remaining):
            if self.model.terminal(state):
                break
            choices = self.model.legal(state)
            state = self.model.step(state, self.rng.choice(choices), self.rng).state
        return self.model.value(state)

    def simulate(self, node, state, remaining):
        if remaining <= 0 or self.model.terminal(state):
            return self.model.value(state)
        legal = self.model.legal(state)
        untried = [c for c in legal if c not in node.edges]
        if untried:
            choice = self.rng.choice(untried)
            edge = node.edges.setdefault(choice, Edge())
        else:
            choice = max(legal, key=lambda c: node.edges[c].total / node.edges[c].visits +
                self.exploration * math.sqrt(math.log(max(1, node.visits)) / node.edges[c].visits))
            edge = node.edges[choice]
        successor = self.model.step(state, choice, self.rng).state
        if successor not in edge.outcomes:
            edge.outcomes[successor] = Node()
            value = self.rollout(successor, remaining - 1)
        else:
            value = self.simulate(edge.outcomes[successor], successor, remaining - 1)
        node.visits += 1
        edge.visits += 1
        edge.total += value
        return value

    def choose(self, state):
        budget = Budget(self.search_time, self.iterations)
        self.root = Node()
        while budget.take():
            self.simulate(self.root, state, self.depth)
        if not self.root.edges:
            choice = self.model.legal(state)[0]
        else:
            choice = max(self.root.edges, key=lambda c: (
                self.root.edges[c].total / self.root.edges[c].visits, self.root.edges[c].visits))
        self.stats = {'iterations': budget.used, 'root_visits': self.root.visits,
            'values': {c.label: {'visits': e.visits, 'mean': e.total / e.visits}
                       for c, e in self.root.edges.items()}}
        return choice

    def observe(self, before, decision, transition):
        # Baseline deliberately replans from the actual observation each decision.
        pass
