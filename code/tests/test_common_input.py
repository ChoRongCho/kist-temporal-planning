"""Shared bytes, honest support checks, and PDTS temporal compilation contracts."""
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

CODE = Path(__file__).resolve().parents[1]
for folder in (CODE, CODE/'reference/00_changmin', CODE/'reference/05_MRTA', CODE/'reference/06_PDTS_IPDTS'):
    sys.path.insert(0, str(folder))
from baseline_common.inputs import independent_jobs
from baseline_runtime.input import load_scenario
from baseline_runtime.model import Action, Decision, Event, Goal, Model, World
from mrta_native.temporal_adapter import convert, execute
from pdts_ipdts.temporal_adapter import PDTSGraphPlanner, compile_graph
from pdts_ipdts.search import pdts

ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')


def episode(model, events=()):
    planner=PDTSGraphPlanner(model,search_time=2,iterations=3000,depth=60)
    world=World(model,events)
    trace=[]
    for _ in range(100):
        if model.terminal(world.state):
            break
        before=world.state
        choice=planner.choose(before)
        transition=world.apply(choice)
        planner.observe(before,choice,transition)
        trace.append(choice)
    return world,trace


class PDTSCompilationTests(unittest.TestCase):
    def test_event_cleanup_and_full_restart_finish_original_and_new_goals(self):
        model,events,_,_,_=load_scenario(CODE/'data/baselines/interrupt_restart.json')
        world,trace=episode(model,events)
        self.assertTrue(model.success(world.state),world.state)
        self.assertIn(Decision('interrupt','cook'),trace)
        self.assertGreaterEqual(trace.count(Decision('start','cook')),2)
        self.assertIn('meal',world.state.facts)
        self.assertIn('served',world.state.facts)

    def test_concurrent_actions_and_deadline_replay(self):
        model=Model([Action('a',4,end_effects=(('a',True),)),
                     Action('b',4,end_effects=(('b',True),))],[],
                    [Goal('both',(('a',True),('b',True)),4)],4)
        problem,config,mapping,stats=compile_graph(model,model.initial,2,3000,60)
        self.assertTrue(stats['compilation_complete'])
        result=pdts(problem,configuration=config,search_time=2,max_nodes=3000)
        self.assertEqual(result.status,'success')
        self.assertEqual(result.plan.cost,4)
        world,trace=episode(model)
        self.assertTrue(model.success(world.state),world.state)
        self.assertEqual(world.state.time,4)
        self.assertEqual({x.action for x in trace[:2]},{'a','b'})

    def test_replanning_from_nonzero_time_preserves_absolute_cost(self):
        model=Model([Action('a',2,end_effects=(('a',True),))],[],[Goal('a',(('a',True),),8)],8)
        state=replace(model.initial,time=3.)
        problem,config,mapping,stats=compile_graph(model,state,2,3000,60)
        result=pdts(problem,configuration=config,search_time=2,max_nodes=3000)
        self.assertEqual(result.plan.cost,5.)

    def test_compilation_cannot_create_plan_after_goal_deadline(self):
        model=Model([Action('late',4,end_effects=(('g',True),))],[],[Goal('g',(('g',True),),2)],8)
        problem,config,_,stats=compile_graph(model,model.initial,2,3000,60)
        self.assertTrue(stats['compilation_complete'])
        result=pdts(problem,configuration=config,search_time=2,max_nodes=3000)
        self.assertEqual(result.status,'no_plan')

    def test_depth_cap_reported_as_incomplete(self):
        model=Model([Action('a',2,end_effects=(('a',True),))],[],[Goal('a',(('a',True),),8)],8)
        _,_,_,stats=compile_graph(model,model.initial,2,3000,1)
        self.assertFalse(stats['compilation_complete'])
        self.assertEqual(stats['compilation_limit'],'compilation_depth')

    def test_event_realization_not_in_compile_and_invalidates_suffix(self):
        model=Model([Action('a',2,end_effects=(('a',True),)),Action('b',1,end_effects=(('b',True),))],[],
                    [Goal('a',(('a',True),),8)],8,finish_at_deadline=True)
        world=World(model,[Event(1,'new',(),(Goal('b',(('b',True),),8),))])
        planner=PDTSGraphPlanner(model,search_time=2,iterations=3000,depth=60)
        for _ in range(10):
            before=world.state
            decision=planner.choose(before)
            transition=world.apply(decision)
            planner.observe(before,decision,transition)
            if transition.events:
                self.assertEqual(planner.queue,[])
                self.assertNotIn('b',[g.name for g in before.goals])
                self.assertIn('b',[g.name for g in transition.state.goals])
                break
        else:
            self.fail('No observed event')


class MRTAProjectionTests(unittest.TestCase):
    def model(self, resources=()):
        return Model([Action('a',2,end_effects=(('a',True),),resources=resources),
                      Action('b',3,end_effects=(('b',True),),resources=resources)],[],
                     [Goal('a',(('a',True),),5),Goal('b',(('b',True),),6)],6)

    def test_independent_jobs_keep_durations_deadlines_resource_capacity(self):
        for resource,count in [((),2),(('robot',),1)]:
            converted=convert(self.model(resource),())
            self.assertEqual(len(converted['agents']),count)
            self.assertEqual([t['Te'] for t in converted['tasks'][1:]],[2,3])
            self.assertEqual([t['tmax'] for t in converted['tasks'][1:]],[5,6])
            self.assertTrue(all(not t['Fragmentability'] for t in converted['tasks']))

    def test_symbolic_precedence_cannot_be_dropped(self):
        model=self.model()
        model.actions['b']=replace(model.actions['b'],start=(('a',True),))
        projected,reasons=independent_jobs(model,())
        self.assertIsNone(projected)
        self.assertTrue(any('symbolic planning' in r for r in reasons))

    def test_mrta_temporal_projection_executes_python_without_external_runtime(self):
        class Args:
            seed=0
            search_time=1
        with patch('mrta_native.temporal_adapter.runner.main') as native:
            result=execute((self.model(),(),[],'mission','jobs'),Args())
        self.assertEqual(result['status'],'success')
        self.assertTrue(result['success'])
        self.assertEqual(result['time'],3)
        self.assertEqual(result['runtime'],'Python standard library')
        native.assert_not_called()


class SharedCLITests(unittest.TestCase):
    def run_cli(self,folder,*flags):
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'out.json'
            process=subprocess.run([sys.executable,str(CODE/'reference'/folder/'main.py'),*flags,'--output',str(output)],
                                   cwd=tmp,env=ENV,capture_output=True,text=True,timeout=30)
            return process,json.loads(output.read_text()) if output.exists() else None

    def test_all_seven_accept_identical_three_file_input_from_other_cwd(self):
        source=CODE/'data/paper/03_hosting_1'
        expected={role:hashlib.sha256((source/file).read_bytes()).hexdigest() for role,file in
                  [('domain','domain.pddl'),('problem','problem.pddl'),('config','config.json')]}
        for folder in ['01_TP_MCTS','02_HOPS','03_OnPlan','04_RAE_UPOM','05_MRTA','06_PDTS_IPDTS','07_Modular_Printers']:
            flags=['--check-input']
            for role,file in [('domain','domain.pddl'),('problem','problem.pddl'),('config','config.json')]:
                flags.extend(['--'+role,str(source/file)])
            with self.subTest(folder=folder):
                process,data=self.run_cli(folder,*flags)
                self.assertIn(process.returncode,(0,3),process.stderr)
                self.assertEqual(data['input_sha256'],expected)
                self.assertIsNone(data['success'])
                self.assertEqual(data['duration_model'],'fixed')

    def test_pdts_stochastic_input_is_unsupported_not_a_failed_plan(self):
        process,data=self.run_cli('06_PDTS_IPDTS','--scenario',str(CODE/'data/baselines/stochastic_retry.json'))
        self.assertEqual(process.returncode,3,process.stderr)
        self.assertEqual(data['status'],'unsupported')
        self.assertIsNone(data['success'])

    def test_comparison_keeps_pending_and_missing_dependencies_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            process=subprocess.run([sys.executable,str(CODE/'tools/compare_baselines.py'),
                '--check-input','--output-dir',tmp],cwd=tmp,env=ENV,capture_output=True,text=True,timeout=30)
            summary=json.loads((Path(tmp)/'summary.json').read_text())
        self.assertEqual(process.returncode,0,process.stderr)
        self.assertEqual(len(summary['runs']),7)
        self.assertTrue(all(r['input_sha256']==summary['input_sha256'] for r in summary['runs']))
        self.assertEqual(summary['status_counts'],{'input_validated':5,'unsupported':1,'unimplemented':1})

    def test_mixed_and_partial_input_flags_are_rejected(self):
        for flags in [('--domain',str(CODE/'data/domain.pddl')),
                      ('--instance','../00_changmin'),
                      ('--instance','.', '--scenario',str(CODE/'data/baselines/stochastic_retry.json'))]:
            process,data=self.run_cli('06_PDTS_IPDTS',*flags)
            self.assertEqual(process.returncode,2)
            self.assertIsNone(data)


if __name__=='__main__':
    unittest.main()
