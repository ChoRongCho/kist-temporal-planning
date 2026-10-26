"""Accepted execution state, distinct from the hypothetical states in MCTS."""

from scripts.temporal.constraints import create_init_stn, update_stn


class SimulatedEnvironment:
    """Apply model outcomes and commit event times using the original semantics.

    Time advances through the STN; this does not sleep or dispatch to hardware.
    No asynchronous external-event behaviour is introduced by this refactor.
    """

    def __init__(self, mdp):
        self.mdp = mdp
        self.state = mdp.initial_state()
        self.stn = create_init_stn(mdp)
        self.previous_action_node = None
        self.history = []

    @property
    def current_time(self):
        return self.stn.get_current_end_time()

    def step(self, action, action_node=None):
        terminal, self.state, reward = self.mdp.step(self.state, action)
        self.previous_action_node = update_stn(
            self.stn, action, self.previous_action_node,
            type="SetTime", action_node=action_node,
        )
        assert self.stn.is_consistent()
        self.history.append(self.previous_action_node)
        return terminal, self.state, reward
