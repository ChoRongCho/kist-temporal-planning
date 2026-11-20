"""Semantic and algorithm tests; all planners face the same observable model."""
import copy
from dataclasses import replace
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

CODE = Path(__file__).resolve().parents[1]
for folder in ['00_changmin', '02_HOPS', '03_OnPlan', '04_RAE_UPOM']:
    sys.path.insert(0, str(CODE / 'reference' / folder))
from baseline_runtime.input import build, load_bundle, load_scenario, read_json
from baseline_runtime.model import Action, Case, Cleanup, Decision, Event, Goal, Group, Model, Outcome, State, World
from baseline_runtime.paths import DATA_ROOT, bundle_paths
from hops import HOPSPlanner
from onplan import OnPlanPlanner
from rae_upom import RAEUPOMPlanner

DATA = CODE / 'data/baselines'
CLASSES = [HOPSPlanner, OnPlanPlanner, RAEUPOMPlanner]


def episode(cls, filename, iterations=1000):
    model, events, methods, task, _ = load_scenario(DATA / filename)
    planner = cls(model, seed=104729, search_time=5, iterations=iterations, depth=60,
                  methods=methods, root_task=task, epsilon=0)
    world = World(model, events, seed=0)
    trace = []
    for _ in range(100):
        if model.terminal(world.state):
            break
        before = world.state
        choice = planner.choose(before)
        result = world.apply(choice)
        planner.observe(before, choice, result)
        trace.append((choice, result.state))
    return model, planner, world, trace


class TemporalSemanticsTests(unittest.TestCase):
    def test_cleanup_precondition_cost_cancellation_and_full_restart(self):
        model, events, _, _, _ = load_scenario(DATA / 'interrupt_restart.json')
        world = World(model)
        world.apply(Decision('start', 'cook'))
        self.assertNotIn(Decision('interrupt', 'cook'), model.legal(world.state))
        world.apply(Decision('wait'))
        world.apply(Decision('wait'))
        world.apply(Decision('start', 'place_knife'))
        world.apply(Decision('interrupt', 'cook'))
        self.assertEqual(world.state.running[0].phase, 'cleanup')
        self.assertNotIn(Decision('start', 'serve'), model.legal(world.state))
        world.apply(Decision('wait'))
        self.assertEqual(world.state.time, 3)
        self.assertNotIn('meal', world.state.facts)
        self.assertNotIn('heat_on', world.state.facts)
        world.apply(Decision('start', 'cook'))
        self.assertEqual(world.state.running[0].due, 11)  # eight new seconds, no saved progress
        world.state = model.advance(world.state, 8, random.Random(0)).state
        self.assertNotIn('meal', world.state.facts)  # discarded original end at t=8
        world.state = model.advance(world.state, 11, random.Random(0)).state
        self.assertIn('meal', world.state.facts)

    def test_interrupted_start_effects_are_not_rolled_back(self):
        a = Action('work', 4, start_effects=(('spent', True),), end_effects=(('done', True),),
                   cleanup=Cleanup(duration=1))
        m = Model([a], [], [Goal('done', (('done', True),), 9)], 9)
        w = World(m);w.apply(Decision('start', 'work'));w.apply(Decision('interrupt', 'work'))
        w.apply(Decision('wait'))
        self.assertIn('spent', w.state.facts)
        self.assertNotIn('done', w.state.facts)

    def test_event_interrupts_wait_without_being_in_rollouts(self):
        m = Model([], [], [Goal('future', (('g', True),), 9)], 9, tick=5, finish_at_deadline=True)
        event = Event(2, 'surprise', (('observed', True),), (Goal('new', (('n', True),), 7),))
        w = World(m, [event])
        prediction = m.step(w.state, Decision('wait'), random.Random(0)).state
        self.assertEqual(prediction.time, 5)
        self.assertNotIn('observed', prediction.facts)
        actual = w.apply(Decision('wait'))
        self.assertEqual(actual.state.time, 2)
        self.assertIn('observed', actual.state.facts)
        self.assertEqual(actual.events, ('surprise',))
        self.assertEqual([g.name for g in actual.state.goals], ['future', 'new'])

    def test_due_end_effects_at_deadline_are_checked_as_a_batch(self):
        actions = [Action('a', 2, end_effects=(('a', True),)), Action('b', 2, end_effects=(('b', True),))]
        m = Model(actions, [], [Goal('both', (('a', True), ('b', True)), 2)], 2)
        w = World(m);w.apply(Decision('start', 'a'));w.apply(Decision('start', 'b'))
        w.state = m.advance(w.state, 2, random.Random(0)).state
        self.assertTrue(m.success(w.state), w.state)

    def test_advance_cannot_skip_an_earlier_goal_deadline(self):
        m = Model([Action('late', 4, end_effects=(('g', True),))], [],
                  [Goal('g', (('g', True),), 2)], 8)
        w = World(m);w.apply(Decision('start', 'late'))
        s = m.advance(w.state, 6, random.Random(0)).state
        self.assertEqual(s.time, 2)
        self.assertEqual(s.failure, 'goal_deadline:g')

    def test_invariant_violation_is_irreversible_failure(self):
        a = Action('work', 4, overall=(('safe', True),))
        m = Model([a], ['safe'], [Goal('g', (('g', True),), 8)], 8)
        w = World(m, [Event(1, 'unsafe', (('safe', False),))])
        w.apply(Decision('start', 'work'));w.apply(Decision('wait'))
        self.assertEqual(w.state.failure, 'invariant_violation:work')
        self.assertEqual(m.legal(w.state), [])

    def test_planning_does_not_consume_execution_randomness(self):
        m, events, methods, task, _ = load_scenario(DATA / 'stochastic_retry.json')
        a, b = World(m, seed=123), World(m, seed=123)
        for cls in CLASSES:
            p = cls(m, seed=3, search_time=2, iterations=40, depth=20, methods=methods, root_task=task)
            p.choose(a.state)
        for w in (a, b):
            w.apply(Decision('start', 'work'));w.apply(Decision('wait'));w.apply(Decision('wait'))
        self.assertEqual(a.state, b.state)


class AlgorithmTests(unittest.TestCase):
    def test_three_algorithms_solve_cleanup_restart_scenario(self):
        for cls in CLASSES:
            with self.subTest(cls=cls):
                model, planner, world, trace = episode(cls, 'interrupt_restart.json')
                self.assertTrue(model.success(world.state), (cls, trace))
                self.assertTrue(any(c == Decision('interrupt', 'cook') for c, _ in trace))
                self.assertEqual(world.state.time, 14)

    def test_continue_can_beat_interruption(self):
        # RAE selects between two explicit operational methods by UPOM rollouts.
        model, planner, world, trace = episode(RAEUPOMPlanner, 'continue_better.json')
        self.assertTrue(model.success(world.state), trace)
        self.assertFalse(any(c.kind == 'interrupt' for c, _ in trace))

    def test_all_planners_can_overlap_durative_actions(self):
        model = Model([Action('a', 4, end_effects=(('a', True),)),
                       Action('b', 4, end_effects=(('b', True),))], [],
                      [Goal('both', (('a', True), ('b', True)), 4)], 4)
        methods = [{'name':'parallel','task':'mission','body':[
            {'start':'a'}, {'start':'b'}, {'wait_for':'a'}, {'wait_for':'b'},
            {'check':['a','b']}]}]
        for cls in CLASSES:
            with self.subTest(cls=cls):
                planner = cls(model, seed=2, search_time=5, iterations=1000, depth=30, methods=methods)
                world = World(model)
                for _ in range(20):
                    if model.terminal(world.state):break
                    before=world.state;decision=planner.choose(before)
                    result=world.apply(decision);planner.observe(before,decision,result)
                self.assertTrue(model.success(world.state), world.state)
                self.assertEqual(world.state.time,4)

    def test_hops_updates_outcome_map_and_invalidates_predicted_suffix(self):
        m, events, _, _, _ = load_scenario(DATA / 'stochastic_retry.json')
        p = HOPSPlanner(m, seed=0, iterations=100, search_time=2, epsilon=0)
        w = World(m, seed=0)  # first Bernoulli .844 -> failure (p_success=.8)
        c = p.choose(w.state);self.assertEqual(c, Decision('start', 'work'))
        before = w.state;r=w.apply(c);p.observe(before,c,r)
        while w.state.running:
            c=p.choose(w.state);before=w.state;r=w.apply(c);p.observe(before,c,r)
        key=('work','end',0,0)
        self.assertEqual(p.counts[key], [0,1])
        self.assertEqual(p.probabilities(key,2), [1/3,2/3])
        self.assertEqual(p.queue, [])

    def test_onplan_uses_chance_successors_and_iteration_budget(self):
        m, _, _, _, _=load_scenario(DATA/'stochastic_retry.json')
        p=OnPlanPlanner(m,seed=4,iterations=80,search_time=5,depth=12)
        self.assertIn(p.choose(m.initial),m.legal(m.initial))
        self.assertEqual(p.root.visits,80)
        self.assertEqual(p.stats['iterations'],80)
        self.assertTrue(any(edge.outcomes for edge in p.root.edges.values()))

    def test_rae_runs_nested_methods_and_preserves_actor_program(self):
        model, p, world, trace = episode(RAEUPOMPlanner,'interrupt_restart.json')
        self.assertTrue(model.success(world.state))
        self.assertTrue(any(c == Decision('start','place_knife') for c,_ in trace))
        self.assertTrue(p.table is not None)


class InputAndCLITests(unittest.TestCase):
    def test_shared_data_selector_and_invalid_combinations(self):
        self.assertEqual(DATA_ROOT, CODE / 'data')
        expected = tuple(CODE / 'data/paper/03_hosting_1' / name
                         for name in ('domain.pddl', 'problem.pddl', 'config.json'))
        self.assertEqual(bundle_paths(), expected)
        self.assertEqual(bundle_paths(instance='paper/03_hosting_1'), expected)
        for options in [{'instance': '../00_changmin'}, {'domain': expected[0]},
                        {'instance': 'paper/03_hosting_1', 'domain': expected[0]}]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                bundle_paths(**options)

    def test_three_cli_defaults_read_identical_shared_files(self):
        import hashlib
        expected = {role: hashlib.sha256(path.read_bytes()).hexdigest()
                    for role, path in zip(('domain', 'problem', 'config'), bundle_paths())}
        with tempfile.TemporaryDirectory() as tmp:
            for folder in ['02_HOPS', '03_OnPlan', '04_RAE_UPOM']:
                output = Path(tmp) / (folder + '.json')
                result = subprocess.run([sys.executable, str(CODE/'reference'/folder/'main.py'),
                    '--iterations', '20', '--search-time', '.05', '--depth', '30',
                    '--output', str(output)], cwd=tmp, capture_output=True, text=True, timeout=30)
                self.assertIn(result.returncode, (0, 1), result.stderr)
                self.assertEqual(json.loads(output.read_text())['input_sha256'], expected)

    def test_all_25_existing_pddl_bundles_load(self):
        for cfg in sorted((CODE/'data/paper').glob('*/config.json')):
            with self.subTest(path=cfg.parent.name):
                m, events, _, _, _=load_bundle(cfg.parent/'domain.pddl',cfg.parent/'problem.pddl',cfg)
                self.assertTrue(m.actions)
                self.assertFalse(events)
                self.assertFalse(m.initial.failure)

    def test_invalid_probabilities_and_future_goal_names_rejected(self):
        spec=read_json(DATA/'stochastic_retry.json')
        spec['actions'][0]['probabilistic_effects']['end'][0]['cases'][0]['outcomes'][0]['probability']=2
        with self.assertRaises(ValueError):build(spec)
        spec=read_json(DATA/'interrupt_restart.json')
        spec['events'][0]['goals'][0]['name']='meal'
        with self.assertRaises(ValueError):build(spec)

    def test_each_standalone_cli_from_another_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            for folder in ['02_HOPS','03_OnPlan','04_RAE_UPOM']:
                output=Path(tmp)/(folder+'.json')
                p=subprocess.run([sys.executable,str(CODE/'reference'/folder/'main.py'),
                    '--scenario',str(DATA/'stochastic_retry.json'),'--iterations','100',
                    '--search-time','2','--depth','30','--output',str(output)],
                    cwd=tmp,capture_output=True,text=True,timeout=30)
                self.assertEqual(p.returncode,0,(folder,p.stderr,p.stdout))
                result=json.loads(output.read_text())
                self.assertTrue(result['success'])
                self.assertTrue(result['trace'])

if __name__=='__main__':unittest.main()
