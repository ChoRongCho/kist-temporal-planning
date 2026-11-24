"""Native Env tests: no Python transition implementation or planner replacement."""
import copy
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import unittest
import yaml

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path.insert(0, str(BASE))
from pomcp_cpp.cpp_backend import binary_path
from pomcp_cpp.temporal_input import compile_yaml
from temporal_test_support import nominal_domain, compile_nominal

BENCH = ROOT / 'benchmark/03_pomdp/01_tomato'


class NativeEnv:
    def __init__(self, payload):
        self.proc = subprocess.Popen([str(binary_path()), '--temporal-replay', '--steps', '3000'],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.buffer = b''
        self.commands = []
        self.events = []
        self.proc.stdin.write(payload.encode()); self.proc.stdin.flush()
        assert self.read()['event'] == 'ready'

    def read(self):
        while b'\n' not in self.buffer:
            if not select.select([self.proc.stdout], [], [], 5)[0]: raise TimeoutError('Native Env did not respond')
            chunk = os.read(self.proc.stdout.fileno(), 65536)
            if not chunk: raise RuntimeError(self.proc.stderr.read().decode())
            self.buffer += chunk
        line, self.buffer = self.buffer.split(b'\n', 1)
        event = json.loads(line)
        self.events.append(event)
        return event

    def available(self):
        self.commands.append('ACTIONS')
        self.proc.stdin.write(b'ACTIONS\n'); self.proc.stdin.flush()
        return self.read()['actions']

    def step(self, command):
        self.commands.append(command)
        self.proc.stdin.write(('STEP ' + json.dumps(command) + '\n').encode()); self.proc.stdin.flush()
        return self.read()

    def perform(self, action):
        command = 'start:' + action
        for _ in range(30):
            if command in self.available(): break
            event = self.step('__advance__')
            assert event['environment_status'] == 'running', event
        else: raise AssertionError('Action never enabled: ' + action)
        event = self.step(command)
        assert event['event'] == 'step'
        if action in event['observation']['completed']: return event
        for _ in range(30):
            event = self.step('__advance__')
            assert event['event'] == 'step', event
            if action in event['observation']['completed']: return event
            assert event['environment_status'] == 'running', event
        raise AssertionError('Action never completed: ' + action)

    def close(self):
        if not self.proc.stdin.closed: self.proc.stdin.close()
        self.proc.wait(timeout=5)
        self.proc.stdout.close(); self.proc.stderr.close()


class TemporalAdapterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = yaml.safe_load((BENCH / 'instance/p1.yaml').read_text())
        cls.payload, _ = compile_nominal(BENCH / 'domain.yaml', BENCH / 'instance/p1.yaml')

    def env(self, problem=None, domain=None):
        if problem is None and domain is None: client = NativeEnv(self.payload)
        else:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'problem.yaml'
                path.write_text(yaml.safe_dump(self.original if problem is None else problem, sort_keys=False))
                domain_path = Path(directory) / 'domain.yaml'
                original_domain = yaml.safe_load((BENCH / 'domain.yaml').read_text()) if domain is None else domain
                domain_path.write_text(yaml.safe_dump(nominal_domain(original_domain), sort_keys=False))
                payload, _ = compile_yaml(domain_path, path)
            client = NativeEnv(payload)
        self.addCleanup(client.close)
        return client

    def test_all_five_compile_and_validate_in_native(self):
        for i in range(1, 6):
            with self.subTest(instance=i):
                payload, _ = compile_yaml(BENCH/'domain.yaml', BENCH/f'instance/p{i}.yaml')
                result = subprocess.run([str(binary_path()), '--temporal', '--check-input'], input=payload,
                                        text=True, capture_output=True, timeout=5, check=True)
                self.assertEqual(json.loads(result.stdout)['status'], 'input_valid')

    def test_hidden_truth_does_not_change_initial_actions(self):
        other = copy.deepcopy(self.original)
        # Exchange identities without violating the declared 5/1/0 population.
        other['initial_state']['hidden_facts'].remove('(ripe t01)')
        other['initial_state']['hidden_facts'].remove('(unripe t06)')
        other['initial_state']['hidden_facts'].remove('(resolved t06)')
        other['initial_state']['hidden_facts'] += ['(unripe t01)', '(resolved t01)', '(ripe t06)']
        other['initial_state']['hidden_facts'].remove('(tomato-at t01 row1)')
        other['initial_state']['hidden_facts'].remove('(on-stem t01 stem1)')
        other['initial_state']['hidden_facts'] += ['(tomato-at t01 row2)', '(on-stem t01 stem2)']
        first, second = self.env(), self.env(other)
        self.assertEqual(first.available(), second.available())
        self.assertFalse(any('pick_tomato' in a or 'inspect_ripeness' in a for a in first.available()))

    def test_sensing_gates_pick_without_endpoint_gap(self):
        env = self.env()
        arrival = env.perform('navigate depot row1')
        self.assertEqual(arrival['reward'], 0)
        self.assertEqual(dict(arrival['observation']['values'])['(tomato-at t04 row1)'], False)
        self.assertTrue(all(f.startswith(('(tomato-at ', '(at ')) for f, _ in arrival['observation']['values']))
        self.assertEqual(env.step('start:pick_tomato t01 row1')['event'], 'rejected')
        detected = env.perform('inspect_ripeness t01 row1')
        self.assertEqual(detected['observation']['values'], [['(ripe t01)', True]])
        pick_start = env.step('start:pick_tomato t01 row1')
        self.assertEqual(pick_start['event'], 'step')
        self.assertEqual(pick_start['model_time'], detected['model_time'])
        self.assertEqual(pick_start['reward'], 0)
        picked = env.step('__advance__')
        self.assertEqual(picked['reward'], 10)
        self.assertEqual(env.step('start:pick_tomato t01 row1')['event'], 'rejected')
        # With no pending action, the next advance is the actual calendar
        # change at 600 seconds, never an artificial dependency-release tick.
        self.assertEqual(env.step('__advance__')['model_time'], 600)

    def test_unripe_detection_does_not_enable_pick(self):
        env = self.env()
        env.perform('navigate depot row2')
        result = env.perform('inspect_ripeness t06 row2')
        self.assertEqual(result['observation']['values'], [['(ripe t06)', False]])
        self.assertEqual(env.step('start:pick_tomato t06 row2')['event'], 'rejected')

    def test_quality_inference_and_once_only_rewards(self):
        # p2 has a rotten fruit without reducing the required packing supply.
        other = yaml.safe_load((BENCH/'instance/p2.yaml').read_text())
        env = self.env(other)
        env.perform('navigate depot row2')
        env.perform('inspect_ripeness t12 row2')
        self.assertEqual(env.perform('pick_tomato t12 row2')['reward'], 10)
        self.assertEqual(env.step('start:discard_tomato t12')['event'], 'rejected')
        observation = env.perform('scan_quality t12 row2')
        self.assertEqual(observation['observation']['values'], [['(fresh t12)', False]])
        self.assertEqual(env.perform('discard_tomato t12')['reward'], 10)
        self.assertEqual(env.step('start:discard_tomato t12')['event'], 'rejected')
        self.assertEqual(sum(e.get('reward', 0) for e in env.events), 20)

    def test_cooldown_does_not_occupy_robot(self):
        env = self.env()
        env.perform('navigate depot row1')
        water = env.perform('press_water_switch stem1 row1')
        self.assertEqual(water['model_time'], 35)
        started = env.step('start:inspect_ripeness t01 row1')
        self.assertEqual(started['model_time'], 35)
        sensor_end = env.step('__advance__')
        self.assertEqual(sensor_end['model_time'], 37)
        self.assertEqual(sensor_end['observation']['completed'], ['inspect_ripeness t01 row1'])
        # Keep the unrelated mandatory hive opening while testing the cooldown.
        env.perform('navigate row1 depot')
        env.perform('open_hive hive1 depot')
        self.assertEqual(env.step('__advance__')['model_time'], 600)
        self.assertEqual(env.step('__advance__')['model_time'], 1835)

    def test_repeated_watering_cooldown(self):
        other = copy.deepcopy(self.original)
        other['initial_state']['numeric_values']['(water-target stem1)'] = 2
        env = self.env(other)
        env.perform('navigate depot row1')
        first = env.perform('press_water_switch stem1 row1')
        self.assertEqual(first['model_time'], 35)
        self.assertEqual(env.step('start:press_water_switch stem1 row1')['event'], 'rejected')
        env.perform('navigate row1 depot')
        env.perform('open_hive hive1 depot')
        env.perform('navigate depot row1')
        self.assertEqual(env.step('__advance__')['model_time'], 600)
        self.assertNotIn('start:press_water_switch stem1 row1', env.available())
        self.assertEqual(env.step('__advance__')['model_time'], 1835)
        second_start = env.step('start:press_water_switch stem1 row1')
        self.assertEqual(second_start['model_time'] - first['model_time'], 1800)
        second = env.step('__advance__')
        self.assertEqual(second['model_time'], 1845)
        self.assertEqual(second['reward'], 0)

    def test_deadline_and_end_only_window_semantics(self):
        other = copy.deepcopy(self.original)
        other['timed_initial_literals'].append({'time': 25, 'effect': '(not (shift-open))'})
        env = self.env(other)
        env.step('start:navigate depot row1')
        result = env.step('__advance__')
        self.assertEqual(result['environment_status'], 'constraint_violation')
        self.assertEqual(result['reward'], -100)
        # Hive window is over_all only: deleting it exactly at that action's
        # own end does not add an unrequested at_end window condition.
        other = copy.deepcopy(self.original)
        for event in other['timed_initial_literals']:
            if event['effect'] == '(not (hive-open-window hive1))': event['time'] = 20
        env = self.env(other)
        result = env.perform('open_hive hive1 depot')
        self.assertEqual(result['environment_status'], 'running')

    def test_failure_penalty_is_read_from_yaml(self):
        problem = copy.deepcopy(self.original)
        problem['timed_initial_literals'].append({'time': 25, 'effect': '(not (shift-open))'})
        domain = yaml.safe_load((BENCH / 'domain.yaml').read_text())
        domain['reward_model']['failure_penalty'] = -37
        env = self.env(problem, domain)
        env.step('start:navigate depot row1')
        self.assertEqual(env.step('__advance__')['reward'], -37)

    def test_earned_reward_is_preserved_on_later_failure(self):
        env = self.env()
        env.perform('navigate depot row1')
        env.perform('inspect_ripeness t01 row1')
        self.assertEqual(env.perform('pick_tomato t01 row1')['total_reward'], 10)
        for _ in range(10):
            failed = env.step('__advance__')
            if failed['environment_status'] == 'constraint_violation': break
        else: self.fail('Shift deadline did not terminate the unfinished episode')
        self.assertEqual(failed['reward'], -100)
        self.assertEqual(failed['total_reward'], -90)

    def test_full_p1_feasibility_witness(self):
        env = self.env()
        env.perform('open_hive hive1 depot')
        env.perform('load_basket basket1 depot')
        for row, stem, fruit in [('row1', 'stem1', ['t01','t02','t03']), ('row2', 'stem2', ['t04','t05'])]:
            origin = 'depot' if row == 'row1' else 'row1'
            env.perform(f'navigate {origin} {row}')
            env.perform(f'press_water_switch {stem} {row}')
            for t in fruit:
                env.perform(f'inspect_ripeness {t} {row}')
                env.perform(f'pick_tomato {t} {row}')
                env.perform(f'scan_quality {t} {row}')
                env.perform(f'place_in_basket {t} basket1')
        env.perform('inspect_ripeness t06 row2')
        env.perform('navigate row2 packing')
        env.perform('unload_basket basket1')
        env.perform('place_basket basket1 packing')
        for t in ['t01','t02','t03','t04','t05']:
            env.perform(f'pack_tomato {t} basket1 box1 packing')
        env.perform('send_box_to_conveyor box1 packing')
        env.perform('navigate packing depot')
        final = env.perform('close_hive hive1 depot')
        self.assertEqual(final['environment_status'], 'solved')
        self.assertEqual(final['total_reward'], 50)
        self.assertGreaterEqual(final['model_time'], 12620)
        self.assertLess(final['model_time'], 13200)
        # This is a hand-specified Env witness, NOT a POMCP success.
        destination = os.environ.get('POMCP_WITNESS_OUTPUT')
        if destination:
            Path(destination).write_text(json.dumps(env.commands, indent=2) + '\n')

    def test_simultaneous_end_conflicts_remain_rejected(self):
        domain = yaml.safe_load((BENCH / 'domain.yaml').read_text())
        for name in ['conflict_a', 'conflict_b']:
            domain['actions'][name] = {
                'parameters': ['?s'], 'duration': 1,
                'conditions': {'at_start': ['(stem ?s)']},
                'effects': {'at_end': ['(water-complete ?s)']}}
        env = self.env(domain=domain)
        self.assertEqual(env.step('start:conflict_a stem1')['model_time'], 0)
        self.assertEqual(env.step('start:conflict_b stem1')['model_time'], 0)
        failed = env.step('__advance__')
        self.assertEqual(failed['environment_status'], 'constraint_violation')
        self.assertEqual(failed['reward'], -100)

    def test_p2_has_a_complete_feasible_execution(self):
        # This fixed witness checks the problem's feasibility in Env. Its
        # ground-truth-informed action sequence is never given to the planner.
        payload, _ = compile_nominal(BENCH / 'domain.yaml', BENCH / 'instance/p2.yaml')
        env = NativeEnv(payload)
        self.addCleanup(env.close)
        commands = json.loads((BASE / 'tests/fixtures/tomato_p2_witness.json').read_text())
        final = None
        for command in commands:
            if command == 'ACTIONS':
                env.available()
            else:
                final = env.step(command)
                self.assertEqual(final['event'], 'step', final)
                self.assertIn(final['environment_status'], ['running', 'solved'], final)
        self.assertEqual(final['environment_status'], 'solved')
        self.assertEqual(final['model_time'], 12620)
        self.assertEqual(final['total_reward'], 120)

    def test_p2_factorized_update_without_simulated_observation_branch(self):
        payload, _ = compile_nominal(BENCH / 'domain.yaml', BENCH / 'instance/p2.yaml')
        # One simulation only expands a root and runs its rollout: there is no
        # next-observation subtree. This tests the belief adapter, not search
        # performance with a one-simulation budget.
        result = subprocess.run(
            [str(binary_path()), '--temporal', '--rollout', 'tomato',
             '--guide-prior-visits', '100',
             '--belief-update', 'factorized', '--sims', '1', '--depth', '1',
             '--steps', '7', '--particles', '32', '--seed', '0'],
            input=payload, text=True, capture_output=True, timeout=5, check=True)
        events = [json.loads(line) for line in result.stdout.splitlines()]
        final = events[-1]
        self.assertEqual(final['status'], 'step_limit')
        self.assertEqual(final['decisions'], 7)
        arrival = next(e for e in events if e['event'] == 'step' and e['decision'] == 6)
        self.assertEqual(len(arrival['observation']['values']), 16)
        updated = next(e for e in events if e['event'] == 'belief_updated' and e['decision'] == 6)
        self.assertEqual(updated['particles'], 32)
        self.assertFalse(updated['tree_reused'])

    def test_reference_and_rule_rollout_keep_same_tree_expansion(self):
        roots = []
        for mode in ['random', 'tomato']:
            result = subprocess.run(
                [str(binary_path()), '--temporal', '--rollout', mode,
                 '--sims', '1', '--depth', '2', '--steps', '1',
                 '--particles', '32', '--seed', '0', '--trace-search'],
                input=self.payload, text=True, capture_output=True, timeout=5, check=True)
            events = [json.loads(line) for line in result.stdout.splitlines()]
            ready = events[0]
            self.assertEqual(ready['belief_update'], 'tree')
            self.assertEqual(ready['prior_visits'], 0)
            self.assertEqual(ready['tree_action_order'], 'model')
            self.assertEqual(ready['tree_rejuvenation'], 'none')
            self.assertFalse(ready['extra_search_batches'])
            diagnostic = next(e for e in events if e['event'] == 'search_diagnostics')
            self.assertEqual(diagnostic['num_sims'], 1)
            self.assertEqual(diagnostic['search_batches'], 1)
            roots.append(diagnostic['root_actions'])
            # A new root's first rollout does not populate a next belief in
            # the reference. Do not hide this failure with a fallback/retry.
            self.assertEqual(events[-1]['status'], 'search_failed')
            self.assertEqual(events[-1]['reason'], 'Particle deprivation.')
        self.assertEqual(roots[0], roots[1])


if __name__ == '__main__': unittest.main()
