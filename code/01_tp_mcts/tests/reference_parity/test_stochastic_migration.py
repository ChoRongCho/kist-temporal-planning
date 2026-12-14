"""Native stochastic TP-MCTS migration checked against unchanged GitHub code."""
import importlib.util
import itertools
import json
import random
from pathlib import Path
import sys
import unittest

PLANNER=Path(__file__).resolve().parents[2]
ROOT=PLANNER.parents[1]
sys.path.insert(0,str(PLANNER))
spec=importlib.util.spec_from_file_location('source_benchmarks',ROOT/'code/tools/compare_tp_mcts_upstream.py')
benchmarks=importlib.util.module_from_spec(spec);spec.loader.exec_module(benchmarks)
from python.execution.native_session import CppPlanner
from python.model_input.model_compiler import fact_index
from python.model_input.probability_compiler import compile_probability
from python.execution.native_binary import probe_online_binary
from tests.support.reference_support import PythonPlanner


class StochasticMigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference=benchmarks.load_upstream()
        cls.up=cls.reference[0]
        cls.rows=json.loads(benchmarks.MANIFEST.read_text())['instances']

    def test_stochastic_native_capability_probe(self):
        self.assertTrue(probe_online_binary().is_file())

    def test_all_original_native_inputs_preserve_initial_state_and_legality(self):
        for row in self.rows:
            with self.subTest(instance=row['id']):
                problem,_=benchmarks.generate(row,self.reference)
                with PythonPlanner(problem,self.reference) as py,CppPlanner(problem) as cpp:
                    self.assertEqual(py.snapshot(),cpp.snapshot())

    def test_all_original_probability_partitions_match_real_state_callbacks(self):
        # Test both minimal and fully extended states under every guard. The
        # callback is called with a real upstream State, not the tracing oracle.
        checked=0
        for row in self.rows:
            problem,_=benchmarks.generate(row,self.reference)
            facts,index=fact_index(problem)
            for action in problem.actions:
                for effect in action.probabilistic_effects:
                    for pos,neg,outcomes in compile_probability(effect,index):
                        expected=[(p,{**dict.fromkeys(add,True),**dict.fromkeys(delete,False)}) for p,add,delete in outcomes]
                        for state in (set(pos),set(facts)-set(neg)):
                            result=effect.probability_function(self.up.engines.State(state),None)
                            self.assertEqual(list((result or {}).items()),expected,(row['id'],action.name))
                            checked+=1
        self.assertGreater(checked,1000)

    def coin_problem(self):
        up=self.up;sh=up.shortcuts
        p=up.model.Problem('native_joint_probability')
        a,b,c,goal=[up.model.Fluent(name,sh.BoolType()) for name in ('a','b','c','goal')]
        for f in (a,b,c,goal):p.add_fluent(f,default_initial_value=False)
        action=up.model.InstantaneousAction('coin')
        action.add_effect(c,True)
        # Probability functions must inspect the pre-action state, not the
        # just-written deterministic effect, and groups sample independently.
        def conditional(state,_):
            probability=.73 if c() in state.predicates and a() in state.predicates else .21
            return {probability:{a():False},1-probability:{a():True}}
        def second(state,_):return {.61:{b():True},.39:{b():False}}
        action.add_probabilistic_effect([a()],conditional)
        action.add_probabilistic_effect([b()],second)
        p.add_action(action);p.add_goal(goal)
        p.set_deadline(sh.Timing(delay=100,timepoint=sh.Timepoint(sh.TimepointKind.START)))
        return self.reference[1](p).converted_problem

    def test_numpy_randomstate_and_group_transition_order_match(self):
        import numpy as np
        problem=self.coin_problem()
        _,index=fact_index(problem)
        for seed in (0,1,42,2**32-1):
            np.random.seed(seed)
            mdp=self.reference[2](problem,.95);state=mdp.initial_state()
            with CppPlanner(problem,seed=seed) as native:
                for step in range(100):
                    _,state,_=mdp.step(state,problem.actions[0])
                    native.apply(0)
                    self.assertEqual(sorted(index[f] for f in state.predicates),native.snapshot()['state'],(seed,step))

    def test_chance_nodes_keep_distinct_outcome_states(self):
        problem=self.coin_problem()
        with CppPlanner(problem) as native:
            result=native.decide(iterations=64,depth=4,selection='avg',details=True)
            self.assertGreater(len(result['actions'][0]['outcome_states']),1)

    def test_python_random_sample_max_initialization_matches_pool_and_set_branches(self):
        import numpy as np
        model=self.up.domains.Simple(kind='regular',deadline=15,object_amount=1,garbage_amount=100)
        ground=self.up.engines.compilers.Grounder()._compile(model.problem).problem
        problem=self.reference[1](ground).converted_problem
        for seed,k in itertools.product((0,7,42),(3,10,50)):
            random.seed(seed);np.random.seed(seed)
            with PythonPlanner(problem,self.reference,k=k) as py,CppPlanner(problem,seed=seed,k=k) as cpp:
                a=py.decide(iterations=4,depth=3,selection='max',details=True)
                b=cpp.decide(iterations=4,depth=3,selection='max',details=True)
                for field in ('action','iterations','root_visits','actions'):
                    self.assertTrue(benchmarks.equivalent(a[field],b[field]),(seed,k,field))


if __name__=='__main__':unittest.main()
