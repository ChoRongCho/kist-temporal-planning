"""Construct a symbolic UP problem from the combined PDDL/JSON definition."""

import itertools
import math
from scripts import up
from unified_planning.shortcuts import (
    BoolType, Fluent, Problem, UserType, Timing, Timepoint, TimepointKind,
    StartPreconditionTiming, EndPreconditionTiming, OverallPreconditionTiming,
)
from .config import InputError, keys, positive_integer

def build_problem(spec):
    keys(spec, {"format", "name", "types", "objects", "fluents", "initial", "actions", "goals", "deadline"},
         {"format", "name", "fluents", "actions", "goals", "deadline"})
    if spec["format"] != "tp-mcts-1":
        raise InputError("Expected format tp-mcts-1")
    problem = Problem(spec["name"])
    type_names = spec.get("types", [])
    if len(set(type_names)) != len(type_names):
        raise InputError("Duplicate types")
    types = {name: UserType(name) for name in type_names}
    objects = {}
    for name, type_name in spec.get("objects", {}).items():
        if type_name not in types:
            raise InputError(f"Unknown type: {type_name}")
        objects[name] = up.model.Object(name, types[type_name])
        problem.add_object(objects[name])
    fluents = {}
    signatures = {}
    for definition in spec["fluents"]:
        keys(definition, {"name", "parameters", "default"}, {"name", "default"})
        name = definition["name"]
        if name in fluents or type(definition["default"]) is not bool:
            raise InputError(f"Duplicate fluent or non-Boolean default: {name}")
        parameters = definition.get("parameters", {})
        if any(t not in types for t in parameters.values()):
            raise InputError(f"Unknown fluent parameter type: {name}")
        fluent = Fluent(name, BoolType(), **{p: types[t] for p, t in parameters.items()})
        fluents[name] = fluent
        signatures[name] = list(parameters.values())
        problem.add_fluent(fluent, default_initial_value=definition["default"])

    def atom(tokens):
        if not isinstance(tokens, list) or not tokens or tokens[0] not in fluents:
            raise InputError(f"Unknown or malformed atom: {tokens}")
        signature = signatures[tokens[0]]
        if len(tokens) - 1 != len(signature):
            raise InputError(f"Wrong arity: {tokens}")
        for obj, expected in zip(tokens[1:], signature):
            if obj not in objects or str(objects[obj].type) != expected:
                raise InputError(f"Unknown object or wrong type in {tokens}")
        return fluents[tokens[0]](*(objects[o] for o in tokens[1:]))

    def literal(item):
        keys(item, {"atom", "value"}, {"atom", "value"})
        if type(item["value"]) is not bool:
            raise InputError("Literal value must be Boolean")
        return atom(item["atom"]), item["value"]

    initial_seen = set()
    for item in spec.get("initial", []):
        fluent, value = literal(item)
        if fluent in initial_seen:
            raise InputError(f"Duplicate initial assignment: {fluent}")
        initial_seen.add(fluent)
        problem.set_initial_value(fluent, value)

    def add_probability_group(action, group, allow_zero=True):
        keys(group, {"fluents", "cases"}, {"fluents", "cases"})
        declared = [atom(tokens) for tokens in group["fluents"]]
        if not declared or not group["cases"]:
            raise InputError("Probability group needs affected fluents and cases")
        cases = []
        for case in group["cases"]:
            keys(case, {"when", "outcomes"}, {"when", "outcomes"})
            guard = [literal(item) for item in case["when"]]
            if len({f for f, _ in guard}) != len(guard):
                raise InputError("Duplicate guard literal")
            distribution = {}
            for outcome in case["outcomes"]:
                keys(outcome, {"probability", "effects"}, {"probability", "effects"})
                probability = outcome["probability"]
                if (type(probability) not in (int, float) or not math.isfinite(probability)
                        or not (0 <= probability <= 1 if allow_zero else 0 < probability <= 1)):
                    raise InputError("Invalid probability")
                if probability in distribution:
                    raise InputError("Equal outcome probabilities cannot be separate upstream dictionary keys")
                changes = {}
                for item in outcome["effects"]:
                    fluent, value = literal(item)
                    if fluent in changes:
                        raise InputError(f"Duplicate outcome assignment: {fluent}")
                    changes[fluent] = value
                distribution[probability] = changes
            if not math.isclose(sum(distribution), 1.0, abs_tol=1e-9, rel_tol=0):
                raise InputError("Outcome probabilities must sum to 1")
            cases.append((guard, distribution))
        variables = sorted({f for guard, _ in cases for f, _ in guard}, key=str)
        if len(variables) > 16:
            raise InputError("Probability guards exceed this adapter's validation limit (16 facts)")
        for bits in itertools.product((False, True), repeat=len(variables)):
            assignment = dict(zip(variables, bits))
            matches = sum(all(assignment[f] == value for f, value in guard) for guard, _ in cases)
            if matches != 1:
                raise InputError("Probability cases must be mutually exclusive and exhaustive")

        def probability_function(state, actual_params, rules=cases):
            for guard, outcomes in rules:
                if all((fluent in state.predicates) == value for fluent, value in guard):
                    return {p: changes.copy() for p, changes in outcomes.items()}
            raise InputError("No probability case matches state")

        action.add_probabilistic_effect(declared, probability_function)

    timings = {"start": StartPreconditionTiming, "overall": OverallPreconditionTiming,
               "end": EndPreconditionTiming}
    names = set()
    for definition in spec["actions"]:
        keys(definition, {"name", "kind", "duration", "conditions", "effects", "outcomes", "probabilistic_effects"}, {"name"})
        name = definition["name"]
        if name in names:
            raise InputError(f"Duplicate action: {name}")
        names.add(name)
        kind = definition.get("kind", "durative")
        if kind == "durative":
            action = up.model.DurativeAction(name)
            action.set_fixed_duration(positive_integer(definition.get("duration"), "duration"))
        elif kind == "instantaneous":
            if "duration" in definition:
                raise InputError("Instantaneous action must not have a duration")
            action = up.model.InstantaneousAction(name)
        else:
            raise InputError(f"Unsupported action kind: {kind}")
        conditions = definition.get("conditions", {})
        keys(conditions, timings)
        for timing, items in conditions.items():
            for item in items:
                fluent, value = literal(item)
                if kind == "instantaneous":
                    if timing != "start":
                        raise InputError("Instantaneous conditions must use start")
                    action.add_precondition(fluent, value)
                else:
                    action.add_precondition(timings[timing](), fluent, value)
        effects = definition.get("effects", {})
        keys(effects, {"start", "end"})
        for timing, items in effects.items():
            for item in items:
                fluent, value = literal(item)
                if kind == "instantaneous" and timing == "start":
                    raise InputError("Instantaneous effects must use end")
                method = action.add_start_effect if timing == "start" else action.add_effect
                method(fluent, value)
        if "outcomes" in definition:
            if "probabilistic_effects" in definition:
                raise InputError("Use one probability representation per action")
            affected = []
            for outcome in definition["outcomes"]:
                for item in outcome["effects"]:
                    if item["atom"] not in affected:
                        affected.append(item["atom"])
            add_probability_group(action, {"fluents": affected,
                "cases": [{"when": [], "outcomes": definition["outcomes"]}]}, allow_zero=False)
        for group in definition.get("probabilistic_effects", []):
            add_probability_group(action, group)
        problem.add_action(action)
    if not spec["goals"]:
        raise InputError("At least one positive goal is required")
    for goal in spec["goals"]:
        problem.add_goal(atom(goal))
    problem.set_deadline(Timing(delay=positive_integer(spec["deadline"], "deadline"),
                                timepoint=Timepoint(TimepointKind.START)))
    return problem
