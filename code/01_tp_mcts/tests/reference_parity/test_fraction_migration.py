"""Original Fraction and API behavior, not an invented time-grid policy."""
import json
from pathlib import Path
import subprocess
import tempfile
import sys
import unittest

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'code/tools'))
import compare_tp_mcts_upstream as source


class FractionMigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference=source.load_upstream()

    def problem(self):
        up=self.reference[0];sh=up.shortcuts
        problem=up.model.Problem('original_duration_interval')
        done=up.model.Fluent('done',sh.BoolType());problem.add_fluent(done,default_initial_value=False)
        action=up.model.DurativeAction('work');action.set_fixed_duration(1)
        action._set_duration(up.model.timing.ClosedDurationInterval(sh.Int(1),sh.Int(3)))
        action.add_effect(done,True);problem.add_action(action);problem.add_goal(done)
        problem.set_deadline(sh.Timing(delay=5,timepoint=sh.Timepoint(sh.TimepointKind.START)))
        return self.reference[1](problem).converted_problem

    def test_duration_upper_bound_matches_original(self):
        from tests.support.reference_support import PythonPlanner
        from python.execution.native_session import CppPlanner
        problem=self.problem()
        with PythonPlanner(problem,self.reference) as py,CppPlanner(problem) as cpp:
            for action,time in ((0,0),(1,3)):
                expected=py.apply(action,native_time=time)
                actual=cpp.apply(action,native_time=time)
                self.assertTrue(source.equivalent(expected,actual),(expected,actual))
            self.assertTrue(py.snapshot()['terminal'])

    def test_zero_k_max_is_not_rejected(self):
        from tests.support.reference_support import PythonPlanner
        from python.execution.native_session import CppPlanner
        problem=self.problem()
        with PythonPlanner(problem,self.reference,k=0) as py,CppPlanner(problem,k=0) as cpp:
            a=py.decide(selection='max',iterations=8,details=True)
            b=cpp.decide(selection='max',iterations=8,details=True)
            for key in ('action','root_visits','actions'):
                self.assertTrue(source.equivalent(a[key],b[key]),key)

    def test_native_fraction_arithmetic_without_added_grid_or_range(self):
        from python.execution.native_binary import online_binary
        test=online_binary().with_name('stn_numeric_test')
        result=subprocess.run([str(test)],capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertIn('source arithmetic regression passed',result.stdout)

    def test_fo_duration_is_not_rejected_at_a_millisecond_boundary(self):
        from compare_tp_mcts_fo import NativeSession, indexed_converter
        from fo_python_adapter import python_session
        from python.model_input.finite_input import FiniteInput
        with tempfile.TemporaryDirectory() as folder:
            folder=Path(folder)
            (folder/'domain.pddl').write_text('''(define (domain fraction-time)
(:requirements :strips :durative-actions :timed-initial-literals)
(:predicates (shift-open) (robot-idle) (window) (done))
(:durative-action work :parameters () :duration (= ?duration 2.0101)
 :condition (and (at start (robot-idle)) (over all (window)) (over all (shift-open)))
 :effect (and (at start (not (robot-idle))) (at end (robot-idle)) (at end (done)))))''')
            (folder/'problem.pddl').write_text('''(define (problem fraction-time-p1) (:domain fraction-time)
(:objects) (:init (robot-idle) (shift-open) (at 1 (window)) (at 5 (not (window))) (at 10.0003 (not (shift-open))))
(:goal (and (done))))''')
            finite=FiniteInput(folder/'domain.pddl',folder/'problem.pddl')
            finite.compile(package=(self.reference[0],indexed_converter(self.reference[1])))
            payload=finite.serialize();py=python_session(finite,self.reference)
            up=self.reference[0]
            node=up.plans.stn.STNPlanNode
            kind=up.model.timing.TimepointKind
            deadline=py.stn._stn.calculate_shortest_path(node(kind.GLOBAL_START),node(kind.GLOBAL_END))
            self.assertEqual(deadline,finite.exact_deadline)
            cpp=NativeSession(payload,0)
            try:
                for _ in range(12):
                    self.assertTrue(source.equivalent(py.snapshot(),cpp.snapshot()))
                    if py.snapshot()['terminal']:break
                    a=py.decide(iterations=32,details=True);b=cpp.decide(iterations=32,details=True)
                    for key in ('action','root_visits','actions'):
                        self.assertTrue(source.equivalent(a[key],b[key]),key)
                    self.assertGreaterEqual(a['action'],0)
                    self.assertTrue(source.equivalent(py.apply(a['action']),cpp.apply(b['action'])))
                self.assertTrue(py.snapshot()['terminal'])
            finally:cpp.close()


if __name__=='__main__':unittest.main()
