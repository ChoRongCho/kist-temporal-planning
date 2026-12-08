from benchmark_test_support import BENCHMARK_FOLDERS
"""PO integration of TP-MCTS's two temporal components, not full TP-MCTS parity."""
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
from pomcp_cpp.temporal_input import compile_yaml
from pomcp_cpp.cpp_backend import binary_path


class PtrpgStnTest(unittest.TestCase):
    def payload(self, benchmark='tomato_po', instance='p1'):
        folder = ROOT/'benchmark'/BENCHMARK_FOLDERS[benchmark]
        return compile_yaml(folder/'domain.yaml', folder/f'instance/{instance}.yaml')[0]

    def run_native(self, flags, payload=None):
        p = subprocess.run([str(binary_path()), *flags], input=payload or self.payload(),
                           text=True, capture_output=True, timeout=20)
        return p, [json.loads(line) for line in p.stdout.splitlines()]

    def test_ptrpg_replaces_rollout_and_stn_is_used_in_expansion(self):
        p, events = self.run_native(['--temporal', '--ptrpg-stn', '--sims', '8', '--depth', '8',
                                    '--steps', '1', '--particles', '64', '--seed', '0', '--trace-search'])
        self.assertEqual(p.returncode, 0, p.stderr)
        diagnostic = next(e for e in events if e['event'] == 'temporal_search_diagnostics')
        self.assertEqual(diagnostic['ptrpg_evaluations'], 8)
        self.assertGreater(diagnostic['stn_checks'], 0)
        self.assertGreater(diagnostic['stn_rejected'], 0)
        self.assertEqual(diagnostic['tree_value'], 'ptrpg_only')
        root = next(e for e in events if e['event'] == 'search_diagnostics')
        self.assertTrue(all(0 <= a['q'] <= 1 for a in root['root_actions']))
        self.assertNotIn('execution_error', [e.get('status') for e in events])

    def test_environment_transition_observation_reward_are_unchanged(self):
        payload = self.payload()+''.join('STEP '+json.dumps(c)+'\n' for c in [
            'start:open_hive hive1 depot', '__advance__', 'start:navigate depot row1', '__advance__'])
        flags = ['--temporal-replay', '--steps', '100', '--env-seed', '7']
        a, ea = self.run_native(flags, payload)
        b, eb = self.run_native(flags+['--ptrpg-stn'], payload)
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertEqual(b.returncode, 0, b.stderr)
        self.assertEqual([e for e in ea if e['event'] != 'ready'], [e for e in eb if e['event'] != 'ready'])

    def test_unsupported_first_stage_domain_is_explicit(self):
        p, _ = self.run_native(['--temporal', '--check-input', '--ptrpg-stn'], self.payload('butler_po'))
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('Tomato PO only', p.stderr)

    def test_no_temporally_feasible_root_is_reported_without_argmax_error(self):
        folder = ROOT/'benchmark/03_pomdp/01_tomato'
        problem = yaml.safe_load((folder/'instance/p1.yaml').read_text())
        # Regression fixture: opening requires 20s, but only 3s remain.
        # The production benchmark keeps its original 600-second deadline.
        problem['goal_deadlines'][0]['time'] = 3
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'late.yaml'
            path.write_text(yaml.safe_dump(problem))
            payload = compile_yaml(folder/'domain.yaml', path)[0]
        p, events = self.run_native(['--temporal', '--ptrpg-stn', '--sims', '8',
                                    '--steps', '1', '--particles', '64'], payload)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(events[-1]['status'], 'temporal_dead_end')
        self.assertEqual(events[-1]['decisions'], 0)
        self.assertIn('hive-opened at 3s (3s remaining)', events[-1]['reason'])
        self.assertNotIn('argmax', events[-1]['reason'])

    def test_default_belief_propagates_all_particles_without_a_tree_branch(self):
        p, events = self.run_native(['--temporal', '--ptrpg-stn', '--sims', '1', '--depth', '1',
                                    '--steps', '4', '--particles', '1024', '--seed', '0',
                                    '--env-seed', '5319654134951790697'])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(events[-1]['status'], 'step_limit')
        self.assertEqual(events[0]['belief_update'], 'reachable')
        updates = [e for e in events if e['event'] == 'belief_updated']
        self.assertEqual(len(updates), 4)
        self.assertTrue(all(e['source_particles'] == 1024 and e['particles'] == 1024 for e in updates))
        self.assertTrue(all(not e['tree_reused'] for e in updates))
        self.assertEqual(updates[0]['propagated_without_refresh'], 1024)
        self.assertGreater(updates[0]['unique_states'], 100)

    def test_reference_tree_update_is_still_explicitly_selectable(self):
        p, events = self.run_native(['--temporal', '--ptrpg-stn', '--belief-update', 'tree',
                                    '--sims', '1', '--depth', '1', '--steps', '2', '--particles', '64'])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(events[0]['belief_update'], 'tree')
        self.assertEqual(events[-1]['reason'], 'Particle deprivation.')


if __name__ == '__main__': unittest.main()
