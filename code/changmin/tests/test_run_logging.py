"""Check persisted logs against real planning, failed search, and interruption."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from scripts._bootstrap import PROJECT_ROOT
from scripts.execution.planner import plan
from scripts.execution.recorder import RunRecorder
from scripts.input.loader import load_bundle
from scripts.model.compiler import compile_mdp
from scripts.search.mcts import C_MCTS
from scripts.search.reporting import search_snapshot
from scripts.temporal.constraints import create_init_stn, update_stn

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


def inputs():
    return {"domain": FIXTURES / "two_jobs_domain.pddl", "problem": FIXTURES / "two_jobs_problem.pddl",
            "config": FIXTURES / "two_jobs_config.json"}


def problem():
    return load_bundle(**{name + "_path": path for name, path in inputs().items()})


def read(path):
    return json.loads(path.read_text(), parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


class RunLoggingTests(unittest.TestCase):
    def test_success_records_metadata_search_execution_and_plan(self):
        np.random.seed(0)
        random.seed(0)
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            with RunRecorder(folder, "jobs", {"test": True}) as recorder:
                recorder.capture_inputs(inputs())
                mdp = compile_mdp(problem())
                success, makespan = plan(mdp, 90, .1, 15, 10, "rootInterval", recorder=recorder)
            self.assertEqual(success, 1)
            self.assertLessEqual(makespan, mdp.deadline())
            directory = recorder.run_dir
            metadata, summary = read(directory / "metadata.json"), read(directory / "summary.json")
            searches, execution = lines(directory / "search.jsonl"), lines(directory / "execution.jsonl")
            accepted = read(directory / "plan.json")
            self.assertEqual(summary["status"], "succeeded")
            self.assertEqual(summary["makespan"], makespan)
            self.assertEqual(summary["final_state"]["goals_remaining"], [])
            self.assertEqual(summary["executed_events"], 4)
            self.assertEqual(len(searches), 4)
            self.assertEqual(len(execution), 4)
            self.assertEqual(len(accepted), 4)
            self.assertEqual([row["choice"]["event"] for row in execution], [row["event"] for row in accepted])
            self.assertEqual(summary["search_totals"]["iterations"], sum(row["statistics"]["iterations"] for row in searches))
            self.assertGreater(summary["search_totals"]["heuristic_evaluations"], 0)
            for search in searches:
                chosen = [row for row in search["candidates"] if row["selected"]]
                self.assertEqual(len(chosen), 1)
                self.assertEqual(chosen[0]["event"], search["selected_event"])
                self.assertGreater(chosen[0]["visits"], 0)
                self.assertTrue(chosen[0]["value_intervals"])
                self.assertIsNotNone(chosen[0]["best_value_interval"])
            for role, source in inputs().items():
                snapshot = directory / metadata["inputs"][role]["snapshot"]
                self.assertEqual(snapshot.read_bytes(), source.read_bytes())
                self.assertEqual(metadata["inputs"][role]["sha256"], hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertIn(f"The amount of time the plan took: {makespan}", (directory / "console.log").read_text())

    def test_no_action_failure_is_a_valid_saved_result(self):
        symbolic = problem()
        symbolic.clear_actions()
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            with RunRecorder(folder, "no_actions") as recorder:
                success, _ = plan(compile_mdp(symbolic), 90, .01, 10, 10, "rootInterval", recorder=recorder)
            self.assertEqual(success, 0)
            summary = read(recorder.run_dir / "summary.json")
            self.assertEqual(summary["status"], "failed")
            self.assertEqual(summary["reason"], "no_feasible_action")
            self.assertIsNone(summary["makespan"])
            self.assertEqual(read(recorder.run_dir / "plan.json"), [])
            self.assertEqual(lines(recorder.run_dir / "search.jsonl")[0]["candidates"], [])

    def test_scalar_search_saves_scores_without_interval_values(self):
        np.random.seed(0)
        random.seed(0)
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            with RunRecorder(folder, "earliest") as recorder:
                success, makespan = plan(compile_mdp(problem()), 90, .05, 15, 10, "max", recorder=recorder)
            self.assertEqual(success, 1)
            self.assertLessEqual(makespan, 12)
            self.assertEqual(read(recorder.run_dir / "summary.json")["makespan"], makespan)
            searches = lines(recorder.run_dir / "search.jsonl")
            for search in searches:
                selected = next(row for row in search["candidates"] if row["selected"])
                self.assertEqual(selected["value_intervals"], [])
                self.assertIsNone(selected["best_value_interval"])
                self.assertIsNotNone(selected["uct_exploitation"])
                self.assertEqual(search["selection_type"], "max")

    def test_interrupt_keeps_initial_state_and_partial_search(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            recorder = RunRecorder(folder, "interrupted")
            with self.assertRaises(KeyboardInterrupt):
                with recorder, patch.object(C_MCTS, "search", side_effect=KeyboardInterrupt):
                    plan(compile_mdp(problem()), 90, .1, 10, 10, "rootInterval", recorder=recorder)
            self.assertEqual(read(recorder.run_dir / "summary.json")["status"], "interrupted")
            self.assertEqual(read(recorder.run_dir / "error.json")["type"], "KeyboardInterrupt")
            self.assertEqual(lines(recorder.run_dir / "search.jsonl")[0]["search_error"], "KeyboardInterrupt")
            self.assertTrue((recorder.run_dir / "initial_state.json").is_file())

    def test_temporal_pruning_is_visible_in_root_snapshot(self):
        mdp = compile_mdp(problem())
        stn, state = create_init_stn(mdp), mdp.initial_state()
        start_a, start_b = [mdp.problem.action_by_name("start_work_" + part) for part in ["a", "b"]]
        previous = update_stn(stn, start_a, type="SetTime")
        _, state, _ = mdp.step(state, start_a)
        previous = update_stn(stn, start_b, previous)
        stn.fix_action_time(previous, 1)
        _, state, _ = mdp.step(state, start_b)
        search = C_MCTS(mdp, None, state, 10, 10, stn, "rootInterval", 10, previous)
        snapshot = search_snapshot(search, -1, "rootInterval", 0)
        self.assertEqual(snapshot["logical_candidates"], 2)
        self.assertEqual(snapshot["feasible_candidates"], 1)
        self.assertEqual(snapshot["statistics"]["temporal_prunes"], 1)
        pruned = [row["event"] for row in snapshot["candidates"] if not row["temporally_feasible"]]
        self.assertEqual(pruned, ["end_work_b"])

    def test_cli_initialize_and_input_error_leave_separate_runs(self):
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, str(PROJECT_ROOT / "main.py"), "--log-dir", folder]
            for role, path in inputs().items():
                command.extend(["--" + role, str(path)])
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            directory = Path(json.loads(result.stdout)["log_dir"])
            self.assertEqual(read(directory / "summary.json")["status"], "initialized")
            bad_command = command.copy()
            bad_command[bad_command.index("--config") + 1] = str(Path(folder) / "missing.json")
            result = subprocess.run(bad_command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            runs = list(Path(folder).iterdir())
            self.assertEqual(len(runs), 2)
            failed = next(run for run in runs if run != directory)
            self.assertEqual(read(failed / "summary.json")["status"], "error")
            self.assertTrue((failed / "error.json").is_file())
            self.assertIn("missing.json", (failed / "console.log").read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)
