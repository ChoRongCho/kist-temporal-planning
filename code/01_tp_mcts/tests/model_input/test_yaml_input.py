import copy
from pathlib import Path
import sys
import tempfile
import unittest
import yaml

BASE=Path(__file__).resolve().parents[2];ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from tests.support.benchmark_test_support import BENCHMARK_FOLDERS
from python.model_input.yaml_compiler import YamlInput
from tests.support.yaml_test_support import NativeWitness


class YamlInputTest(unittest.TestCase):
    def model(self,name,failed=(),instance='p1'):
        folder=ROOT/'benchmark'/BENCHMARK_FOLDERS.get(name,name)
        domain=yaml.safe_load((folder/'domain.yaml').read_text())
        for key,a in domain['actions'].items():
            options=a['transition']['outcomes']
            if len(options)>1:
                if key in failed:continue
                desired=options[0]['name']
                for o in options:o['probability']=int(o['name']==desired)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'domain.yaml';path.write_text(yaml.safe_dump(domain))
            return YamlInput(path,folder/f'instance/{instance}.yaml')
    def witness(self,name,failed=(),instance='p1'):
        env=NativeWitness(self.model(name,failed,instance),seed=4 if failed else 0);self.addCleanup(env.close);return env
    def test_paired_fo_po_changes_only_initial_information_and_observability(self):
        for name in ('tomato','butler','cafe'):
            fo=ROOT/'benchmark'/BENCHMARK_FOLDERS[name+'_fo'];po=ROOT/'benchmark'/BENCHMARK_FOLDERS[name+'_po']
            if name=='cafe':
                fo=ROOT/'benchmark/reference/cafe_stir_mdp'
                po=ROOT/'benchmark/reference/cafe_stir_pomdp'
            a=yaml.safe_load((fo/'domain.yaml').read_text());b=yaml.safe_load((po/'domain.yaml').read_text())
            for value in (a,b):
                for key in ('name','format','observability'):value.pop(key,None)
            self.assertEqual(a,b)
            for path in (po/'instance').glob('p*.yaml'):
                a=yaml.safe_load((fo/'instance'/path.name).read_text());b=yaml.safe_load(path.read_text())
                initial=b['initial_state'];expected=set(initial.pop('public_facts')+initial.pop('hidden_facts'))
                self.assertEqual(set(a['initial_state'].pop('facts')),expected)
                b.pop('initial_belief')
                for value in (a,b):
                    for key in ('name','format','domain'):value.pop(key)
                self.assertEqual(a,b)
    def test_automatic_washing_starts_at_button_completion(self):
        e=self.witness('butler_fo')
        for op in ('navigate kitchen bedroom','collect_laundry shirt1 laundry1 laundry_basket1 bedroom',
                   'pick_up laundry_basket1 bedroom','navigate bedroom kitchen','navigate kitchen laundry_room',
                   'put_down laundry_basket1 laundry_room','load_washer laundry1 laundry_basket1 laundry_room'):
            e.perform(op)
        start=e.now;e.perform('start_washer laundry1 laundry_room')
        auto=[r for r in e.rows if r['action'].get('action')=='washing_cycle laundry1' and r['action']['stage']=='start']
        self.assertEqual(len(auto),1);self.assertEqual(auto[0]['time'],start+10)
        e.advance(start+10+1800)
        self.assertIn('(washed laundry1)',e.replay.facts)
    def test_failed_preparation_restores_only_its_numeric_reservation(self):
        e=self.witness('butler_fo',('prepare_ingredients',))
        e.perform('prepare_ingredients breakfast kitchen')
        self.assertEqual(e.replay.numbers['(ingredient-portions)'],1)
        self.assertIn('(robot-idle)',e.replay.facts)
        self.assertIn('(meal-unprepared breakfast)',e.replay.facts)
    def test_successful_water_cooldown_begins_at_button_completion(self):
        e=self.witness('tomato_fo')
        e.perform('open_hive hive1 depot');e.perform('navigate depot row1');start=e.now;e.perform('press_water_switch stem1 row1')
        self.assertNotIn('(water-ready stem1)',e.replay.facts)
        timers=[r for r in e.rows if r['action']['kind']=='cooldown' and r['action']['stage']=='start']
        self.assertEqual(timers[-1]['time'],start+10)
        e.advance(start+1810);self.assertIn('(water-ready stem1)',e.replay.facts)
    def test_failed_water_can_retry_without_cooldown(self):
        e=self.witness('tomato_fo',('press_water_switch',))
        e.perform('navigate depot row1');e.perform('press_water_switch stem1 row1')
        self.assertIn('(water-ready stem1)',e.replay.facts)
        self.assertEqual(e.replay.numbers['(water-delivered stem1)'],0)
        self.assertFalse(any(r['action']['kind']=='cooldown' for r in e.rows))
    def test_nonfinal_numeric_watering_is_relevant_and_can_repeat(self):
        e=self.witness('tomato_fo',instance='p3')
        numbers=e.model.data['numeric']
        key=next(k for k,v in numbers.items() if k.startswith('(water-target ') and v>1)
        stem=key.strip('()').split()[1]
        location=next(f.strip('()').split()[2] for f in e.model.data['public'] if f.startswith('(stem-at '+stem+' '))
        e.perform('open_hive hive1 depot');e.perform('navigate depot '+location)
        e.perform(f'press_water_switch {stem} {location}')
        self.assertEqual(e.replay.numbers[f'(water-delivered {stem})'],1)
        self.assertNotIn(f'(water-complete {stem})',e.replay.facts)
        e.advance(e.now+1800);e.perform(f'press_water_switch {stem} {location}')
        self.assertEqual(e.replay.numbers[f'(water-delivered {stem})'],2)
    def test_hold_failure_is_immediate_and_success_retains_full_duration(self):
        original='reference/cafe_stir_mdp'
        e=self.witness(original,('hold-cup',));start=e.now
        e.start('hold-cup left cup1')
        self.assertEqual(e.now,start);self.assertIn('(handempty left)',e.replay.facts)
        self.assertFalse(e.replay.pending)
        e=self.witness(original);start=e.now;e.start('hold-cup left cup1')
        self.assertIn('(cup-held cup1)',e.replay.facts)
        e.advance(start+8)
        self.assertNotIn('(cup-held cup1)',e.replay.facts)
        self.assertIn('(handempty left)',e.replay.facts)

    def test_cafe_tray_orders_allow_parallel_pick_and_require_both_stirs(self):
        orders = {
            'p1': (('cup1',), ('cookie1',)),
            'p2': (('cup1',), ('cookie1', 'cookie2', 'cookie3')),
            'p3': (('cup1', 'cup2'), ('cookie1', 'cookie2')),
        }
        for instance, (cups, cookies) in orders.items():
            with self.subTest(instance=instance):
                env = self.witness('cafe_fo', instance=instance)
                env.start('pick left napkin1 tissuebox1')
                env.start('pick right cookie1 cookieplate1')
                env.advance(1)
                env.start('place left napkin1 counter1')
                env.start('place right cookie1 tray1')
                env.advance(4)
                self.assertIn('(item-at napkin1 counter1)', env.replay.facts)
                env.perform('pick right napkin1 counter1')
                env.perform('place right napkin1 tray1')
                for cookie in cookies[1:]:
                    env.perform(f'pick right {cookie} cookieplate1')
                    env.perform(f'place right {cookie} tray1')
                env.perform('pick-spoon right spoon1')
                for cup in cups:
                    start = env.now
                    env.start(f'hold-cup left {cup}')
                    env.perform(f'stir-fast-held right spoon1 {cup}')
                    self.assertIn(f'(cup-held {cup})', env.replay.facts)
                    env.perform(f'stir-slow-task right spoon1 {cup}')
                    self.assertEqual(env.now, start + 8)
                    self.assertNotIn(f'(cup-held {cup})', env.replay.facts)
                env.perform('return-spoon right spoon1')
                for cup in cups:
                    env.perform(f'pick-cup right {cup}')
                    env.perform(f'place right {cup} tray1')
                self.assertTrue(env.snapshot['terminal'])
    def test_cafe_without_deadline_can_execute_at_a_late_time(self):
        model=self.model('cafe_fo');self.assertFalse(model.bounded)
        self.assertFalse(model.data['tils']);self.assertFalse(model.data['deadlines'])
        self.assertIsNone(model.horizon)
        e=self.witness('cafe_fo');e.now=4001
        e.start('pick left napkin1 tissuebox1')
        self.assertEqual(e.replay.now,4001)

    def test_missing_deadline_is_reported_by_ptrpg(self):
        from time import monotonic
        from python.model_input.pddl_adapter import UnsupportedModel

        env = self.witness('cafe_fo')
        with self.assertRaisesRegex(UnsupportedModel, 'finite deadline: ptrpg'):
            env.native.request('EVALUATE\n', monotonic() + 5)
        env.native.request('HEURISTIC legacy:optic\n', monotonic() + 5)
        decision = env.native.request('DECIDE 40 10 1 8 1 0\n', monotonic() + 5)
        self.assertGreaterEqual(decision['action'], 0)

    def test_barman_plate_windows_switch_at_60_seconds(self):
        for instance, orders in (('p1', 1), ('p2', 2), ('p3', 3)):
            with self.subTest(instance=instance):
                env = self.witness('barman_fo', instance=instance)
                self.assertFalse(env.model.bounded)
                self.assertEqual(len(env.model.data['tils']), 1 if orders == 1 else 2)
                self.assertFalse(env.model.data['deadlines'])
                self.assertEqual(sum(g[0] == 'on-plate' for g in env.model.data['goals']), orders)
                self.assertIn('(serving-open plate1)', env.replay.facts)
                self.assertNotIn('(serving-open plate2)', env.replay.facts)
                env.advance(60)
                self.assertNotIn('(serving-open plate1)', env.replay.facts)
                self.assertEqual('(serving-open plate2)' in env.replay.facts, orders > 1)

    def test_barman_can_fill_with_one_hand_while_opening_the_lid_with_the_other(self):
        env = self.witness('barman_fo')
        env.perform('grasp left jigger1')
        start = env.now
        env.start('fill-jigger jigger1 gin left gin-dispenser')
        env.start('open-lid right shaker1')
        env.advance(start + 2)
        self.assertIn('(open-top shaker1)', env.replay.facts)
        self.assertNotIn('(dispenser-idle gin-dispenser)', env.replay.facts)
        env.advance(start + 3)
        self.assertIn('(contains jigger1 gin)', env.replay.facts)
        self.assertIn('(dispenser-idle gin-dispenser)', env.replay.facts)

    def test_write_only_counter_is_projected_without_a_fake_cap(self):
        model=self.model('butler_fo')
        self.assertIn('(loaded-count laundry1)',model.projected)
        self.assertNotIn('(loaded-count laundry1)',model.bounds)

if __name__=='__main__':unittest.main()
