"""Compare the same physical prefix in the offline and probability-one MDP encodings."""
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import yaml

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from tp_mcts_cpp.finite_input import FiniteInput
from tp_mcts_cpp.bundle_adapter import Bundle
from tp_mcts_cpp.paper_fo_input import read_native_model, source_paths
from tp_mcts_cpp.pddl_replay import PddlReplay
from tp_mcts_cpp import pddl_replay
from tp_mcts_cpp.leaf_evaluation import install
from tp_mcts_cpp.online_runner import NativeOnline
from tp_mcts_cpp.pddl_adapter import UnsupportedModel
from tp_mcts_cpp.yaml_compiler import YamlInput
import test_pddl_reference_heuristics as reference


def certain_inputs(directory, domain, action, instance='p1'):
    benchmark = BASE.parents[1] / 'benchmark'
    offline = benchmark / '01_offline' / domain
    mdp = benchmark / '02_mdp' / domain
    definition = yaml.safe_load((mdp / 'domain.yaml').read_text())
    for schema in definition['actions'].values():
        if 'transition' in schema:
            outcomes = schema['transition']['outcomes']
            success = max(outcomes, key=lambda o: o['probability'])
            for outcome in outcomes:
                outcome['probability'] = int(outcome is success)
    domain_yaml = directory / (domain + '.yaml')
    domain_yaml.write_text(yaml.safe_dump(definition, sort_keys=False))
    deterministic = FiniteInput(offline / 'domain.pddl', offline / 'instance' / (instance + '.pddl'))
    deterministic.compile()
    mdp_input = YamlInput(domain_yaml, mdp / 'instance' / (instance + '.yaml'))
    for i, snap in enumerate(deterministic.actions):
        if snap.name.startswith('start_'):
            variant = deterministic.by_name[snap.name[6:]]
            if not variant.calendar:
                physical = deterministic.physical.actions[variant.original]
                if ' '.join((physical.schema, *physical.arguments)) == action:
                    break
    else:
        raise AssertionError(action)
    j = next(i for i, m in enumerate(mdp_input.metadata)
             if m.get('stage') == 'start' and m.get('action') == action)
    return (deterministic, i), (mdp_input, j)


def at_endpoints(model, start, heuristic):
    with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
        def request(cmd):
            return native.request(cmd + '\n', time.monotonic() + 15)
        pair = request('LEAF_MODEL')['actions'][start]
        if heuristic == 'ptrpg':
            request('HEURISTIC ptrpg')
        else:
            install(native, heuristic, model)
        values = [request('EVALUATE')]
        for endpoint, at in ((start, 1), (pair[1], 1 + Fraction(pair[3]))):
            request(f'APPLY {endpoint} 1 {at}')
            values.append(request('EVALUATE'))
        return values


class DeterministicLeafParity(unittest.TestCase):
    domains = (
        ('03_barman', 'grasp left jigger1', [24, 23, 24], [26, 24, 26]),
        ('04_cafe', 'pick-spoon right spoon1', [17, 17, 17], [34, 34, 34]),
    )

    def test_actual_benchmarks_at_root_start_and_end(self):
        metrics = ['temporal_landmark', 'sapa_maxspan', 'sapa_sumduration', 'lpg_time_threats',
                   'variant:sapa_goal_time_sum']
        if reference.OPTIC.is_file():
            metrics.extend(('optic', 'variant:optic_length_control', 'variant:optic_length_x_lpg_threats'))
        if reference.TRH.is_file() and reference.COLIN.is_file():
            metrics.append('til_relaxed')
            if reference.OPTIC.is_file():
                metrics.append('variant:optic_length_x_til_relaxed')
        with tempfile.TemporaryDirectory() as temp:
            for domain, action, expected_optic, expected_duration in self.domains:
                inputs = certain_inputs(Path(temp), domain, action)
                for metric in metrics:
                    with self.subTest(domain=domain, metric=metric):
                        pddl, mdp = [at_endpoints(model, start, metric) for model, start in inputs]
                        for left, right in zip(pddl, mdp):
                            self.assertIsNotNone(left['raw'])
                            self.assertAlmostEqual(left['raw'], right['raw'], places=10)
                            self.assertAlmostEqual(left['score'], right['score'], places=12)
                            self.assertAlmostEqual(right['score'], 1/(1+right['raw']), places=12)
                        if metric == 'optic':
                            self.assertEqual([v['raw'] for v in mdp], expected_optic)
                        if metric == 'sapa_sumduration':
                            self.assertEqual([v['raw'] for v in mdp], expected_duration)
                missing_deadline = ['ptrpg', 'sapa_min_slack']
                if reference.OPTIC.is_file():
                    missing_deadline.append('variant:optic_length_x_sapa_slack')
                for metric in missing_deadline:
                    for model, start in inputs:
                        with self.subTest(domain=domain, metric=metric, model=type(model).__name__):
                            with self.assertRaisesRegex(UnsupportedModel, 'finite.*deadline'):
                                at_endpoints(model, start, metric)
                if reference.OPTIC.is_file():
                    for instance, expected in zip(('p2', 'p3'), (37, 45) if domain == '03_barman' else (23, 27)):
                        for model, _ in certain_inputs(Path(temp), domain, action, instance):
                            with self.subTest(domain=domain, instance=instance, model=type(model).__name__):
                                with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
                                    install(native, 'optic', model)
                                    result = native.request('EVALUATE\n', time.monotonic()+15)
                                self.assertEqual(result['raw'], expected)

    @unittest.skipUnless(reference.OPTIC.is_file(), 'requires author OPTIC build')
    def test_certain_failure_is_not_replaced_with_the_nominal_pddl_effect(self):
        from tp_mcts_cpp.vendor_model.model.effect import ProbabilisticEffect
        with tempfile.TemporaryDirectory() as temp:
            domain, instance = Path(temp)/'domain.pddl', Path(temp)/'p.pddl'
            domain.write_text(reference.COUNTING)
            instance.write_text('(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))')
            model = FiniteInput(domain, instance)
            model.compile()
            start = next(a for a in model.actions if a.name.startswith('start_'))
            done = model.fluents[('done',)]()
            start.add_effects.remove(done)
            start.probabilistic_effects.append(ProbabilisticEffect(
                [done], lambda state, arguments: {1.: {}, 0.: {done: True}}))
            with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
                install(native, 'optic', model)
                value = native.request('EVALUATE\n', time.monotonic()+10)
                self.assertIsNone(value['raw'])
                self.assertEqual(value['score'], 0)
                self.assertEqual(value['reference_input'], 'grounded_scenario')

    def test_sapa_native_deterministic_evaluator_and_leaf_evaluator(self):
        domain = reference.COUNTING.replace('(at start (done))', '(at end (done))')
        problem = '(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))'
        with tempfile.TemporaryDirectory() as temp:
            d, p = Path(temp)/'domain.pddl', Path(temp)/'p.pddl'
            d.write_text(domain)
            p.write_text(problem)
            model = FiniteInput(d, p, reference_horizon=200)
            model.compile()
            facts = model.sapa_pddl_facts()
            start = next(i for i, a in enumerate(model.actions) if a.name.startswith('start_'))
            for metric, expected in (('sapa_maxspan', [5, 5, 0]), ('sapa_sumduration', [5, 0, 0]),
                                     ('sapa_min_slack', [195, 194, 194])):
                with self.subTest(metric=metric):
                    with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
                        def request(cmd):
                            return native.request(cmd + '\n', time.monotonic()+10)
                        end = request('LEAF_MODEL')['actions'][start][1]
                        request(f'SAPA_PDDL {metric} {len(facts)} ' + ' '.join(map(str, facts)))
                        original = [request('EVALUATE')]
                        for action, at in ((start, 1), (end, 6)):
                            request(f'APPLY {action} 1 {at}')
                            original.append(request('EVALUATE'))
                    sampled = at_endpoints(model, start, metric)
                    self.assertEqual([x['raw'] for x in original], expected)
                    self.assertEqual([x['raw'] for x in sampled], expected)
                    self.assertEqual([x['score'] for x in sampled], [x['score'] for x in original])

    def test_nominal_paper_benchmarks_against_existing_offline_instances(self):
        benchmarks = BASE.parents[1] / 'benchmark'
        engines = [(h, binary, sub) for h, binary, sub in (
            ('optic', reference.OPTIC, None), ('til_relaxed', reference.TRH, reference.COLIN))
            if binary.is_file() and (sub is None or sub.is_file())]
        if not engines:
            self.skipTest('requires a reference evaluator')
        for domain, optic, til in (('05_machine_shop', 32, .001), ('06_prob_match_cellar', 6, None)):
            offline = benchmarks / '01_offline' / domain
            paths = source_paths(benchmarks / '02_mdp' / domain, 'p1')
            info, payload, _ = read_native_model(paths, .95)
            source = Bundle(*paths)
            source.snap_labels = info['actions']
            for metric, binary, sub in engines:
                with self.subTest(domain=domain, metric=metric):
                    with PddlReplay(binary, offline/'domain.pddl', offline/'instance/p1.pddl',
                                    None, subplanner=sub) as evaluator:
                        evaluator._plan.write_text('')
                        author = evaluator.invoke([], time.monotonic()+15, None)
                    self.assertEqual(author, optic if metric == 'optic' else til)
                    model = SimpleNamespace(serialize=lambda: payload)
                    with NativeOnline(model, server='--server', protocol='TPMCTS_PROCESS1') as native:
                        install(native, metric, source)
                        # Match the offline export policy per source guard. Leave the real benchmark untouched.
                        for action in native.paper_leaf.task.actions:
                            for group in action[10]:
                                for _, _, outcomes in group:
                                    most_likely = max(range(len(outcomes)), key=lambda k: outcomes[k][0])
                                    for k, outcome in enumerate(outcomes):
                                        outcome[0] = int(k == most_likely)
                        result = native.request('EVALUATE\n', time.monotonic()+15)
                        self.assertEqual(result['reference_input'], 'offline_bundle_schemas')
                        self.assertEqual(result['raw'], author)
                        self.assertAlmostEqual(result['score'], 0 if author is None else 1/(1+author))

    def test_ptrpg_matches_the_original_python_on_integer_seconds(self):
        from reference_support import PythonPlanner, load_reference
        domain = reference.COUNTING.replace('(at start (done))', '(at end (done))')
        with tempfile.TemporaryDirectory() as temp:
            d, p = Path(temp)/'domain.pddl', Path(temp)/'p.pddl'
            d.write_text(domain)
            p.write_text('(define (problem p) (:domain counting) (:init (ready)) (:goal (done)))')
            mdp = FiniteInput(d, p, reference_horizon=200)
            mdp.compile()
            start = next(i for i, a in enumerate(mdp.actions) if a.name.startswith('start_'))
            end = next(i for i, a in enumerate(mdp.actions) if a.name.startswith('end_'))
            values = at_endpoints(mdp, start, 'ptrpg')
            # The C++ interface converts its internal clock ticks back to seconds.
            # Supply the same seconds directly to the author's Python TRPG.
            oracle = FiniteInput(d, p, reference_horizon=200)
            for variant in oracle.variants:
                self.assertEqual(variant.duration % oracle.scale, 0)
                variant.duration //= oracle.scale
            oracle.exact_deadline //= oracle.scale
            oracle.scale = 1
            oracle.compile()
            ref = load_reference()
            python = PythonPlanner(oracle.converted, ref)
            for result, (event, at) in zip(values, ((None, 0), (start, 1), (end, 6))):
                if event is not None:
                    python.apply(event, at)
                graph = ref[0].engines.heuristics.TRPG(python.mdp, python.state,
                                                       python.stn.get_current_end_time())
                original = graph.get_heuristic(python.stn.get_lower_bound_potential_end_action())
                self.assertAlmostEqual(result['raw'], original, places=12)
                self.assertEqual(result['score'], result['raw'])

    def test_same_time_ends_can_be_committed_in_reverse_start_order(self):
        domain = '''(define (domain pair) (:requirements :strips :durative-actions)
        (:predicates (free ?x) (busy ?x) (done ?x))
        (:durative-action work :parameters (?x) :duration (= ?duration 5)
          :condition (and (at start (free ?x)) (at end (busy ?x)))
          :effect (and (at start (not (free ?x))) (at start (busy ?x))
                       (at end (done ?x)) (at end (not (busy ?x))))))'''
        problem = '''(define (problem p) (:domain pair) (:objects a b)
        (:init (free a) (free b)) (:goal (and (done a) (done b))))'''
        engines = [(b, s) for b, s in ((reference.OPTIC, None), (reference.TRH, reference.COLIN))
                   if b.is_file() and (s is None or s.is_file())]
        if not engines:
            self.skipTest('requires a reference evaluator')
        with tempfile.TemporaryDirectory() as temp:
            d, p = Path(temp)/'domain.pddl', Path(temp)/'p.pddl'
            d.write_text(domain)
            p.write_text(problem)
            for binary, sub in engines:
                with self.subTest(binary=binary), PddlReplay(binary, d, p, None, subplanner=sub) as engine:
                    engine._plan.write_text('0: (work a) [5]\n0: (work b) [5]\n')
                    starts = [('(work a) start', 0), ('(work b) start', 0)]
                    ends = [('(work a) end', 5), ('(work b) end', 5)]
                    original = engine.invoke(starts+ends, time.monotonic()+15, None)
                    parser = 'trh_prefix_value' if sub else 'prefix_value'
                    with patch.object(pddl_replay, parser, wraps=getattr(pddl_replay, parser)) as read:
                        swapped = engine.invoke(starts+ends[::-1], time.monotonic()+15, None)
                    stdout = pddl_replay._ANSI.sub('', read.call_args.args[0])
                    endpoints = [m.groups() for s in stdout.splitlines()
                                 if (m := pddl_replay._ABOUT.fullmatch(s.strip()))]
                    self.assertEqual([(label, Fraction(t)) for label, t in endpoints], starts+ends[::-1])
                    if sub:
                        # This version of COLIN rejects these simultaneous starts in its LP.
                        self.assertIn('LP deemed action choice invalid', stdout)
                    else:
                        self.assertEqual(original, 0)
                    self.assertEqual(original, swapped)
