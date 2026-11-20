"""Model-based posterior is independent of the POMCP tree and simulation budget."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from pomcp_cpp.cpp_backend import binary_path
from pomcp_cpp.temporal_input import compile_yaml
BENCH=ROOT/'code/data/benchmarks/03_tomato_po'

class ReachableFilterTest(unittest.TestCase):
    def test_stochastic_policy_only_p1_p2(self):
        # Policy-only Env executions verify posterior/model integration, not
        # POMCP's ability to choose a successful plan with a limited horizon.
        for p in ['p1','p2']:
            with self.subTest(instance=p):
                payload,_=compile_yaml(BENCH/'domain.yaml',BENCH/f'instance/{p}.yaml')
                result=subprocess.run([str(binary_path().with_name('reachable_tomato_test'))],
                                      input=payload,text=True,capture_output=True,timeout=20)
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)
                self.assertEqual(json.loads(result.stdout)['status'],'solved')

    def test_update_without_any_next_observation_tree(self):
        payload,_=compile_yaml(BENCH/'domain.yaml',BENCH/'instance/p2.yaml')
        result=subprocess.run([str(binary_path()),'--temporal','--belief-update','reachable',
                               '--rollout','tomato','--sims','1','--depth','1',
                               '--steps','4','--particles','64','--seed','0','--env-seed','8'],
                              input=payload,text=True,capture_output=True,timeout=5)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        events=[json.loads(l) for l in result.stdout.splitlines()]
        self.assertEqual(events[-1]['status'],'step_limit')
        updates=[e for e in events if e['event']=='belief_updated']
        self.assertEqual(len(updates),4)
        self.assertTrue(all(not e['tree_reused'] and e['source_particles']==64 for e in updates))
        self.assertTrue(all(e['unique_states']>1 for e in updates))

if __name__=='__main__':unittest.main()
