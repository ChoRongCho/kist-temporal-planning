"""Replay rejects missed hard deadlines and distinguishes pose facts from TILs."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from validate_fo_plan import replay


class DeadlineReplayTest(unittest.TestCase):
    def check(self,deadline):
        with tempfile.TemporaryDirectory() as tmp:
            d,p,plan=[Path(tmp)/n for n in ('domain.pddl','problem.pddl','plan.txt')]
            d.write_text('''(define (domain test) (:requirements :strips :durative-actions :constraints)
                (:predicates (at ?x ?l) (done))
                (:durative-action work :parameters (?x ?l) :duration (= ?duration 2)
                 :condition (and (at start (at ?x ?l))) :effect (and (at end (done)))))''')
            p.write_text(f'''(define (problem test-p1) (:domain test) (:objects robot room)
                (:init (at robot room)) (:goal (and (done))) (:constraints (within {deadline} (done))))''')
            plan.write_text('0.000: (work robot room) [2.000]\n')
            return replay(d,p,plan)

    def test_pose_and_exact_deadline_are_accepted(self):
        result=self.check(2)
        self.assertEqual(result['status'],'replayed')
        self.assertTrue(result['hard_within_constraints'][0]['satisfied'])

    def test_late_goal_is_rejected(self):
        with self.assertRaisesRegex(AssertionError,'within deadline missed'):self.check(1)


if __name__=='__main__':unittest.main()
