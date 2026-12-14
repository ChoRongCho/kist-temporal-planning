"""Analytic examples and stochastic regressions through the TP-MCTS leaf interface."""
from fractions import Fraction
from pathlib import Path
import sys
import tempfile
import time
import unittest

from . import test_pddl_reference_heuristics as reference
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from python.leaf_evaluation.leaf_task import GroundTask
from python.leaf_evaluation.leaf_pddl import fold_start_outcomes, project
from python.leaf_evaluation.evaluator import COMPONENTS, install
from python.execution.native_process import NativeOnline


def pddl(metric, domain, problem, *, initial=True, deadline=None):
    return reference.ReferenceReplay().run_problem(metric, domain, problem, 3, initial_only=initial, deadline=deadline)


MATCH = """(define (domain modified-matchcellar) (:requirements :strips :durative-actions)
 (:predicates (has-match) (has-flashlight) (light) (fixed))
 (:durative-action fix-fuse :parameters () :duration (= ?duration 10)
  :condition (and (at start (light)) (over all (light))) :effect (at end (fixed)))
 (:durative-action light-match :parameters () :duration (= ?duration 5)
  :condition (at start (has-match))
  :effect (and (at start (light)) (at start (not (has-match))) (at end (not (light)))))
 (:durative-action find-flashlight :parameters () :duration (= ?duration 2)
  :condition (and (at start (light)) (over all (light))) :effect (at end (has-flashlight)))
 (:durative-action turn-on-flashlight :parameters () :duration (= ?duration 1)
  :condition (at start (has-flashlight)) :effect (at end (light))))"""
THREAT = """(define (domain timed-insertion)
 (:requirements :strips :durative-actions :timed-initial-literals)
 (:predicates (ready) (prepared) (available) (window) (done))
 (:durative-action support :parameters () :duration (= ?duration DELAY)
  :condition (at start (ready)) :effect (at end (prepared)))
 (:durative-action assemble :parameters () :duration (= ?duration 20)
  :condition (at start (prepared)) :effect (at end (available)))
 (:durative-action finish :parameters () :duration (= ?duration 70)
  :condition (and (at start (available)) (over all (window))) :effect (at end (done))))"""


class PaperLeafTests(unittest.TestCase):
    @unittest.skipUnless(reference.OPTIC.is_file() and reference.TRH.is_file() and reference.COLIN.is_file(),
                         'requires author reference builds')
    def test_certain_outcome_preserves_offline_h_at_each_endpoint(self):
        from python.model_input.finite_input import FiniteInput
        problem = '(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))'
        names = ('optic', 'til_relaxed', 'temporal_landmark', 'lpg_time_threats',
                 'sapa_maxspan', 'sapa_sumduration', 'sapa_min_slack', 'variant:sapa_goal_time_sum',
                 'variant:optic_length_control', 'variant:optic_length_x_lpg_threats',
                 'variant:optic_length_x_sapa_slack', 'variant:optic_length_x_til_relaxed')
        with tempfile.TemporaryDirectory() as temp:
            domain, instance = (Path(temp)/name for name in ('domain.pddl', 'p.pddl'))
            domain.write_text(reference.COUNTING)
            instance.write_text(problem)
            finite = FiniteInput(domain, instance, reference_horizon=200)
            finite.compile()
            certain = FiniteInput(domain, instance, reference_horizon=200)
            certain.compile()
            from python.vendor_model.model.effect import ProbabilisticEffect
            start = next(a for a in certain.actions if a.name.startswith('start_'))
            done = certain.fluents[('done',)]()
            start.add_effects.remove(done)
            start.probabilistic_effects.append(ProbabilisticEffect(
                [done], lambda state, arguments: {1.: {done: True}, 0.: {}}))
            endpoint = [next(i for i,a in enumerate(finite.actions) if a.name.startswith(stage))
                        for stage in ('start_', 'end_')]
            for name in names:
                with self.subTest(heuristic=name):
                    raw = []
                    for model, original in ((finite, (domain, instance)), (certain, None)):
                        with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
                            def request(cmd):
                                return native.request(cmd, time.monotonic() + 15)
                            request('CONFIG 1 10\n')
                            selected = install(native, name, model, original)
                            if 'components' in selected:
                                self.assertEqual([c['name'] for c in selected['components']],
                                                 list(COMPONENTS.get(name, (name,))))
                            values = [request('EVALUATE\n')['raw']]
                            for action, at in zip(endpoint, (0, 5)):
                                request(f'APPLY {action} 1 {at}\n')
                                values.append(request('EVALUATE\n')['raw'])
                        raw.append(values)
                    self.assertEqual(raw[0], raw[1])
                    if name == 'optic':
                        self.assertEqual(raw[0], [2, 1, 0])

    def test_rejected_fixed_prefix_and_missing_trh_result_are_distinct(self):
        events = [('(work) start', Fraction(0))]
        start = 'TP_MCTS_TRH_RESULT 0 0 0.001\nAbout to apply (work) start, originally at 0\n'
        rejected = '*** After step (work) start, a dead end has been reached: LP deemed action choice invalid\n'
        self.assertIsNone(reference.trh_prefix_value(start + rejected, events))
        with self.assertRaisesRegex(reference.InputError, 'did not compute'):
            reference.trh_prefix_value(start + 'TP_MCTS_TRH_RESULT 1 0 nan\n', events)

    @unittest.skipUnless(reference.OPTIC.is_file(), 'requires author OPTIC build')
    def test_optic_can_evaluate_a_prefix_that_its_goal_relevance_filter_would_remove(self):
        # An already-started action produces an unrelated fact. A different
        # action is still needed to achieve the task goal.
        def action(stage, mate, duration, pre, effects):
            return [stage, mate, -1, duration, duration, 0, pre, [], effects, [], []]
        task = GroundTask({'n': 3, 'initial': [0], 'goals': [1], 'deadline': None,
                           'gap': '0', 'timed': [], 'actions': [
                               action(1, 1, '5', [0], []), action(2, 0, '5', [], [2]),
                               action(1, 3, '1', [0], []), action(2, 2, '1', [], [1])]})
        ops = task.operators(task.sample(None))
        history = task.prefix({'pddl_prefix': [[0, '0', []]], 'state': [0]})
        domain, problem, rows, expected = project(task, ops, [], history)
        with tempfile.TemporaryDirectory() as temp:
            d, p = Path(temp)/'domain.pddl', Path(temp)/'problem.pddl'
            d.write_text(domain)
            p.write_text(problem)
            with reference.PddlReplay(reference.OPTIC, d, p, None) as engine:
                engine._plan.write_text(rows)
                self.assertGreater(engine.invoke(expected, time.monotonic()+5, None), 0)

    def test_cafe_hold_keeps_its_observed_start_and_duration(self):
        from python.model_input.yaml_compiler import YamlInput
        folder = Path(__file__).resolve().parents[4]/'benchmark/02_mdp/04_cafe'
        model = YamlInput(folder/'domain.yaml', folder/'instance/p1.yaml')
        with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
            task = GroundTask(native.request('LEAF_MODEL\n', time.monotonic()+5), model)
        name = 'hold-cup right cup1'
        instant = next(i for i, m in enumerate(model.metadata) if m.get('stage') == 'instant'
                       and model.data['grounded'][m['source']]['name'] == name)
        held = model.ids['(cup-held cup1)']
        forecasts = {}
        for seed in range(100):
            ops = task.operators(task.sample(seed))
            future, _, _ = fold_start_outcomes(task, ops, [])
            physical = next(o for o in future if o.name.startswith(f'a{instant}v'))
            self.assertEqual((physical.lo, physical.hi), (8, 8))
            start = next(o.start for o in ops if o.start_id == instant)
            forecasts[held in physical.start.effects] = (ops, start)
            if len(forecasts) == 2:
                break
        self.assertEqual(set(forecasts), {True, False})
        # The pending hold succeeded; the next forecast for the same hand fails.
        _, _, committed = fold_start_outcomes(task, forecasts[False][0],
                                               [(instant, Fraction(0), forecasts[True][1])])
        self.assertIn(held, committed[0].start.effects)

    def test_landmarks_from_operators_eliminate_short_match(self):
        problem = '(define (problem p) (:domain modified-matchcellar) (:init (has-match)) (:goal (fixed)))'
        # With an 11-second match the 10-second repair fits. The match's
        # remaining burn time still contributes to the plan's makespan.
        with_light = MATCH.replace('?duration 5)', '?duration 11)')
        for domain, minimum in ((MATCH, 13), (with_light, 11)):
            with self.subTest(minimum=minimum):
                report, _ = pddl('temporal_landmark', domain, problem)
                raw = report['initial_heuristic']['raw']
                self.assertAlmostEqual(raw, minimum, delta=.005)
                self.assertAlmostEqual(report['initial_heuristic']['score'], 1/(1+raw))

    def test_landmark_bound_after_a_match_was_already_lit(self):
        from python.model_input.finite_input import FiniteInput
        problem = '(define (problem p) (:domain modified-matchcellar) (:init (has-match)) (:goal (fixed)))'
        with tempfile.TemporaryDirectory() as temp:
            domain, instance = Path(temp)/'domain.pddl', Path(temp)/'problem.pddl'
            instance.write_text(problem)
            for duration, expected in ((5, 13), (11, 11)):
                domain.write_text(MATCH.replace('?duration 5)', f'?duration {duration})'))
                model = FiniteInput(domain, instance, reference_horizon=200)
                model.compile()
                start = next(i for i,a in enumerate(model.actions) if a.name.startswith('start_')
                             and model.physical.actions[model.by_name[a.name[6:]].original].schema == 'light-match')
                with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
                    install(native, 'temporal_landmark', model)
                    native.request(f'APPLY {start} 1 0\n', time.monotonic()+5)
                    raw = native.request('EVALUATE\n', time.monotonic()+5)['raw']
                # Both leaves have light. Only the 11-second match can support
                # the entire repair. The 5-second case still needs the flashlight.
                self.assertIsNotNone(raw)
                self.assertAlmostEqual(raw, expected, delta=.005)

    def test_lpg_threats_from_operators_and_tils(self):
        problem = """(define (problem p) (:domain timed-insertion)
         (:init (ready) (at 5 (window)) (at 125 (not (window)))) (:goal (done)))"""
        # Ignoring endpoint separation, the latest start is 35 for an end
        # effect and 55 when the start effect lets finish overlap assemble.
        for phase, slack in (('end',35), ('start',55)):
            domain = THREAT.replace('(at end (available))', f'(at {phase} (available))')
            for delay, count in ((30, 0), (150, 1)):
                with self.subTest(phase=phase, delay=delay, slack=slack):
                    report, _ = pddl('lpg_time_threats', domain.replace('DELAY', str(delay)), problem)
                    self.assertEqual(report['initial_heuristic']['raw'], count)

    def test_goal_sum_uses_individual_times(self):
        domain = """(define (domain d) (:requirements :strips :durative-actions)
         (:predicates (ready) (a) (b))
         (:durative-action x :parameters () :duration (= ?duration 2)
          :condition (at start (ready)) :effect (at end (a)))
         (:durative-action y :parameters () :duration (= ?duration 5)
          :condition (at start (ready)) :effect (at end (b))))"""
        problem = '(define (problem p) (:domain d) (:init (ready)) (:goal (and (a) (b))))'
        result, _ = pddl('variant:sapa_goal_time_sum', domain, problem)
        self.assertEqual(result['initial_heuristic']['raw'], 7)

    @unittest.skipUnless(reference.OPTIC.is_file() and reference.TRH.is_file(), 'requires author reference builds')
    def test_products_use_actual_raw_components(self):
        problem = '(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))'
        optic, _ = pddl('optic', reference.COUNTING, problem, deadline=200)
        length = optic['initial_heuristic']['raw']
        self.assertEqual(length, 2)
        alias, _ = pddl('variant:optic_length_control', reference.COUNTING, problem, deadline=200)
        self.assertEqual(alias['initial_heuristic']['raw'], length)
        for name, part in (('sapa_slack', 'sapa_min_slack'), ('lpg_threats', 'lpg_time_threats'),
                           ('til_relaxed', 'til_relaxed')):
            with self.subTest(part=part):
                baseline, _ = pddl(part, reference.COUNTING, problem, deadline=200)
                other = baseline['initial_heuristic']['raw']
                result, _ = pddl('variant:optic_length_x_' + name, reference.COUNTING, problem, deadline=200)
                actual = result['initial_heuristic']
                self.assertEqual(actual['components'], {'optic': length, part: other})
                self.assertAlmostEqual(actual['score'], 1/(1+length)/(1+other))

    def test_future_sample_and_realized_prefix_are_independent(self):
        group = [[[[], [], [[0.9, [1], []], [0.1, [], []]]]]]
        task = GroundTask({'n': 2, 'goals':[1], 'initial':[0], 'timed':[], 'deadline':None, 'gap':'0',
                           'actions': [[0,-1,-1,'0','0',0,[0],[],[],[],group]]})
        samples = [task.operators(task.sample(seed))[0].start.effects for seed in range(2000)]
        success = sum(1 in effects for effects in samples)
        self.assertTrue(1740 <= success <= 1860, success)
        self.assertEqual(task.sample(7), task.sample(7))
        # For this past occurrence the recorded draw was failure, whereas
        # this independently drawn future action succeeds.
        request = {'pddl_prefix': [[0, '0', [[0,1]]]], 'state': [0]}
        prefix = task.prefix(request)
        self.assertEqual(prefix[0][2].effects, set())
        ops = task.operators(task.sample(1))
        self.assertEqual(ops[0].start.effects, {1})
        domain, problem, rows, expected = project(task, ops, [], prefix)
        self.assertIn('past0', rows)
        self.assertIn('(once0)', problem)
        self.assertEqual(expected, [('(past0) start', Fraction(0))])
        for p, expected_effects in ((1, {1}), (0, set())):
            group[0][0][2][0][0], group[0][0][2][1][0] = p, 1-p
            self.assertEqual(task.operators(task.sample(None))[0].start.effects, expected_effects)


if __name__ == '__main__':
    unittest.main()
