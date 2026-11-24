from benchmark_test_support import BENCHMARK_FOLDERS
"""Domain binding and legacy compatibility through the actual native entry point."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
sys.path.insert(0, str(BASE))
from pomcp_cpp.cpp_backend import binary_path
from pomcp_cpp.temporal_input import compile_yaml


class EnvironmentStructureTest(unittest.TestCase):
    def payload(self, folder):
        folder = ROOT/'benchmark'/BENCHMARK_FOLDERS.get(folder, folder)
        return compile_yaml(folder/'domain.yaml', folder/'instance/p1.yaml')[0]

    def native(self, payload, check=False, commands=()):
        args = [str(binary_path()), '--temporal-replay', '--particles', '1', '--steps', '100', '--env-seed', '7']
        if check: args.append('--check-input')
        payload += ''.join('ACTIONS\n' if c == 'ACTIONS' else 'STEP '+json.dumps(c)+'\n' for c in commands)
        return subprocess.run(args, input=payload, text=True, capture_output=True, timeout=5)

    def test_yaml_identity_selects_each_po_environment_and_mdp_counterpart(self):
        for folder, expected in [('tomato_po', 'TomatoEnv'), ('butler_po', 'ButlerEnv'),
                                 ('barman_po', 'BarmanEnv'), ('cafe_po', 'CafeEnv'),
                                 ('reference/07_barman_mdp', 'BarmanEnv'),
                                 ('reference/08_cafe_mdp', 'CafeEnv')]:
            with self.subTest(folder=folder):
                result = self.native(self.payload(folder), check=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                event = json.loads(result.stdout)
                self.assertEqual(event['environment'], expected)
                self.assertEqual(event['status'], 'input_valid')
                self.assertTrue(event['instance'].endswith('-p1'))

    def test_domain_binding_preserves_actual_transitions_and_observations(self):
        cases = {
            'tomato_po': ['start:open_hive hive1 depot', '__advance__', 'start:navigate depot row1', '__advance__'],
            'butler_po': ['start:prepare_ingredients breakfast kitchen', '__advance__',
                          'start:start_cooking breakfast pot1 kitchen', '__advance__', '__advance__'],
            'barman_po': ['start:grasp left shot1', '__advance__', 'start:leave left shot1', '__advance__'],
            'cafe_po': ['start:hold-cup left cup1', 'ACTIONS', '__advance__'],
        }
        for domain, commands in cases.items():
            with self.subTest(domain=domain):
                payload = self.payload(domain)
                legacy = '\n'.join(l for l in payload.splitlines() if not l.startswith('ENVIRONMENT_V1 '))+'\n'
                typed = self.native(payload, commands=commands)
                generic = self.native(legacy, commands=commands)
                self.assertEqual(typed.returncode, 0, typed.stderr)
                self.assertEqual(generic.returncode, 0, generic.stderr)
                def physical(result):
                    return [e for e in map(json.loads, result.stdout.splitlines()) if e['event'] != 'ready']
                self.assertEqual(physical(typed), physical(generic))

    def test_unknown_identity_is_rejected_instead_of_using_another_domain(self):
        payload = self.payload('tomato_po').replace('ENVIRONMENT_V1 "tomato-po"', 'ENVIRONMENT_V1 "unknown-po"', 1)
        result = self.native(payload, check=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Unknown environment domain', result.stderr)


if __name__ == '__main__':
    unittest.main()
