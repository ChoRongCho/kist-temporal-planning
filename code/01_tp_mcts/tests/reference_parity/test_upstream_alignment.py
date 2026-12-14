"""Differential checks against freshly downloaded, unmodified GitHub source."""
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest

PLANNER=Path(__file__).resolve().parents[2]
ROOT=PLANNER.parents[1]
UPSTREAM=ROOT/'code/reference/01_TP_MCTS_UPSTREAM'
sys.path.insert(0,str(PLANNER))
from python.execution.native_session import CppPlanner
from python.execution.native_binary import online_binary
from python.model_input.finite_input import FiniteInput
from tests.support.reference_support import PythonPlanner


class UpstreamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0,str(UPSTREAM))
        previous=sys.argv
        try:
            sys.argv=[previous[0]]
            import unified_planning as up
            import unified_planning.shortcuts
            from unified_planning.engines.convert_problem import Convert_problem
            from unified_planning.engines.mdp import MDP
            from unified_planning.engines.solvers.mcts import C_MCTS
            from unified_planning.engines.utils import create_init_stn, update_stn
        finally: sys.argv=previous
        assert UPSTREAM in Path(up.__file__).resolve().parents
        cls.up=up
        cls.reference=(up,Convert_problem,MDP,C_MCTS,create_init_stn,update_stn)
        cls.old_binary=os.environ.get('TP_MCTS_CPP_BINARY')
        os.environ['TP_MCTS_CPP_BINARY']=str(online_binary())

    @classmethod
    def tearDownClass(cls):
        if cls.old_binary is None: os.environ.pop('TP_MCTS_CPP_BINARY',None)
        else: os.environ['TP_MCTS_CPP_BINARY']=cls.old_binary

    def assert_equivalent(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(set(a),set(b))
            for key in a: self.assert_equivalent(a[key],b[key])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b): self.assert_equivalent(x,y)
        elif isinstance(a,(int,float)) and not isinstance(a,bool):
            self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
        else:self.assertEqual(a,b)

    def test_downloaded_source_matches_all_101_github_blob_hashes(self):
        manifest=json.loads((PLANNER/'upstream_source.json').read_text())
        self.assertEqual(len(manifest['files']),101)
        for row in manifest['files']:
            data=(UPSTREAM/row['path']).read_bytes()
            digest=hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()
            self.assertEqual(digest,row['sha'],row['path'])

    def test_runtime_python_support_has_no_algorithm_changes_from_github(self):
        vendor=PLANNER/'python/vendor_model'
        files=sorted(vendor.rglob('*.py'))
        self.assertEqual(len(files),73)
        for path in files:
            name=path.relative_to(vendor)
            original=(UPSTREAM/'unified_planning'/name).read_text()
            frozen=path.read_text()
            self.assertEqual(original.replace('unified_planning','python.vendor_model'),frozen,name)

    def test_actual_finite_tomato_input_decisions_match_github_python(self):
        folder=ROOT/'benchmark/01_offline/01_tomato'
        adapter=FiniteInput(folder/'domain.pddl',folder/'instance/p1.pddl')
        problem=adapter.compile(package=(self.up,self.reference[1]))
        # Compare the exact same converted model, in compiler milliseconds,
        # before the separately tested TIL initialization/PDDL epsilon adapter.
        with PythonPlanner(problem,self.reference) as py,CppPlanner(problem) as cpp:
            for step in range(4):
                self.assert_equivalent(py.snapshot(probe=True),cpp.snapshot(probe=True))
                a=py.decide(iterations=8,selection='rootInterval',details=True)
                b=cpp.decide(iterations=8,selection='rootInterval',details=True)
                for field in ('action','iterations','root_visits','actions'):self.assert_equivalent(a[field],b[field])
                if a['action']<0:break
                self.assert_equivalent(py.apply(a['action']),cpp.apply(b['action']))

    def problem(self,case):
        up=self.up;sh=up.shortcuts
        p=up.model.Problem(case)
        f={name:up.model.Fluent(name,sh.BoolType()) for name in ['a','b','c','light','meal','clean','free']}
        for name,fluent in f.items():p.add_fluent(fluent,default_initial_value=name in ('clean','free'))
        def add(name,duration,start=(),overall=(),end=(),begin=(),finish=()):
            action=up.model.DurativeAction(name);action.set_fixed_duration(duration)
            for timing,terms in [(sh.StartPreconditionTiming,start),(sh.OverallPreconditionTiming,overall),(sh.EndPreconditionTiming,end)]:
                for fact,value in terms:action.add_precondition(timing(),f[fact],value)
            for fact,value in begin:action.add_start_effect(f[fact],value)
            for fact,value in finish:action.add_effect(f[fact],value)
            p.add_action(action)
        deadline=12
        if case=='chain':
            add('first',2,finish=[('a',True)])
            add('second',3,start=[('a',True)],finish=[('b',True)])
            p.add_goal(f['b'])
        elif case=='concurrent':
            add('first',4,finish=[('a',True)]);add('second',2,finish=[('b',True)])
            p.add_goal(f['a']);p.add_goal(f['b']);deadline=4
        elif case=='required_overlap':
            add('light_match',6,begin=[('light',True)],finish=[('light',False)])
            add('repair',2,overall=[('light',True)],finish=[('b',True)])
            p.add_goal(f['b']);deadline=6
        elif case=='cleanup':
            add('cook',3,finish=[('meal',True),('clean',False)])
            add('clean_floor',2,start=[('clean',False)],finish=[('clean',True)])
            p.add_goal(f['meal']);p.add_goal(f['clean'])
        elif case=='resource':
            for name,fact in [('first','a'),('second','b')]:
                add(name,2,start=[('free',True)],begin=[('free',False)],finish=[('free',True),(fact,True)])
            p.add_goal(f['a']);p.add_goal(f['b']);deadline=5
        elif case=='impossible':
            add('irrelevant',2,finish=[('a',True)]);p.add_goal(f['b'])
        p.set_deadline(sh.Timing(delay=deadline,timepoint=sh.Timepoint(sh.TimepointKind.START)))
        return self.reference[1](p).converted_problem

    def test_rootinterval_and_earliest_match_actual_github_python(self):
        for case in ('chain','concurrent','required_overlap','cleanup','resource','impossible'):
            for mode in ('rootInterval','avg'):
                with self.subTest(case=case,selection=mode):
                    problem=self.problem(case)
                    with PythonPlanner(problem,self.reference) as py,CppPlanner(problem) as cpp:
                        for step in range(12):
                            self.assert_equivalent(py.snapshot(probe=True),cpp.snapshot(probe=True))
                            if py.snapshot()['terminal']:break
                            a=py.decide(iterations=16,selection=mode,details=True)
                            b=cpp.decide(iterations=16,selection=mode,details=True)
                            for field in ('action','root_visits','actions'):
                                self.assert_equivalent(a[field],b[field])
                            # The Python loop counts calls that return immediately at an empty root.
                            expected_iterations = a['iterations'] if a['actions'] else 0
                            self.assertEqual(b['iterations'], expected_iterations)
                            if a['action']<0:break
                            self.assert_equivalent(py.apply(a['action']),cpp.apply(b['action']))

    def test_all_fo_inputs_have_finite_exact_quantity_ranges(self):
        for domain in ('01_tomato_fo','02_butler_fo'):
            folder=ROOT/'benchmark/01_offline'/{'01_tomato_fo':'01_tomato','02_butler_fo':'02_butler'}[domain]
            for i in range(1,6):
                with self.subTest(domain=domain,instance=i):
                    adapter=FiniteInput(folder/'domain.pddl',folder/f'instance/p{i}.pddl')
                    self.assertTrue(adapter.variants)
                    self.assertTrue(adapter.bounds)
                    for key,values in adapter.bounds.items():
                        active=[adapter.number_fact(key,v) for v in values if adapter.number_fact(key,v) in adapter.initial]
                        self.assertEqual(len(active),1)
                    self.assertFalse(any('agenda' in v.name for v in adapter.variants))

    def test_numeric_updates_keep_the_original_start_and_end_phases(self):
        folder=ROOT/'benchmark/01_offline/01_tomato'
        adapter=FiniteInput(folder/'domain.pddl',folder/'instance/p1.pddl')
        press=[v for v in adapter.variants if not v.calendar and adapter.physical.actions[v.original].schema=='press_water_switch']
        self.assertTrue(press)
        for v in press:
            stem=adapter.physical.actions[v.original].arguments[0]
            self.assertIn((adapter.number_fact(('water-delivered',stem),0),False),v.effects['start'])
            self.assertIn((adapter.number_fact(('water-delivered',stem),1),True),v.effects['start'])
        place=[v for v in adapter.variants if not v.calendar and adapter.physical.actions[v.original].schema=='place_in_basket']
        self.assertTrue(any((adapter.number_fact(('basket-count','basket1'),5),True) in v.effects['end'] for v in place))
        self.assertFalse(any((adapter.number_fact(('basket-count','basket1'),6),True) in v.effects['end'] for v in place))
        folder=ROOT/'benchmark/01_offline/02_butler'
        butler=FiniteInput(folder/'domain.pddl',folder/'instance/p1.pddl')
        self.assertIn(('loaded-count','laundry1'),butler.bookkeeping)
        self.assertNotIn(('loaded-count','laundry1'),butler.bounds)

    def test_reference_runner_handles_a_calendar_as_the_first_snap(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            (folder/'domain.pddl').write_text('''(define (domain calendar-test)
(:requirements :strips :durative-actions :timed-initial-literals)
(:predicates (shift-open) (robot-idle) (window) (done))
(:durative-action work :parameters () :duration (= ?duration 2)
 :condition (and (at start (robot-idle)) (over all (window)) (over all (shift-open)))
 :effect (and (at start (not (robot-idle))) (at end (robot-idle)) (at end (done)))))''')
            (folder/'problem.pddl').write_text('''(define (problem calendar-first) (:domain calendar-test)
(:objects) (:init (robot-idle) (shift-open) (at 1 (window)) (at 5 (not (window))) (at 10 (not (shift-open))))
(:goal (and (done))))''')
            result=subprocess.run([sys.executable,'-B',str(PLANNER/'main.py'),'--online',
                '--domain',str(folder/'domain.pddl'),'--problem',str(folder/'problem.pddl'),
                '--output',str(folder/'out'),'--search-time','.05','--search-iterations','32'],
                capture_output=True,text=True,timeout=20)
            report=json.loads((folder/'out/result.json').read_text())
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertEqual(report['status'],'solved')
            self.assertTrue(report['decisions'][0]['calendar'])
            self.assertTrue(report['validation']['valid'])
            self.assertLess(report['makespan'],5)
            self.assertTrue(all(d['charged_compute_seconds']==0 for d in report['decisions']))
            self.assertIn('PTRPG',report['algorithm'])


if __name__=='__main__':unittest.main()
