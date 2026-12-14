"""Numeric/event-clock integration tests; no external benchmark folder needed."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

PLANNER = Path(__file__).resolve().parents[2]
ROOT = PLANNER.parents[1]
sys.path.insert(0, str(PLANNER))
from python.model_input.online_model import OnlineModel
from python.execution.native_process import NativeOnline, DecisionTimeout
from python.validation.online_validation import validate
from python.execution.native_binary import online_binary, probe_online_binary

FOLDER = ROOT / 'benchmark/01_offline/01_tomato'
try:
    BINARY = online_binary()
except ValueError:
    BINARY = PLANNER/'build/portable/tp_mcts'


def model():
    result = OnlineModel(FOLDER / 'domain.pddl', FOLDER / 'instance/p1.pddl')
    result.serialize()
    return result


def action(m, name, args):
    return next(i for i, a in enumerate(m.actions) if (a.schema, a.arguments) == (name, tuple(args)))


class InputTests(unittest.TestCase):
    def test_incompatible_executable_is_reported_before_batch_execution(self):
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder)/'incompatible'
            fake.write_text('#!/bin/sh\necho "GLIBC_2.38 not found" >&2\nexit 1\n')
            fake.chmod(0o755)
            with patch.dict(os.environ, {'TP_MCTS_CPP_BINARY': str(fake)}):
                with self.assertRaisesRegex(ValueError, 'GLIBC_2.38'):
                    probe_online_binary()
                output = Path(folder)/'results'
                run = subprocess.run([sys.executable, '-B', str(ROOT/'code/tools/run_tp_mcts_fo.py'),
                    '--benchmarks', '01_tomato_fo', '--instances', 'p1', 'p2',
                    '--results-dir', str(output)], capture_output=True, text=True, timeout=5)
                self.assertEqual(run.returncode, 1)
                self.assertIn('GLIBC_2.38', run.stderr)
                self.assertNotIn('[01_tomato_fo/p1] 시작', run.stdout)
                self.assertFalse(output.exists())

    def test_portable_executable_is_preferred_and_explicit_override_is_respected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ('portable', 'online'):
                binary = root/f'build/{name}/tp_mcts'
                binary.parent.mkdir(parents=True)
                binary.write_text('#!/bin/sh\nexit 0\n')
                binary.chmod(0o755)
            with patch('python.execution.native_binary.PLANNER', root):
                with patch.dict(os.environ, {'TP_MCTS_CPP_BINARY': ''}):
                    self.assertEqual(online_binary(), root/'build/portable/tp_mcts')
                with patch.dict(os.environ, {'TP_MCTS_CPP_BINARY': str(root/'build/online/tp_mcts')}):
                    self.assertEqual(online_binary(), root/'build/online/tp_mcts')

    def test_both_families_all_instances_compile_without_rewriting_pddl(self):
        for name in ('01_tomato_fo', '02_butler_fo'):
            folder = FOLDER.parent / {'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler'}[name]
            for i in range(1, 6):
                with self.subTest(domain=name, instance=i):
                    m = OnlineModel(folder/'domain.pddl', folder/f'instance/p{i}.pddl')
                    payload = m.serialize()
                    self.assertGreater(len(m.actions), 0)
                    self.assertIn('TOMATO2' if name.startswith('01') else 'BUTLER1', payload)

    def test_public_numeric_model_and_fractional_envelope_are_preserved(self):
        m = model()
        self.assertEqual(m.horizon, 14400)
        self.assertEqual(m.initial_numbers[('basket-capacity', 'basket1')], 5)
        self.assertEqual(len([f for f in m.initial_facts if f[0] == 'ripe']), 5)
        self.assertEqual(len([f for f in m.initial_facts if f[0] == 'unripe']), 1)
        a = m.actions[action(m, 'water-cycle-final', ['stem1'])]
        self.assertEqual(float(a.duration), 10.010)
        self.assertEqual(m.grounding_candidates, 59)

    def test_undefined_numeric_fluent_is_rejected(self):
        m = model()
        with self.assertRaisesRegex(ValueError, 'Undefined numeric fluent'):
            m.expr(['missing-count', 'basket1'])


@unittest.skipUnless(BINARY.is_file(), 'Build the online C++ executable first')
class NativeTests(unittest.TestCase):
    def butler(self):
        folder = FOLDER.parent / '02_butler'
        return OnlineModel(folder/'domain.pddl', folder/'instance/p1.pddl')

    def test_butler_cooking_is_fixed_and_navigation_can_overlap_it(self):
        m = self.butler()
        with NativeOnline(m) as p:
            p.request(f'APPLY {action(m,"prepare_ingredients",["breakfast","kitchen"])} 0 0\n', time.monotonic()+1)
            result = p.request(f'APPLY {action(m,"start_cooking",["breakfast","kitchen"])} 0 0\n', time.monotonic()+1)
            setup = next(x for x in result['started'] if m.actions[x['id']].robot)
            cycle = next(x for x in result['started'] if m.actions[x['id']].schema == 'cooking_cycle')
            self.assertAlmostEqual(cycle['end']-cycle['start'], 900)
            self.assertAlmostEqual(cycle['start']-setup['end'], .001)
            nav = p.request(f'APPLY {action(m,"navigate",["kitchen","bedroom"])} 0 0\n', time.monotonic()+1)
            self.assertLess(nav['state']['time'], cycle['end'])
            self.assertGreater(nav['state']['active'], 0)
            final = p.request('ADVANCE 1000000000\n', time.monotonic()+1)['state']
            self.assertIn(m.fact_ids[('cooked','breakfast')], final['facts'])

    def test_registered_appliances_and_floor_drying_finish_automatically(self):
        cases = [
            ('start_washer', ['laundry1','laundry_room'], [('washer-loaded','laundry1'), ('in-washer','laundry1')], 'washing_cycle', 1800, ('washed','laundry1')),
            ('start_dryer', ['laundry1','laundry_room'], [('dryer-loaded','laundry1'), ('in-dryer','laundry1')], 'drying_cycle', 1800, ('dried','laundry1')),
            ('start_dishwasher', ['pot1','kitchen'], [('dishwasher-loaded','pot1'), ('in-dishwasher','pot1')], 'dishwashing_cycle', 1800, ('dish-clean','pot1')),
            ('mop_floor', ['kitchen','mop1'], [('vacuumed','kitchen'), ('holding','mop1')], 'floor_drying', 300, ('clean','kitchen'))]
        for name, args, facts, cycle_name, duration, goal in cases:
            with self.subTest(action=name):
                m = self.butler()
                m.initial_facts.discard(('at','kitchen'))
                m.initial_facts.add(('at',args[-1] if name != 'mop_floor' else 'kitchen'))
                m.initial_facts.update(facts)
                if name == 'mop_floor':
                    m.initial_facts.discard(('hand-empty',))
                    m.initial_facts.discard(('object-at','mop1','kitchen'))
                with NativeOnline(m) as p:
                    r = p.request(f'APPLY {action(m,name,args)} 0 0\n', time.monotonic()+1)
                    setup = next(x for x in r['started'] if m.actions[x['id']].robot)
                    cycle = next(x for x in r['started'] if m.actions[x['id']].schema == cycle_name)
                    self.assertAlmostEqual(cycle['start']-setup['end'], .001)
                    self.assertAlmostEqual(cycle['end']-cycle['start'], duration)
                    final = p.request(f'ADVANCE {round((duration+.02)*1e6)}\n', time.monotonic()+1)['state']
                    self.assertIn(m.fact_ids[goal], final['facts'])
                    self.assertEqual(final['active'], 0)

    def test_future_cooking_recontamination_rejects_overlapping_floor_process(self):
        m = self.butler()
        m.initial_facts.add(('prepared','breakfast'))
        m.initial_facts.add(('vacuumed','kitchen'))
        m.initial_facts.discard(('meal-unprepared','breakfast'))
        with NativeOnline(m) as p:
            p.request(f'APPLY {action(m,"start_cooking",["breakfast","kitchen"])} 0 0\n', time.monotonic()+1)
            p.request(f'APPLY {action(m,"pick_up",["mop1","kitchen"])} 0 0\n', time.monotonic()+1)
            before = p.request('ADVANCE 400000000\n', time.monotonic()+1)['state']
            with self.assertRaisesRegex(RuntimeError, 'invariant'):
                p.request(f'APPLY {action(m,"mop_floor",["kitchen","mop1"])} 0 0\n', time.monotonic()+1)
            self.assertEqual(p.request('SNAPSHOT\n', time.monotonic()+1), before)

    def test_calendar_is_applied_without_planner_selecting_it(self):
        m = model()
        with NativeOnline(m) as p:
            after = p.request('ADVANCE 600000000\n', time.monotonic() + 1)['state']
            self.assertNotIn(m.fact_ids[('hive-open-window', 'hive1')], after['facts'])
            with self.assertRaisesRegex(RuntimeError, 'invariant'):
                p.request(f'APPLY {action(m,"open_hive",["hive1","depot"])} 0 0\n', time.monotonic()+1)

    def test_computation_time_is_charged_and_duration_is_fixed(self):
        m = model()
        with NativeOnline(m) as p:
            result = p.request(f'APPLY {action(m,"open_hive",["hive1","depot"])} 1250000 0\n', time.monotonic()+1)
            start = result['started'][0]
            self.assertAlmostEqual(start['start'], 1.251, places=6)
            self.assertAlmostEqual(start['end']-start['start'], 20, places=6)
            self.assertAlmostEqual(result['state']['time'], 21.251, places=6)

    def test_hive_close_requires_open_hive_and_window(self):
        m = model()
        with NativeOnline(m) as p:
            # A close operation cannot be selected just because its deadline
            # lies in the future. The hive is closed and the window is shut.
            with self.assertRaises(RuntimeError):
                p.request(f'APPLY {action(m,"close_hive",["hive1","depot"])} 0 0\n', time.monotonic()+1)

    def test_future_window_violation_is_rejected_before_committing_start(self):
        m = model()
        with NativeOnline(m) as p:
            p.request('ADVANCE 590000000\n', time.monotonic()+1)
            with self.assertRaisesRegex(RuntimeError, 'invariant'):
                p.request(f'APPLY {action(m,"open_hive",["hive1","depot"])} 0 0\n', time.monotonic()+1)
            after = p.request('SNAPSHOT\n', time.monotonic()+1)
            self.assertEqual(after['time'], 590)
            self.assertIn(m.fact_ids[('hive-closed','hive1')], after['facts'])
            self.assertEqual(after['active'], 0)

    def test_real_previous_states_remain_available_for_recovery(self):
        m = model()
        with NativeOnline(m) as p:
            p.request(f'APPLY {action(m,"navigate",["depot","row1"])} 0 0\n', time.monotonic()+1)
            choice = p.request('DECIDE 4 2 0.05 10\n', time.monotonic()+1)
            back = action(m,'navigate',['row1','depot'])
            self.assertIn(back, [c['id'] for c in choice['candidates']])

    def test_watering_cooldown_starts_after_button_and_blocks_repeat(self):
        m = model()
        m.initial_facts.remove(('at', 'depot')); m.initial_facts.add(('at', 'row1'))
        m.initial_numbers[('water-target', 'stem1')] = 2
        aid = action(m, 'press_water_switch', ['stem1', 'row1'])
        with NativeOnline(m) as p:
            first = p.request(f'APPLY {aid} 0 0\n', time.monotonic()+1)
            first_button = next(r for r in first['started'] if r['id'] == aid)
            cooldown = next(r for r in first['started'] if m.actions[r['id']].schema == 'automatic-cooldown')
            self.assertGreater(cooldown['start'], first_button['end'])
            with self.assertRaises(RuntimeError):
                p.request(f'APPLY {aid} 0 0\n', time.monotonic()+1)
            now = first['state']['time']
            p.request(f'ADVANCE {round((1810.020-now)*1e6)}\n', time.monotonic()+1)
            second = p.request(f'APPLY {aid} 0 0\n', time.monotonic()+1)
            second_button = next(r for r in second['started'] if r['id'] == aid)
            self.assertGreaterEqual(second_button['start']-first_button['end'], 1800)
            self.assertEqual(second['state']['numbers'][m.number_ids[('water-delivered','stem1')]], 2)

    def test_legacy_protocol_still_recovers_from_an_invalid_model(self):
        r = subprocess.run([str(BINARY), '--server'], input='MODEL 0\nCLOSE\n',
            capture_output=True, text=True, timeout=2)
        hello, error, closed = map(json.loads, r.stdout.splitlines())
        self.assertEqual(hello['protocol'], 'TPMCTS_PROCESS1')
        self.assertIn('error', error)
        self.assertTrue(closed['closed'])

    def test_full_online_p1_and_independent_invalid_trace_rejection(self):
        with tempfile.TemporaryDirectory(prefix='tomato-online-test-') as out:
            r = subprocess.run([sys.executable, '-B', str(PLANNER/'main.py'), '--experimental-online',
                '--domain', str(FOLDER/'domain.pddl'), '--problem', str(FOLDER/'instance/p1.pddl'),
                '--search-time', '0.5', '--search-iterations', '16', '--max-steps', '120', '--output', out],
                capture_output=True, text=True, timeout=65)
            report = json.loads((Path(out)/'result.json').read_text())
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(report['status'], 'solved', report.get('reason'))
            self.assertFalse(report['retiming'])
            self.assertLess(report['max_decision_seconds'], 5)
            self.assertTrue(report['validation']['valid'])
            m = model()
            broken = copy.deepcopy(report['started_actions'])
            row = next(r for r in broken if r['action'] == 'pick_tomato')
            row['end'] -= 1
            self.assertFalse(validate(m, broken)['valid'])


class DeadlineTests(unittest.TestCase):
    def test_blocked_native_response_is_interrupted_by_watchdog(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory)/'native'
            fake.write_text('''#!/usr/bin/env python3
import json,sys,time
print('{"protocol":"TPMCTS_ONLINE1","abi":1}',flush=True)
for raw in sys.stdin.buffer:
    line=raw.decode().split()
    if line[0]=='MODEL':
        sys.stdin.buffer.read(int(line[1]))
        print('{"ready":true}',flush=True)
    elif line[0]=='SEED': print('{"seeded":true}',flush=True)
    else: time.sleep(2)
''')
            fake.chmod(0o755)
            with patch.dict(os.environ, {'TP_MCTS_CPP_BINARY': str(fake)}):
                with NativeOnline(model()) as p:
                    began = time.monotonic()
                    with self.assertRaises(DecisionTimeout):
                        p.request('STALL\n', began+.03)
                    self.assertLess(time.monotonic()-began, .3)


if __name__ == '__main__':
    unittest.main()
