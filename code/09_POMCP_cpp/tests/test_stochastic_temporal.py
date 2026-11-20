"""Categorical action outcomes and immediate exact completion observations."""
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
from pomcp_cpp.cpp_backend import binary_path
from pomcp_cpp.temporal_input import compile_yaml
BENCH = ROOT / 'code/data/benchmarks/03_tomato_po'


class StochasticTemporalTest(unittest.TestCase):
    def test_native_stochastic_engine(self):
        payload, metadata = compile_yaml(BENCH/'domain.yaml', BENCH/'instance/p1.yaml')
        self.assertGreater(metadata['stochastic_actions'], 0)
        result = subprocess.run([str(binary_path().with_name('stochastic_temporal_test'))],
                                input=payload, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'passed')

    def compile_domain(self, domain):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'domain.yaml';path.write_text(yaml.safe_dump(domain,sort_keys=False))
            return compile_yaml(path,BENCH/'instance/p1.yaml')

    def test_bad_probability_mass_is_rejected(self):
        domain=yaml.safe_load((BENCH/'domain.yaml').read_text())
        domain['actions']['pick_tomato']['transition']['outcomes'][0]['probability']=0.8
        with self.assertRaisesRegex(ValueError,'sum to 1'):self.compile_domain(domain)

    def test_negative_probability_is_rejected(self):
        domain=yaml.safe_load((BENCH/'domain.yaml').read_text())
        outcomes=domain['actions']['pick_tomato']['transition']['outcomes']
        outcomes[0]['probability']=1.1;outcomes[1]['probability']=-0.1
        with self.assertRaisesRegex(ValueError,'Negative'):self.compile_domain(domain)

    def test_missing_distribution_is_rejected(self):
        domain=yaml.safe_load((BENCH/'domain.yaml').read_text())
        del domain['actions']['pick_tomato']['transition']
        with self.assertRaisesRegex(ValueError,'explicit transition'):self.compile_domain(domain)

    def test_unsupported_factorized_filter_is_rejected(self):
        payload,_=compile_yaml(BENCH/'domain.yaml',BENCH/'instance/p1.yaml')
        result=subprocess.run([str(binary_path()),'--temporal','--belief-update','factorized'],
                              input=payload,text=True,capture_output=True,timeout=5)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('deterministic transitions only',result.stderr)


if __name__=='__main__':unittest.main()
