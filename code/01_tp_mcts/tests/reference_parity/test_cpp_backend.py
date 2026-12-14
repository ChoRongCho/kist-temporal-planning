"""Differential contracts against the untouched reference C_MCTS implementation."""
import contextlib
import io
import math
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

PLANNER = Path(__file__).resolve().parents[2]
ROOT = PLANNER.parents[1]
sys.path.insert(0, str(PLANNER))
from python.execution.native_session import CppPlanner
from python.model_input.pddl_adapter import Benchmark
from python.execution.pddl_runner import solve
from tests.support.reference_support import load_reference
from tests.support.reference_support import PythonPlanner

AVAILABLE = os.access(os.environ.get("TP_MCTS_CPP_BINARY", PLANNER / "build/tp_mcts"), os.X_OK)


@unittest.skipUnless(AVAILABLE, "Build the C++ executable with CMake first")
class NativeParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = load_reference()
        cls.paths = sorted((ROOT / "benchmark").glob("*/p[0-9]*.pddl"))

    def assert_numbers(self, a, b):
        if isinstance(a, dict):
            self.assertEqual(a.keys(), b.keys())
            for key in a:
                self.assert_numbers(a[key], b[key])
        elif isinstance(a, list):
            self.assertEqual(len(a), len(b))
            for left, right in zip(a, b):
                self.assert_numbers(left, right)
        elif isinstance(a, (int, float)) and not isinstance(a, bool):
            self.assertTrue(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12), (a, b))
        else:
            self.assertEqual(a, b)

    def sessions(self, path, deadline=200):
        benchmark = Benchmark(path.with_name("domain.pddl"), path)
        problem = self.reference[1](benchmark.to_tp_mcts(deadline)).converted_problem
        return PythonPlanner(problem, self.reference), CppPlanner(problem)

    def test_every_input_state_legality_stn_bounds_and_leaf_heuristic(self):
        for path in self.paths:
            with self.subTest(problem=path.relative_to(ROOT)):
                python, cpp = self.sessions(path)
                with python, cpp:
                    self.assert_numbers(python.snapshot(probe=True), cpp.snapshot(probe=True))

    def test_every_input_fixed_work_decisions_values_intervals_and_transitions(self):
        for selection in ("rootInterval", "avg"):
            for path in self.paths:
                with self.subTest(selection=selection, problem=path.relative_to(ROOT)):
                    python, cpp = self.sessions(path)
                    with python, cpp:
                        for step in range(20):
                            a, b = python.snapshot(), cpp.snapshot()
                            self.assert_numbers(a, b)
                            if a["terminal"] and not a["active"]:
                                break
                            a = python.decide(iterations=8, selection=selection, details=True)
                            b = cpp.decide(iterations=8, selection=selection, details=True)
                            for field in ("action", "iterations", "root_visits", "actions"):
                                self.assert_numbers(a[field], b[field])
                            if a["action"] == -1:
                                break
                            self.assert_numbers(python.apply(a["action"]), cpp.apply(b["action"]))

    def test_non_pivot_replay_and_pending_end_bounds(self):
        path = ROOT / "benchmark/matchcellar/p1.pddl"
        python, cpp = self.sessions(path)
        with python, cpp:
            for name, stage, native_time in [("light-match", "start", 0), ("mend-fuse", "start", 1),
                                             ("mend-fuse", "end", 3), ("light-match", "end", 6)]:
                candidates = [i for i, a in enumerate(python.actions) if a.name.startswith(stage + "_")]
                benchmark = Benchmark(path.with_name("domain.pddl"), path)
                key = next(k for k, a in benchmark.actions.items() if a.schema == name
                           and a.arguments[0] == ("left" if name == "light-match" else "right"))
                action = next(i for i in candidates if python.actions[i].name == f"{stage}_{key}")
                self.assert_numbers(python.apply(action, native_time), cpp.apply(action, native_time))
                self.assert_numbers(python.snapshot(probe=True), cpp.snapshot(probe=True))
            self.assertTrue(cpp.snapshot()["terminal"])

    def test_native_end_to_end_requires_overlapping_barman_grasps(self):
        directory = ROOT / "benchmark/barman"
        text = (directory / "p1.pddl").read_text()
        for hand, container in (("left", "shot2"), ("left", "shaker1"),
                                ("right", "shot1"), ("right", "shaker1")):
            text = text.replace(f"(can-grasp {hand} {container})", "")
        text = text[:text.index("(:goal")] + "(:goal (and (holding left shot1) (holding right shot2))))"
        with tempfile.TemporaryDirectory() as directory_name:
            problem_file = Path(directory_name) / "p1.pddl"
            problem_file.write_text(text)
            benchmark = Benchmark(directory / "domain.pddl", problem_file)
        problem = self.reference[1](benchmark.to_tp_mcts(2)).converted_problem
        args = SimpleNamespace(seed=0, max_steps=6, time_limit=10, search_depth=20,
            exploration_constant=10, selection_type="rootInterval", search_time=.01,
            deadline=2, backend="cpp", search_iterations=32, trace_search=True)
        with contextlib.redirect_stdout(io.StringIO()):
            result = solve(benchmark, problem, args, self.reference)
        self.assertEqual(result["status"], "solved", result)
        self.assertEqual(result["makespan"], 2)
        self.assertTrue(result["validation"]["valid"])
        self.assertEqual(len(result["plan"]), 2)
        self.assertEqual(sum(a["duration"] for a in result["plan"]), 4)


if __name__ == "__main__":
    unittest.main()
