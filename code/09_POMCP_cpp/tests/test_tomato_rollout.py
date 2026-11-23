"""Public-knowledge policy tests across private-world variants and object names."""
import copy
import json
from pathlib import Path
import re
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
from temporal_test_support import compile_nominal
BENCH = ROOT / 'benchmark/tomato_po'


class TomatoRolloutTest(unittest.TestCase):
    def check_world(self, problem, expected_reward=50):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'problem.yaml'
            path.write_text(yaml.safe_dump(problem, sort_keys=False))
            payload, _ = compile_nominal(BENCH / 'domain.yaml', path)
        result = subprocess.run([str(binary_path().with_name('tomato_rollout_test'))], input=payload,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'solved')
        self.assertEqual(report['reward'], expected_reward)

    def original(self):
        return yaml.safe_load((BENCH / 'instance/p1.yaml').read_text())

    def test_policy_and_conditional_sampler_original_world(self):
        self.check_world(self.original())

    def test_ripe_rotten_fruit_follows_observation(self):
        problem = self.original()
        hidden = problem['initial_state']['hidden_facts']
        for f in ['(fresh t06)', '(unripe t06)', '(resolved t06)']: hidden.remove(f)
        hidden += ['(ripe t06)', '(rotten t06)']
        # This variant still has five marketable fruits; declare the changed
        # sixth class rather than contradicting the public population model.
        classes = problem['initial_belief']['population_groups'][0]['classes']
        classes[1]['count'], classes[2]['count'] = 0, 1
        self.check_world(problem, 70)

    def test_unripe_identity_and_positions_change(self):
        problem = self.original()
        hidden = problem['initial_state']['hidden_facts']
        for f in ['(ripe t01)', '(unripe t06)', '(resolved t06)']: hidden.remove(f)
        hidden += ['(unripe t01)', '(resolved t01)', '(ripe t06)']
        for i, fact in enumerate(hidden):
            if fact.startswith('(tomato-at '): hidden[i] = fact.replace('row2', 'row1')
            if fact.startswith('(on-stem '): hidden[i] = fact.replace('stem2', 'stem1')
        self.check_world(problem)

    def test_object_renaming_does_not_encode_a_fixed_plan(self):
        problem = self.original()
        mapping = {name: f'object_{i}' for i, name in enumerate(problem['objects'])}
        pattern = re.compile(r'(?<![\w-])(' + '|'.join(map(re.escape, mapping)) + r')(?![\w-])')
        def replace(item):
            if isinstance(item, str): return pattern.sub(lambda m: mapping[m[0]], item)
            if isinstance(item, list): return [replace(x) for x in item]
            if isinstance(item, dict): return {replace(k): replace(v) for k, v in item.items()}
            return item
        self.check_world(replace(problem))


if __name__ == '__main__': unittest.main()
