from benchmark_test_support import BENCHMARK_FOLDERS
"""Task intent checks against the native environment, not planner performance tests."""
from pathlib import Path
import sys
import tempfile
import unittest
import yaml

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path.insert(0, str(BASE))
from pomcp_cpp.temporal_input import compile_yaml
from temporal_test_support import nominal_domain
from test_temporal_adapter import NativeEnv


class TaskSemanticsTest(unittest.TestCase):
    def env(self, benchmark, failures=(), change_problem=None, instance='p1'):
        folder = ROOT / 'benchmark' / BENCHMARK_FOLDERS[benchmark]
        if benchmark == 'cafe_po':
            folder = ROOT / 'benchmark/reference/cafe_stir_pomdp'
        domain = nominal_domain(yaml.safe_load((folder/'domain.yaml').read_text()))
        problem = yaml.safe_load((folder/f'instance/{instance}.yaml').read_text())
        for name in failures:
            for outcome in domain['actions'][name]['transition']['outcomes']:
                outcome['probability'] = int(outcome['name'] == 'failed')
        if change_problem:
            change_problem(problem)
        with tempfile.TemporaryDirectory() as tmp:
            dp, pp = Path(tmp)/'domain.yaml', Path(tmp)/'p.yaml'
            dp.write_text(yaml.safe_dump(domain)); pp.write_text(yaml.safe_dump(problem))
            payload, _ = compile_yaml(dp, pp)
        env = NativeEnv(payload)
        self.addCleanup(env.close)
        return env

    def test_barman_every_physically_graspable_container_can_be_regrasped(self):
        for container in ('shot1', 'shot2', 'shaker1'):
            with self.subTest(container=container):
                env = self.env('barman_po')
                for _ in range(2):
                    self.assertIn(f'start:grasp left {container}', env.available())
                    self.assertEqual(env.perform(f'grasp left {container}')['reward'], 0)
                    self.assertEqual(env.perform(f'leave left {container}')['reward'], 0)

    def test_barman_recovery_then_all_four_drink_stages_receive_rewards(self):
        env = self.env('barman_po')
        env.perform('grasp left shot1')
        env.perform('leave left shot1')
        env.perform('grasp left shot1')
        env.perform('fetch-new-bottle right gin gin-open gin-spare')
        env.perform('fill-shot shot1 gin left right gin-spare')
        self.assertEqual(env.perform('pour-shot-to-clean-shaker shot1 gin shaker1 left l0 l1')['reward'], 10)
        env.perform('clean-shot shot1 gin left right')
        env.perform('fill-shot shot1 tonic left right tonic-open')
        self.assertEqual(env.perform('pour-shot-to-used-shaker shot1 tonic shaker1 left l1 l2')['reward'], 10)
        env.perform('clean-shot shot1 tonic left right')
        env.perform('leave left shot1')
        env.perform('grasp right shaker1')
        self.assertEqual(env.perform('shake drink1 gin tonic shaker1 right left')['reward'], 10)
        final = env.perform('pour-shaker-to-shot drink1 shot1 right shaker1 l2 l1')
        self.assertEqual(final['reward'], 10)
        self.assertEqual(final['environment_status'], 'solved')
        self.assertEqual(sum(e.get('reward', 0) for e in env.events), 40)

    def test_failed_barman_work_does_not_receive_its_progress_reward(self):
        env = self.env('barman_po', failures=['pour-shot-to-clean-shaker'])
        env.perform('grasp left shot1')
        env.perform('fetch-new-bottle right gin gin-open gin-spare')
        env.perform('fill-shot shot1 gin left right gin-spare')
        failed = env.perform('pour-shot-to-clean-shaker shot1 gin shaker1 left l0 l1')
        self.assertEqual(failed['reward'], 0)
        self.assertIn('start:pour-shot-to-clean-shaker shot1 gin shaker1 left l0 l1', env.available())

    def test_stirring_retries_preserve_prepared_napkin_and_cannot_farm_rewards(self):
        env = self.env('cafe_po', failures=['stir'])
        env.perform('fetch-napkins left supply1 pack1')
        prepared = env.perform('prepare-napkin left cup1 supply1')
        self.assertEqual(prepared['reward'], 10)
        env.perform('pick-spoon right spoon1')
        for _ in range(2):
            env.step('start:hold-cup left cup1')
            failed = env.perform('stir right spoon1 cup1')
            self.assertEqual(failed['environment_status'], 'running')
            self.assertEqual(failed['reward'], 0)
            self.assertNotIn('start:prepare-napkin left cup1 supply1', env.available())
            env.step('__advance__')
        self.assertEqual(sum(e.get('reward', 0) for e in env.events), 10)

    def test_cafe_can_put_down_spoon_before_jobs_and_pick_it_up_again(self):
        env = self.env('cafe_po')
        env.perform('pick-spoon right spoon1')
        self.assertIn('start:return-spoon right spoon1', env.available())
        returned = env.perform('return-spoon right spoon1')
        self.assertEqual(returned['reward'], 0)
        self.assertEqual(returned['environment_status'], 'running')
        env.perform('pick-spoon left spoon1')
        self.assertIn('start:return-spoon left spoon1', env.available())

    def test_cafe_failed_spoon_return_preserves_hold_and_allows_retry(self):
        env = self.env('cafe_po', failures=['return-spoon'])
        env.perform('pick-spoon right spoon1')
        failed = env.perform('return-spoon right spoon1')
        self.assertEqual(failed['environment_status'], 'running')
        self.assertIn('start:return-spoon right spoon1', env.available())
        self.assertNotIn('start:pick-spoon left spoon1', env.available())

    def test_tomato_can_be_carried_and_inspected_at_the_destination(self):
        env = self.env('tomato_po')
        env.perform('open_hive hive1 depot')
        env.perform('navigate depot row1')
        env.perform('inspect_ripeness t01 row1')
        env.perform('pick_tomato t01 row1')
        self.assertIn('start:navigate row1 depot', env.available())
        arrival = env.perform('navigate row1 depot')
        self.assertTrue(dict(arrival['observation']['values'])['(at depot)'])
        inspected = env.perform('scan_quality t01 depot')
        self.assertTrue(dict(inspected['observation']['values'])['(fresh t01)'])
        # The hand still holds the fruit, rather than silently dropping it.
        self.assertNotIn('start:load_basket basket1 depot', env.available())

    def test_tomato_loaded_basket_moves_but_hand_held_basket_does_not(self):
        env = self.env('tomato_po')
        env.perform('open_hive hive1 depot')
        env.perform('load_basket basket1 depot')
        env.perform('navigate depot row1')
        env.perform('unload_basket basket1')
        self.assertFalse(any(a.startswith('start:navigate ') for a in env.available()))
        env.perform('place_basket basket1 row1')
        self.assertIn('start:navigate row1 depot', env.available())

    def test_tomato_failed_unload_keeps_loaded_basket_movable(self):
        env = self.env('tomato_po', failures=['unload_basket'])
        env.perform('open_hive hive1 depot')
        env.perform('load_basket basket1 depot')
        env.perform('unload_basket basket1')
        self.assertIn('start:navigate depot row1', env.available())
        self.assertIn('start:unload_basket basket1', env.available())

    def test_tomato_failed_basket_placement_still_blocks_movement(self):
        env = self.env('tomato_po', failures=['place_basket'])
        env.perform('open_hive hive1 depot')
        env.perform('load_basket basket1 depot')
        env.perform('unload_basket basket1')
        env.perform('place_basket basket1 depot')
        self.assertFalse(any(a.startswith('start:navigate ') for a in env.available()))
        self.assertIn('start:place_basket basket1 depot', env.available())

    def test_tomato_ground_basket_recovers_harvesting_without_loading_first(self):
        env = self.env('tomato_po')
        env.perform('open_hive hive1 depot')
        env.perform('navigate depot row1')
        env.perform('inspect_ripeness t01 row1')
        env.perform('pick_tomato t01 row1')
        env.perform('scan_quality t01 row1')
        self.assertNotIn('start:place_in_ground_basket t01 basket1 depot', env.available())
        env.perform('navigate row1 depot')
        self.assertIn('start:place_in_ground_basket t01 basket1 depot', env.available())
        placed = env.perform('place_in_ground_basket t01 basket1 depot')
        self.assertEqual(placed['reward'], 0)
        env.perform('load_basket basket1 depot')
        env.perform('navigate depot packing')
        env.perform('unload_basket basket1')
        env.perform('place_basket basket1 packing')
        env.perform('pack_tomato t01 basket1 box1 packing')

    def test_tomato_failed_ground_insertion_preserves_fruit_and_allows_retry(self):
        env = self.env('tomato_po', failures=['place_in_ground_basket'])
        env.perform('open_hive hive1 depot')
        env.perform('navigate depot row1')
        env.perform('inspect_ripeness t01 row1')
        env.perform('pick_tomato t01 row1')
        env.perform('navigate row1 depot')
        env.perform('scan_quality t01 depot')
        for _ in range(2):
            failed = env.perform('place_in_ground_basket t01 basket1 depot')
            self.assertEqual(failed['environment_status'], 'running')
            self.assertIn('start:place_in_ground_basket t01 basket1 depot', env.available())
            self.assertNotIn('start:load_basket basket1 depot', env.available())

    def test_cafe_prepared_napkin_survives_stirring_started_later(self):
        env = self.env('cafe_po')
        env.perform('fetch-napkins right supply1 pack1')
        prepared = env.perform('prepare-napkin right cup1 supply1')
        self.assertEqual(prepared['reward'], 10)
        env.perform('pick-spoon left spoon1')
        env.step('start:hold-cup right cup1')
        stirred = env.perform('stir left spoon1 cup1')
        self.assertEqual(stirred['reward'], 10)
        self.assertNotIn('start:prepare-napkin right cup1 supply1', env.available())
        self.assertEqual(sum(e.get('reward', 0) for e in env.events), 20)

    def test_tomato_full_basket_with_another_held_fruit_has_a_recovery_path(self):
        env = self.env('tomato_po', instance='p2')
        env.perform('open_hive hive1 depot')
        env.perform('load_basket basket1 depot')
        current = 'depot'
        for i in range(1, 7):
            tomato = f't{i:02d}'; row = 'row1' if i % 2 else 'row2'
            env.perform(f'navigate {current} {row}'); current = row
            env.perform(f'inspect_ripeness {tomato} {row}')
            env.perform(f'pick_tomato {tomato} {row}')
            env.perform(f'scan_quality {tomato} {row}')
            if i < 6: env.perform(f'place_in_basket {tomato} basket1')
        self.assertNotIn('start:place_in_basket t06 basket1', env.available())
        env.perform(f'navigate {current} packing')
        env.perform('place_tomato_on_table t06 packing')
        env.perform('unload_basket basket1')
        env.perform('place_basket basket1 packing')
        for i in range(1, 6): env.perform(f'pack_tomato t{i:02d} basket1 box1 packing')
        env.perform('send_box_to_conveyor box1 packing')
        picked = env.perform('pick_up_tomato t06 packing')
        self.assertEqual(picked['reward'], 0)  # Regrasping is not another harvest.
        env.perform('place_in_ground_basket t06 basket1 packing')
        env.perform('pack_tomato t06 basket1 box2 packing')
        self.assertEqual(sum(e.get('reward', 0) for e in env.events), 60)

    def test_tomato_table_regrasp_failure_preserves_fruit_and_retries(self):
        for failure in ('place_tomato_on_table', 'pick_up_tomato'):
            with self.subTest(failure=failure):
                env = self.env('tomato_po', failures=[failure])
                env.perform('open_hive hive1 depot')
                env.perform('navigate depot row1')
                env.perform('inspect_ripeness t01 row1')
                env.perform('pick_tomato t01 row1')
                env.perform('navigate row1 packing')
                env.perform('place_tomato_on_table t01 packing')
                if failure == 'place_tomato_on_table':
                    self.assertIn('start:place_tomato_on_table t01 packing', env.available())
                    self.assertNotIn('start:pick_up_tomato t01 packing', env.available())
                else:
                    env.perform('pick_up_tomato t01 packing')
                    self.assertIn('start:pick_up_tomato t01 packing', env.available())
                    self.assertNotIn('start:place_tomato_on_table t01 packing', env.available())

    def test_butler_successful_preparation_gets_progress_reward(self):
        env = self.env('butler_po')
        self.assertEqual(env.perform('prepare_ingredients breakfast kitchen')['reward'], 10)

    def test_butler_cooks_automatically_while_robot_leaves_the_kitchen(self):
        env = self.env('butler_po')
        env.perform('prepare_ingredients breakfast kitchen')
        setup = env.perform('start_cooking breakfast pot1 kitchen')
        self.assertEqual(setup['model_time'], 630)
        self.assertNotIn('start:cooking_cycle breakfast kitchen', env.available())
        self.assertEqual(env.step('start:cooking_cycle breakfast kitchen')['event'], 'rejected')
        env.perform('navigate kitchen bedroom')
        cooked = env.step('__advance__')
        self.assertEqual(cooked['model_time'], 1530)
        self.assertIn('cooking_cycle breakfast kitchen', cooked['observation']['completed'])
        self.assertEqual(cooked['reward'], 10)
        self.assertEqual(cooked['environment_status'], 'running')

    def test_butler_wash_unload_store_earns_the_storage_bonus(self):
        env = self.env('butler_po')
        env.perform('prepare_ingredients breakfast kitchen')
        env.perform('start_cooking breakfast pot1 kitchen')
        env.step('__advance__')
        env.perform('turn_off_stove breakfast kitchen')
        env.perform('plate_meal breakfast pot1 tray_breakfast kitchen')
        env.perform('load_dishwasher pot1 kitchen')
        setup = env.perform('start_dishwasher pot1 kitchen')
        washed = env.step('__advance__')
        self.assertEqual(washed['model_time']-setup['model_time'], 1800)
        self.assertIn('dishwashing_cycle pot1', washed['observation']['completed'])
        env.perform('unload_dishwasher pot1 kitchen')
        stored = env.perform('store_clean_dishes pot1 kitchen')
        self.assertEqual(stored['reward'], 10)
        self.assertEqual(env.perform('store_clean_dishes pot1 kitchen')['reward'], 0)

    def test_tomato_fails_immediately_if_hive_opening_is_missed(self):
        env = self.env('tomato_po')
        event = env.step('__advance__')
        self.assertEqual(event['model_time'], 600)
        self.assertEqual(event['environment_status'], 'constraint_violation')
        self.assertEqual(event['reward'], -100)

    def test_tomato_fails_immediately_if_hive_closing_is_missed(self):
        env = self.env('tomato_po')
        env.perform('open_hive hive1 depot')
        for _ in range(4):
            event = env.step('__advance__')
            if event['environment_status'] != 'running': break
        self.assertEqual(event['model_time'], 13200)
        self.assertEqual(event['environment_status'], 'constraint_violation')
        self.assertEqual(event['reward'], -100)

    def test_tomato_opening_completed_at_deadline_satisfies_the_goal(self):
        def clock_marker(problem):
            problem['timed_initial_literals'].append({'time': 580, 'effect': '(stationary)'})
        env = self.env('tomato_po', change_problem=clock_marker)
        self.assertEqual(env.step('__advance__')['model_time'], 580)
        opened = env.perform('open_hive hive1 depot')
        self.assertEqual(opened['model_time'], 600)
        self.assertEqual(opened['environment_status'], 'running')

    def test_observing_an_initially_clean_room_gives_no_work_reward(self):
        env = self.env('butler_po')
        env.perform('navigate kitchen bedroom')
        inspected = env.perform('inspect_room bedroom')
        self.assertTrue(dict(inspected['observation']['values'])['(clean bedroom)'])
        self.assertEqual(inspected['reward'], 0)

    def test_breakfast_miss_fails_at_nine_instead_of_continuing(self):
        env = self.env('butler_po')
        missed = env.step('__advance__')
        self.assertEqual(missed['model_time'], 3600)
        self.assertEqual(missed['environment_status'], 'constraint_violation')
        self.assertEqual(missed['reward'], -100)
        self.assertEqual(missed['observation']['status'], 'constraint_violation')

    def test_dinner_miss_fails_at_seventeen_after_breakfast_was_plated(self):
        def breakfast_done(problem):
            problem['initial_state']['public_facts'].append('(plated breakfast)')
        env = self.env('butler_po', change_problem=breakfast_done)
        for _ in range(10):
            event = env.step('__advance__')
            if event['environment_status'] != 'running':
                break
        self.assertEqual(event['model_time'], 32400)
        self.assertEqual(event['environment_status'], 'constraint_violation')
        self.assertEqual(event['reward'], -100)


if __name__ == '__main__':
    unittest.main()
