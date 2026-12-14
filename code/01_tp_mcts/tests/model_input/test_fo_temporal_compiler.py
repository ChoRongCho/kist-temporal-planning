"""Temporal FO encoding: required overlaps, invariant protection and witnesses."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT/'code/tools'))
sys.path.insert(0, str(ROOT/'code/01_tp_mcts'))
from python.model_input.finite_input import FiniteInput
from compare_tp_mcts_fo import prepared
from build_butler_reference import build
from tests.support.fo_witness_support import exact_session, snap_id, replay_witness


class FOTemporalCompilerTests(unittest.TestCase):
    def test_tomato_witness_preserves_required_watering_overlap(self):
        finite, _, _ = prepared('01_tomato_fo', 'p1')
        rows = [(0.001, 'open_hive hive1 depot', 20),
                (20.002, 'load_basket basket1 depot', 60),
                (80.003, 'navigate depot row1', 25),
                (105.004, 'water-cycle-final stem1', 10.010),
                (105.005, 'press_water_switch stem1 row1', 10)]
        now = 115.015
        for tomato in ('t01', 't02', 't03'):
            rows.extend([(now, f'pick_tomato {tomato} row1', 15),
                         (now+15.001, f'place_in_basket {tomato} basket1', 10)])
            now += 25.002
        rows.extend([(now, 'navigate row1 row2', 25),
                     (now+25.001, 'water-cycle-final stem2', 10.010),
                     (now+25.002, 'press_water_switch stem2 row2', 10)])
        now += 35.012
        for tomato in ('t04', 't05'):
            rows.extend([(now, f'pick_tomato {tomato} row2', 15),
                         (now+15.001, f'place_in_basket {tomato} basket1', 10)])
            now += 25.002
        rows.extend([(now, 'navigate row2 packing', 25),
                     (now+25.001, 'unload_basket basket1', 30),
                     (now+55.002, 'place_basket basket1 packing', 30)])
        now += 85.003
        for tomato in ('t01', 't02', 't03', 't04', 't05'):
            rows.append((now, f'pack_tomato {tomato} basket1 box1 packing', 30))
            now += 30.001
        rows.extend([(now, 'send_box_to_conveyor box1 packing', 15),
                     (now+15.001, 'navigate packing depot', 25),
                     (12600.001, 'close_hive hive1 depot', 20)])
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp)/'source.plan', Path(tmp)/'compiled.plan'
            source.write_text('\n'.join(f'{t:.3f}: ({a}) [{d:.3f}]' for t,a,d in rows)+'\n')
            base = ROOT/'benchmark/01_offline/01_tomato'
            result = replay_witness(finite, base/'domain.pddl', base/'instance/p1.pddl', source, output)
            self.assertTrue(result['compiled_goal'])
            self.assertEqual(result['physical_replay']['final_water_delivered'], {'stem1': 1, 'stem2': 1})

    def test_butler_witness_preserves_nested_cooking_washing_and_drying(self):
        finite, _, _ = prepared('02_butler_fo', 'p1')
        with tempfile.TemporaryDirectory() as tmp:
            source, _ = build('p1', tmp)
            base = ROOT/'benchmark/01_offline/02_butler'
            result = replay_witness(finite, base/'domain.pddl', base/'instance/p1.pddl',
                                    source, Path(tmp)/'compiled.plan')
            self.assertTrue(result['compiled_goal'])

    def test_positive_and_negative_invariants_protect_both_endpoints(self):
        from python.model_input.model_compiler import load_model_compiler
        from python.model_input.fo_temporal_compiler import endpoint_converter
        from python.execution.native_session import CppPlanner
        up, converter = load_model_compiler(); sh = up.shortcuts
        problem = up.model.Problem('endpoint_guards')
        safe, unsafe, done = [up.model.Fluent(n, sh.BoolType()) for n in ('safe','unsafe','done')]
        for f in (safe, unsafe, done): problem.add_fluent(f, default_initial_value=False)
        problem.set_initial_value(safe, True)
        guard = up.model.DurativeAction('guard'); guard.set_fixed_duration(10)
        guard.add_precondition(sh.OverallPreconditionTiming(), safe, True)
        guard.add_precondition(sh.OverallPreconditionTiming(), unsafe, False)
        guard.add_effect(done, True); problem.add_action(guard)
        for name, phase, fluent, value in [('erase_start','start',safe,False),
                                          ('erase_end','end',safe,False),
                                          ('set_start','start',unsafe,True),
                                          ('set_end','end',unsafe,True)]:
            a = up.model.DurativeAction(name); a.set_fixed_duration(20)
            (a.add_start_effect if phase=='start' else a.add_effect)(fluent, value)
            problem.add_action(a)
        problem.add_goal(done)
        problem.set_deadline(sh.Timing(delay=100,timepoint=sh.Timepoint(sh.TimepointKind.START)))
        compiled = endpoint_converter(converter)(problem).converted_problem
        ids = {a.name:i for i,a in enumerate(compiled.actions)}
        for intruder in ('erase_end','set_end'):
            with CppPlanner(compiled) as session:
                session.apply(ids['start_'+intruder],native_time=1)
                session.apply(ids['start_guard'],native_time=2)
                legal = session.snapshot()['mdp_legal']
                self.assertNotIn(ids['end_'+intruder],legal)
                self.assertNotIn(ids['start_erase_start'],legal)
                self.assertNotIn(ids['start_set_start'],legal)
                before = session.snapshot()
                with self.assertRaisesRegex(RuntimeError,'illegal native action'):
                    session.apply(ids['end_'+intruder],native_time=3)
                self.assertEqual(before,session.snapshot())
                session.apply(ids['end_guard'],native_time=12)
                self.assertIn(ids['end_'+intruder],session.snapshot()['mdp_legal'])
                session.apply(ids['end_'+intruder],native_time=21)

    def test_own_endpoint_effects_and_calendar_invariant_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'domain.pddl').write_text('''(define (domain own-invariant)
(:requirements :strips :durative-actions :timed-initial-literals)
(:predicates (robot-idle) (safe) (done) (shift-open))
(:durative-action activate :parameters () :duration (= ?duration 1)
 :condition (and (at start (robot-idle)) (over all (safe)) (over all (shift-open)))
 :effect (and (at start (not (robot-idle))) (at start (safe))
              (at end (not (safe))) (at end (robot-idle)) (at end (done))))
(:durative-action invalid :parameters () :duration (= ?duration 1)
 :condition (and (at start (robot-idle)) (over all (safe)))
 :effect (and (at start (not (robot-idle))) (at start (not (safe)))
              (at end (robot-idle)) (at end (done)))))''')
            (folder/'problem.pddl').write_text('''(define (problem own-p1) (:domain own-invariant)
(:objects) (:init (robot-idle) (shift-open) (at 100 (not (shift-open))))
(:goal (and (done) (shift-open))))''')
            finite = FiniteInput(folder/'domain.pddl',folder/'problem.pddl');finite.compile()
            self.assertFalse(snap_id(finite,'invalid',()))
            start = snap_id(finite,'activate',())[0];end = snap_id(finite,'activate',(),'end')[0]
            calendar = next(i for i,a in enumerate(finite.actions) if a.name=='end_calendar0')
            session = exact_session(finite)
            try:
                self.assertIn(start,session.snapshot()['mdp_legal'])
                session.native.request(f'APPLY {start} 1 1\n',session.deadline)
                self.assertNotIn(calendar,session.snapshot()['mdp_legal'])
                self.assertIn(end,session.snapshot()['mdp_legal'])
                session.native.request(f'APPLY {end} 1 1001\n',session.deadline)
                self.assertTrue(session.snapshot()['terminal'])
            finally:session.close()


if __name__ == '__main__': unittest.main()
