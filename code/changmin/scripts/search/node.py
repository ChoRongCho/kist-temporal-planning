"""TP-MCTS implementation relocated from the original repository; numerical rules preserved."""

from scripts.model.action import Action
from scripts.model.state import State
from scripts.temporal.stn import STNPlan, STNPlanNode
import math
from typing import List, Dict
from scripts import up
from scripts.temporal.constraints import update_stn
from .intervals import LinkedList
from .backup import update_node

class Node:
    def __init__(self, isInterval=False):
        if isInterval:
            # The node value is per intervals, each interval is a node in the link list
            self._linkList = LinkedList()
        else:
            self._value = 0.0
        self._count = 0.0
        self._isInterval = isInterval


    def __repr__(self):
        s = "Node; visits: %d; value: %f" % (self.count, self.value)
        return s

    @property
    def count(self):
        return self._count

    @property
    def isInterval(self):
        return self._isInterval

    @property
    def value(self):
        if self._isInterval:
            return self._linkList.max_value / self.count
        return self._value

    def interval_value(self, lower, upper):
        return self._linkList.interval_value(lower, upper)


    def max_interval(self):
        if self._isInterval:
            return self._linkList.max_interval

    def update(self, reward, lower = None, upper = None):
        update_node(self, reward, lower, upper)


class C_SNode(Node):
    """ State node with consistency STN check """

    def __init__(self, state: "State", depth: int, possible_actions: List["Action"],
                 stn: "STNPlan", parent: "C_ANode" = None,
                 previous_chosen_action_node: "STNPlanNode" = None, isInterval=False, statistics=None):
        super().__init__(isInterval)
        self._state = state
        self._depth = depth
        self._parent = parent
        self._children: Dict["Action", "C_ANode"] = {}
        self._possible_actions = possible_actions
        self._statistics = statistics
        self.logical_root_actions = tuple(possible_actions) if parent is None else ()
        if statistics is not None:
            statistics.state_nodes_created += 1
            statistics.max_depth = max(statistics.max_depth, depth)
        self._add_children(stn, previous_chosen_action_node)

    def __repr__(self):
        s = "state Node; depth: %d; children: %d; visits: %d; reward: %f" % (
            self.depth, len(self.children), self.count, self.value)
        return s

    @property
    def state(self):
        return self._state

    @property
    def depth(self):
        return self._depth

    def set_depth(self, depth):
        self._depth = depth

    @property
    def parent(self):
        return self._parent

    @property
    def children(self):
        return self._children

    @property
    def possible_actions(self):
        return self._possible_actions

    def remove_action(self, action: "Action"):
        if action in self._possible_actions:
            self._possible_actions.remove(action)

    def _add_children(self, stn: "STNPlan",
                      previous_chosen_action_node: "STNPlanNode" = None):
        """
        Adds to the SNode the possible actions as children.
        If a specific children is not consistent (adding the constaints of the action to the `stn`)
        then the action is not possible in this SNode

        :param stn: The STN from the previous node
        :param previous_chosen_action_node: the action chosen in the last search step
        :return:
        """
        not_consistent = []
        for action in self.possible_actions:
            if self._statistics is not None:
                self._statistics.action_nodes_created += 1
                self._statistics.stn_checks += 1
            child = C_ANode(action, stn.clone(), self, previous_chosen_action_node, isInterval=self.isInterval)

            if child.is_consistent():
                self.children[action] = child
            else:
                not_consistent.append(action)
                if self._statistics is not None:
                    self._statistics.temporal_prunes += 1

        for a in not_consistent:
            self.possible_actions.remove(a)

    def max_update(self, node=None):
        self._count += 1
        if node is None:
            return self.max_update_wo_interval()
        else:
            return self.max_update_interval(node)

    def max_update_wo_interval(self):
        max_v = -math.inf
        for child in self.children.values():
           if child.count > 0 and child.value > max_v:
                max_v = child.value
        self._value = max_v
        return max_v

    def max_update_interval(self, node):
        update_node = self._linkList.update(node, type='Max')
        return update_node


class C_ANode(Node):
    """ Action node with consistency STN check """

    def __init__(self, action: "Action", stn: "STNPlan",
                 parent: "C_SNode" = None,
                 previous_chosen_action_node: "STNPlanNode" = None, isInterval = False):
        super().__init__(isInterval)
        self._action = action
        self._parent = parent
        self._children: Dict["State", "C_SNode"] = {}
        self._stn = stn
        self._STNNode = self._add_constraints(previous_chosen_action_node)

    def __repr__(self):
        s = "action Node; children: %d; visits: %d; reward: %f" % (len(self.children), self.count, self.value)
        return s

    @property
    def action(self):
        return self._action

    @property
    def parent(self):
        return self._parent

    @property
    def children(self):
        return self._children

    @property
    def STNNode(self):
        return self._STNNode

    def add_child(self, child_node: "C_SNode"):
        self._children[child_node.state] = child_node

    def isLeaf(self):
        return self.children

    @property
    def stn(self):
        return self._stn

    @property
    def STNNode(self):
        return self._STNNode

    def max_interval(self):
        return self._linkList.max_interval

    def is_consistent(self):
        return self._stn.is_consistent()

    def _add_constraints(self, previous_chosen_action_node: "STNPlanNode" = None):
        """

        add constraints to the STN according to this `self` action
        If this parent node is not the root of this tree,
        the previous node is the parent of the parent (last action in the searching tree)

        Otherwise, the previous node is the last chosen action (from the previous search step) if exists (not the first round)

        :param previous_chosen_action_node: The action node chosen in the previous step
        :return: The added STN node to the STN
        """
        previous_action = self.parent.parent
        previous_node = previous_chosen_action_node

        if previous_action:
            previous_node = previous_action.STNNode

        return update_stn(self.stn, self.action, previous_node)

