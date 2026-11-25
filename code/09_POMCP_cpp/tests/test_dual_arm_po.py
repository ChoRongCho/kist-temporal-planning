from benchmark_test_support import BENCHMARK_FOLDERS
"""Persistent hidden inventory, observation aliasing, recovery and temporal coupling.

Probability-one domains are explicit test fixtures, never planner performance runs.
"""
import copy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import yaml

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path.insert(0, str(BASE))
from pomcp_cpp.temporal_input import compile_yaml
from pomcp_cpp.cpp_backend import binary_path
from test_temporal_adapter import NativeEnv


class DualArmPOTest(unittest.TestCase):
    def env(self, benchmark, instance='p1', gin=None, stock=None, failures=(), observe_parent=False):
        folder = ROOT / 'benchmark' / BENCHMARK_FOLDERS[benchmark]
        domain = yaml.safe_load((folder/'domain.yaml').read_text())
        problem = yaml.safe_load((folder/f'instance/{instance}.yaml').read_text())
        for name, action in domain['actions'].items():
            outcomes = action['transition']['outcomes']
            for i, o in enumerate(outcomes):
                o['probability'] = int((o['name'] == 'failed') if name in failures else i == 0)
        hidden = problem['initial_state']['hidden_facts']
        if gin is not None:
            hidden[:] = [f for f in hidden if 'gin-open)' not in f]
            hidden.append(f'(bottle-dose{gin} gin-open)')
        if stock is not None:
            hidden[:] = ['(napkin-stocked supply1)'] if stock else []
        if observe_parent:
            # Test-only observation of the shared work, not a production sensor.
            domain['actions']['stir-slow-task']['observation'] = {
                'timing': 'at_end', 'model': 'exact_boolean_values',
                'fluents': ['(napkin-ready ?c)', '(napkin-job-done)',
                            '(napkin-pending ?c)', '(slow-task-pending ?c)']}
        with tempfile.TemporaryDirectory() as tmp:
            dp, pp = Path(tmp)/'domain.yaml', Path(tmp)/'p.yaml'
            dp.write_text(yaml.safe_dump(domain, sort_keys=False))
            pp.write_text(yaml.safe_dump(problem, sort_keys=False))
            payload, metadata = compile_yaml(dp, pp)
        env = NativeEnv(payload); self.addCleanup(env.close)
        env.metadata = metadata
        return env

    def values(self, event):
        observation = event['observation']
        self.assertNotIn('active_actions', observation)
        self.assertNotIn('numeric_values', observation)
        return dict(observation['values'])

    def test_six_po_inputs_are_valid_and_have_nontrivial_priors(self):
        for benchmark in ('barman_po', 'cafe_po'):
            folder = ROOT / 'benchmark' / BENCHMARK_FOLDERS[benchmark]
            for i in range(1, 4):
                with self.subTest(benchmark=benchmark, instance=i):
                    payload, meta = compile_yaml(folder/'domain.yaml', folder/f'instance/p{i}.yaml')
                    self.assertTrue(payload.startswith('TEMPORAL_PO3\n'))
                    self.assertGreater(meta['prior_groups'], 0)
                    result = subprocess.run([str(binary_path()), '--temporal', '--check-input'],
                                            input=payload, text=True, capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout)['status'], 'input_valid')

    def test_bottle_worlds_share_actions_and_filling_only_partially_resolves_belief(self):
        observations = {}
        available = []
        for level in range(3):
            env = self.env('barman_po', gin=level)
            available.append(env.available())
            grasp = env.perform('grasp left shot1')
            self.assertEqual(self.values(grasp), {})
            fill = env.perform('fill-shot shot1 gin left right gin-open')
            values = self.values(fill)
            self.assertFalse(any(k.startswith('(bottle-dose') for k in values))
            self.assertEqual(values['(contains shot1 gin)'], level > 0)
            observations[level] = fill['observation']
        self.assertEqual(available[0], available[1])
        self.assertEqual(available[1], available[2])
        self.assertEqual(observations[1], observations[2])
        self.assertNotEqual(observations[0], observations[1])
        # Exact Bayes calculation over the three initial worlds, not a new filter.
        for target, expected in [(0, {0: Fraction(1)}), (1, {1: Fraction(1, 2), 2: Fraction(1, 2)})]:
            weights = {s: Fraction(1, 3) for s, o in observations.items() if o == observations[target]}
            total = sum(weights.values())
            self.assertEqual({s: w/total for s, w in weights.items()}, expected)

    def test_bottle_stock_is_consumed_and_empty_bottle_does_not_resample(self):
        for level in range(3):
            env = self.env('barman_po', gin=level)
            env.perform('grasp left shot1')
            env.perform('fill-shot shot1 gin left right gin-open')
            measured = env.perform('inspect-bottle right gin-open')
            values = self.values(measured)
            self.assertTrue(values[f'(bottle-dose{max(0, level-1)} gin-open)'])
            if level == 0:
                for _ in range(2):
                    fill = env.perform('fill-shot shot1 gin left right gin-open')
                    self.assertTrue(self.values(fill)['(empty shot1)'])

    def test_fetching_new_bottle_recovers_from_shortage(self):
        env = self.env('barman_po', gin=0)
        env.perform('grasp left shot1')
        empty = env.perform('fill-shot shot1 gin left right gin-open')
        self.assertTrue(self.values(empty)['(empty shot1)'])
        env.perform('fetch-new-bottle right gin gin-open gin-spare')
        full = env.perform('fill-shot shot1 gin left right gin-spare')
        self.assertTrue(self.values(full)['(contains shot1 gin)'])
        self.assertNotIn('start:fill-shot shot1 gin left right gin-open', env.available())
        measured = env.perform('inspect-bottle right gin-spare')
        self.assertTrue(self.values(measured)['(bottle-dose1 gin-spare)'])

    def test_mechanical_failure_does_not_identify_initial_bottle_quantity(self):
        observations = []
        for level in range(3):
            env = self.env('barman_po', gin=level, failures=['fill-shot'])
            env.perform('grasp left shot1')
            failure = env.perform('fill-shot shot1 gin left right gin-open')
            self.assertEqual(failure['observation']['outcomes'][0][1], 'failed')
            observations.append(failure['observation'])
        self.assertEqual(observations[0], observations[1])
        self.assertEqual(observations[1], observations[2])

    def test_new_mechanical_failure_replaces_previous_telemetry(self):
        folder = ROOT/'benchmark/03_pomdp/03_barman'
        domain = yaml.safe_load((folder/'domain.yaml').read_text())
        for action in domain['actions'].values():
            for i, outcome in enumerate(action['transition']['outcomes']):
                outcome['probability'] = int(i == 0)
        failure = copy.deepcopy(domain['actions']['fill-shot'])
        failure['transition']['outcomes'][0]['probability'] = 0
        failure['transition']['outcomes'][1]['probability'] = 1
        domain['actions']['failed-fill'] = failure
        with tempfile.TemporaryDirectory() as tmp:
            dp = Path(tmp)/'domain.yaml'; dp.write_text(yaml.safe_dump(domain))
            payload, _ = compile_yaml(dp, folder/'instance/p1.yaml')
        env = NativeEnv(payload); self.addCleanup(env.close)
        env.perform('grasp left shot1')
        first = env.perform('fill-shot shot1 gin left right gin-open')
        self.assertTrue(self.values(first)['(dispense-operated shot1)'])
        second = env.perform('failed-fill shot1 gin left right gin-open')
        values = self.values(second)
        self.assertFalse(values['(dispense-operated shot1)'])
        self.assertTrue(values['(dispense-mechanical-failed shot1)'])

    def test_cafe_hidden_stock_is_not_an_applicability_or_observation_leak(self):
        lists, observations = [], []
        for stocked in (False, True):
            env = self.env('cafe_po', stock=stocked)
            lists.append(env.available())
            pick = env.perform('pick-spoon left spoon1')
            self.assertEqual(self.values(pick), {})
            inspect = env.perform('inspect-napkins right supply1')
            self.assertEqual(self.values(inspect), {'(napkin-stocked supply1)': stocked})
            observations.append(inspect['observation'])
        self.assertEqual(lists[0], lists[1])
        self.assertNotEqual(observations[0], observations[1])

    def test_stock_shortage_can_be_repaired_after_stirring_finishes(self):
        env = self.env('cafe_po', stock=False)
        env.perform('pick-spoon left spoon1')
        env.step('start:stir-slow-task left spoon1 cup1')
        shortage = env.perform('prepare-napkin right cup1 supply1')
        self.assertFalse(self.values(shortage)['(napkin-ready cup1)'])
        self.assertEqual(shortage['model_time'], 4)
        env.step('start:fetch-napkins right supply1 pack1')
        end = env.step('__advance__')
        self.assertEqual(end['model_time'], 7)
        self.assertEqual(end['environment_status'], 'running')
        env.step('__advance__')  # The independent replenishment finishes at t=8.
        ready = env.perform('prepare-napkin right cup1 supply1')
        self.assertTrue(self.values(ready)['(napkin-ready cup1)'])

    def test_hold_start_feedback_remains_observed_without_revealing_inventory(self):
        for failed in (False, True):
            env = self.env('cafe_po', stock=False, failures=['hold-cup'] if failed else [])
            env.perform('pick-spoon left spoon1')
            event = env.step('start:hold-cup right cup1')
            self.assertEqual(self.values(event), {})
            self.assertEqual(event['observation']['outcomes'][0][1], 'failed' if failed else 'succeeded')
            self.assertEqual('start:stir-fast-held left spoon1 cup1' in env.available(), not failed)
            if failed:
                self.assertEqual(event['model_time'], 1)
                self.assertEqual(event['observation']['completed'], ['hold-cup right cup1'])
                self.assertNotIn('__advance__', env.available())
                self.assertIn('start:inspect-napkins right supply1', env.available())
                self.assertEqual(env.perform('inspect-napkins right supply1')['model_time'], 2)

    def test_parent_failure_preserves_other_arms_work_and_consumed_stock(self):
        env = self.env('cafe_po', stock=True, failures=['stir-slow-task'], observe_parent=True)
        env.perform('pick-spoon left spoon1')
        env.step('start:stir-slow-task left spoon1 cup1')
        ready = env.perform('prepare-napkin right cup1 supply1')
        self.assertTrue(self.values(ready)['(napkin-ready cup1)'])
        end = env.step('__advance__')
        self.assertEqual(end['environment_status'], 'running')
        self.assertEqual(end['observation']['outcomes'], [['stir-slow-task left spoon1 cup1', 'failed']])
        values = self.values(end)
        self.assertTrue(values['(napkin-ready cup1)'])
        self.assertTrue(values['(napkin-job-done)'])
        self.assertFalse(values['(napkin-pending cup1)'])
        self.assertTrue(values['(slow-task-pending cup1)'])
        measured = env.perform('inspect-napkins right supply1')
        self.assertFalse(self.values(measured)['(napkin-stocked supply1)'])
        self.assertIn('start:stir-slow-task left spoon1 cup1', env.available())

    def test_immediate_completion_is_rejected_for_end_outcomes_and_non_boolean_flag(self):
        folder = ROOT/'benchmark/03_pomdp/04_cafe'
        for action, flag, message in [('pick-spoon', True, 'requires a start-time'),
                                      ('hold-cup', 'true', 'must be Boolean')]:
            with self.subTest(action=action):
                domain = yaml.safe_load((folder/'domain.yaml').read_text())
                domain['actions'][action]['transition']['outcomes'][1]['finish_at_start'] = flag
                with tempfile.TemporaryDirectory() as tmp:
                    dp = Path(tmp)/'domain.yaml'
                    dp.write_text(yaml.safe_dump(domain))
                    with self.assertRaisesRegex(ValueError, message):
                        compile_yaml(dp, folder/'instance/p1.yaml')

    def test_successful_work_can_finish_without_forcing_prior_stock_inspection(self):
        env = self.env('cafe_po', stock=True)
        env.perform('pick-spoon left spoon1')
        env.step('start:hold-cup right cup1')
        for action in ['stir-fast-held left spoon1 cup1', 'stir-fast left spoon1 cup1',
                       'stir-slow left spoon1 cup1']:
            env.perform(action)
        env.step('start:stir-slow-task left spoon1 cup1')
        ready = env.perform('prepare-napkin right cup1 supply1')
        self.assertTrue(self.values(ready)['(napkin-job-done)'])
        env.step('__advance__')
        self.assertIn('start:return-spoon left spoon1', env.available())
        self.assertEqual(env.perform('return-spoon left spoon1')['environment_status'], 'solved')

    def test_old_initial_factor_filter_rejects_changing_hidden_inventory(self):
        folder = ROOT/'benchmark/03_pomdp/03_barman'
        payload, _ = compile_yaml(folder/'domain.yaml', folder/'instance/p1.yaml')
        result = subprocess.run([str(binary_path()), '--temporal', '--belief-update', 'reachable'],
                                input=payload, text=True, capture_output=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('latent conditional effects', result.stderr)

    def test_nominal_contingent_goal_witnesses_for_all_six_instances(self):
        for instance in ('p1', 'p2', 'p3'):
            with self.subTest(domain='barman', instance=instance):
                env = self.env('barman_po', instance)
                active = {i: i+'-open' for i in ('gin', 'tonic', 'juice')}
                def fill(shot, ingredient):
                    bottle = active[ingredient]
                    measured = env.perform(f'inspect-bottle right {bottle}')
                    if self.values(measured)[f'(bottle-dose0 {bottle})']:
                        env.perform(f'fetch-new-bottle right {ingredient} {bottle} {ingredient}-spare')
                        bottle = active[ingredient] = ingredient+'-spare'
                    return env.perform(f'fill-shot {shot} {ingredient} left right {bottle}')
                drinks = [('shot1', 'drink1', 'tonic')]
                if instance == 'p2': drinks.append(('shot2', 'drink2', 'juice'))
                for index, (shot, drink, second) in enumerate(drinks):
                    if index:
                        env.perform('empty-shaker left shaker1 drink1 l1 l0')
                        env.perform('clean-shaker left right shaker1')
                        env.perform('leave left shaker1')
                    measure = 'shot3' if instance in ('p2', 'p3') else 'shot2'
                    env.perform(f'grasp left {measure}')
                    fill(measure, second)
                    env.perform(f'pour-shot-to-clean-shaker {measure} {second} shaker1 left l0 l1')
                    env.perform(f'clean-shot {measure} {second} left right')
                    fill(measure, 'gin')
                    env.perform(f'pour-shot-to-used-shaker {measure} gin shaker1 left l1 l2')
                    env.perform(f'clean-shot {measure} gin left right')
                    env.perform(f'leave left {measure}')
                    env.perform('grasp left shaker1')
                    env.perform(f'shake {drink} gin {second} shaker1 left right')
                    final = env.perform(f'pour-shaker-to-shot {drink} {shot} left shaker1 l2 l1')
                    if instance == 'p3':
                        final = env.perform('pour-shaker-to-shot drink1 shot2 left shaker1 l1 l0')
                self.assertEqual(final['environment_status'], 'solved')
            with self.subTest(domain='cafe', instance=instance):
                env = self.env('cafe_po', instance)
                measured = env.perform('inspect-napkins right supply1')
                if not self.values(measured)['(napkin-stocked supply1)']:
                    env.perform('fetch-napkins right supply1 pack1')
                fast, held, slow = {'p1': ('cup1', 'cup1', 'cup1'), 'p2': ('cup1', 'cup1', 'cup2'),
                                    'p3': ('cup1', 'cup2', 'cup3')}[instance]
                env.perform('pick-spoon left spoon1')
                env.step(f'start:hold-cup right {held}')
                for action in [f'stir-fast-held left spoon1 {held}', f'stir-fast left spoon1 {fast}',
                               f'stir-slow left spoon1 {slow}']:
                    env.perform(action)
                env.step(f'start:stir-slow-task left spoon1 {slow}')
                env.perform(f'prepare-napkin right {slow} supply1')
                env.step('__advance__')
                final = env.perform('return-spoon left spoon1')
                self.assertEqual(final['environment_status'], 'solved')


if __name__ == '__main__': unittest.main()
