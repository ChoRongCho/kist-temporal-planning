"""TP-MCTS implementation relocated from the original repository; numerical rules preserved."""

from .action import Action
import numpy as np
from scripts import up
from .state import State
from .action import InstantaneousStartAction, NoOpAction

class MDP:
    def __init__(self, problem: "up.model.problem.Problem", discount_factor: float):
        self._problem = problem
        self._discount_factor = discount_factor

    @property
    def problem(self):
        return self._problem

    @property
    def discount_factor(self):
        return self._discount_factor

    def deadline(self):
        return self.problem.deadline

    def initial_state(self):
        """

        :return: the initial state of the problem
        """
        predicates = self.problem.initial_values
        pos_predicates = set([key for key, value in predicates.items() if value.bool_constant_value()])
        return State(pos_predicates)

    def is_terminal(self, state: "State"):
        """
        Checks if all the goal predicates hold in the `state`

        :param state: checked state
        :return: True is the `state` is a terminal state, False otherwise
        """

        return self.problem.goals.issubset(state.predicates)

    def legal_actions(self, state: "State"):
        """
        If the positive preconditions of an action are true in the state
        and the negative preconditions of the action are false in the state
        The action is considered legal for the state

        :param state: the current state of the system
        :return: the legal actions that can be preformed in the state `state`
        """

        legal_actions = []
        for action in self.problem.actions:
            if isinstance(action, NoOpAction):
               continue
            if action.pos_preconditions.issubset(state.predicates) and \
                    action.neg_preconditions.isdisjoint(state.predicates):
                if self.check_action_relevant(state, action):
                    # prone action that don't add new effects
                    legal_actions.append(action)

        return legal_actions

    def update_predicate(self, state: "State", new_preds: set, action: "Action"):
        new_preds |= action.add_effects
        new_preds -= action.del_effects

        add_predicates, del_predicates = self.apply_probabilistic_effects(state, action)
        new_preds |= add_predicates
        new_preds -= del_predicates

        return new_preds

    def step(self, state: "State", action: "Action"):
        """
               Apply the action to this state to produce the next state.
        """
        new_preds = set(state.predicates)
        new_preds = self.update_predicate(state, new_preds, action)
        next_state = State(new_preds)

        terminal = self.is_terminal(next_state)
        relevant_reward = 0
        # relevant_reward = self.check_action_relevant(state, action)

        # common = len(self.problem.goals.intersection(state.predicates))
        # reward = 100 if terminal else 2 ** (common - len(self.problem.goals))

        # reward = 10 if terminal else relevant_reward
        reward = 1 if terminal else relevant_reward

        return terminal, next_state, reward

    def check_action_relevant(self, state: "State", action):
        if not isinstance(action, InstantaneousStartAction):
            return True #-1

        add = action.add_effects.copy()
        # Remove inExecution - this is not considered new effect
        for add_effect in add.copy():
            if add_effect._content.payload == self.problem.fluent_by_name('inExecution'):
                add.remove(add_effect)

        not_relevant = add.issubset(state.predicates)
        # not_relevant &= action.del_effects.isdisjoint(state.predicates)
        not_relevant &= action.end_action.add_effects.issubset(state.predicates)
        not_relevant &= action.end_action.del_effects.isdisjoint(state.predicates)
        for pe in action.end_action.probabilistic_effects:
            not_relevant = not_relevant & set(pe.fluents).issubset(state.predicates)

        if not_relevant:
            return False #-50
        return True #-1

    def probabilistic_effects(self, prob_outcomes, index):
        """ Gets the add and delete effect of the prob_outcome index effect"""
        add_predicates = set()
        del_predicates = set()

        probability = list(prob_outcomes.keys())[index]
        values = list(prob_outcomes.values())[index]
        for v in values:
            if values[v]:
                add_predicates.add(v)
            else:
                del_predicates.add(v)

        return probability, add_predicates, del_predicates

    def apply_probabilistic_effects(self, state: "State", action: "Action"):
        """

        :param action: draw the outcome of the probabilistic effects
        :return: the precicates that needs to be added and removed from the state
        """
        add_predicates = set()
        del_predicates = set()

        for pe in action.probabilistic_effects:
            prob_outcomes = pe.probability_function(state, None)
            if prob_outcomes:
                index = np.random.choice(len(prob_outcomes), p=list(prob_outcomes.keys()))

                _, add, delete = self.probabilistic_effects(prob_outcomes, index)

                add_predicates.update(add)
                del_predicates.update(delete)

        return add_predicates, del_predicates

