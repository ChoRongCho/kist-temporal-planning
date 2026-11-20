"""Differential verification of every exported instance against the original code."""

import argparse
import itertools
import json
import random
from pathlib import Path

from scripts.tools.paper_instances import INSTANCES, ROOT, original_instance
from scripts import up
from scripts.model.compiler import compile_mdp
from scripts.search.node import C_SNode as ModularSNode
from scripts.temporal.constraints import create_init_stn as modular_init_stn, update_stn as modular_update_stn
from scripts.input.loader import load_bundle
from unified_planning.engines import Convert_problem, MDP
from unified_planning.engines.node import C_SNode
from unified_planning.engines.utils import create_init_stn, update_stn
import numpy as np


def canonical(symbols=None):
    symbols = symbols or {}

    def obj(name):
        if name in symbols.get("objects", {}):
            return symbols["objects"][name]
        if name.startswith("start-"):
            action = name[len("start-"):]
            return "start-" + symbols.get("actions", {}).get(action, action)
        return name

    def fact(node):
        return (symbols.get("fluents", {}).get(node.fluent().name, node.fluent().name.lower()),
                *(obj(arg.object().name) for arg in node.args))

    def action(name):
        if name in symbols.get("actions", {}):
            return symbols["actions"][name]
        for prefix in ("start_", "end_"):
            if name.startswith(prefix):
                return prefix + symbols.get("actions", {}).get(name[len(prefix):], name[len(prefix):])
        return name
    return fact, action


def model_signature(problem, fact, action_name):
    def valued(items):
        return sorted((fact(p.fluent), p.value.bool_constant_value()) for p in items)
    actions = {}
    for action in problem.actions:
        durative = isinstance(action, up.model.DurativeAction)
        conditions = action.preconditions if durative else {"START": action.preconditions}
        actions[action_name(action.name)] = {
            "kind": "durative" if durative else "instantaneous",
            "duration": int(action.duration.lower.constant_value()) if durative else None,
            "conditions": {timing: valued(items) for timing, items in conditions.items() if items and timing != "PARAM"},
            "start": valued(action.start_effects) if durative else [], "end": valued(action.effects),
            "probability_fluents": [sorted(fact(f) for f in pe.fluents) for pe in action.probabilistic_effects],
        }
    return {"initial": sorted((fact(f), v.bool_constant_value()) for f, v in problem.initial_values.items()),
            "goals": sorted(fact(g) for g in problem.goals), "deadline": problem.deadline, "actions": actions}


def engine_signature(mdp, fact, action_name):
    return {action_name(a.name): {
        attr: sorted(fact(f) for f in getattr(a, attr))
        for attr in ["pos_preconditions", "neg_preconditions", "add_effects", "del_effects"]}
        for a in mdp.problem.actions}


def verify(entry, folder):
    model, _, original = original_instance(entry)
    config = json.loads((folder / "config.json").read_text())
    loaded = load_bundle(folder / "domain.pddl", folder / "problem.pddl", folder / "config.json")
    of, oa = canonical(config["symbols"])
    lf, la = canonical()
    assert model_signature(original, of, oa) == model_signature(loaded, lf, la), f"Model mismatch: {entry['id']}"
    assert len(loaded.actions) == entry["paper_actions"]
    assert len(loaded.initial_values) == entry["paper_propositions"]
    loaded_actions = {a.name: a for a in loaded.actions}
    original_facts = {of(f): f for f in original.initial_values}
    loaded_facts = {lf(f): f for f in loaded.initial_values}
    rng = random.Random(2026)
    probability_checks = 0

    def outcomes(pe, state, fact):
        return [(p, sorted((fact(f), bool(value)) for f, value in changes.items()))
                for p, changes in pe.probability_function(state, None).items()]

    for action in original.actions:
        target = loaded_actions[oa(action.name)]
        for group_index, source_pe in enumerate(action.probabilistic_effects):
            group = config["actions"][oa(action.name)]["probabilistic_effects"][group_index]
            variables = sorted({tuple(item["atom"]) for case in group["cases"] for item in case["when"]})
            others = set(original_facts) - set(variables)
            # All guard assignments, with empty/full/two random backgrounds.
            backgrounds = [set(), others, {f for f in others if rng.random() < .5},
                           {f for f in others if rng.random() < .5}]
            for bits in itertools.product((False, True), repeat=len(variables)):
                selected = {fact for fact, bit in zip(variables, bits) if bit}
                for background in backgrounds:
                    true = background | selected
                    source_state = up.engines.State({original_facts[f] for f in true})
                    target_state = up.engines.State({loaded_facts[f] for f in true})
                    assert outcomes(source_pe, source_state, of) == outcomes(target.probabilistic_effects[group_index], target_state, lf), (
                        entry["id"], action.name, group_index, bits)
                    probability_checks += 1
    source_mdp = MDP(Convert_problem(original).converted_problem, discount_factor=.95)
    target_mdp = compile_mdp(loaded)
    assert engine_signature(source_mdp, of, oa) == engine_signature(target_mdp, lf, la), "Compiled events differ"

    mdps, encoders, names = [source_mdp, target_mdp], [of, lf], [oa, la]
    states = [m.initial_state() for m in mdps]
    initializers = [create_init_stn, modular_init_stn]
    updaters = [update_stn, modular_update_stn]
    node_classes = [C_SNode, ModularSNode]
    stns = [initializers[i](m) for i, m in enumerate(mdps)]
    previous = [None, None]
    assert str(stns[0]) == str(stns[1]), "Initial STNs differ"
    checked_candidates, steps = 0, 0
    for step in range(12):
        roots, candidates = [], []
        for i, mdp in enumerate(mdps):
            root = node_classes[i](states[i], 0, mdp.legal_actions(states[i]).copy(), stns[i],
                          None, previous[i], True)
            roots.append(root)
            candidates.append({names[i](a.name): a for a in root.possible_actions})
        assert set(candidates[0]) == set(candidates[1]), (entry["id"], "legal candidates differ", step)
        for name in candidates[0]:
            nodes = [roots[i].children[candidates[i][name]] for i in range(2)]
            assert nodes[0].stn.get_legal_interval(nodes[0].STNNode) == nodes[1].stn.get_legal_interval(nodes[1].STNNode), (
                entry["id"], "STN intervals differ", name)
            checked_candidates += 1
        if not candidates[0]:
            break
        selected = sorted(candidates[0])[step % len(candidates[0])]
        terminals, rewards = [], []
        for i, mdp in enumerate(mdps):
            action = candidates[i][selected]
            np.random.seed(100 + step)
            terminal, states[i], reward = mdp.step(states[i], action)
            previous[i] = updaters[i](stns[i], action, previous[i], type="SetTime")
            assert stns[i].is_consistent()
            terminals.append(terminal)
            rewards.append(reward)
        assert terminals[0] == terminals[1] and rewards[0] == rewards[1]
        assert {of(f) for f in states[0].predicates} == {lf(f) for f in states[1].predicates}, "MDP state differs"
        assert stns[0].get_current_end_time() == stns[1].get_current_end_time(), "Committed time differs"
        steps += 1
        if terminals[0]:
            break
    return {"id": entry["id"], "passed": True, "actions": len(loaded.actions),
        "propositions": len(loaded.initial_values), "events": len(target_mdp.problem.actions),
        "probability_branch_checks": probability_checks, "stn_candidate_intervals": checked_candidates,
        "paired_execution_steps": steps}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT.parent / "data" / "paper")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    results = []
    for entry in INSTANCES:
        result = verify(entry, args.input / entry["id"])
        results.append(result)
        print(f"PASS {entry['id']}: probability={result['probability_branch_checks']}, STN={result['stn_candidate_intervals']}", flush=True)
    report = {"passed": len(results), "total": len(INSTANCES), "instances": results,
        "totals": {key: sum(r[key] for r in results) for key in
                   ["probability_branch_checks", "stn_candidate_intervals", "paired_execution_steps"]},
        "scope": "Source model equivalence, exhaustive local probability guards with four backgrounds, compiled events and bounded paired execution; not a rerun of success-rate experiments."}
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"passed": report["passed"], **report["totals"]}), flush=True)


if __name__ == "__main__":
    main()
