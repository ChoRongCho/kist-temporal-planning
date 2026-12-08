from benchmark_test_support import BENCHMARK_FOLDERS
"""Paper-derived PO environments: actual hidden outcomes and exact inspections."""
from pathlib import Path
import sys
import tempfile
import unittest
import yaml
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from pomcp_cpp.temporal_input import compile_yaml
from test_temporal_adapter import NativeEnv

class PaperPOTest(unittest.TestCase):
    def env(self,name,nominal=False):
        folder=ROOT/'benchmark'/BENCHMARK_FOLDERS[name]
        if nominal:
            d=yaml.safe_load((folder/'domain.yaml').read_text())
            for a in d['actions'].values():
                for i,o in enumerate(a['transition']['outcomes']):o['probability']=int(i==0)
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'domain.yaml';path.write_text(yaml.safe_dump(d))
                payload,_=compile_yaml(path,folder/'instance/p1.yaml')
        else:payload,_=compile_yaml(folder/'domain.yaml',folder/'instance/p1.yaml')
        env=NativeEnv(payload);self.addCleanup(env.close);return env
    def test_machine_processing_result_is_hidden_until_inspected(self):
        env=self.env('machine_shop_po')
        env.perform('place x0 m0')
        done=env.perform('lathe x0 m0')
        self.assertEqual(done['environment_status'],'running')
        self.assertEqual(done['observation']['outcomes'],[])
        self.assertNotIn('(shaped x0)',dict(done['observation']['values']))
        measured=env.perform('inspect_piece x0 m0')
        self.assertIn('(shaped x0)',dict(measured['observation']['values']))
    def test_machine_excludes_overlapping_operations_on_the_same_station(self):
        env = self.env('machine_shop_po', nominal=True)
        env.perform('move x1 m0 m1')
        env.perform('place x0 m0')
        env.perform('place x1 m1')
        env.step('start:polish x1 m1')
        self.assertNotIn('start:spraypaint x1 m1', env.available())
        self.assertIn('start:lathe x0 m0', env.available())
        env.step('start:lathe x0 m0')
        env.step('__advance__')
        self.assertNotIn('start:spraypaint x1 m1', env.available())
        env.step('__advance__')
        self.assertIn('start:spraypaint x1 m1', env.available())
    def test_conditional_move_outcomes_work_both_on_and_off_machine(self):
        for on in (False,True):
            env=self.env('machine_shop_po')
            if on:env.perform('place x0 m0')
            moved=env.perform('move x0 m0 m1')
            self.assertEqual(moved['environment_status'],'running')
            values=dict(moved['observation']['values'])
            self.assertEqual(sum(values[f'(at x0 m{i})'] for i in (0,1)),1)
    def test_original_match_goal_does_not_wait_for_light_to_burn_out(self):
        env=self.env('prob_match_cellar_po',nominal=True)
        env.step('start:light_match m0')
        env.step('start:mend_fuse m0 f0')
        completed=env.step('__advance__')
        self.assertEqual(completed['model_time'],2)
        self.assertEqual(completed['environment_status'],'solved')
    def test_exported_deadlines_and_instance_sizes_are_traceable(self):
        expected={'machine_shop_po':(3,27),'prob_match_cellar_po':(5,10)}
        for name,(count,deadline) in expected.items():
            folder=ROOT/'benchmark'/BENCHMARK_FOLDERS[name]
            files=list((folder/'instance').glob('p*.yaml'));self.assertEqual(len(files),count)
            for path in files:
                p=yaml.safe_load(path.read_text())
                self.assertEqual(p['timed_initial_literals'],[])
                self.assertEqual(p['goal_deadlines'][0]['time'],deadline)
                self.assertNotIn('(shift-open)',p['goal'])
                self.assertEqual(p['initial_state']['hidden_facts'],[])
                self.assertEqual(p['initial_belief']['independent_groups'],[])
    def test_paper_deadline_allows_completion_at_the_exact_endpoint(self):
        folder=ROOT/'benchmark/03_pomdp/06_prob_match_cellar'
        d=yaml.safe_load((folder/'domain.yaml').read_text());p=yaml.safe_load((folder/'instance/p1.yaml').read_text())
        d['predicates']['test-tick']=[]
        p['timed_initial_literals']=[{'time':5,'effect':'(test-tick)'},{'time':8,'effect':'(not (test-tick))'}]
        for a in d['actions'].values():
            for i,o in enumerate(a['transition']['outcomes']):o['probability']=int(i==0)
        with tempfile.TemporaryDirectory() as tmp:
            dp,pp=Path(tmp)/'d.yaml',Path(tmp)/'p.yaml'
            dp.write_text(yaml.safe_dump(d));pp.write_text(yaml.safe_dump(p));payload,_=compile_yaml(dp,pp)
        env=NativeEnv(payload);self.addCleanup(env.close)
        self.assertEqual(env.step('__advance__')['model_time'],5)
        env.step('start:light_match m0')
        self.assertEqual(env.step('__advance__')['model_time'],8)
        env.step('start:mend_fuse m0 f0')
        last=env.step('__advance__')
        self.assertEqual((last['model_time'],last['environment_status']),(10,'solved'))

if __name__=='__main__':unittest.main()
