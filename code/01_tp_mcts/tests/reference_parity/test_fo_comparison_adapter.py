"""Representation adapter parity, including subsecond durations and TIL ends."""
import sys
import tempfile
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'code/tools'))
import compare_tp_mcts_upstream as original
from compare_tp_mcts_fo import NativeSession, indexed_converter, prepared
from fo_python_adapter import python_session


class FOComparisonAdapterTest(unittest.TestCase):
    def test_butler_fixed_work_passes_former_native_stall(self):
        import random
        import time
        import numpy as np
        finite,ref,payload=prepared('02_butler_fo','p1')
        np.random.seed(0);random.seed(0)
        py=python_session(finite,ref);cpp=NativeSession(payload,0)
        try:
            for step in range(8):
                with self.subTest(step=step):
                    cpp.deadline=time.monotonic()+5
                    self.assertTrue(original.equivalent(py.snapshot(),cpp.snapshot()))
                    a=py.decide(depth=40,iterations=8,selection='rootInterval',details=True)
                    cpp.deadline=time.monotonic()+5
                    b=cpp.decide(depth=40,iterations=8,selection='rootInterval',details=True)
                    for key in ('action','iterations','root_visits','actions'):
                        self.assertTrue(original.equivalent(a[key],b[key]),key)
                    self.assertGreaterEqual(a['action'],0)
                    cpp.deadline=time.monotonic()+5
                    self.assertTrue(original.equivalent(py.apply(a['action']),cpp.apply(b['action'])))
        finally:cpp.close()

    def test_indexed_compilation_preserves_numeric_calendar_payload(self):
        ref=original.load_upstream()
        from python.model_input.finite_input import FiniteInput
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            (folder/'domain.pddl').write_text('''(define (domain numeric-adapter)
(:requirements :strips :durative-actions :fluents :timed-initial-literals)
(:predicates (shift-open) (robot-idle) (window) (done) (basket ?b))
(:functions (basket-count ?b) (basket-capacity ?b))
(:durative-action work :parameters (?b) :duration (= ?duration 2.010)
 :condition (and (at start (basket ?b)) (at start (robot-idle))
   (at start (< (basket-count ?b) (basket-capacity ?b)))
   (over all (window)) (over all (shift-open)))
 :effect (and (at start (not (robot-idle))) (at end (robot-idle))
   (at end (increase (basket-count ?b) 1)) (at end (done)))))''')
            (folder/'problem.pddl').write_text('''(define (problem numeric-adapter-p1)
(:domain numeric-adapter) (:objects basket1)
(:init (basket basket1) (robot-idle) (shift-open)
 (= (basket-count basket1) 0) (= (basket-capacity basket1) 2)
 (at 1 (window)) (at 5 (not (window))) (at 10 (not (shift-open))))
(:goal (and (done))))''')
            first=FiniteInput(folder/'domain.pddl',folder/'problem.pddl')
            first.compile(package=(ref[0],ref[1]))
            second=FiniteInput(folder/'domain.pddl',folder/'problem.pddl')
            second.compile(package=(ref[0],indexed_converter(ref[1])))
            self.assertGreater(len(first.variants),len(first.physical.actions))
            self.assertEqual(first.serialize(),second.serialize())

    def test_seconds_heuristic_calendar_dispatch_and_fixed_durations_match(self):
        ref=original.load_upstream()
        from python.model_input.finite_input import FiniteInput
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            (folder/'domain.pddl').write_text('''(define (domain calendar-adapter-test)
(:requirements :strips :durative-actions :timed-initial-literals)
(:predicates (shift-open) (robot-idle) (window) (done))
(:durative-action work :parameters () :duration (= ?duration 2.010)
 :condition (and (at start (robot-idle)) (over all (window)) (over all (shift-open)))
 :effect (and (at start (not (robot-idle))) (at end (robot-idle)) (at end (done)))))''')
            (folder/'problem.pddl').write_text('''(define (problem calendar-adapter) (:domain calendar-adapter-test)
(:objects) (:init (robot-idle) (shift-open) (at 1 (window)) (at 5 (not (window))) (at 10 (not (shift-open))))
(:goal (and (done))))''')
            f=FiniteInput(folder/'domain.pddl',folder/'problem.pddl')
            f.compile(package=(ref[0],ref[1]));payload=f.serialize()
            cpp=NativeSession(payload,0)
            try:
                py=python_session(f,ref);times=[]
                for _ in range(12):
                    self.assertTrue(original.equivalent(py.snapshot(probe=True),cpp.snapshot(probe=True)))
                    if py.snapshot()['terminal']:break
                    a=py.decide(iterations=32,selection='rootInterval',details=True)
                    b=cpp.decide(iterations=32,selection='rootInterval',details=True)
                    for key in ('action','iterations','root_visits','actions'):
                        self.assertTrue(original.equivalent(a[key],b[key]),key)
                    self.assertGreaterEqual(a['action'],0)
                    a,b=py.apply(a['action']),cpp.apply(b['action'])
                    self.assertTrue(original.equivalent(a,b),(a,b));times.append(a['native_time'])
                self.assertTrue(py.snapshot()['terminal'])
                self.assertAlmostEqual(times[-1]-times[-2],2.010)
                self.assertLess(times[-1],5)
            finally:cpp.close()


if __name__=='__main__':unittest.main()
