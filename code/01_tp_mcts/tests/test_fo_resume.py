"""Completed FO results must not be reused across C++ rebuilds."""
import copy
import hashlib
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'code/tools'))
from compare_tp_mcts_fo import reusable_result, input_fingerprint


class ResumeTests(unittest.TestCase):
    def test_rebuild_invalidates_only_cpp_and_unstamped_cpp_results(self):
        settings=dict(search_time=1,depth=40,selection='rootInterval',decision_limit=5,
                      episode_limit=300,max_steps=1000,seed=0)
        args=SimpleNamespace(**settings)
        with tempfile.TemporaryDirectory() as folder:
            source=Path(folder)/'problem.pddl';source.write_text('(benchmark input)')
            result=dict(status='episode_time_limit',backend='cpp',settings=settings,
                input_adapter_sha256=input_fingerprint(),
                source_sha256={str(source):hashlib.sha256(source.read_bytes()).hexdigest()},
                native_build=dict(binary_sha256='before'))
            self.assertTrue(reusable_result(result,args,'before'))
            self.assertFalse(reusable_result(result,args,'after'))
            unstamped=copy.deepcopy(result);unstamped.pop('native_build')
            self.assertFalse(reusable_result(unstamped,args,'after'))
            stale_input=copy.deepcopy(result);stale_input.pop('input_adapter_sha256')
            self.assertFalse(reusable_result(stale_input,args,'before'))
            stale_input['input_adapter_sha256']='old input encoding'
            self.assertFalse(reusable_result(stale_input,args,'before'))
            result['backend']='python'
            self.assertTrue(reusable_result(result,args,'after'))
            source.write_text('(changed input)')
            self.assertFalse(reusable_result(result,args,'after'))


if __name__=='__main__':unittest.main()
