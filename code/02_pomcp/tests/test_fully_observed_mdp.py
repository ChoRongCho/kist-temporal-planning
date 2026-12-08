"""Native full-state Env checks. Probability-one inputs below are test fixtures."""
import copy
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


class FullyObservedMDPTest(unittest.TestCase):
    def env(self, benchmark, failures=(), instance='p1'):
        folder = ROOT / 'benchmark/reference' / benchmark
        domain = yaml.safe_load((folder / 'domain.yaml').read_text())
        for name, action in domain['actions'].items():
            for outcome in action['transition']['outcomes']:
                outcome['probability'] = int(outcome['name'] == ('failed' if name in failures else 'succeeded'))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'domain.yaml'
            path.write_text(yaml.safe_dump(domain, sort_keys=False))
            payload, metadata = compile_yaml(path, folder / f'instance/{instance}.yaml')
        env = NativeEnv(payload)
        self.addCleanup(env.close)
        self.assertEqual(metadata['prior_groups'], 0)
        return env

    def values(self, event):
        self.assertIn('numeric_values', event['observation'])
        self.assertIn('active_actions', event['observation'])
        return dict(event['observation']['values'])

    def test_barman_and_archived_cafe_mdp_parse_without_a_belief(self):
        for mdp in (ROOT / 'benchmark/02_mdp/03_barman', ROOT / 'benchmark/reference/cafe_stir_mdp'):
            for i in range(1, 4):
                instance = f'instance/p{i}.yaml'
                with self.subTest(domain=mdp.name, instance=i):
                    payload, meta = compile_yaml(mdp/'domain.yaml', mdp/instance)
                    self.assertEqual(meta['prior_groups'], 0)
                    result = subprocess.run([str(binary_path()), '--temporal', '--check-input'],
                                            input=payload, text=True, capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout)['status'], 'input_valid')

    def test_archived_cafe_mdp_matches_its_pomdp(self):
        mdp = ROOT / 'benchmark/reference/cafe_stir_mdp'
        pomdp = ROOT / 'benchmark/reference/cafe_stir_pomdp'
        mdp_domain = yaml.safe_load((mdp/'domain.yaml').read_text())
        pomdp_domain = yaml.safe_load((pomdp/'domain.yaml').read_text())
        self.assertEqual(mdp_domain['actions'], pomdp_domain['actions'])
        for i in range(1, 4):
            instance = f'instance/p{i}.yaml'
            with self.subTest(instance=i):
                problem = yaml.safe_load((mdp/instance).read_text())
                po_problem = yaml.safe_load((pomdp/instance).read_text())
                self.assertEqual(problem['goal'], po_problem['goal'])
                po_initial = po_problem['initial_state']
                self.assertCountEqual(problem['initial_state']['facts'],
                                      po_initial['public_facts'] + po_initial['hidden_facts'])

    def test_cafe_nominal_actions_match_offline(self):
        from pddl_test_support import parse, section
        folder = ROOT / 'benchmark/reference/cafe_stir_offline'
        mdp = ROOT / 'benchmark/reference/cafe_stir_mdp'
        domain = yaml.safe_load((mdp/'domain.yaml').read_text())
        source = parse(folder/'domain.pddl')
        offline_actions = {a[1]: dict(zip(a[2::2], a[3::2])) for a in source[2:] if a[0] == ':durative-action'}
        def flat(x):
            return '(' + ' '.join(flat(y) if isinstance(y, list) else y for y in x) + ')'
        for name in ('pick-spoon', 'return-spoon', 'hold-cup', 'stir'):
            action = domain['actions'][name]
            offline = offline_actions[name]
            self.assertEqual(action['duration'], int(offline[':duration'][2]))
            self.assertEqual([o['probability'] for o in action['transition']['outcomes']], [0.9, 0.1])
            for phase, tag in [('at_start', ['at', 'start']), ('over_all', ['over', 'all']),
                               ('at_end', ['at', 'end'])]:
                expected = [flat(c[2]) for c in offline[':condition'][1:] if c[:2] == tag]
                self.assertCountEqual(action['conditions'][phase], expected)
            success = action['transition']['outcomes'][0]
            for phase, tag, effect_key in [('at_start', 'start', 'effects'),
                                           ('at_end', 'end', 'completion_effects')]:
                effects = action['effects'][phase]
                if action['transition']['timing'] == 'at_start':
                    effects = effects + success.get(effect_key, [])
                elif phase == 'at_end':
                    effects = effects + success['effects']
                self.assertCountEqual(effects, [flat(e[2]) for e in offline[':effect'][1:] if e[:2] == ['at', tag]])
        for i in range(1, 4):
            problem = yaml.safe_load((mdp/f'instance/p{i}.yaml').read_text())
            offline_problem = parse(folder/f'instance/p{i}.pddl')
            self.assertCountEqual(problem['goal'], [flat(g) for g in section(offline_problem, ':goal')[1][1:]])

    def test_hold_failure_is_known_at_start_and_blocks_supported_stir(self):
        env = self.env('08_cafe_mdp', failures=['hold-cup'])
        env.perform('pick-spoon left spoon1')
        event = env.step('start:hold-cup right cup1')
        facts = self.values(event)
        self.assertEqual(event['model_time'], 1)
        self.assertEqual(event['observation']['outcomes'], [['hold-cup right cup1', 'failed']])
        self.assertFalse(facts['(cup-held cup1)'])
        self.assertTrue(facts['(hand-idle right)'])
        self.assertTrue(facts['(handempty right)'])
        self.assertEqual(event['observation']['active_actions'], [])
        self.assertEqual(event['observation']['completed'], ['hold-cup right cup1'])
        self.assertNotIn('start:stir-fast-held left spoon1 cup1', env.available())
        self.assertNotIn('__advance__', env.available())
        self.assertIn('start:hold-cup right cup1', env.available())
        retry = env.perform('hold-cup right cup1')
        self.assertEqual(retry['model_time'], 1)
        self.assertEqual(retry['observation']['active_actions'], [])
        # The other arm's next operation starts at the same model time; the
        # failed initiation must not leave an eight-second pending timer.
        env.step('start:stir-fast left spoon1 cup1')
        event = env.step('__advance__')
        self.assertEqual(event['model_time'], 3)

    def test_successful_support_and_stir_overlap(self):
        env = self.env('08_cafe_mdp')
        env.perform('pick-spoon left spoon1')
        support = env.step('start:hold-cup right cup1')
        self.assertTrue(self.values(support)['(cup-held cup1)'])
        env.step('start:stir-fast-held left spoon1 cup1')
        stir = env.step('__advance__')
        self.assertEqual(stir['model_time'], 3)
        self.assertTrue(self.values(stir)['(stirred-fast-held cup1)'])
        self.assertTrue(self.values(stir)['(cup-held cup1)'])
        self.assertEqual(len(stir['observation']['active_actions']), 1)
        release = env.step('__advance__')
        self.assertEqual(release['model_time'], 9)
        self.assertFalse(self.values(release)['(cup-held cup1)'])

    def test_failed_support_cleanup_does_not_overwrite_other_hand_support(self):
        # Only the left-hand grounding fails in this fixture.
        folder = ROOT / 'benchmark/reference/08_cafe_mdp'
        domain = yaml.safe_load((folder/'domain.yaml').read_text())
        for action in domain['actions'].values():
            action['transition']['outcomes'][0]['probability'] = 1
            action['transition']['outcomes'][1]['probability'] = 0
        # Public static outcome filters separate left failure from right success.
        domain['predicates']['failure-hand'] = ['?h']
        # An extra action name keeps each distribution normalized and disjoint.
        failed = copy.deepcopy(domain['actions']['hold-cup'])
        failed['conditions']['at_start'].append('(failure-hand ?h)')
        failed['transition']['outcomes'][0]['probability'] = 0
        failed['transition']['outcomes'][1]['probability'] = 1
        domain['actions']['hold-cup']['conditions']['at_start'].append('(not (failure-hand ?h))')
        domain['actions']['failed-support'] = failed
        problem = yaml.safe_load((folder/'instance/p1.yaml').read_text())
        problem['initial_state']['facts'].append('(failure-hand left)')
        with tempfile.TemporaryDirectory() as tmp:
            dp, pp = Path(tmp)/'domain.yaml', Path(tmp)/'p.yaml'
            dp.write_text(yaml.safe_dump(domain)); pp.write_text(yaml.safe_dump(problem))
            payload, _ = compile_yaml(dp, pp)
        client = NativeEnv(payload); self.addCleanup(client.close)
        client.step('start:failed-support left cup1')
        client.step('start:hold-cup right cup1')
        end = client.step('__advance__')
        self.assertEqual(end['environment_status'], 'running')
        self.assertTrue(self.values(end)['(handempty left)'])
        self.assertTrue(self.values(end)['(handempty right)'])

    def test_all_barman_action_failures_restore_only_their_start_reservations(self):
        path = ['grasp left shot1', 'fill-shot left right shot1 gin',
                'pour-first left shot1 shaker1 gin drink1', 'clean-shot left right shot1',
                'fill-shot left right shot1 tonic', 'pour-second left shot1 shaker1 tonic drink1',
                'clean-shot left right shot1', 'leave left shot1', 'grasp left shaker1',
                'shake left right shaker1 drink1', 'handover left right shaker1',
                'serve right left shaker1 shot1 drink1', 'leave right shaker1']
        first = {}
        for i, action in enumerate(path): first.setdefault(action.split()[0], i)
        for action, target in first.items():
            with self.subTest(action=action):
                env = self.env('07_barman_mdp', failures=[action], instance='p3')
                before = None
                for item in path[:target]: before = env.perform(item)
                start = env.step('start:' + path[target])
                end = env.step('__advance__')
                self.assertEqual(end['environment_status'], 'running')
                self.assertEqual(end['observation']['outcomes'][0][1], 'failed')
                if before:
                    self.assertEqual(self.values(before), self.values(end))
                else:
                    facts = self.values(end)
                    for fact in ['(handempty left)', '(hand-idle left)', '(ontable shot1)', '(grasp-needed shot1)']:
                        self.assertTrue(facts[fact])
                self.assertGreater(end['model_time'], start['model_time'])

    def test_failed_napkin_does_not_silently_satisfy_temporal_condition(self):
        env = self.env('08_cafe_mdp', failures=['prepare-napkin'])
        env.perform('pick-spoon left spoon1')
        env.step('start:stir-slow-task left spoon1 cup1')
        env.step('start:prepare-napkin right cup1')
        failed = env.step('__advance__')
        self.assertFalse(self.values(failed)['(napkin-ready cup1)'])
        self.assertTrue(self.values(failed)['(hand-idle right)'])
        end = env.step('__advance__')
        self.assertEqual(end['environment_status'], 'constraint_violation')

    def test_failed_parent_requires_new_napkin_work_on_retry(self):
        env = self.env('08_cafe_mdp', failures=['stir-slow-task'])
        env.perform('pick-spoon left spoon1')
        for attempt in range(2):
            start = env.step('start:stir-slow-task left spoon1 cup1')
            self.assertFalse(self.values(start)['(napkin-ready cup1)'])
            self.assertFalse(self.values(start)['(napkin-job-done)'])
            self.assertTrue(self.values(start)['(napkin-pending cup1)'])
            env.step('start:prepare-napkin right cup1')
            ready = env.step('__advance__')
            self.assertTrue(self.values(ready)['(napkin-ready cup1)'])
            end = env.step('__advance__')
            self.assertEqual(end['environment_status'], 'running')
            facts = self.values(end)
            self.assertTrue(facts['(napkin-ready cup1)'])
            self.assertTrue(facts['(napkin-job-done)'])
            self.assertFalse(facts['(napkin-pending cup1)'])
            self.assertTrue(facts['(slow-task-pending cup1)'])
            self.assertTrue(facts['(hand-idle left)'])
            self.assertTrue(facts['(hand-idle right)'])
            self.assertTrue(facts['(cup-idle cup1)'])
            self.assertFalse(facts['(stirring-slow-task cup1)'])
            self.assertFalse(facts['(slow-task-job-done)'])

    def test_all_six_nominal_goal_paths_in_native_env(self):
        for instance in ('p1', 'p2', 'p3'):
            with self.subTest(domain='barman', instance=instance):
                env = self.env('07_barman_mdp', instance=instance)
                drinks = [('shot1', 'drink1', 'tonic')]
                if instance == 'p2': drinks.append(('shot2', 'drink2', 'juice'))
                for shot, drink, ingredient in drinks:
                    for action in [f'grasp left {shot}', f'fill-shot left right {shot} gin',
                                   f'pour-first left {shot} shaker1 gin {drink}', f'clean-shot left right {shot}',
                                   f'fill-shot left right {shot} {ingredient}',
                                   f'pour-second left {shot} shaker1 {ingredient} {drink}',
                                   f'clean-shot left right {shot}', f'leave left {shot}',
                                   'grasp left shaker1', f'shake left right shaker1 {drink}']:
                        env.perform(action)
                    if instance == 'p3':
                        env.perform('handover left right shaker1')
                        env.perform(f'serve right left shaker1 {shot} {drink}')
                        final = env.perform('leave right shaker1')
                    else:
                        env.perform(f'serve left right shaker1 {shot} {drink}')
                        final = env.perform('leave left shaker1')
                self.assertEqual(final['environment_status'], 'solved')
            with self.subTest(domain='cafe', instance=instance):
                env = self.env('08_cafe_mdp', instance=instance)
                fast, held, slow = {'p1': ('cup1', 'cup1', 'cup1'),
                                    'p2': ('cup1', 'cup1', 'cup2'),
                                    'p3': ('cup1', 'cup2', 'cup3')}[instance]
                env.perform('pick-spoon left spoon1')
                env.step(f'start:hold-cup right {held}')
                env.perform(f'stir-fast-held left spoon1 {held}')
                env.perform(f'stir-fast left spoon1 {fast}')
                env.perform(f'stir-slow left spoon1 {slow}')
                env.step(f'start:stir-slow-task left spoon1 {slow}')
                env.perform(f'prepare-napkin right {slow}')
                env.step('__advance__')
                final = env.perform('return-spoon left spoon1')
                self.assertEqual(final['environment_status'], 'solved')


if __name__ == '__main__': unittest.main()
