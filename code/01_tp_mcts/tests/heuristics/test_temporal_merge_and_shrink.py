"""Analytic schedules for Temporal Merge-and-Shrink through the leaf-cost protocol."""

import sys
import time
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from python.execution.native_process import NativeOnline
from python.leaf_evaluation.evaluator import graph_input
from python.leaf_evaluation.leaf_task import End, Operator


BASE = "TPMCTS4 1 1 10 0.95 0 0 10/1 1/1 0/1\n1 0\n0\n1 0\n0 -1 0 -1 0/1 0/1\n0\n0\n0\n0\n0\n0\n"


class Layout:
    n = 5
    gap = 0
    initial = frozenset()
    impossible = frozenset()
    required_ends = frozenset()

    def __init__(self, goals, deadline):
        self.goals = frozenset(goals)
        self.deadline = deadline

    def serialize(self):
        return BASE

    def signed_state(self, true):
        return frozenset(i if i in true else ~i for i in range(self.n))


def operation(i, duration, *, start_pre=(), invariant=(), start_effect=(), end_effect=()):
    return Operator(
        str(i), 2 * i, 2 * i + 1,
        End(frozenset(start_pre), frozenset(start_effect)),
        End(frozenset(), frozenset(end_effect)),
        frozenset(invariant), Fraction(duration), Fraction(duration),
    )


def leaf_cost(goals, operators, *, initial=(), timed=(), pending=(), deadline=None):
    task = Layout(goals, deadline)
    with NativeOnline(task, server="--server", protocol="TPMCTS_PROCESS1") as native:
        stop = time.monotonic() + 8
        native.request("PAPER_LEAF temporal_merge_and_shrink\n", stop)
        # Issue EVALUATE directly to inspect the registered C++ raw cost of the
        # constructed graph without the search loop or an external planner.
        native.process.stdin.write(b"EVALUATE\n")
        native.process.stdin.flush()
        native.read(stop)
        graph = graph_input(task, operators, timed, Fraction(0),
                            {"state": initial, "pending": pending}, precedence_gap=0)
        native.process.stdin.write(f"LEAF_COST temporal_merge_and_shrink {graph}\n".encode())
        native.process.stdin.flush()
        raw = native.read(stop)["leaf_cost"]
        native.process.stdin.write(f"PDDL_COMPONENTS temporal_merge_and_shrink {raw}\n".encode())
        native.process.stdin.flush()
        reply = native.read(stop)
        return raw, reply["score"]


class TemporalMergeAndShrinkTest(unittest.TestCase):
    def test_serial_and_concurrent_durations(self):
        first = operation(0, 2, end_effect=[0])
        independent = operation(1, 3, end_effect=[1])
        dependent = operation(1, 3, start_pre=[0], end_effect=[1])
        self.assertEqual(leaf_cost([0, 1], [first, independent]), ("3", 0.25))
        raw, score = leaf_cost([1], [first, dependent])
        self.assertEqual(raw, "5")
        self.assertAlmostEqual(score, 1 / 6)

    def test_start_goal_requires_the_action_to_finish(self):
        start_goal = operation(0, 5, start_effect=[0])
        self.assertEqual(leaf_cost([0], [start_goal]), ("5", 1 / 6))

    def test_pending_end_uses_remaining_duration(self):
        work = operation(0, 5, end_effect=[0])
        self.assertEqual(leaf_cost([0], [work], pending=[(1, 2)]), ("2", 1 / 3))

    def test_all_projected_paths_miss_the_til_deadline(self):
        first = operation(0, 2, end_effect=[0])
        finish = operation(1, 3, start_pre=[0, 2], invariant=[2], end_effect=[1])
        closing = [(4, 4, End(frozenset(), frozenset({~2})))]
        self.assertEqual(leaf_cost([1], [first, finish], initial=[2],
                                   timed=closing, pending=[(4, 4)]), ("dead_end", 0))
        reopening = (8, 5, End(frozenset(), frozenset({2})))
        raw, score = leaf_cost([1], [first, finish], initial=[2],
                               timed=[*closing, reopening], pending=[(4, 4), (5, 8)])
        self.assertEqual(raw, "5")
        self.assertAlmostEqual(score, 1 / 6)

    def test_deleted_precondition_cannot_support_the_next_action(self):
        first = operation(0, 2, start_pre=[0], end_effect=[~0, 1])
        finish = operation(1, 3, start_pre=[0, 1], end_effect=[2])
        self.assertEqual(leaf_cost([2], [first, finish], initial=[0]), ("dead_end", 0))


class ElapsedOptionTest(unittest.TestCase):
    def select(self, command):
        with NativeOnline(Layout([0], None), server="--server", protocol="TPMCTS_PROCESS1") as native:
            return native.request(command + "\n", time.monotonic() + 8)

    def test_only_remaining_time_costs_accept_elapsed(self):
        for name in ("temporal_landmark", "sapa_maxspan", "temporal_merge_and_shrink"):
            self.assertTrue(self.select(f"PAPER_LEAF {name} elapsed")["include_elapsed"])
            self.assertNotIn("include_elapsed", self.select(f"PAPER_LEAF {name}"))
        for command in ("PAPER_LEAF sapa_min_slack elapsed", "PAPER_LEAF optic elapsed",
                        "PAPER_LEAF sapa_maxspan typo", "PAPER_LEAF sapa_maxspan elapsed extra"):
            with self.subTest(command=command), self.assertRaises((RuntimeError, ValueError)):
                self.select(command)
