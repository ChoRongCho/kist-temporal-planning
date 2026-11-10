"""Frozen Python oracle for C++ regression tests; never used by the runner."""
import sys
import time
from tp_mcts_cpp.model_compiler import fact_index, load_model_compiler


def load_reference():
    up, converter = load_model_compiler()
    from tp_mcts_cpp.vendor_model.engines.mdp import MDP
    from tp_mcts_cpp.vendor_model.engines.solvers.mcts import C_MCTS
    from tp_mcts_cpp.vendor_model.engines.utils import create_init_stn, update_stn
    return up, converter, MDP, C_MCTS, create_init_stn, update_stn


class PythonPlanner:
    def __init__(self, problem, reference, k=10):
        self.reference = reference
        self.mdp = reference[2](problem, discount_factor=.95)
        self.state, self.stn, self.previous = self.mdp.initial_state(), reference[4](self.mdp), None
        self.actions = list(problem.actions)
        self.action_ids = {a.name: i for i, a in enumerate(self.actions)}
        self.facts, self.fact_ids = fact_index(problem)
        self.search = None
        self.selection = "rootInterval"
        self.k=k

    def snapshot(self, probe=False):
        result = {"state": sorted(self.fact_ids[f] for f in self.state.predicates),
                  "terminal": self.mdp.is_terminal(self.state), "active": len(self.stn._potential_end_actions),
                  "end_time": self.stn.get_current_end_time(),
                  "mdp_legal": [self.action_ids[a.name] for a in self.mdp.legal_actions(self.state)]}
        if probe:
            solver = self.reference[3](self.mdp, None, self.state, 40, 10, self.stn, "rootInterval", 10, self.previous)
            result["candidates"] = []
            for action, node in solver.root_node.children.items():
                _, state, _ = self.mdp.step(self.state, action)
                child, _ = solver.create_Snode_root_interval(state, 1, node.stn, node)
                lower, upper = node.stn.get_legal_interval(node.STNNode)
                result["candidates"].append({"id": self.action_ids[action.name], "heuristic": solver.heuristic(child),
                                              "lower": lower, "upper": upper})
        return result

    def decide(self, depth=40, constant=10, selection="rootInterval", iterations=None, seconds=.1, details=False):
        began = time.perf_counter()
        solver = self.reference[3](self.mdp, None, self.state, depth, constant, self.stn, selection, self.k, self.previous)
        self.search, self.selection = solver, selection
        choose = solver.selection_root_interval if selection == "rootInterval" else solver.selection_max if selection=='max' else solver.selection
        count = 0
        if iterations is not None:
            for _ in range(iterations):
                choose(solver.root_node)
                count += 1
        else:
            start = time.time()
            current = start
            while current < start + seconds:
                choose(solver.root_node)
                current = time.time()
                count += 1
        selected = solver.best_action(solver.root_node)
        elapsed = time.perf_counter() - began
        result = {"action": -1 if selected == -1 else self.action_ids[selected.name],
                  "iterations": count, "root_visits": int(solver.root_node.count), "decision_s": elapsed}
        if details:
            result["actions"] = []
            for action, node in solver.root_node.children.items():
                result["actions"].append({"id": self.action_ids[action.name], "visits": int(node.count),
                    "value": node.value if node.count else None,
                    "lower": node.max_interval()[0] if node.count and selection == "rootInterval" else None,
                    "upper": node.max_interval()[1] if node.count and selection == "rootInterval" else None,
                    "outcome_states": [sorted(self.fact_ids[f] for f in state.predicates) for state in node.children]})
        return result

    def apply(self, action, native_time=None):
        original = self.actions[action]
        if original not in self.mdp.legal_actions(self.state):
            raise ValueError("Applying an illegal reference action")
        _, self.state, _ = self.mdp.step(self.state, original)
        if native_time is not None:
            self.previous = self.reference[5](self.stn, original, self.previous)
            self.stn.fix_action_time(self.previous, native_time)
        else:
            node = self.search.root_node.children[original] if self.selection == "rootInterval" else None
            self.previous = self.reference[5](self.stn, original, self.previous, type="SetTime", action_node=node)
        if not self.stn.is_consistent():
            raise RuntimeError("Selected action makes the STN inconsistent")
        self.search = None
        return {"native_time": float(self.stn.get_current_time(self.previous)),
                "terminal": self.mdp.is_terminal(self.state), "active": len(self.stn._potential_end_actions)}

    def close(self):
        self.search = None

    def __enter__(self):
        return self

    def __exit__(self, *unused):
        self.close()

