"""Correlated initial-world model checks; no POMCP policy or filter changes."""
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
from pomcp_cpp.temporal_input import compile_yaml
from pomcp_cpp.cpp_backend import binary_path

BENCH = ROOT/'benchmark/tomato_po'


class PopulationPriorTest(unittest.TestCase):
    def test_all_five_instances_sample_only_the_declared_class_counts(self):
        for i in range(1, 6):
            with self.subTest(instance=i):
                payload, metadata = compile_yaml(BENCH/'domain.yaml', BENCH/f'instance/p{i}.yaml')
                self.assertEqual(metadata['prior_populations'], 1)
                result = subprocess.run([str(binary_path().with_name('counted_prior_test')), '--input'],
                                        input=payload, text=True, capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['samples'], 256)

    def compile_problem(self, problem):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'p.yaml'; path.write_text(yaml.safe_dump(problem))
            return compile_yaml(BENCH/'domain.yaml', path)

    def test_wrong_population_counts_and_wrong_private_world_are_rejected(self):
        original = yaml.safe_load((BENCH/'instance/p1.yaml').read_text())
        for bad in ('sum', 'world', 'negative', 'fractional'):
            with self.subTest(case=bad):
                problem = copy.deepcopy(original)
                classes = problem['initial_belief']['population_groups'][0]['classes']
                if bad == 'sum': classes[0]['count'] += 1
                elif bad == 'world': classes[0]['count'], classes[1]['count'] = 4, 2
                elif bad == 'negative': classes[0]['count'], classes[1]['count'] = 7, -1
                else: classes[0]['count'], classes[1]['count'] = 4.5, 1.5
                with self.assertRaises(ValueError): self.compile_problem(problem)

    def test_private_class_identity_does_not_enter_compiled_public_distribution(self):
        first = yaml.safe_load((BENCH/'instance/p1.yaml').read_text())
        second = copy.deepcopy(first); hidden = second['initial_state']['hidden_facts']
        for fact in ('(ripe t01)', '(unripe t06)', '(resolved t06)'): hidden.remove(fact)
        hidden += ['(unripe t01)', '(resolved t01)', '(ripe t06)']
        a, _ = self.compile_problem(first); b, _ = self.compile_problem(second)
        # Only the native private-world line may differ.
        differing = [(x, y) for x, y in zip(a.splitlines(), b.splitlines()) if x != y]
        self.assertEqual(len(differing), 1)


if __name__ == '__main__': unittest.main()
