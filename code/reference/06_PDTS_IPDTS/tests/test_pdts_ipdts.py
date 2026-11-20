"""Behavioral checks of the Python reconstruction, including actual CLI runs."""
import copy
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from pdts_ipdts.model import Automaton,Configuration,load_problem
from pdts_ipdts.search import Infeasible,pdts,ipdts,request_response,verify_plan
from pdts_ipdts.simulation import run,validate_events,verify_temporary

DATA=PROJECT.parent.parent/'data'/'baselines'/'pdts_ipdts'


def scenario(name='nominal'):
    return json.loads((DATA/(name+'.json')).read_text())


class AllocationTests(unittest.TestCase):
    def setUp(self):
        self.problem=load_problem(scenario())

    def test_request_response_selects_by_arrival_not_distance(self):
        task=self.problem.task('ap1')
        cfg=Configuration(((0,2),(0,4),(0,2),(0,4)),(10,0,0,0))
        selected,new=request_response(self.problem,cfg,task)
        self.assertEqual(selected,(1,2))
        self.assertEqual(new.ready,(10,10,10,0))
        self.assertEqual(new.positions[0],cfg.positions[0])

    def test_unselected_robot_hypothetical_travel_does_not_delay_task(self):
        task=self.problem.task('ap1')
        cfg=Configuration(((0,2),(1000,0),(0,2),(1000,1)),(0,0,0,0))
        selected,new=request_response(self.problem,cfg,task)
        self.assertEqual(selected,(0,2))
        self.assertEqual(new.ready,(0,0,0,0))
        self.assertEqual(new.positions[1],cfg.positions[1])

    def test_types_and_coalition_counts(self):
        task=replace(self.problem.task('ap2'),requirements=(('A',2),('B',1)))
        selected,_=request_response(self.problem,self.problem.initial_configuration(),task)
        kinds=[self.problem.robots[i].kind for i in selected]
        self.assertEqual(kinds.count('A'),2)
        self.assertEqual(kinds.count('B'),1)

    def test_failed_robot_is_excluded(self):
        problem=replace(self.problem,robots=tuple(replace(r,active=False) if r.name=='r1' else r for r in self.problem.robots))
        selected,_=request_response(problem,problem.initial_configuration(),problem.task('ap1'))
        self.assertNotIn(0,selected)

    def test_insufficient_type_is_infeasible(self):
        task=replace(self.problem.task('ap1'),requirements=(('A',3),))
        with self.assertRaises(Infeasible):
            request_response(self.problem,self.problem.initial_configuration(),task)


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.data=scenario()
        self.problem=load_problem(self.data)

    def test_pdts_prefix_transition_and_accepting_suffix(self):
        result=pdts(self.problem)
        self.assertEqual(result.status,'success')
        self.assertTrue(verify_plan(self.problem,result.plan))
        self.assertEqual([s.proposition for s in result.plan.suffix],['ap1','ap2','ap3'])
        self.assertEqual(result.plan.suffix[0].before,result.plan.suffix[-1].after)

    def test_replanning_from_accepting_state(self):
        result=pdts(self.problem,state='s3',phase='tra')
        self.assertEqual(result.status,'success')
        self.assertFalse(result.plan.prefix)
        self.assertTrue(verify_plan(self.problem,result.plan))

    def test_certificate_rejects_a_broken_suffix(self):
        plan=pdts(self.problem).plan
        broken=replace(plan,suffix=plan.suffix[:-1])
        self.assertFalse(verify_plan(self.problem,broken))

    def test_certificate_rejects_an_incomplete_coalition(self):
        plan=pdts(self.problem).plan
        bad=replace(plan.prefix[0],selected=(plan.prefix[0].selected[0],))
        self.assertFalse(verify_plan(self.problem,replace(plan,prefix=(bad,)+plan.prefix[1:])))

    def test_accepting_self_loop_is_a_valid_nonempty_cycle(self):
        auto=Automaton.from_dict({'kind':'buchi','states':['a'],'initial':['a'],'accepting':['a'],
             'alphabet':['ap1'],'transitions':[{'from':'a','to':'a','on':['ap1']}]},'buchi')
        result=pdts(replace(self.problem,global_automaton=auto))
        self.assertEqual(result.status,'success')
        self.assertEqual(len(result.plan.suffix),1)

    def test_accepting_dead_end_does_not_certify_infinite_task(self):
        auto=replace(self.problem.global_automaton,edges=self.problem.global_automaton.edges[:-1])
        self.assertEqual(pdts(replace(self.problem,global_automaton=auto)).status,'no_plan')

    def test_all_nondeterministic_initial_states_are_considered(self):
        auto=replace(self.problem.global_automaton,states=('dead',)+self.problem.global_automaton.states,
                     initial=('dead','s0'))
        result=pdts(replace(self.problem,global_automaton=auto))
        self.assertEqual(result.status,'success')
        self.assertEqual(result.plan.start_state,'s0')

    def test_limit_is_not_reported_as_unsatisfiability(self):
        result=pdts(self.problem,max_nodes=1)
        self.assertEqual(result.status,'search_limit')
        self.assertEqual(result.statistics['limit'],'max_nodes')

    def test_impossible_inventory_returns_no_plan(self):
        problem=replace(self.problem,robots=tuple(replace(r,active=False) if r.kind=='B' else r for r in self.problem.robots))
        self.assertEqual(pdts(problem).status,'no_plan')

    def test_ipdts_inserts_global_only_tasks_when_local_conflicts(self):
        local=Automaton.from_dict(scenario('coupled_request')['events'][0]['automaton'],'nfa')
        result=ipdts(self.problem,local,state='s1')
        self.assertEqual(result.status,'success')
        self.assertTrue(any(s.proposition=='ap2' for s in result.temporary))
        self.assertGreater(result.statistics['conflict_expansions'],0)
        self.assertTrue(verify_temporary(self.problem,local,result.temporary,'s1'))
        self.assertTrue(verify_plan(self.problem,result.plan))
        for s in result.temporary:
            if s.proposition=='ap4':
                self.assertEqual(s.before,s.after)

    def test_incompatible_temporary_request_returns_no_plan(self):
        local=Automaton.from_dict({'kind':'nfa','states':['l0','l1'],'initial':['l0'],
            'accepting':['l1'],'alphabet':['ap1','ap3'],'transitions':[{'from':'l0','to':'l1','on':['ap3']}]},'nfa')
        self.assertEqual(ipdts(self.problem,local,state='s0').status,'no_plan')

    def test_ipdts_respects_shared_node_limit(self):
        local=Automaton.from_dict(scenario('coupled_request')['events'][0]['automaton'],'nfa')
        result=ipdts(self.problem,local,max_nodes=1)
        self.assertEqual(result.status,'search_limit')


class ExecutionTests(unittest.TestCase):
    def test_coupled_request_completes_and_global_cycle_remains(self):
        data=scenario('coupled_request')
        result=run(load_problem(data),data)
        self.assertTrue(result['success'])
        self.assertIsNotNone(result['local_requests'][0]['completed_after_steps'])
        self.assertTrue(result['plans'][-1]['accepting_cycle_verified'])

    def test_observed_failure_removes_robot_from_future_dispatches(self):
        data=scenario('robot_failure')
        result=run(load_problem(data),data)
        self.assertTrue(result['success'])
        self.assertTrue(all('r1' not in s['robots'] for s in result['trace'][1:]))

    def test_changed_requirement_is_used_in_future_allocations(self):
        data=scenario('requirement_change')
        result=run(load_problem(data),data)
        self.assertTrue(result['success'])
        for step in result['trace'][1:]:
            if step['task']=='ap2':
                self.assertIn('r1',step['robots'])
                self.assertIn('r2',step['robots'])
                self.assertEqual(len(step['robots']),3)

    def test_blocked_mandatory_region_fails_honestly(self):
        data=scenario('blocked_region')
        result=run(load_problem(data),data)
        self.assertFalse(result['success'])
        self.assertEqual(result['status'],'no_plan')
        self.assertEqual([s['task'] for s in result['trace']],['ap1'])

    def test_future_event_does_not_change_initial_plan(self):
        one=scenario('coupled_request')
        two=copy.deepcopy(one)
        two['events']=[]
        first=run(load_problem(one),one)['plans'][0]
        second=run(load_problem(two),two)['plans'][0]
        for phase in ['prefix','transition','suffix']:
            self.assertEqual(first[phase],second[phase])

    def test_event_beyond_horizon_cannot_be_silently_skipped(self):
        data=scenario('coupled_request')
        data['events'][0]['after_steps']=data['execution_steps']
        with self.assertRaises(ValueError):
            validate_events(data,load_problem(data))

    def test_pending_request_at_short_horizon_is_failure(self):
        data=scenario('coupled_request')
        data['execution_steps']=2
        result=run(load_problem(data),data)
        self.assertEqual(result['status'],'local_request_incomplete_at_horizon')
        self.assertFalse(result['success'])


class InputAndCLITests(unittest.TestCase):
    def test_pddl_scenario_is_rejected(self):
        with self.assertRaises(ValueError):
            load_problem({'format':'temporal-baseline-1'})

    def test_unknown_durative_semantics_are_not_ignored(self):
        data=scenario()
        data['tasks'][0]['duration']=10
        with self.assertRaisesRegex(ValueError,'Unknown task fields'):
            load_problem(data)

    def test_unknown_automaton_transition_is_rejected(self):
        data=scenario()
        data['global']['transitions'][0]['to']='missing'
        with self.assertRaises(ValueError):
            load_problem(data)

    def test_cli_executes_without_matlab_or_docker_from_other_cwd(self):
        with tempfile.TemporaryDirectory() as temp:
            output=Path(temp)/'result.json'
            result=subprocess.run([sys.executable,str(PROJECT/'main.py'),'--native','--output',str(output)],
                                  cwd=temp,capture_output=True,text=True,timeout=10)
            report=json.loads(output.read_text())
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue(report['success'])
        self.assertFalse(report['common_pddl_adapter'])
        self.assertIn('Paper-based Python',report['implementation'])


if __name__=='__main__':
    unittest.main()
