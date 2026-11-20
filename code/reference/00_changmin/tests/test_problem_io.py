"""Differential checks against original domains and the original planning loop."""

import contextlib
import copy
import io
import itertools
import json
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

from scripts import up
from scripts.input.config import InputError
from scripts.input.builder import build_problem
from scripts.input.loader import load_json
from scripts.model.compiler import compile_mdp
from scripts.input.loader import load_bundle, load_pddl
from unified_planning.domains import Prob_Conc
from scripts.temporal.constraints import create_init_stn, update_stn
from scripts.execution.planner import plan
import numpy as np

DATA = ROOT / "tests" / "fixtures"
BUNDLE = ROOT.parent / "data"


def model_signature(problem):
    actions = {}
    for action in problem.actions:
        actions[action.name] = {
            "duration": str(action.duration),
            "conditions": {timing: sorted((str(p.fluent), str(p.value)) for p in predicates)
                           for timing, predicates in action.preconditions.items()},
            "start": sorted((str(e.fluent), str(e.value)) for e in action.start_effects),
            "end": sorted((str(e.fluent), str(e.value)) for e in action.effects),
        }
    return {"initial": {str(f): str(v) for f, v in problem.initial_values.items()},
            "goals": sorted(map(str, problem.goals)), "deadline": problem.deadline, "actions": actions}


def engine_signature(mdp):
    return {a.name: {"positive": sorted(map(str, a.pos_preconditions)),
                     "negative": sorted(map(str, a.neg_preconditions)),
                     "add": sorted(map(str, a.add_effects)), "delete": sorted(map(str, a.del_effects))}
            for a in mdp.problem.actions}


def distribution(action, state):
    # Enumerate all outcomes, rather than checking only a lucky random sample.
    results = {frozenset(state.predicates): 1.0}
    for pe in action.probabilistic_effects:
        updated = {}
        for existing, weight in results.items():
            for probability, changes in pe.probability_function(state, None).items():
                predicates = set(existing)
                for fluent, value in changes.items():
                    if value:
                        predicates.add(fluent)
                    else:
                        predicates.discard(fluent)
                key = frozenset(predicates)
                updated[key] = updated.get(key, 0) + weight * probability
        results = updated
    canonical = {}
    for predicates, probability in results.items():
        predicates = (set(predicates) - action.del_effects) | action.add_effects
        key = tuple(sorted(map(str, predicates)))
        canonical[key] = canonical.get(key, 0) + probability
    return canonical


class FileInputTests(unittest.TestCase):
    def setUp(self):
        self.original = Prob_Conc("regular", 12, 1, 2).problem
        self.loaded = load_bundle(BUNDLE / "domain.pddl", BUNDLE / "problem.pddl", BUNDLE / "config.json")

    def test_original_and_three_file_model_and_compilation_match(self):
        self.assertEqual(model_signature(self.original), model_signature(self.loaded))
        original, loaded = compile_mdp(self.original), compile_mdp(self.loaded)
        self.assertEqual(engine_signature(original), engine_signature(loaded))
        self.assertEqual(len(loaded.problem.actions), 12)
        self.assertEqual(loaded.initial_state().predicates, original.initial_state().predicates)

    def test_all_prob_conc_outcome_distributions_match(self):
        original, loaded = compile_mdp(self.original), compile_mdp(self.loaded)
        checked = 0
        loaded_facts = {str(f): f for f in loaded.problem.initial_values}
        # All 32 assignments of the original five domain facts. Start an action
        # first, then compare every possible completion outcome for that action.
        facts = [f for f in original.problem.initial_values if str(f).startswith("got(")]
        for bits in itertools.product((False, True), repeat=5):
            base = up.engines.State({f for f, value in zip(facts, bits) if value})
            for action in self.original.actions:
                start = original.problem.action_by_name("start_" + action.name)
                _, active, _ = original.step(base, start)
                end_o = original.problem.action_by_name("end_" + action.name)
                end_l = loaded.problem.action_by_name("end_" + action.name)
                # PDDL is case-insensitive (part); the Python domain calls its
                # type Part. Each model must receive its own typed expressions.
                active_l = up.engines.State({loaded_facts[str(f)] for f in active.predicates})
                self.assertEqual(distribution(end_o, active), distribution(end_l, active_l))
                checked += 1
        self.assertEqual(checked, 192)

    def test_seeded_real_mdp_samples_match(self):
        original, loaded = compile_mdp(self.original), compile_mdp(self.loaded)
        for name in ("four", "two", "one"):
            for seed in range(20):
                results = []
                for mdp in (original, loaded):
                    np.random.seed(seed)
                    _, state, _ = mdp.step(mdp.initial_state(), mdp.problem.action_by_name("start_" + name))
                    terminal, state, reward = mdp.step(state, mdp.problem.action_by_name("end_" + name))
                    results.append((terminal, sorted(map(str, state.predicates)), reward))
                self.assertEqual(*results)

    def test_stn_durations_and_deadline_match(self):
        mdps = [compile_mdp(p) for p in (self.original, self.loaded)]
        for name, duration in (("eight", 8), ("four", 4), ("two", 2), ("one", 1), ("garbage0", 1)):
            intervals = []
            for mdp in mdps:
                stn = create_init_stn(mdp)
                start = mdp.problem.action_by_name("start_" + name)
                start_node = update_stn(stn, start, type="SetTime")
                end_node = update_stn(stn, start.end_action, start_node)
                self.assertTrue(stn.is_consistent())
                intervals.append(stn.get_legal_interval(end_node))
            self.assertEqual(intervals, [(duration, duration)] * 2)
        for mdp in mdps:
            stn = create_init_stn(mdp)
            start = mdp.problem.action_by_name("start_eight")
            node = update_stn(stn, start)
            stn.fix_action_time(node, 5)  # 5 + 8 > deadline 12
            update_stn(stn, start.end_action, node)
            self.assertFalse(stn.is_consistent())

    def test_bundle_preserves_pddl_conditions_and_initial_state(self):
        pddl = load_bundle(DATA / "two_jobs_domain.pddl", DATA / "two_jobs_problem.pddl", DATA / "two_jobs_config.json")
        json_problem = load_json(DATA / "two_jobs.json")
        self.assertEqual(model_signature(pddl), model_signature(json_problem))
        self.assertEqual(engine_signature(compile_mdp(pddl)), engine_signature(compile_mdp(json_problem)))
        self.assertEqual(sorted(map(str, compile_mdp(pddl).initial_state().predicates)),
                         ["enabled(a)", "enabled(b)"])

    def test_original_planner_solves_bundle_with_concurrency(self):
        problems = [load_bundle(DATA / "two_jobs_domain.pddl", DATA / "two_jobs_problem.pddl", DATA / "two_jobs_config.json")]
        for problem in problems:
            with self.subTest(problem=problem.name):
                np.random.seed(0)
                with contextlib.redirect_stdout(io.StringIO()):
                    success, makespan = plan(compile_mdp(problem), 90, 0.2, 20, 10, "rootInterval", 10)
                self.assertEqual(success, 1)
                self.assertEqual(makespan, 4)  # two 4-second jobs overlap

    def test_json_outcomes_replace_nominal_pddl_end_effects(self):
        nominal = load_pddl(BUNDLE / "domain.pddl", BUNDLE / "problem.pddl", 12)
        self.assertEqual(len(nominal.action_by_name("four").effects), 1)
        four = self.loaded.action_by_name("four")
        self.assertEqual(len(four.effects), 0)
        self.assertEqual(len(four.probabilistic_effects), 1)
        mdp = compile_mdp(self.loaded)
        end = mdp.problem.action_by_name("end_four")
        got_b = self.loaded.fluent_by_name("got")(self.loaded.object_by_name("b"))
        results = distribution(end, mdp.initial_state())
        self.assertAlmostEqual(results[()], 0.3)
        self.assertAlmostEqual(results[(str(got_b),)], 0.7)

    def test_invalid_config_is_rejected(self):
        base = json.loads((BUNDLE / "config.json").read_text())
        bad_cases = []
        config = copy.deepcopy(base)
        config["actions"]["unknown"] = config["actions"].pop("four")
        bad_cases.append(config)
        config = copy.deepcopy(base)
        config["initial"] = []  # initial state belongs to problem.pddl
        bad_cases.append(config)
        config = copy.deepcopy(base)
        config["actions"]["four"]["end_outcomes"][0]["probability"] = 0.8
        bad_cases.append(config)
        for config in bad_cases:
            with self.subTest(config=config), patch("scripts.input.loader.read_json", return_value=config):
                with self.assertRaises(InputError):
                    load_bundle(BUNDLE / "domain.pddl", BUNDLE / "problem.pddl", "config.json")

    def test_edit_initial_state_and_deadline_in_data(self):
        spec = json.loads((DATA / "prob_conc.json").read_text())
        spec["initial"] = [{"atom": ["got", "a"], "value": True}]
        spec["deadline"] = 9
        mdp = compile_mdp(build_problem(spec))
        self.assertEqual(sorted(map(str, mdp.initial_state().predicates)), ["got(a)"])
        self.assertIn("<= 9", str(create_init_stn(mdp)))

    def test_invalid_json_features_are_rejected(self):
        base = json.loads((DATA / "prob_conc.json").read_text())
        bad_cases = []
        spec = copy.deepcopy(base)
        spec["timed_events"] = []
        bad_cases.append(spec)
        spec = copy.deepcopy(base)
        spec["actions"][1]["outcomes"][0]["probability"] = 0.8
        bad_cases.append(spec)
        spec = copy.deepcopy(base)
        for outcome in spec["actions"][1]["outcomes"]:
            outcome["probability"] = 0.5
        bad_cases.append(spec)
        spec = copy.deepcopy(base)
        spec["actions"][0]["duration"] = 1.5
        bad_cases.append(spec)
        spec = copy.deepcopy(base)
        spec["goals"] = [["got", "unknown"]]
        bad_cases.append(spec)
        for spec in bad_cases:
            with self.subTest(spec=spec), self.assertRaises(InputError):
                build_problem(spec)

    def test_unsupported_pddl_is_rejected(self):
        domain = (DATA / "two_jobs_domain.pddl").read_text()
        problem = (DATA / "two_jobs_problem.pddl").read_text()
        cases = [
            (domain.replace(":strips", ":probabilistic-effects"), problem),
            (domain.replace("(at end (done ?p))", "(at end (probabilistic 0.7 (done ?p)))"), problem),
            (domain.replace("(= ?duration 4)", "(>= ?duration 4)"), problem),
            (domain, problem.replace("(:init", "(:init (at 5 (enabled a))")),
        ]
        for domain_text, problem_text in cases:
            with self.subTest(domain=domain_text, problem=problem_text):
                with patch("scripts.input.pddl.Path.read_text", side_effect=[domain_text, problem_text]):
                    with self.assertRaises(InputError):
                        load_pddl("domain.pddl", "problem.pddl", 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
