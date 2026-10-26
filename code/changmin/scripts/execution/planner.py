"""Online TP-MCTS: search, accept one event, update state/time, and search again."""

import math
import time

from scripts.search.mcts import C_MCTS
from .environment import SimulatedEnvironment
from scripts.search.reporting import environment_snapshot, event_description, search_snapshot


def plan(mdp, steps, search_time, search_depth, exploration_constant,
         selection_type="avg", k=10, *, recorder=None):
    """Preserve the original plan() signature and (success, makespan) result.

    The upstream loop always has reuse=False, so each decision builds a new tree.
    The legacy steps argument remains for call compatibility; the deadline bounds
    execution exactly as in the original loop.
    """
    environment = SimulatedEnvironment(mdp)
    if recorder is not None:
        recorder.initial_state(environment_snapshot(environment))
    step = 0
    while environment.current_time <= mdp.deadline():
        print(f"started step {step}")
        decision_started = time.perf_counter()
        mcts = C_MCTS(
            mdp, None, environment.state, search_depth, exploration_constant,
            environment.stn, selection_type, k, environment.previous_action_node,
        )
        try:
            action = mcts.search(search_time, selection_type)
        except BaseException as error:
            if recorder is not None:
                snapshot = search_snapshot(mcts, -1, selection_type, time.perf_counter() - decision_started)
                snapshot["search_error"] = type(error).__name__
                recorder.record_search(step, snapshot)
            raise
        if recorder is not None:
            snapshot = search_snapshot(mcts, action, selection_type, time.perf_counter() - decision_started)
            snapshot["plan_time_before"] = environment.current_time
            recorder.record_search(step, snapshot)
        if action == -1:
            print("A valid plan is not found")
            if recorder is not None:
                recorder.finish("failed", success=False, reason="no_feasible_action",
                                final_state=environment_snapshot(environment))
            return 0, -math.inf

        print(f"Current state is {environment.state}")
        print(f"The chosen action is {action.name}")
        action_node = mcts.root_node.children[action] if selection_type == "rootInterval" else None
        before = environment_snapshot(environment) if recorder is not None else None
        terminal, state, reward = environment.step(action, action_node)
        if recorder is not None:
            after = environment_snapshot(environment)
            recorder.record_execution(step, {
                "choice": event_description(action),
                "execution_time": environment.stn.get_current_time(environment.previous_action_node),
                "reward": reward, "terminal": terminal, "before": before, "after": after,
                "added": sorted(set(after["state_true"]) - set(before["state_true"])),
                "removed": sorted(set(before["state_true"]) - set(after["state_true"])),
            })
        print(f"The time of the plan so far: {environment.current_time}")
        if terminal:
            print(f"Current state is {state}")
            print(f"The amount of time the plan took: {environment.current_time}")
            if recorder is not None:
                recorder.finish("succeeded", success=True, makespan=environment.current_time,
                                reason="goal_reached", final_state=environment_snapshot(environment))
            return 1, environment.current_time
        step += 1
    print("A valid plan is not found")
    if recorder is not None:
        recorder.finish("failed", success=False, reason="deadline_exceeded",
                        final_state=environment_snapshot(environment))
    return 0, -math.inf
