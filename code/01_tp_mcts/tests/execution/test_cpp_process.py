"""Executable lifecycle and protocol failures; no compiler is called at runtime."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

PLANNER = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLANNER))
from python.execution.native_session import CppPlanner, binary_info
from tests.support.reference_support import load_reference

AVAILABLE = os.access(os.environ.get("TP_MCTS_CPP_BINARY", PLANNER / "build/tp_mcts"), os.X_OK)


class MissingBinaryTests(unittest.TestCase):
    def test_missing_binary_reports_build_command_without_running_a_compiler(self):
        with patch.dict(os.environ, {"TP_MCTS_CPP_BINARY": str(PLANNER / "missing-tp-mcts")}):
            with patch("subprocess.Popen") as popen:
                with self.assertRaisesRegex(RuntimeError, "Build it first"):
                    binary_info()
                popen.assert_not_called()


@unittest.skipUnless(AVAILABLE, "Build the C++ executable with CMake first")
class ProcessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reference = load_reference()
        # Lifecycle tests need a small valid model, not the removed legacy
        # benchmark/matchcellar directory.
        up = reference[0]; sh = up.shortcuts
        problem = up.model.Problem('native_process_fixture')
        done = up.model.Fluent('done', sh.BoolType())
        problem.add_fluent(done, default_initial_value=False)
        action = up.model.DurativeAction('work'); action.set_fixed_duration(2)
        action.add_effect(done, True); problem.add_action(action); problem.add_goal(done)
        problem.set_deadline(sh.Timing(delay=10, timepoint=sh.Timepoint(sh.TimepointKind.START)))
        cls.problem = reference[1](problem).converted_problem

    def test_one_process_is_reused_and_close_reaps_it(self):
        planner = CppPlanner(self.problem)
        self.addCleanup(planner.close)
        process = planner.process
        before = planner.snapshot()
        chosen = planner.decide(iterations=8)["action"]
        planner.apply(chosen)
        self.assertIs(planner.process, process)
        self.assertNotEqual(planner.snapshot(), before)
        planner.close()
        self.assertEqual(process.poll(), 0)
        planner.close()
        with self.assertRaisesRegex(RuntimeError, "closed"):
            planner.snapshot()

    def test_native_error_propagates_and_session_remains_usable(self):
        with CppPlanner(self.problem) as planner:
            before = planner.snapshot()
            with self.assertRaisesRegex(RuntimeError, "illegal native action"):
                planner.apply(-1)
            self.assertEqual(planner.snapshot(), before)

    def test_initialization_error_reaps_child(self):
        original = subprocess.Popen
        started = []

        def track(*args, **kwargs):
            child = original(*args, **kwargs)
            started.append(child)
            return child

        with patch("python.execution.native_session.export_model", return_value="invalid model\n"), \
                patch("python.execution.native_session.subprocess.Popen", side_effect=track):
            with self.assertRaisesRegex(RuntimeError, "Invalid native model header"):
                CppPlanner(self.problem)
        self.assertEqual(len(started), 1)
        self.assertIsNotNone(started[0].poll())

    def test_protocol_recovers_after_bad_command_and_handles_eof(self):
        binary, _ = binary_info()
        result = subprocess.run([str(binary), "--server"],
            input="MODEL 0\nCLOSE\n", capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        hello, error, closed = map(json.loads, result.stdout.splitlines())
        self.assertEqual(hello["protocol"], "TPMCTS_PROCESS1")
        self.assertIn("error", error)
        self.assertTrue(closed["closed"])

        result = subprocess.run([str(binary), "--server"],
            input="MODEL 100\nshort", capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Truncated model transfer", json.loads(result.stdout.splitlines()[-1])["error"])

    def test_empty_root_skips_fixed_and_timed_simulations(self):
        binary, _ = binary_info()
        model = "TPMCTS1 1 0 10 0.95\n0\n0\n1 0\n"
        decisions = "".join(
            f"DECIDE 4 10 {mode} {iterations} 30 1\n"
            for mode in range(3) for iterations in (8, -1)
        )
        result = subprocess.run(
            [str(binary), "--server"],
            input=f"MODEL {len(model)}\n{model}{decisions}CLOSE\n",
            capture_output=True, text=True, timeout=5, check=True,
        )
        responses = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(len(responses[2:-1]), 6)
        for response in responses[2:-1]:
            self.assertEqual(response["action"], -1)
            self.assertEqual(response["actions"], [])
            self.assertEqual(response["iterations"], 0)
            self.assertEqual(response["root_visits"], 0)
            self.assertEqual(response["heuristic_evaluations"], 0)


if __name__ == "__main__":
    unittest.main()
