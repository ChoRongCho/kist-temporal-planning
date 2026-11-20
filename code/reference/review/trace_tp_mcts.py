"""Trace the original TP-MCTS components without changing their implementation.

Run inside code/reference/01_TP_MCTS's existing Docker image; see README.md.
"""

import json
import sys
import unittest
from pathlib import Path


run_tests = "--tests" in sys.argv[1:]
# unified_planning/__init__.py imports its experiment CLI parser.
# Do not let it consume this helper's arguments or unittest's module names.
sys.argv = [sys.argv[0]]
source = Path(__file__).resolve().parent.parent / "01_TP_MCTS"
if source.exists():
    sys.path.insert(0, str(source))

import numpy as np
import unified_planning as up
from unified_planning.shortcuts import (
    BoolType,
    Convert_problem,
    Fluent,
    MDP,
    Problem,
    Timepoint,
    TimepointKind,
    Timing,
)
from unified_planning.engines.node import C_SNode, Node
from unified_planning.engines.utils import create_init_stn, update_stn


def emit(name, **values):
    print(json.dumps({"trace": name, **values}, ensure_ascii=False, default=str), flush=True)


def build_problem():
    problem = Problem("review_two_actions")
    done_a = Fluent("done_a", BoolType())
    done_b = Fluent("done_b", BoolType())
    problem.add_fluent(done_a, default_initial_value=False)
    problem.add_fluent(done_b, default_initial_value=False)
    a = up.model.DurativeAction("a")
    a.set_fixed_duration(10)
    a.add_effect(done_a, True)
    b = up.model.DurativeAction("b")
    b.set_fixed_duration(4)
    b.add_effect(done_b, True)
    problem.add_action(a)
    problem.add_action(b)
    problem.add_goal(done_a)
    problem.add_goal(done_b)
    problem.set_deadline(Timing(delay=20, timepoint=Timepoint(TimepointKind.START)))
    return Convert_problem(problem).converted_problem


def main():
    np.random.seed(0)
    converted = build_problem()
    mdp = MDP(converted, discount_factor=0.95)
    initial = mdp.initial_state()
    start_a = converted.action_by_name("start_a")
    start_b = converted.action_by_name("start_b")
    end_a = converted.action_by_name("end_a")
    end_b = converted.action_by_name("end_b")
    emit("compilation", actions=[a.name for a in converted.actions])

    stn = create_init_stn(mdp)
    previous = update_stn(stn, start_a, type="SetTime")
    terminal, active_a, _ = mdp.step(initial, start_a)
    assert not terminal
    emit("after_start_a", predicates=sorted(map(str, active_a.predicates)),
         has_current_time=hasattr(active_a, "current_time"),
         fixed_start=stn.get_current_time(previous),
         legal_actions=[a.name for a in mdp.legal_actions(active_a)])

    # Candidate generation clones and checks the STN for every action.
    root = C_SNode(active_a, 0, mdp.legal_actions(active_a), stn, None, previous, True)
    b_node = root.children[start_b]
    root_event = b_node.STNNode
    emit("candidate_start_b", interval=b_node.stn.get_legal_interval(root_event),
         has_own_stn=b_node.stn is not stn)

    a_then_b = b_node.stn.clone()
    event = update_stn(a_then_b, end_a, root_event)
    update_stn(a_then_b, end_b, event)
    assert a_then_b.is_consistent()
    assert a_then_b.get_legal_interval(root_event) == (6, 10)
    emit("future_end_a_then_end_b", root_start_b_interval=a_then_b.get_legal_interval(root_event))

    b_then_a = b_node.stn.clone()
    event = update_stn(b_then_a, end_b, root_event)
    update_stn(b_then_a, end_a, event)
    assert b_then_a.is_consistent()
    assert b_then_a.get_legal_interval(root_event) == (0, 6)
    emit("future_end_b_then_end_a", root_start_b_interval=b_then_a.get_legal_interval(root_event))

    impossible = b_node.stn.clone()
    impossible.fix_action_time(root_event, 1)
    update_stn(impossible, end_a, root_event)
    assert not impossible.is_consistent()
    emit("end_a_before_early_end_b", consistent=impossible.is_consistent())

    # Feed a real inconsistent candidate into C_SNode, not only an STN query.
    fixed_b = b_node.stn.clone()
    fixed_b.fix_action_time(root_event, 1)
    _, active_both, _ = mdp.step(active_a, start_b)
    legal = mdp.legal_actions(active_both)
    after_filter = C_SNode(active_both, 0, legal.copy(), fixed_b, None, root_event, True)
    emit("candidate_pruning", logical_candidates=[a.name for a in legal],
         temporal_candidates=[a.name for a in after_filter.possible_actions])
    assert end_a in legal and end_a not in after_filter.possible_actions
    assert end_b in after_filter.possible_actions

    value_node = Node(isInterval=True)
    value_node.update(0.8, 3, 5)
    value_node.update(0.6, 4, 6)
    segments = []
    cursor = value_node._linkList.head
    while cursor is not None:
        segments.append([cursor.lower_bound, cursor.upper_bound, cursor.value])
        cursor = cursor.next
    emit("interval_backup", segments=segments, visits=value_node.count,
         max_interval=value_node.max_interval(), value=value_node.value,
         uct_exploitation=value_node.value / value_node.count)
    assert value_node.max_interval() == (4, 5)
    assert abs(value_node.value - 0.7) < 1e-12

    h = up.engines.heuristics.TRPG(mdp, initial, 0)
    estimate = h.get_heuristic()
    emit("ptrpg", value=estimate, logistic_at_t10=h.logistic_evaluate(10),
         logistic_after_deadline=h.logistic_evaluate(21))

    scalar = Node()
    scalar.update(1)
    scalar.update(1)
    emit("scalar_storage", updates=[1, 1], visits=scalar.count, value=scalar.value,
         uct_exploitation=scalar.value / scalar.count)

    # The real search and plan loop, using the same two-action problem.
    # A fixed budget makes this a reproducible command, not identical random trees.
    from unified_planning.engines.solvers.mcts import plan
    success, makespan = plan(mdp, 90, 1, 12, 10, "rootInterval", 10)
    emit("plan", success=success, makespan=makespan)
    assert success == 1

    if run_tests:
        suite = unittest.defaultTestLoader.loadTestsFromNames([
            "unified_planning.tests.test_stn",
            "unified_planning.tests.test_linkedList",
        ])
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        emit("existing_tests", run=result.testsRun, failures=len(result.failures), errors=len(result.errors))
        if not result.wasSuccessful():
            raise SystemExit(1)


if __name__ == "__main__":
    main()
