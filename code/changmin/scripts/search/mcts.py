"""TP-MCTS implementation relocated from the original repository; numerical rules preserved."""

from .node import C_ANode
from scripts.model.state import State
from scripts.model.mdp import MDP
from scripts.temporal.stn import STNPlan, STNPlanNode
import math
import time
import random
import numpy as np
from scripts import up
from .node import C_SNode
from .ptrpg import TRPG
from .intervals import LinkedListNode
from .backup import backup_average, backup_max, backup_interval
from .statistics import SearchStatistics

class Base_MCTS:
    def __init__(self, mdp: "MDP", search_depth: int,
                 exploration_constant: float, k: int):
        self._mdp = mdp
        self._search_depth = search_depth
        self._exploration_constant = exploration_constant
        self._root_node = None
        self._k = k
        self.statistics = SearchStatistics()

    def transition(self, state, action):
        self.statistics.simulated_transitions += 1
        return self.mdp.step(state, action)

    @property
    def mdp(self):
        return self._mdp

    @property
    def root_node(self):
        return self._root_node

    @property
    def k(self):
        return self._k

    def root_state(self):
        return self.root_node.state

    @property
    def search_depth(self):
        return self._search_depth

    @property
    def exploration_constant(self):
        return self._exploration_constant

    def set_root_node(self, root_node):
        self._root_node = root_node

    def default_policy(self, state: "State"):
        """ Choose a random action. Heustics can be used here to improve simulations. """
        return random.choice(self.mdp.legal_actions(state))

    def uct(self, snode: "C_SNode", explore_constant: float):
        anodes = snode.children
        best_ub = -float('inf')
        best_action = -1
        possible_actions = snode.possible_actions
        for action in possible_actions:
            if anodes[action].count == 0:
                return action

            ub = (anodes[action].value / anodes[action].count) + (
                    explore_constant * math.sqrt(math.log(snode.count) / anodes[action].count))
            # ub = anodes[action].value + (
            #         explore_constant * math.sqrt(math.log(snode.count + 1) / anodes[action].count))
            if ub > best_ub:
                best_ub = ub
                best_action = action

        assert best_action != -1
        return best_action

    def best_action(self, root_node: "C_SNode"):
        """

        :param root_node: the root node of the MCTS tree
        :return: returns the best action for the `root_node`
        """
        anodes = root_node.children
        aStart_value = float("-inf")
        aStar = -1

        for action in root_node.possible_actions:
            if anodes[action].count > 0 and anodes[action].value > aStart_value:
                aStart_value = anodes[action].value
                aStar = action

        if aStar == -1:
            print(4)

        return aStar

    def search(self, timeout=1, selection_type='avg'):
        """
        Execute the MCTS algorithm from the initial state given, with timeout in seconds
        """
        start_time = time.time()
        measured_start = time.perf_counter()
        current_time = time.time()
        i = 0
        selection = self.selection if selection_type == 'avg' else (self.selection_root_interval if selection_type == 'rootInterval' else self.selection_max)
        try:
            while current_time < start_time + timeout:
                selection(self.root_node)
                current_time = time.time()
                i += 1
            return self.best_action(self.root_node)
        finally:
            self.statistics.iterations += i
            self.statistics.search_seconds += time.perf_counter() - measured_start

    def selection(self, snode: "C_SNode"):
        raise NotImplementedError

    def selection_max(self, snode: "C_SNode"):
        raise NotImplementedError

    def selection_root_interval(self, snode: "C_SNode"):
        raise NotImplementedError
    def selection_root_interval_max(self, snode: "C_SNode"):
        raise NotImplementedError

    def simulate(self, state, depth):
        raise NotImplementedError


class C_MCTS(Base_MCTS):
    """
    TP MCTS solver implementation.
    Contains STNs in each node
    """
    def __init__(self, mdp, root_node: "C_SNode", root_state: "State", search_depth: int,
                 exploration_constant: float, stn: "STNPlan", selection_type, k: int,
                 previous_chosen_action_node: "STNPlanNode" = None):
        super().__init__(mdp, search_depth, exploration_constant, k)
        self._previous_chosen_action_node = previous_chosen_action_node

        create_snode = self.create_Snode_max if selection_type == 'max' else (self.create_Snode_root_interval if selection_type == 'rootInterval' else self.create_Snode)
        snode, _ = create_snode(root_state, 0, stn,
                                previous_chosen_action_node=previous_chosen_action_node)
        self.set_root_node(root_node if root_node is not None else snode)
        self._stn = stn

    @property
    def previous_chosen_action_node(self):
        return self._previous_chosen_action_node

    @property
    def stn(self):
        return self._stn

    def create_Snode(self, state: "State", depth: int, stn: "STNPlan",
                     parent: "C_ANode" = None,
                     previous_chosen_action_node: "STNPlanNode" = None, isInterval=False):
        """ Create a new Snode for the state `state` with parent `parent`"""
        return C_SNode(state, depth, self.mdp.legal_actions(state), stn, parent,
                                  previous_chosen_action_node, isInterval, statistics=self.statistics), None

    def create_Snode_root_interval(self, state: "State", depth: int, stn: "STNPlan",
                     parent: "C_ANode" = None,
                     previous_chosen_action_node: "STNPlanNode" = None, isInterval=True):
        """ Create a new Snode for the state `state` with parent `parent`
        RootInterval approach """
        return C_SNode(state, depth, self.mdp.legal_actions(state), stn, parent,
                                  previous_chosen_action_node, isInterval, statistics=self.statistics), None

    def create_Snode_max(self, state: "State", depth: int, stn: "STNPlan",
                         parent: "C_ANode" = None,
                         previous_chosen_action_node: "STNPlanNode" = None):
        """ Create a new Snode for the state `state` with parent `parent`
         In this approach k children of snode are evaluated and the initiate value of snode is set to maximum value."""
        snode = C_SNode(state, depth, self.mdp.legal_actions(state), stn, parent,
                                   previous_chosen_action_node, statistics=self.statistics)
        best = -math.inf

        actions_idx = list(range(len(snode.children)))
        if self.k < len(snode.children):
            actions_idx = random.sample(range(0, len(snode.children)), self.k)

        for action_idx in actions_idx:
            action = list(snode.children.keys())[action_idx]
            terminal, next_state, reward = self.transition(snode.state, action)
            reward += self.mdp.discount_factor * self.heuristic_init(next_state, snode.children[action].stn)
            snode.children[action].update(reward)
            if reward > best:
                best = reward
        if best == -math.inf:
            best = self.heuristic(snode)

        snode.update(best)
        return snode, best


    def selection(self, snode: "C_SNode"):
        """
                Traverse the tree until reaching a leaf node.
         """
        if len(snode.possible_actions) == 0:
            # Stop when there are no possible actions to take so the plan remains consistent
            return -100

        if snode.depth > self.search_depth:
            # Stop if the search depth is reached
            # return 0
            return self.heuristic(snode)

        explore_constant = self.exploration_constant

        # Choose a consistent action
        action = self.uct(snode, explore_constant)
        terminal, next_state, reward = self.transition(snode.state, action)
        anode = snode.children[action]
        if not terminal:
            snodes = anode.children
            if next_state in snodes:
                reward += self.mdp.discount_factor * self.selection(snodes[next_state])

            else: # leaf
                next_snode, _ = self.create_Snode(next_state, snode.depth + 1, anode.stn, anode)
                reward += self.mdp.discount_factor * self.heuristic(next_snode)
                anode.add_child(next_snode)
                next_snode.update(reward)

        return backup_average(snode, anode, reward)

    def selection_max(self, snode: "C_SNode"):
        """
        Traverse the tree until reaching a leaf node.
        Selection with max logic -
        average between states and maximum between possible actions
        """
        if len(snode.possible_actions) == 0:
            # Stop when there are no possible actions to take so the plan remains consistent
            return -100

        if snode.depth > self.search_depth:
            # Stop if the search depth is reached
            return self.heuristic(snode)
        explore_constant = self.exploration_constant

        # Choose a consistent action
        action = self.uct(snode, explore_constant)
        terminal, next_state, reward = self.transition(snode.state, action)
        anode = snode.children[action]
        if not terminal:
            snodes = anode.children
            if next_state in snodes:
                reward += self.mdp.discount_factor * self.selection_max(snodes[next_state])

            else: #leaf
                next_snode, snode_reward = self.create_Snode_max(next_state, snode.depth + 1, anode.stn, anode)
                reward += snode_reward
                anode.add_child(next_snode)

        return backup_max(snode, anode, reward)

    def selection_root_interval(self, snode: "C_SNode", root_STNnode: "STNPlanNode" = None):
        """
        Traverse the tree until reaching a leaf node.
        Selection with root interval logic -
        set the value per root action legal interval.
        The value is propagated and updated according the legal interval
        """
        if len(snode.possible_actions) == 0:
            # Stop when there are no possible actions to take so the plan remains consistent
            if root_STNnode is None:
                return 0
            return 0, *snode.parent.stn.get_legal_interval(root_STNnode)

        if snode.depth > self.search_depth:
            # Stop if the search depth is reached
            return self.heuristic(snode), *snode.parent.stn.get_legal_interval(root_STNnode)

        explore_constant = self.exploration_constant
        # Choose a consistent action
        action = self.uct(snode, explore_constant)
        terminal, next_state, reward = self.transition(snode.state, action)

        anode = snode.children[action]
        if root_STNnode is None:
            root_STNnode = anode.STNNode

        if not terminal:
            snodes = anode.children
            if next_state in snodes:
                next_reward, lower, upper = self.selection_root_interval(snodes[next_state], root_STNnode)
                reward += next_reward * self.mdp.discount_factor

            else: # leaf
                next_snode, _ = self.create_Snode_root_interval(next_state, snode.depth + 1, anode.stn, anode)
                # legal interval of the root action node in the leaf node
                lower, upper = anode.stn.get_legal_interval(root_STNnode)
                reward += self.heuristic(next_snode) * self.mdp.discount_factor
                anode.add_child(next_snode)
                next_snode.update(reward, lower, upper)

        else:
            # when the state is terminal set the lower and upper according to anode root
            lower, upper = anode.stn.get_legal_interval(root_STNnode)

        return backup_interval(snode, anode, reward, lower, upper)


    def selection_root_interval_max(self, snode: "C_SNode", root_STNnode: "STNPlanNode" = None):
        if len(snode.possible_actions) == 0:
            if root_STNnode is None:
                return -100
            # Stop when there are no possible actions to take so the plan remains consistent
            return LinkedListNode(*snode.parent.stn.get_legal_interval(root_STNnode), - 100)

        if snode.depth > self.search_depth:
            # Stop if the search depth is reached
            return LinkedListNode(*snode.parent.stn.get_legal_interval(root_STNnode), self.heuristic(snode))
        explore_constant = self.exploration_constant
        # Choose a consistent action
        action = self.uct(snode, explore_constant)
        terminal, next_state, reward = self.transition(snode.state, action)
        anode = snode.children[action]
        if root_STNnode is None:
            root_STNnode = anode.STNNode

        if not terminal:
            snodes = anode.children
            if next_state in snodes:
                backup_node = self.selection_root_interval_max(snodes[next_state], root_STNnode)
                backup_node.update_df_reward(self.mdp.discount_factor, reward)

            else:
                next_snode, backup_node = self.create_Snode_root_interval_max(next_state, snode.depth + 1, anode.stn, anode, root_STNnode=root_STNnode)
                backup_node.update_df_reward(self.mdp.discount_factor, reward) #TODO: should it be with discount reward
                anode.add_child(next_snode)

        else:
            backup_node = LinkedListNode(*anode.stn.get_legal_interval(root_STNnode), reward)

        anode.update(None, backup_node)
        backup_node = snode.max_update(backup_node)
        return backup_node

    def heuristic(self, snode: "C_SNode"):
        current_time = 0
        lower_bounds = None
        if snode.parent:
            current_time = snode.parent.stn.get_current_end_time()
            lower_bounds = snode.parent.stn.get_lower_bound_potential_end_action()
        self.statistics.heuristic_evaluations += 1
        started = time.perf_counter()
        try:
            h = TRPG(self.mdp, snode.state, current_time)
            value = h.get_heuristic(lower_bounds)
            self.statistics.record_heuristic(value)
            return value
        finally:
            self.statistics.heuristic_seconds += time.perf_counter() - started

    def heuristic_init(self, state, stn):
        current_time = stn.get_current_end_time()
        self.statistics.heuristic_evaluations += 1
        started = time.perf_counter()
        try:
            h = TRPG(self.mdp, state, current_time)
            value = h.get_heuristic()
            self.statistics.record_heuristic(value)
            return value
        finally:
            self.statistics.heuristic_seconds += time.perf_counter() - started



TemporalMCTS = C_MCTS
