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

BENCH = ROOT/'benchmark/03_pomdp/01_tomato'


class PopulationPriorTest(unittest.TestCase):
    def counted_fixture(self, i=1):
        # Counted priors remain an optional input feature, not robot knowledge
        # in the shipped Tomato problems. Use an explicit test-only fixture.
        problem = yaml.safe_load((BENCH/f'instance/p{i}.yaml').read_text())
        group = problem['initial_belief']['independent_groups'].pop()
        hidden = set(problem['initial_state']['hidden_facts'])
        classes = []
        for alternative in group.pop('alternatives'):
            truth = alternative['true_fluents']
            count = sum(all(f.replace('?t', obj) in hidden for f in truth)
                        for obj in group['objects'])
            classes.append({'count': count, 'true_fluents': truth})
        group['classes'] = classes
        problem['initial_belief']['population_groups'] = [group]
        return problem

    def test_optional_counted_prior_samples_only_explicit_fixture_counts(self):
        for i in range(1, 6):
            with self.subTest(instance=i):
                payload, metadata = self.compile_problem(self.counted_fixture(i))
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
        original = self.counted_fixture()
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
        # Change class totals as well as identity. Neither may enter the prior.
        hidden.remove('(ripe t01)')
        hidden += ['(unripe t01)', '(resolved t01)']
        a, _ = self.compile_problem(first); b, _ = self.compile_problem(second)
        # Only the native private-world line may differ.
        differing = [(x, y) for x, y in zip(a.splitlines(), b.splitlines()) if x != y]
        self.assertEqual(len(differing), 1)

    def test_shipped_instances_hide_class_counts_and_keep_independent_quality(self):
        for i in range(1, 6):
            with self.subTest(instance=i):
                problem = yaml.safe_load((BENCH/f'instance/p{i}.yaml').read_text())
                payload, metadata = self.compile_problem(problem)
                self.assertEqual(metadata['prior_populations'], 0)
                self.assertNotIn('PRIOR_POPULATIONS_V1', payload)
                quality = problem['initial_belief']['independent_groups'][1]
                tomatoes = quality['objects']
                self.assertEqual(len(quality['alternatives']), 3)
                self.assertTrue(all(a['probability'] == '1/3' for a in quality['alternatives']))
                # Even after one fruit is observed unripe, every other fruit
                # retains all three classes. No fixed population is inferred.
                for obj in tomatoes[1:2]:
                    worlds = [set(f.replace('?t', tomatoes[0]) for f in quality['alternatives'][1]['true_fluents'])
                              | set(f.replace('?t', obj) for f in a['true_fluents'])
                              for a in quality['alternatives']]
                    for world in worlds:
                        changed = copy.deepcopy(problem)
                        hidden = changed['initial_state']['hidden_facts']
                        footprint = {f.replace('?t', t) for t in (tomatoes[0], obj) for f in quality['fluents']}
                        changed['initial_state']['hidden_facts'] = [f for f in hidden if f not in footprint] + sorted(world)
                        self.compile_problem(changed)


if __name__ == '__main__': unittest.main()
