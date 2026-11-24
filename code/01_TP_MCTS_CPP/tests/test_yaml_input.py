from benchmark_test_support import BENCHMARK_FOLDERS
import copy
from pathlib import Path
import sys
import tempfile
import unittest
import yaml

BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from tp_mcts_cpp.yaml_compiler import YamlInput
from yaml_test_support import NativeWitness


class YamlInputTest(unittest.TestCase):
    def model(self,name,failed=(),instance='p1'):
        folder=ROOT/'benchmark'/BENCHMARK_FOLDERS[name]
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
    def test_fo_changes_only_initial_information_and_observability(self):
        for name in ('tomato','butler','barman','cafe'):
            fo=ROOT/'benchmark'/BENCHMARK_FOLDERS[name+'_fo'];po=ROOT/'benchmark'/BENCHMARK_FOLDERS[name+'_po']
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
        e=self.witness('cafe_fo',('hold-cup',));start=e.now
        e.start('hold-cup left cup1')
        self.assertEqual(e.now,start);self.assertIn('(handempty left)',e.replay.facts)
        self.assertFalse(e.replay.pending)
        e=self.witness('cafe_fo');start=e.now;e.start('hold-cup left cup1')
        self.assertIn('(cup-held cup1)',e.replay.facts)
        e.advance(start+8)
        self.assertNotIn('(cup-held cup1)',e.replay.facts)
        self.assertIn('(handempty left)',e.replay.facts)
    def test_no_task_deadline_is_added_to_barman_or_cafe(self):
        for name in ('barman_fo','cafe_fo'):
            model=self.model(name);self.assertFalse(model.bounded)
            self.assertFalse(model.data['tils']);self.assertFalse(model.data['deadlines'])
            self.assertEqual(model.horizon,3600)
        e=self.witness('barman_fo');e.now=4001
        e.start('grasp left shot1')
        self.assertEqual(e.replay.now,4001)
    def test_write_only_counter_is_projected_without_a_fake_cap(self):
        model=self.model('butler_fo')
        self.assertIn('(loaded-count laundry1)',model.projected)
        self.assertNotIn('(loaded-count laundry1)',model.bounds)

if __name__=='__main__':unittest.main()
