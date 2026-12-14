"""File round-trip regression against the actual pinned upstream benchmarks."""
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

PLANNER = Path(__file__).resolve().parents[2]
ROOT = PLANNER.parents[1]
sys.path.insert(0, str(PLANNER))
sys.path.insert(0, str(ROOT / 'code/tools'))
import verify_tp_mcts_pddl as audit
from python.model_input.bundle_adapter import Bundle, InputError
from python.execution.pddl_runner import arguments


class PddlBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = audit.upstream.load_upstream()
        cls.rows = json.loads(audit.upstream.MANIFEST.read_text())['instances']

    def files(self, instance):
        folder = ROOT / 'code/data/paper' / instance
        return tuple(folder / name for name in ('domain.pddl', 'problem.pddl', 'config.json'))

    def test_all_25_round_trips_preserve_compiled_model_and_probability_tables(self):
        probability_checks = 0
        for row in self.rows:
            with self.subTest(instance=row['id']):
                _, _, report = audit.prepare(row, self.reference)
                probability_checks += report['probability_checks']
                self.assertEqual(report['probability_groups'], row['probability_groups'])
                self.assertEqual(report['instantaneous_actions'], row['instantaneous_actions'])
        self.assertGreater(probability_checks, 2000)

    def test_cli_detects_metadata_without_overriding_its_settings(self):
        _, problem, config = self.files('07_machine_shop_2')
        args = arguments(['--problem', str(problem)])
        self.assertEqual(args.config, config)
        self.assertIsNone(args.deadline)
        self.assertIsNone(args.search_depth)
        self.assertIsNone(args.exploration_constant)
        args = arguments(['--problem', str(problem), '--deadline', '40', '--search-depth', '12',
                          '--exploration-constant', '3'])
        self.assertEqual((args.deadline, args.search_depth, args.exploration_constant), (40, 12, 3))

    def test_online_pddl_uses_only_an_explicit_deadline(self):
        with tempfile.TemporaryDirectory() as temporary:
            for flags, deadline in (([], 200), (['--online'], None), (['--online', '--deadline', '80'], 80)):
                args = arguments(['--problem', str(Path(temporary) / 'p1.pddl'), *flags])
                self.assertIsNone(args.config)
                self.assertEqual((args.deadline, args.search_depth, args.exploration_constant), (deadline, 40, 10))

    def test_pddl_and_config_changes_drive_model_without_source_regeneration(self):
        paths = self.files('03_hosting_1')
        with tempfile.TemporaryDirectory() as temporary:
            copied = [Path(temporary) / p.name for p in paths]
            for source, target in zip(paths, copied):
                shutil.copyfile(source, target)
            copied[0].write_text(copied[0].read_text().replace('(= ?duration 10)', '(= ?duration 7)'))
            config = json.loads(copied[2].read_text())
            config['deadline'] = 9
            copied[2].write_text(json.dumps(config))
            model = Bundle(*copied).to_tp_mcts()
            self.assertEqual(model.action('cook').duration.lower.int_constant_value(), 7)
            self.assertEqual(model.deadline, 9)

    def test_unknown_groundings_and_nonexhaustive_probabilities_rejected(self):
        domain, problem, config_path = self.files('16_prob_conc_7')
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / 'config.json'
            config = json.loads(config_path.read_text())
            config['groundings'][0]['action'] = 'does-not-exist'
            target.write_text(json.dumps(config))
            with self.assertRaisesRegex(InputError, 'Unknown template'):
                Bundle(domain, problem, target)
            config = json.loads(config_path.read_text())
            config['actions']['four']['probabilistic_effects'][0]['cases'][0]['when'] = [
                {'atom': ['got', 'a'], 'value': True}]
            target.write_text(json.dumps(config))
            with self.assertRaisesRegex(InputError, 'exclusive and exhaustive'):
                Bundle(domain, problem, target).to_tp_mcts()

    def test_json_duplicate_keys_rejected(self):
        domain, problem, _ = self.files('03_hosting_1')
        with tempfile.TemporaryDirectory() as temporary:
            config = Path(temporary) / 'config.json'
            config.write_text('{"format":"tp-mcts-extensions-2","deadline":10,"deadline":11,"groundings":[]}')
            with self.assertRaisesRegex(InputError, 'Duplicate JSON key'):
                Bundle(domain, problem, config)

    def test_public_cli_matches_original_actions_times_and_search_values(self):
        import numpy as np
        from tests.support.reference_support import PythonPlanner
        instances = ('03_hosting_1', '16_prob_conc_7', '21_prob_match_cellar_1')
        for instance in instances:
            with self.subTest(instance=instance), tempfile.TemporaryDirectory() as temporary:
                row = next(r for r in self.rows if r['id'] == instance)
                source, _, _ = audit.prepare(row, self.reference)
                _, problem, _ = self.files(instance)
                process = subprocess.run([sys.executable, '-B', str(PLANNER / 'main.py'),
                    '--problem', str(problem), '--search-iterations', '8', '--search-depth', '20',
                    '--trace-search', '--seed', '0', '--output', temporary], capture_output=True, text=True, timeout=30)
                self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
                report = json.loads((Path(temporary) / 'result.json').read_text())
                self.assertEqual(report['status'], 'solved')
                self.assertEqual(report['settings']['deadline'], row['deadline'])
                random.seed(0)
                np.random.seed(0)
                with PythonPlanner(source, self.reference) as oracle:
                    for decision, event in zip(report['decisions'], report['events']):
                        expected = oracle.decide(iterations=8, depth=20, details=True)
                        for key in ('action', 'iterations', 'root_visits', 'actions'):
                            self.assertTrue(audit.upstream.equivalent(expected[key], decision[key]), key)
                        self.assertEqual(event['action'], oracle.actions[expected['action']].name)
                        transition = oracle.apply(expected['action'])
                        self.assertTrue(audit.upstream.equivalent(transition, {k: event[k] for k in transition}))
                    self.assertTrue(audit.upstream.equivalent(oracle.snapshot(), report['final_state']))
                if instance == '21_prob_match_cellar_1':
                    self.assertGreater(report['final_state']['active'], 0)


if __name__ == '__main__':
    unittest.main()
