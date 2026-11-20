"""Export the original Table 1 models as PDDL + JSON, without changing the models."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from types import SimpleNamespace

from scripts.tools.paper_instances import INSTANCES, ROOT, original_instance
from scripts import up, source
from unified_planning.engines.compilers.grounder import GrounderHelper


def symbol(name, prefix):
    result = name.lower()
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", result):
        result = prefix + "-" + re.sub(r"[^a-z0-9_-]", "-", result)
    return result


def mapping(values, prefix):
    result = {name: symbol(name, prefix) for name in values}
    if len(set(result.values())) != len(result):
        raise ValueError("Symbol normalization collision")
    return result


class NeedFact(Exception):
    def __init__(self, fact):
        self.fact = fact


class MembershipProbe:
    """Discover each membership branch; fail if a callback uses a different API."""
    def __init__(self, assignment):
        self.assignment = assignment

    def __contains__(self, fact):
        if fact not in self.assignment:
            raise NeedFact(fact)
        return self.assignment[fact]


def probability_cases(callback, encode):
    """Enumerate all paths, not merely outcomes observed in sampled states."""
    cases = []

    def visit(assignment):
        if len(assignment) > 16:
            raise ValueError("Callback has more than 16 relevant state facts")
        try:
            outcomes = callback(SimpleNamespace(predicates=MembershipProbe(assignment)), None)
        except NeedFact as branch:
            for value in [False, True]:
                visit({**assignment, branch.fact: value})
            return
        cases.append({"when": [{"atom": encode(f), "value": value} for f, value in assignment.items()],
            "outcomes": [{"probability": p, "effects": [
                {"atom": encode(f), "value": value} for f, value in changes.items()]}
                for p, changes in outcomes.items()]})
    visit({})
    return cases


def write_instance(entry, folder):
    model, grounding_map, grounded = original_instance(entry)
    problem = model.problem
    # Materialize defaults, including resource availability, before writing :init.
    initial = problem.initial_values
    if (len(grounded.actions), len(initial)) != (entry["paper_actions"], entry["paper_propositions"]):
        raise ValueError(f"Table 1 count mismatch for {entry['id']}: {len(grounded.actions)}, {len(initial)}")
    symbols = {
        "types": {t.name: "type-" + symbol(t.name, "type") for t in problem.user_types},
        "objects": mapping([o.name for o in problem.all_objects], "obj"),
        "fluents": mapping([f.name for f in problem.fluents], "pred"),
        "templates": mapping([a.name for a in problem.actions], "action"),
        "actions": mapping([a.name for a in grounded.actions], "action"),
    }

    def encode(node):
        if not node.is_fluent_exp():
            raise ValueError(f"Expected Boolean fluent: {node}")
        return [symbols["fluents"][node.fluent().name],
                *(symbols["objects"][arg.object().name] for arg in node.args)]

    def expression(node):
        if node.is_fluent_exp():
            parts = [symbols["fluents"][node.fluent().name], *(expression(a) for a in node.args)]
            return "(" + " ".join(parts) + ")"
        if node.is_object_exp():
            return symbols["objects"][node.object().name]
        if node.is_parameter_exp():
            return "?" + symbol(node.parameter().name, "p")
        if node.is_equals():
            return "(= " + " ".join(expression(a) for a in node.args) + ")"
        raise ValueError(f"Unsupported original expression: {node}")

    def valued(item):
        text = expression(item.fluent)
        return text if item.value.bool_constant_value() else f"(not {text})"

    constants = set()

    def collect(node):
        if node.is_object_exp():
            constants.add(node.object().name)
        for arg in node.args:
            collect(arg)
    for action in problem.actions:
        preconditions = action.preconditions
        groups = preconditions.values() if isinstance(preconditions, dict) else [preconditions]
        for predicates in groups:
            for precondition in predicates:
                collect(precondition.fluent)
        for effect in [*getattr(action, "start_effects", []), *action.effects]:
            collect(effect.fluent)

    domain_name = symbol(entry["domain"], "domain")
    lines = [f"(define (domain {domain_name})",
        "  (:requirements :strips :typing :durative-actions :negative-preconditions :equality)",
        "  (:types " + " ".join(symbols["types"].values()) + ")"]
    constant_declarations = [f"{symbols['objects'][o.name]} - {symbols['types'][o.type.name]}"
                             for o in problem.all_objects if o.name in constants]
    if constant_declarations:
        lines.append("  (:constants " + " ".join(constant_declarations) + ")")
    lines.append("  (:predicates")
    for fluent in problem.fluents:
        params = " ".join(f"?{symbol(p.name, 'p')} - {symbols['types'][p.type.name]}" for p in fluent.signature)
        lines.append(f"    ({symbols['fluents'][fluent.name]}" + (" " + params if params else "") + ")")
    lines.append("  )")
    for action in problem.actions:
        durative = isinstance(action, up.model.DurativeAction)
        params = " ".join(f"?{symbol(p.name, 'p')} - {symbols['types'][p.type.name]}" for p in action.parameters)
        lines.extend([f"  (:{'durative-action' if durative else 'action'} {symbols['templates'][action.name]}",
                      f"    :parameters ({params})"])
        if durative:
            duration = action.duration.lower.constant_value()
            if int(duration) != duration or action.duration.lower != action.duration.upper:
                raise ValueError("Expected fixed integer original duration")
            lines.append(f"    :duration (= ?duration {int(duration)})")
            conditions = []
            for timing, predicates in action.preconditions.items():
                qualifier = {"START": "at start", "OVERALL": "over all", "END": "at end", "PARAM": "at start"}[timing]
                conditions.extend(f"({qualifier} {valued(p)})" for p in predicates)
            effects = [f"(at start {valued(e)})" for e in action.start_effects]
            effects += [f"(at end {valued(e)})" for e in action.effects]
            lines.append("    :condition (and " + " ".join(conditions) + ")")
        else:
            lines.append("    :precondition (and " + " ".join(valued(p) for p in action.preconditions) + ")")
            effects = [valued(e) for e in action.effects]
        lines.append("    :effect (and " + " ".join(effects) + "))")
    lines.append(")")

    objects = [f"{symbols['objects'][o.name]} - {symbols['types'][o.type.name]}"
               for o in problem.all_objects if o.name not in constants]
    init = [expression(f) for f, v in sorted(initial.items(), key=lambda item: str(item[0])) if v.bool_constant_value()]
    instance = [f"(define (problem instance-{entry['id']})", f"  (:domain {domain_name})",
        "  (:objects " + " ".join(objects) + ")",
        "  (:init " + " ".join(init) + ")",
        "  (:goal (and " + " ".join(expression(f) for f in sorted(problem.goals, key=str)) + ")))"]
    config = {"format": "tp-mcts-extensions-2", "deadline": entry["deadline"],
              "experiment": {"search_times": [1, 10], "search_depth": 30, "runs": 100,
                             "exploration_constant": 30 if entry["domain"] == "machine_shop" else 10}, "groundings": [],
              "actions": {}, "symbols": symbols}
    helper = GrounderHelper(problem, grounding_map)
    for template, arguments, action in helper.get_grounded_actions():
        if action is None:
            continue
        name = symbols["actions"][action.name]
        config["groundings"].append({"action": symbols["templates"][template.name],
            "arguments": [symbols["objects"][arg.object().name] for arg in arguments], "name": name})
        if action.probabilistic_effects:
            config["actions"][name] = {"probabilistic_effects": [
                {"fluents": [encode(f) for f in pe.fluents],
                 "cases": probability_cases(pe.probability_function, encode)}
                for pe in action.probabilistic_effects]}
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "domain.pddl").write_text("\n".join(lines) + "\n")
    (folder / "problem.pddl").write_text("\n".join(instance) + "\n")
    (folder / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n")
    result = {**entry, "source_actions": len(grounded.actions), "source_propositions": len(initial),
        "instantaneous_actions": sum(isinstance(a, up.model.InstantaneousAction) for a in grounded.actions),
        "probability_groups": sum(len(a.probabilistic_effects) for a in grounded.actions),
        "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.is_file()}}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "data" / "paper")
    args = parser.parse_args()
    results = []
    for entry in INSTANCES:
        result = write_instance(entry, args.output / entry["id"])
        results.append(result)
        print(f"{entry['id']}: actions={result['source_actions']}, propositions={result['source_propositions']}", flush=True)
    paths = [source / "runexpMain", *(source / "unified_planning" / "domains").glob("*.py")]
    manifest = {"paper": "https://www.ijcai.org/proceedings/2025/0941.pdf", "table": 1,
        "deadline_basis": "Released runexpMain constants, not independently recovered historical per-run configs",
        "known_discrepancies": ["Conc: paper narrative describes a 9-second deadline; released runexpMain uses C_DEADLINE=15.",
            "Machine Shop(3) is in Table 1, but its loop entry is commented out in runexpMain. Use the shared MS_DEADLINE=27."],
        "experiment": {"search_times": [1, 10], "search_depth": 30, "runs": 100,
                       "exploration_constant": 10, "machine_shop_exploration_constant": 30},
        "source_sha256": {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)},
        "instances": results}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
