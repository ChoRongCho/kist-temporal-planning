"""Butler native integration. Nominal witnesses are test fixtures, not policies."""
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
from pomcp_cpp.temporal_input import compile_yaml, parse
from pomcp_cpp.cpp_backend import binary_path
from test_temporal_adapter import NativeEnv
from temporal_test_support import nominal_domain

FOLDER = ROOT / 'benchmark/03_pomdp/02_butler'


class ButlerPOTest(unittest.TestCase):
    def env(self, instance='p1', bedroom_dirty=None, failed=(), establish_vacuum_guard=True):
        domain = nominal_domain(yaml.safe_load((FOLDER/'domain.yaml').read_text()))
        problem = yaml.safe_load((FOLDER/f'instance/{instance}.yaml').read_text())
        if not establish_vacuum_guard:
            domain['actions']['vacuum_room']['effects']['at_start'].remove('(vacuum-pass-valid ?l)')
        for name in failed:
            for outcome in domain['actions'][name]['transition']['outcomes']:
                outcome['probability'] = int(outcome['name'] == 'failed')
        if bedroom_dirty is not None:
            hidden = problem['initial_state']['hidden_facts']
            hidden[:] = [f for f in hidden if not f.endswith(' bedroom)')]
            hidden += ['(untidy bedroom)'] if bedroom_dirty else [
                '(tidy bedroom)', '(vacuumed bedroom)', '(mopped bedroom)', '(clean bedroom)']
        with tempfile.TemporaryDirectory() as tmp:
            dp, pp = Path(tmp)/'domain.yaml', Path(tmp)/'problem.yaml'
            dp.write_text(yaml.safe_dump(domain)); pp.write_text(yaml.safe_dump(problem))
            payload, meta = compile_yaml(dp, pp)
        env = NativeEnv(payload)
        self.addCleanup(env.close)
        return env, problem, meta

    def test_all_five_actual_inputs_are_readable(self):
        for i in range(1, 6):
            with self.subTest(instance=i):
                payload, meta = compile_yaml(FOLDER/'domain.yaml', FOLDER/f'instance/p{i}.yaml')
                self.assertTrue(payload.startswith('TEMPORAL_PO4\n'))
                self.assertEqual(meta['time_scale'], 1)
                self.assertGreater(meta['prior_groups'], 0)
                result = subprocess.run([str(binary_path()), '--temporal', '--check-input'],
                                        input=payload, text=True, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['status'], 'input_valid')

    def test_calendar_only_window_does_not_remove_future_dinner_actions(self):
        payload, _ = compile_yaml(FOLDER/'domain.yaml', FOLDER/'instance/p1.yaml')
        self.assertIn('"plate_meal dinner pot1 tray_dinner kitchen"', payload)
        env, _, _ = self.env()
        self.assertNotIn('start:plate_meal dinner pot1 tray_dinner kitchen', env.available())

    def test_navigation_uses_public_travel_time_and_reports_only_pose(self):
        env, problem, _ = self.env()
        first = env.step('start:navigate kitchen bedroom')
        self.assertEqual(first['model_time'], 0)
        self.assertEqual(first['observation']['values'], [])
        event = env.step('__advance__')
        self.assertEqual(event['model_time'], problem['initial_state']['numeric_values']['(travel-time kitchen bedroom)'])
        values = dict(event['observation']['values'])
        self.assertTrue(values['(at bedroom)'])
        self.assertFalse(any(k.startswith('(clean ') for k in values))
        self.assertNotIn('active_actions', event['observation'])

    def test_hidden_room_is_not_used_for_applicability_before_inspection(self):
        actions, observations = [], []
        for dirty in (False, True):
            env, _, _ = self.env(bedroom_dirty=dirty)
            env.perform('navigate kitchen bedroom')
            actions.append(env.available())
            self.assertNotIn('start:tidy_room bedroom', actions[-1])
            event = env.perform('inspect_room bedroom')
            values = dict(event['observation']['values'])
            self.assertEqual(values['(untidy bedroom)'], dirty)
            self.assertEqual(values['(clean bedroom)'], not dirty)
            self.assertEqual('start:tidy_room bedroom' in env.available(), dirty)
            observations.append(event['observation'])
        self.assertEqual(actions[0], actions[1])
        self.assertNotEqual(observations[0], observations[1])

    def test_failed_ingredient_preparation_consumes_time_and_can_retry(self):
        env, _, _ = self.env(failed=['prepare_ingredients'])
        event = env.perform('prepare_ingredients breakfast kitchen')
        self.assertEqual(event['model_time'], 600)
        self.assertEqual(event['observation']['outcomes'], [['prepare_ingredients breakfast kitchen', 'failed']])
        self.assertEqual(event['reward'], 0)
        self.assertEqual(event['environment_status'], 'running')
        self.assertIn('start:prepare_ingredients breakfast kitchen', env.available())
        self.assertNotIn('start:cooking_process breakfast pot1 kitchen', env.available())

    def test_interval_invariant_can_be_established_at_start_but_cannot_be_omitted(self):
        for establishes in (True, False):
            with self.subTest(establishes=establishes):
                env, _, _ = self.env(establish_vacuum_guard=establishes)
                env.perform('tidy_room kitchen')
                env.perform('pick_up vacuum1 kitchen')
                command = 'start:vacuum_room kitchen vacuum1'
                self.assertEqual(command in env.available(), establishes)
                if establishes:
                    finished = env.perform('vacuum_room kitchen vacuum1')
                    self.assertEqual(finished['environment_status'], 'running')

    def test_mutable_or_missing_duration_parameters_are_rejected(self):
        original = yaml.safe_load((FOLDER/'domain.yaml').read_text())
        for mutable in (False, True):
            with self.subTest(mutable=mutable):
                domain = copy.deepcopy(original)
                problem = yaml.safe_load((FOLDER/'instance/p1.yaml').read_text())
                if mutable:
                    domain['actions']['navigate']['effects']['at_end'].append('(increase (travel-time ?from ?to) 1)')
                else:
                    del problem['initial_state']['numeric_values']['(travel-time kitchen bedroom)']
                with tempfile.TemporaryDirectory() as tmp:
                    dp, pp = Path(tmp)/'d.yaml', Path(tmp)/'p.yaml'
                    dp.write_text(yaml.safe_dump(domain)); pp.write_text(yaml.safe_dump(problem))
                    with self.assertRaisesRegex(ValueError, 'duration|Duration'):
                        compile_yaml(dp, pp)

    def test_nominal_full_goal_witnesses_for_p1_to_p5(self):
        for instance in ('p1', 'p2', 'p3', 'p4', 'p5'):
            with self.subTest(instance=instance):
                env, problem, _ = self.env(instance)
                facts = problem['initial_state']['public_facts']
                garments = sorted(f.split()[1][:-1] for f in facts if f.startswith('(garment '))
                rooms = sorted(f.split()[1][:-1] for f in facts if f.startswith('(room '))
                graph = {}
                for fact in facts:
                    if fact.startswith('(connected '):
                        _, source, target = fact.strip('()').split()
                        graph.setdefault(source, []).append(target)
                location = 'kitchen'

                def op(action):
                    recent = [(e['model_time'], e['observation']['completed'])
                              for e in env.events if e.get('event') == 'step'][-6:]
                    self.assertIn('start:' + action, env.available(), (action, recent))
                    event = env.perform(action)
                    self.assertIn(event['environment_status'], ('running', 'solved'), event)
                    return event

                def travel(destination):
                    nonlocal location
                    queue = [(location, [])]
                    seen = set()
                    while queue:
                        place, path = queue.pop(0)
                        if place == destination:
                            for source, target in path: op(f'navigate {source} {target}')
                            location = destination
                            return
                        if place in seen: continue
                        seen.add(place)
                        queue += [(target, path + [(place, target)]) for target in graph[place] if target not in seen]
                    self.fail('No route to ' + destination)

                def process(setup, cycle):
                    op(setup)
                    self.assertNotIn('start:' + cycle, env.available())
                    for _ in range(10):
                        finished = env.step('__advance__')
                        self.assertEqual(finished['environment_status'], 'running', finished)
                        if cycle in finished['observation']['completed']:
                            return finished
                    self.fail('Automatic cycle never completed: ' + cycle)

                def wait_for(action):
                    for _ in range(10):
                        if 'start:' + action in env.available(): return
                        event = env.step('__advance__')
                        self.assertEqual(event['environment_status'], 'running', event)
                    self.fail('Window did not open for ' + action)

                def cook(meal):
                    wait_for(f'prepare_ingredients {meal} kitchen')
                    op(f'prepare_ingredients {meal} kitchen')
                    process(f'start_cooking {meal} pot1 kitchen', f'cooking_cycle {meal} kitchen')
                    op(f'turn_off_stove {meal} kitchen')
                    op(f'plate_meal {meal} pot1 tray_{meal} kitchen')

                def wash_pot():
                    op('load_dishwasher pot1 kitchen')
                    process('start_dishwasher pot1 kitchen', 'dishwashing_cycle pot1')
                    op('unload_dishwasher pot1 kitchen')
                    op('store_clean_dishes pot1 kitchen')

                def clean_room(room):
                    travel(room)
                    measured = dict(op(f'inspect_room {room}')['observation']['values'])
                    if measured[f'(clean {room})']: return
                    if measured[f'(untidy {room})']: op(f'tidy_room {room}')
                    travel('kitchen'); op('pick_up vacuum1 kitchen')
                    travel(room); op(f'vacuum_room {room} vacuum1')
                    travel('kitchen'); op('put_down vacuum1 kitchen'); op('pick_up mop1 kitchen')
                    travel(room)
                    process(f'mop_floor {room} mop1', f'floor_drying {room}')
                    travel('kitchen'); op('put_down mop1 kitchen')

                cook('breakfast'); wash_pot(); travel('bedroom')
                for garment in garments: op(f'collect_laundry {garment} laundry1 laundry_basket1 bedroom')
                op('pick_up laundry_basket1 bedroom'); travel('laundry_room'); op('put_down laundry_basket1 laundry_room')
                op('load_washer laundry1 laundry_basket1 laundry_room')
                process('start_washer laundry1 laundry_room', 'washing_cycle laundry1')
                op('transfer_to_dryer laundry1 laundry_room')
                process('start_dryer laundry1 laundry_room', 'drying_cycle laundry1')
                op('unload_dryer laundry1 laundry_basket1 laundry_room')
                for garment in garments: op(f'fold_laundry {garment} laundry1 laundry_basket1 laundry_room')
                op('pick_up laundry_basket1 laundry_room'); travel('bedroom'); op('put_down laundry_basket1 bedroom')
                for garment in garments: op(f'store_laundry {garment} laundry1 laundry_basket1 wardrobe1 bedroom')
                travel('kitchen'); op('pick_up shopping_bag1 kitchen'); travel('shop'); op('put_down shopping_bag1 shop')
                wait_for('collect_groceries groceries1 shopping_bag1 shop')
                op('collect_groceries groceries1 shopping_bag1 shop'); op('pay_for_groceries groceries1 shop')
                op('pick_up shopping_bag1 shop'); travel('kitchen'); op('put_down shopping_bag1 kitchen')
                op('store_groceries groceries1 shopping_bag1 kitchen')
                for room in rooms:
                    if room != 'kitchen': clean_room(room)
                travel('kitchen'); cook('dinner'); wash_pot(); clean_room('kitchen')
                # Last cleanup puts the mop down in the kitchen and satisfies
                # every original symbolic goal, not a shortened task list.
                final = [e for e in env.events if e.get('event') == 'step'][-1]
                self.assertEqual(final['environment_status'], 'solved')
                initial_truth = set(facts + problem['initial_state']['hidden_facts'])
                def initially_true(term):
                    if term[0] == 'and': return all(initially_true(t) for t in term[1:])
                    return '(' + ' '.join(term) + ')' in initial_truth
                expected_reward = sum(m['reward'] for m in problem['reward_milestones']
                                      if not initially_true(parse(m['condition'])))
                self.assertEqual(sum(e.get('reward', 0) for e in env.events), expected_reward,
                                 'Every initially outstanding milestone must be reachable in the full task witness')


if __name__ == '__main__':
    unittest.main()
