"""Test the moved implementation against the preserved reference implementation."""

import contextlib
import io
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts import up
from scripts._bootstrap import PROJECT_ROOT, UP_PACKAGE
from scripts.input.loader import load_bundle
from scripts.model.compiler import Convert_problem, compile_mdp
from scripts.model.mdp import MDP
from scripts.search.mcts import C_MCTS
from scripts.search.node import C_SNode, C_ANode
from scripts.search.ptrpg import TRPG
from scripts.temporal.stn import STNPlan
from scripts.temporal.constraints import create_init_stn
from scripts.execution.environment import SimulatedEnvironment
from scripts.execution.planner import plan
from unified_planning.engines.convert_problem import Convert_problem as ReferenceCompiler
from unified_planning.engines.mdp import MDP as ReferenceMDP
from unified_planning.engines.solvers.mcts import C_MCTS as ReferenceSearch
from unified_planning.engines.utils import create_init_stn as reference_init_stn
import numpy as np

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


def load_jobs():
    return load_bundle(FIXTURES / "two_jobs_domain.pddl", FIXTURES / "two_jobs_problem.pddl",
                       FIXTURES / "two_jobs_config.json")


def tree_snapshot(search):
    def node_value(node):
        value = node.value if node.count else None
        intervals = []
        if node.isInterval:
            cursor = node._linkList.head
            while cursor is not None:
                intervals.append((cursor.lower_bound, cursor.upper_bound, cursor.value))
                cursor = cursor.next
        return node.count, value, intervals

    return {
        "root": node_value(search.root_node),
        "actions": {a.name: (node_value(n), sorted((tuple(sorted(map(str, state.predicates))),
                                                child.count, child.depth)
                                               for state, child in n.children.items()))
                    for a, n in search.root_node.children.items()},
        "best": search.best_action(search.root_node).name,
    }


class ModularPipelineTests(unittest.TestCase):
    def test_runtime_uses_local_modules_and_bundled_up(self):
        self.assertTrue(Path(up.__file__).resolve().is_relative_to(UP_PACKAGE.resolve()))
        for cls, module in [(MDP, "model.mdp"), (Convert_problem, "model.compiler"),
                            (C_MCTS, "search.mcts"), (C_SNode, "search.node"),
                            (C_ANode, "search.node"), (TRPG, "search.ptrpg"),
                            (STNPlan, "temporal.stn")]:
            self.assertEqual(cls.__module__, "scripts." + module)
        self.assertEqual(plan.__module__, "scripts.execution.planner")

    def test_fixed_iteration_search_matches_reference(self):
        problems = [load_jobs(), load_bundle(PROJECT_ROOT.parent / "data/domain.pddl",
                                            PROJECT_ROOT.parent / "data/problem.pddl",
                                            PROJECT_ROOT.parent / "data/config.json")]
        for problem in problems:
            for selection in ["avg", "max", "rootInterval"]:
                with self.subTest(problem=problem.name, selection=selection):
                    snapshots = []
                    for compiler, mdp_cls, init_stn, search_cls in [
                        (ReferenceCompiler, ReferenceMDP, reference_init_stn, ReferenceSearch),
                        (Convert_problem, MDP, create_init_stn, C_MCTS),
                    ]:
                        np.random.seed(7)
                        random.seed(7)
                        mdp = mdp_cls(compiler(problem).converted_problem, .95)
                        search = search_cls(mdp, None, mdp.initial_state(), 15, 10,
                                            init_stn(mdp), selection, 10)
                        advance = {"avg": search.selection, "max": search.selection_max,
                                   "rootInterval": search.selection_root_interval}[selection]
                        for _ in range(40):
                            advance(search.root_node)
                        snapshots.append(tree_snapshot(search))
                    self.assertEqual(*snapshots)

    def test_search_keeps_execution_state_separate(self):
        mdp = compile_mdp(load_jobs())
        environment = SimulatedEnvironment(mdp)
        original_state = set(environment.state.predicates)
        original_stn = str(environment.stn)
        np.random.seed(0)
        search = C_MCTS(mdp, None, environment.state, 15, 10, environment.stn, "rootInterval", 10)
        for _ in range(10):
            search.selection_root_interval(search.root_node)
        self.assertEqual(environment.state.predicates, original_state)
        self.assertEqual(str(environment.stn), original_stn)
        action = search.best_action(search.root_node)
        environment.step(action, search.root_node.children[action])
        self.assertNotEqual(environment.state.predicates, original_state)
        self.assertEqual(len(environment.history), 1)
        self.assertTrue(environment.stn.is_consistent())

    def test_cli_runs_from_another_working_directory(self):
        with tempfile.TemporaryDirectory() as logs:
            result = subprocess.run([
                sys.executable, str(PROJECT_ROOT / "main.py"),
                "--domain", str(FIXTURES / "two_jobs_domain.pddl"),
                "--problem", str(FIXTURES / "two_jobs_problem.pddl"),
                "--config", str(FIXTURES / "two_jobs_config.json"), "--log-dir", logs,
            ], cwd="/", capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["events"], 4)
        self.assertEqual(output["initial_true"], ["enabled(a)", "enabled(b)"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
