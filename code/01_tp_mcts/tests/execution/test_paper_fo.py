"""Unmodified upstream FO bundles and their bounded batch execution."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import unittest

BASE=Path(__file__).resolve().parents[2]
ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from python.model_input.bundle_adapter import Bundle
from python.execution.native_session import CppPlanner
from python.model_input.native_format import export_model
from python.benchmark_export.export_paper_fo import FAMILIES, machine_shop_domain, machine_shop_problem
from python.model_input.model_compiler import load_model_compiler
from python.model_input.paper_fo_input import read_native_model, source_paths
from python.execution.paper_fo_runner import run_one


class PaperFOTest(unittest.TestCase):
    def test_bundles_preserve_upstream_except_the_machine_resource(self):
        for folder,sources in FAMILIES.items():
            destination=ROOT/'benchmark'/folder
            for i,name in enumerate(sources,1):
                source=ROOT/'code/data/paper'/name
                for src,dst in [('domain.pddl','domain.pddl'),('problem.pddl',f'instance/p{i}.pddl'),
                                ('config.json',f'instance/p{i}.config.json')]:
                    expected = (source/src).read_text()
                    if folder.endswith('/05_machine_shop') and src == 'domain.pddl':
                        expected = machine_shop_domain(expected)
                    if folder.endswith('/05_machine_shop') and src == 'problem.pddl':
                        expected = machine_shop_problem(source/src)
                    self.assertEqual(expected, (destination/dst).read_text())

    def test_native_input_matches_local_compiler_for_all_eight(self):
        _,convert=load_model_compiler()
        for folder,sources in FAMILIES.items():
            destination=ROOT/'benchmark'/folder
            for i in range(1, len(sources)+1):
                original=Bundle(*source_paths(destination, f'p{i}'))
                compiled = convert(original.to_tp_mcts()).converted_problem
                for discount in (.95, .2):
                    data, payload, _ = read_native_model(source_paths(destination, f'p{i}'), discount)
                    self.assertEqual(payload, export_model(compiled, discount=discount))
                    self.assertEqual(data['actions'], [action.name for action in compiled.actions])

    def test_batch_matches_original_native_decisions_and_times(self):
        source=ROOT/'code/data/paper/21_prob_match_cellar_1'
        _,convert=load_model_compiler()
        compiled=convert(Bundle(source/'domain.pddl',source/'problem.pddl',source/'config.json').to_tp_mcts()).converted_problem
        expected=[]
        with CppPlanner(compiled,seed=0) as planner:
            for _ in range(4):
                if planner.snapshot()['terminal']:break
                choice=planner.decide(depth=8,constant=10,selection='rootInterval',iterations=4,seconds=1,details=True)
                if choice['action']<0:break
                action=planner.actions[choice['action']].name
                applied=planner.apply(choice['action'])
                expected.append((action,applied['native_time']))
        args=argparse.Namespace(seed=0,discount=.95,selection_type='rootInterval',memory_gib=12,cpus=2,
            native_trace=False,check_input=False,steps=4,episode_limit=15,decision_limit=5,
            depth=8,exploration=10,iterations=4,planning_time=1)
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'run'
            report=run_one(args,'prob_match_cellar_fo','p1',ROOT/'benchmark/02_mdp/06_prob_match_cellar',output)
            self.assertNotIn(report['status'],('input_error','execution_error','decision_time_limit'))
            trace=[json.loads(l) for l in (output/'trace.jsonl').read_text().splitlines()]
            self.assertEqual([(r['action'],r['applied']['native_time']) for r in trace],expected)


if __name__=='__main__':unittest.main()
