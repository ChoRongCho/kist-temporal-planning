"""Source-derived timing examples and independent feasibility checks of the port."""
import copy
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from mrta_python import run
from mrta_python.api import assess, solve

DATA = PROJECT.parent.parent/'data/baselines/mrta'
ENV = dict(os.environ,PYTHONDONTWRITEBYTECODE='1')


def scenario(robots=1, capacity=100, duration=8, needed=1, fragment=False, relay=False, overhead=0):
    base = json.loads((DATA/'repair_delay.json').read_text())
    base['agents'] = [dict(copy.deepcopy(base['agents'][0]),name='robot_'+str(i+1),type=1,Ft=capacity)
                      for i in range(robots)]
    base['tasks'] = [dict(base['tasks'][0],Hr=[1],Te=2),
                     dict(base['tasks'][1],name='work',Hr=[1],Te=duration,N=needed,
                          Fragmentability=int(fragment),Relayability=int(relay),Fl=overhead,tmax=200)]
    return base


class PythonAllocatorTests(unittest.TestCase):
    def test_integer_valued_json_numbers_match_matlab_numeric_indices(self):
        data = scenario(robots=2,duration=4,needed=2)
        data['tasks'][1]['N'] = 2.0
        data['tasks'][1]['N_hardness'] = 1.0
        result = solve(data)
        self.assertTrue(result['success'],result)
        self.assertEqual(len(result['schedule']),2)

    def test_single_job_closed_form_times_and_input_immutability(self):
        data = scenario()
        before = copy.deepcopy(data)
        result = solve(data)
        self.assertTrue(result['success'],result)
        self.assertEqual(result['time'],8)
        self.assertEqual(result['schedule'][0]['start'],0)
        self.assertEqual(data,before)

    def test_source_v9_lexicographic_order(self):
        data = json.loads((DATA/'repair_delay.json').read_text())
        raw = run(data,seed=0)
        # First: 2-second collect has minimum increment. Then synchronized
        # 4-second coalition increases makespan by 4, versus inspect by 6.
        self.assertEqual(raw['allocation_order'],[3,4,2])
        self.assertEqual(assess(raw,data)['makespan'],14)
        self.assertTrue(assess(raw,data)['valid'])

    def test_colocated_independent_jobs_use_different_robots(self):
        data = scenario(robots=2,duration=2)
        data['tasks'].append(dict(data['tasks'][1],name='longer',Te=3))
        result = solve(data)
        self.assertTrue(result['success'],result)
        self.assertEqual(result['makespan'],3)
        self.assertEqual({s['robot'] for s in result['schedule']},{'robot_1','robot_2'})

    def test_hard_coalition_starts_and_ends_together(self):
        data = scenario(robots=3,duration=4,needed=2)
        result = solve(data)
        self.assertTrue(result['success'])
        self.assertEqual([(s['start'],s['end']) for s in result['schedule']],[(0,4),(0,4)])

    def test_initial_battery_consumption_forces_recharge(self):
        data = scenario(capacity=20,duration=5)
        data['agents'][0]['Ft_0'] = 18
        result = solve(data)
        self.assertTrue(result['success'],result)
        self.assertEqual([s['task'] for s in result['schedule']],['t_R','work'])
        self.assertEqual(result['time'],7)
        self.assertEqual(result['schedule'][-1]['battery_used'],5)

    def test_geometry_speed_and_safety_reserve(self):
        data = scenario(capacity=50,duration=5)
        data['agents'][0]['ts'] = 2
        data['tasks'][1]['wp'] = dict(x=3,y=4,z=0)
        result = solve(data)
        self.assertTrue(result['success'],result)
        self.assertEqual(result['schedule'][0]['travel'],2.5)
        self.assertEqual(result['native']['agents'][0]['Ft_saf'],2.5)
        self.assertEqual(result['time'],7.5)

    def test_fragment_overhead_and_recharge_timing(self):
        data = scenario(capacity=20,duration=40,fragment=True,overhead=10)
        result = solve(data)
        self.assertTrue(result['success'],result)
        self.assertEqual(result['native']['tasks'][1]['nf'],3)
        slots = [s for s in result['schedule'] if s['task']=='work']
        self.assertEqual(len(slots),3)
        self.assertTrue(all(math.isclose(s['duration'],40/3+4) for s in slots))
        self.assertAlmostEqual(result['makespan'],56)

    def test_relay_is_continuous_despite_individual_recharges(self):
        for needed in (1,2):
            with self.subTest(needed=needed):
                data = scenario(robots=3,capacity=20,duration=40,needed=needed,relay=True)
                result = solve(data)
                self.assertTrue(result['success'],result)
                self.assertAlmostEqual(result['makespan'],40)
                self.assertTrue(result['native']['relays'])
                work = [s for s in result['schedule'] if s['task']=='work']
                self.assertAlmostEqual(sum(s['duration'] for s in work),needed*40)

    def test_relay_holes_fail_even_without_reported_coordination_edges(self):
        data = scenario(robots=3,capacity=20,duration=40,relay=True)
        raw = run(data)
        raw['relays'] = []
        raw['agents'][0]['tfin_s'][-1] += 1
        checked = assess(raw,data)
        self.assertFalse(checked['valid'])
        self.assertTrue(any('discontinuous relay coverage' in x for x in checked['violations']))

    def test_deadline_violation_is_failure_even_if_allocator_returns(self):
        data = scenario(duration=8)
        data['tasks'][1]['tmax'] = 7
        result = solve(data)
        self.assertFalse(result['success'])
        self.assertTrue(any('deadline' in x for x in result['violations']))

    def test_insufficient_flight_capacity_is_not_claimed_solved(self):
        result = solve(scenario(capacity=10,duration=20))
        self.assertFalse(result['success'])
        self.assertEqual(result['status'],'plan_failed')
        self.assertIn('Heuristic could not construct',result['failure'])

    def test_source_strict_full_flight_boundary_is_preserved(self):
        result = solve(scenario(capacity=10,duration=10))
        self.assertFalse(result['success'])
        self.assertIn('Not enough compatible',result['failure'])

    def test_timeout_is_not_reported_as_infeasibility(self):
        result = solve(scenario(),seconds=1e-12)
        self.assertEqual(result['status'],'timeout')
        self.assertIsNone(result['success'])

    def test_all_four_exposed_variants_are_reproducible_and_feasible(self):
        data = json.loads((DATA/'repair_delay.json').read_text())
        for version in (4,6,9,12):
            with self.subTest(version=version):
                first,second = run(data,version=version,seed=17),run(data,version=version,seed=17)
                self.assertEqual(first['agents'],second['agents'])
                self.assertEqual(first['allocation_order'],second['allocation_order'])
                self.assertTrue(assess(first,data)['valid'])

    def test_type_requirements_and_coordination_under_varied_geometry(self):
        rng = random.Random(113)
        for _ in range(12):
            data = scenario(robots=4,capacity=10000,duration=4)
            for i,a in enumerate(data['agents']):
                a['type'] = 1+i%2
                a['P0'] = dict(x=rng.randrange(5),y=rng.randrange(5),z=0)
            data['tasks'][0]['Hr'] = [1,2]
            for i in range(4):
                task = copy.deepcopy(data['tasks'][1])
                task.update(name='work'+str(i),Hr=([1,2] if i%2 else [1]),
                            Te=rng.randrange(1,8),N=1+i%2,tmax=1000,
                            wp=dict(x=rng.randrange(5),y=rng.randrange(5),z=0))
                if i == 0:
                    data['tasks'][1] = task
                else:
                    data['tasks'].append(task)
            for version in (4,6,9,12):
                result = solve(data,version=version,seed=3)
                self.assertTrue(result['success'],(version,result))


class PythonRepairTests(unittest.TestCase):
    def test_queue_reordering_keeps_completion_anchors_and_coordination_indices(self):
        data = json.loads((DATA/'repair_delay.json').read_text())
        data['tasks'] = [data['tasks'][0],dict(data['tasks'][1],name='long',Te=4),
                         dict(data['tasks'][1],name='short',Te=2),dict(data['tasks'][3],Te=5)]
        result = solve(data,delays=[[1,1,1]])
        self.assertTrue(result['success'],result)
        self.assertEqual(result['native']['agents'][0]['queue'],[0,3,4,2])
        coalition = [s for s in result['schedule'] if s['task']=='cooperative_job']
        self.assertEqual([(s['start'],s['end']) for s in coalition],[(7,12),(7,12)])
        self.assertTrue(all(d >= 0 for a in result['native']['agents'] for d in a['delay_s']))

    def test_single_job_delay_closed_form(self):
        result = solve(scenario(),delays=[[2,1,1]])
        self.assertTrue(result['success'],result)
        self.assertEqual(result['time'],10)
        self.assertTrue(result['repairs'][0]['repaired'])

    def test_delay_propagates_across_coalition(self):
        data = scenario(robots=2,duration=4,needed=2)
        result = solve(data,delays=[[2,1,1]])
        self.assertTrue(result['success'],result)
        self.assertEqual([(s['start'],s['end']) for s in result['schedule']],[(2,6),(2,6)])

    def test_relay_delay_keeps_continuous_coverage(self):
        data = scenario(robots=3,capacity=20,duration=40,needed=2,relay=True)
        result = solve(data,delays=[[2,1,1]])
        self.assertTrue(result['success'],result)
        self.assertAlmostEqual(result['time'],42)

    def test_repair_failure_can_trigger_v13_reallocation(self):
        data = scenario(robots=3,capacity=100,duration=8)
        data['agents'][0]['Ft'] = 20
        data['tasks'].append(dict(data['tasks'][1],name='second'))
        result = solve(data,delays=[[30,1,1]],replan_on_failure=True)
        self.assertTrue(result['success'],result)
        self.assertFalse(result['repairs'][0]['repaired'])
        self.assertTrue(result['repairs'][0]['replanned'])
        self.assertEqual(result['time'],46)
        self.assertEqual(result['native']['agents'][0]['queue'],[0])

    def test_failed_repair_is_not_counted_as_success(self):
        data = scenario(capacity=20,duration=8)
        result = solve(data,delays=[[30,1,1]])
        self.assertFalse(result['success'])
        self.assertFalse(result['repairs'][0]['repaired'])


class PythonCLITests(unittest.TestCase):
    def test_native_json_cli_runs_without_matlab_docker_or_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'result.json'
            completed = subprocess.run([sys.executable,str(PROJECT/'main.py'),'--native',
                '--repair-delay','2','1','1','--output',str(output)],cwd=tmp,
                env=dict(ENV,PATH=''),capture_output=True,text=True,timeout=10)
            result = json.loads(output.read_text())
        self.assertEqual(completed.returncode,0,completed.stderr)
        self.assertTrue(result['success'])
        self.assertEqual(result['runtime'],'Python standard library')
        self.assertEqual(result['time'],16)

    def test_common_pddl_cli_uses_python_and_identical_source_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'result.json'
            completed = subprocess.run([sys.executable,str(PROJECT/'main.py'),
                '--instance','baselines/common_independent','--output',str(output)],cwd=tmp,
                env=dict(ENV,PATH=''),capture_output=True,text=True,timeout=10)
            result = json.loads(output.read_text())
        self.assertEqual(completed.returncode,0,completed.stderr)
        self.assertTrue(result['common_model_verified'])
        self.assertEqual(result['time'],3)
        self.assertEqual(set(result['input_sha256']),{'domain','problem','config'})


if __name__ == '__main__':
    unittest.main()
