"""Reference h at the root, in a sampled branch and after a real endpoint."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from fractions import Fraction

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from tp_mcts_cpp.pddl_adapter import InputError, UnsupportedModel
from tp_mcts_cpp.pddl_replay import PddlReplay, prefix_value, trh_prefix_value
from tp_mcts_cpp.online_model import OnlineModel
from tp_mcts_cpp.finite_input import FiniteInput

COUNTING = """(define (domain counting)
 (:requirements :strips :durative-actions)
 (:predicates (ready) (done))
 (:durative-action work :parameters () :duration (= ?duration 5)
  :condition (at start (ready))
  :effect (and (at start (done)) (at end (not (ready))))))"""
WINDOW = """(define (domain window)
 (:requirements :strips :durative-actions :timed-initial-literals)
 (:predicates (available) (done))
 (:durative-action work :parameters () :duration (= ?duration 5)
  :condition (and (at start (available)) (over all (available)) (at end (available)))
  :effect (at end (done))))"""
OPTIC = Path(os.getenv("OPTIC_REPLAY_BINARY", BASE/"build/optic-reference/optic-clp"))
TRH = Path(os.getenv("TIL_RELAXED_BINARY", BASE/"build/til-reference/colin-trh"))
TRH_MOD = Path(os.getenv("TIL_RELAXED_MOD_BINARY", BASE/"build/til-reference/colin-trh-mod"))
COLIN = Path(os.getenv("COLIN_SUBPLANNER_BINARY", BASE/"build/til-reference/colin-clp"))


class ReferenceReplay(unittest.TestCase):
    def test_location_fact_and_timed_initial_literal_are_distinct(self):
        domain = WINDOW.replace("(:predicates (available)", "(:predicates (at ?item ?loc) (available)")
        problem = """(define (problem p) (:domain window) (:objects part shop)
                     (:init (at part shop) (at 2 (available))) (:goal (done)))"""
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder/"domain").write_text(domain)
            (folder/"problem").write_text(problem)
            model = OnlineModel(folder/"domain", folder/"problem", reference_horizon=20)
            self.assertIn(("at", "part", "shop"), model.initial_facts)
            self.assertEqual(model.calendar, [(2, [["available"]])])

    def test_rereading_at_a_different_time_is_detected(self):
        output = """Heuristic value of initial state: 2
About to apply (work) start, originally at 3
Minimum timestamp of new step: 0
After step (work) start, heuristic value is 1
"""
        with self.assertRaisesRegex(InputError, "scheduled"):
            prefix_value(output, [("(work) start", Fraction(3))])
        output = """TP_MCTS_TRH_RESULT 0 0 0.001
About to apply (work) start, originally at 3
TP_MCTS_TRH_RESULT 1 0 0.001
"""
        with self.assertRaisesRegex(InputError, "scheduled"):
            trh_prefix_value(output, [("(work) start", Fraction(3))])

    def test_different_action_cannot_supply_the_value(self):
        output = """Heuristic value of initial state: 2
About to apply (other) start, originally at 0
After step (other) start, heuristic value is 1
"""
        with self.assertRaisesRegex(InputError, "expected"):
            prefix_value(output, [("(work) start", Fraction(0))])

    def test_trh_mod_checks_all_timestamps_but_needs_only_the_requested_value(self):
        expected = [("(work) start", Fraction(3))]
        prefix = "TP_MCTS_TRH_RESULT 0 0 nan\nAbout to apply (work) start, originally at 3\n"
        self.assertEqual(trh_prefix_value(prefix + "TP_MCTS_TRH_RESULT 1 3 0.001\n", expected,
                                          leaf_only=True), 0.001)
        with self.assertRaisesRegex(InputError, "scheduled"):
            trh_prefix_value(prefix + "TP_MCTS_TRH_RESULT 1 0 0.001\n", expected, leaf_only=True)
        with self.assertRaisesRegex(InputError, "did not compute"):
            trh_prefix_value(prefix + "TP_MCTS_TRH_RESULT 1 3 nan\n", expected, leaf_only=True)
        rejected = "*** After step (work) start, a dead end has been reached: LP deemed action choice invalid\n"
        with self.assertRaisesRegex(UnsupportedModel, "could not replay"):
            trh_prefix_value(prefix + rejected, expected, leaf_only=True)

    def run_problem(self, heuristic, domain, problem, steps, *, initial_only=False, deadline=None):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            (directory/"domain.pddl").write_text(domain)
            (directory/"problem.pddl").write_text(problem)
            command = [sys.executable, str(BASE/"main.py"), "--online", "--heuristic", heuristic,
                       "--problem", str(directory/"problem.pddl"), "--output", str(directory/"result"),
                       "--search-iterations", "2", "--trace-search", "--native-trace", "--decision-limit", "20",
                       "--max-steps", str(steps)]
            if deadline is not None:
                command.extend(("--deadline", str(deadline)))
            if initial_only:
                command.append("--evaluate-initial")
            result = subprocess.run(command, capture_output=True, text=True, timeout=50)
            report = json.loads((directory/"result/result.json").read_text())
            self.assertIn(report["status"], ("solved", "step_limit", "heuristic_evaluated"), (result.stdout, result.stderr, report.get("reason")))
            if initial_only:
                self.assertEqual(report["decisions"], [])
                return report, []
            trace = [json.loads(row) for row in (directory/"result/native_trace.jsonl").read_text().splitlines()]
            evaluated = [row for row in trace if row["event"] == heuristic + "_replay_end" and row["iteration"] >= 0]
            self.assertTrue(evaluated)
            for row in evaluated:
                self.assertAlmostEqual(row["value"], 0 if row["raw_h"] is None else 1 / (1 + row["raw_h"]))
            return report, evaluated

    @unittest.skipUnless(OPTIC.is_file(), "build the pinned OPTIC binary to test original lengths")
    def test_optic_counts_pending_end_after_goal_start_effect(self):
        problem = "(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))"
        report, evaluated = self.run_problem("optic", COUNTING, problem, 3)
        values = [report["initial_heuristic"]] + [row["heuristic_after"] for row in report["decisions"]]
        self.assertEqual([value["raw"] for value in values], [2, 1, 0])
        self.assertEqual([value["score"] for value in values], [1/3, 1/2, 1])
        self.assertTrue(report["validation"]["valid"])
        self.assertEqual(evaluated[0]["raw_h"], 1)

    @unittest.skipUnless(TRH.is_file() and COLIN.is_file(), "build COLIN-TRH and supply standard COLIN")
    def test_til_relaxed_values_on_two_identical_problems_with_different_closing_times(self):
        for closes, expected in ((9, 0.001), (3, 3.002)):
            with self.subTest(closes=closes):
                problem = (f"(define (problem p) (:domain window) (:init (at 1 (available)) "
                           f"(at {closes} (not (available)))) (:goal (done)))")
                report, evaluated = self.run_problem("til_relaxed", WINDOW, problem, 3, initial_only=(closes == 3))
                self.assertAlmostEqual(report["initial_heuristic"]["raw"], expected)
                if closes == 9:
                    self.assertAlmostEqual(evaluated[0]["raw_h"], expected)
                    self.assertTrue(report["validation"]["valid"])

    @unittest.skipUnless(TRH_MOD.is_file() and COLIN.is_file(), "build the modified replay backend")
    def test_trh_mod_keeps_the_reference_time_window_evaluation(self):
        for closes, expected in ((9, 0.001), (3, 3.002)):
            with self.subTest(closes=closes):
                problem = (f"(define (problem p) (:domain window) (:init (at 1 (available)) "
                           f"(at {closes} (not (available)))) (:goal (done)))")
                report, evaluated = self.run_problem("til_relaxed_mod", WINDOW, problem, 3,
                                                     initial_only=(closes == 3))
                self.assertAlmostEqual(report["initial_heuristic"]["raw"], expected)
                if closes == 9:
                    self.assertAlmostEqual(evaluated[0]["raw_h"], expected)
                    self.assertTrue(report["validation"]["valid"])

    @unittest.skipUnless(TRH_MOD.is_file() and COLIN.is_file(), "build the modified replay backend")
    def test_trh_mod_replays_handoffs_and_parallel_fixed_duration_ends(self):
        domain = """(define (domain handoff)
            (:requirements :strips :durative-actions)
            (:predicates (ready) (a) (b))
            (:durative-action prepare :parameters () :duration (= ?duration 1)
                :condition (and) :effect (at end (ready)))
            (:durative-action left-work :parameters () :duration (= ?duration 2)
                :condition (at start (ready)) :effect (at end (a)))
            (:durative-action right-work :parameters () :duration (= ?duration 2)
                :condition (at start (ready)) :effect (at end (b)))
            (:durative-action no-change :parameters () :duration (= ?duration 1)
                :condition (at start (ready)) :effect (and)))"""
        problem = "(define (problem p) (:domain handoff) (:init) (:goal (and (a) (b))))"
        plan = "0: (prepare) [1]\n1: (left-work) [2]\n1: (right-work) [2]\n"
        expected = [("(prepare) start", 0), ("(prepare) end", 1),
                    ("(left-work) start", 1), ("(right-work) start", 1)]
        with PddlReplay(TRH_MOD, ".", ".", None, subplanner=COLIN, leaf_only=True) as evaluator:
            raw = evaluator.evaluate_projection((domain, problem, plan, expected),
                                                time.monotonic() + 15, None)
        self.assertAlmostEqual(raw, 0.001)

    @unittest.skipUnless(TRH_MOD.is_file() and COLIN.is_file(), "build the modified replay backend")
    def test_trh_mod_deorders_the_committed_chronology_of_overlapping_actions(self):
        domain = """(define (domain overlap)
            (:requirements :strips :durative-actions)
            (:predicates (held) (mixed) (done))
            (:durative-action hold-cup :parameters () :duration (= ?duration 8)
                :condition (and) :effect (and (at start (held)) (at end (not (held)))))
            (:durative-action mix :parameters () :duration (= ?duration 2)
                :condition (and (at start (held)) (over all (held))) :effect (at end (mixed)))
            (:durative-action serve :parameters () :duration (= ?duration 1)
                :condition (at start (mixed)) :effect (at end (done))))"""
        problem = "(define (problem p) (:domain overlap) (:init) (:goal (done)))"
        plan = "0: (hold-cup) [8]\n1: (mix) [2]\n"
        expected = [("(hold-cup) start", 0), ("(mix) start", 1), ("(mix) end", 3),
                    ("(hold-cup) end", 8)]
        with PddlReplay(TRH_MOD, ".", ".", None, subplanner=COLIN, leaf_only=True) as evaluator:
            raw = evaluator.evaluate_projection((domain, problem, plan, expected),
                                                time.monotonic() + 15, None)
        self.assertAlmostEqual(raw, 0.001)

    @unittest.skipUnless(TRH.is_file() and COLIN.is_file(), "build COLIN-TRH and supply standard COLIN")
    def test_prefix_removed_by_colin_preprocessing_has_no_paper_score(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            domain = directory/"domain.pddl"
            problem = directory/"problem.pddl"
            domain.write_text(WINDOW)
            problem.write_text("(define (problem p) (:domain window) (:init (at 1 (available)) "
                               "(at 3 (not (available)))) (:goal (done)))")
            finite = FiniteInput(domain, problem, reference_horizon=20)
            finite.compile()
            with PddlReplay(TRH, domain, problem, finite, subplanner=COLIN) as evaluator:
                labels = [action.name for action in finite.actions]
                prefix = [(labels.index('end_calendar0'), '1'), (labels.index('start_g0v0'), '1001/1000')]
                with self.assertRaisesRegex(InputError, "preprocessing removed"):
                    evaluator.evaluate(prefix, time.monotonic() + 15, None)

    def test_sapa_reads_domain_goals_and_source_action_durations(self):
        domain = COUNTING.replace("(at start (done))", "(at end (done))")
        problem = "(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))"
        # With an explicit deadline at 200 s and a goal time of 5 s, slack is 195 s.
        for metric, h in (("sapa_maxspan", 5), ("sapa_sumduration", 5), ("sapa_min_slack", 195)):
            with self.subTest(metric=metric):
                report, _ = self.run_problem(metric, domain, problem, 2, initial_only=True, deadline=200)
                self.assertEqual(report["initial_heuristic"]["raw"], h)
                self.assertAlmostEqual(report["initial_heuristic"]["score"], 1 / (1 + h))


if __name__ == "__main__":
    unittest.main()
