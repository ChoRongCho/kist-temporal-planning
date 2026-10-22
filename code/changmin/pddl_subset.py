"""PDDL reader for exported TP-MCTS problems, with JSON probability extensions.

Supports flat types, Boolean conjunctions, object equality, instantaneous actions,
and fixed integer durative actions. No numeric fluents, TILs, or quantifiers.
Unsupported constructs raise InputError instead of being silently dropped.
"""

import itertools
import re
from pathlib import Path

from problem_io import InputError, build_problem, keys, positive_integer, read_json


def sexpr(text):
    tokens = re.findall(r"\(|\)|[^\s()]+", re.sub(r";[^\n]*", "", text.lower()))
    stack, roots = [], []
    for token in tokens:
        if token == "(":
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ")":
            if not stack:
                raise InputError("Unbalanced PDDL parentheses")
            stack.pop()
        elif not stack:
            raise InputError("Text outside PDDL expression")
        else:
            stack[-1].append(token)
    if stack or len(roots) != 1 or not roots[0] or roots[0][0] != "define":
        raise InputError("Expected a single balanced (define ...) expression")
    return roots[0]


def typed(tokens):
    result, pending = {}, []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if not isinstance(token, str):
            raise InputError("Expected flat typed names")
        if token == "-":
            if not pending or i + 1 >= len(tokens) or not isinstance(tokens[i + 1], str):
                raise InputError("Malformed typed names")
            for name in pending:
                if name in result:
                    raise InputError(f"Duplicate name: {name}")
                result[name] = tokens[i + 1]
            pending = []
            i += 2
        else:
            pending.append(token)
            i += 1
    for name in pending:
        if name in result:
            raise InputError(f"Duplicate name: {name}")
        result[name] = "object"
    return result


def sections(root, header, allowed):
    if len(root) < 2 or not isinstance(root[1], list) or len(root[1]) != 2 or root[1][0] != header:
        raise InputError(f"Expected ({header} name)")
    result, actions = {}, []
    for item in root[2:]:
        if not isinstance(item, list) or not item or item[0] not in allowed:
            raise InputError(f"Unsupported PDDL section: {item}")
        if item[0] in {":durative-action", ":action"}:
            actions.append(item)
        else:
            if item[0] in result:
                raise InputError(f"Duplicate section: {item[0]}")
            result[item[0]] = item[1:]
    return root[1][1], result, actions


def conjunction(expr):
    if not isinstance(expr, list):
        raise InputError("Expected a literal or conjunction")
    return expr[1:] if expr and expr[0] == "and" else [expr]


def literal(expr, substitutions):
    value = True
    if expr and expr[0] == "not":
        if len(expr) != 2:
            raise InputError("Malformed negative literal")
        expr, value = expr[1], False
    if not isinstance(expr, list) or not expr or not all(isinstance(t, str) for t in expr):
        raise InputError(f"Expected an atomic Boolean literal: {expr}")
    return {"atom": [substitutions.get(t, t) for t in expr], "value": value}


def timed(expr, substitutions, condition):
    result = {}
    for item in conjunction(expr):
        if not isinstance(item, list) or len(item) != 3:
            raise InputError(f"Expected timed literal: {item}")
        if item[:2] == ["over", "all"] and condition:
            timing = "overall"
        elif item[0] == "at" and item[1] in ("start", "end"):
            timing = item[1]
        else:
            raise InputError(f"Unsupported timing: {item}")
        result.setdefault(timing, []).extend(literal(e, substitutions) for e in conjunction(item[2]))
    return result


def pddl_spec(domain_path, problem_path, deadline, groundings=None):
    domain_name, domain, actions = sections(sexpr(Path(domain_path).read_text()), "domain",
        {":requirements", ":types", ":constants", ":predicates", ":durative-action", ":action"})
    problem_name, problem, _ = sections(sexpr(Path(problem_path).read_text()), "problem",
        {":domain", ":objects", ":init", ":goal"})
    if problem.get(":domain") != [domain_name]:
        raise InputError("PDDL domain name does not match problem")
    supported = {":strips", ":typing", ":durative-actions", ":negative-preconditions", ":equality"}
    if set(domain.get(":requirements", [])) - supported:
        raise InputError("Unsupported PDDL requirements")
    type_defs = typed(domain.get(":types", []))
    if any(parent != "object" for parent in type_defs.values()):
        raise InputError("Type inheritance is outside this reader's subset")
    constants = typed(domain.get(":constants", []))
    objects = typed(problem.get(":objects", []))
    if set(constants) & set(objects):
        raise InputError("Domain constants must not be redeclared as problem objects")
    objects = {**constants, **objects}
    types = list(type_defs)
    if "object" not in types:
        types.append("object")
    spec = {"format": "tp-mcts-1", "name": problem_name, "types": types,
            "objects": objects, "fluents": [], "initial": [], "actions": [], "goals": [],
            "deadline": positive_integer(deadline, "deadline")}
    for declaration in domain.get(":predicates", []):
        if not declaration or not isinstance(declaration[0], str):
            raise InputError("Malformed predicate declaration")
        parameters = typed(declaration[1:])
        spec["fluents"].append({"name": declaration[0],
            "parameters": {name.lstrip("?"): t for name, t in parameters.items()}, "default": False})
    spec["initial"] = [literal(expr, {}) for expr in problem.get(":init", [])]
    goal = problem.get(":goal", [])
    if len(goal) != 1:
        raise InputError("Expected one :goal expression")
    for expr in conjunction(goal[0]):
        item = literal(expr, {})
        if not item["value"]:
            raise InputError("This TP-MCTS adapter requires positive goals")
        spec["goals"].append(item["atom"])
    templates = {template[1] for template in actions}
    allowed = None
    if groundings is not None:
        if not isinstance(groundings, list):
            raise InputError("groundings must be a list")
        allowed = {name: [] for name in templates}
        for entry in groundings:
            keys(entry, {"action", "arguments", "name"}, {"action", "arguments", "name"})
            if entry["action"] not in allowed:
                raise InputError("Grounding refers to unknown action template")
            allowed[entry["action"]].append(entry)
    for template in actions:
        if len(template) < 2 or len(template[2:]) % 2:
            raise InputError("Malformed action")
        durative = template[0] == ":durative-action"
        required = {":parameters", ":duration", ":condition", ":effect"} if durative else {":parameters", ":precondition", ":effect"}
        fields = {}
        for i in range(2, len(template), 2):
            key = template[i]
            if key not in required or key in fields:
                raise InputError(f"Unsupported or duplicate action field: {key}")
            fields[key] = template[i + 1]
        if set(fields) != required:
            raise InputError(f"Action requires {sorted(required)}")
        duration = None
        if durative:
            duration = fields[":duration"]
            if len(duration) != 3 or duration[:2] != ["=", "?duration"] or not re.fullmatch(r"[0-9]+", duration[2]):
                raise InputError("Only fixed positive integer durations are supported")
        parameters = typed(fields[":parameters"])
        if any(t not in types for t in parameters.values()):
            raise InputError("Unknown action parameter type")
        if allowed is None:
            choices = [[obj for obj, t in objects.items() if expected == "object" or t == expected]
                       for expected in parameters.values()]
            combinations = [(tuple(args), "_".join([template[1], *args])) for args in itertools.product(*choices)]
        else:
            combinations = [(entry["arguments"], entry["name"]) for entry in allowed[template[1]]]
        for combination, name in combinations:
            if len(combination) != len(parameters) or any(
                obj not in objects or (expected != "object" and objects[obj] != expected)
                for obj, expected in zip(combination, parameters.values())):
                raise InputError("Invalid objects/types in grounding")
            substitutions = dict(zip(parameters, combination))
            if durative:
                conditions = timed(fields[":condition"], substitutions, True)
                effects = timed(fields[":effect"], substitutions, False)
            else:
                conditions = {"start": [literal(expr, substitutions) for expr in conjunction(fields[":precondition"])]}
                effects = {"end": [literal(expr, substitutions) for expr in conjunction(fields[":effect"])]}
            valid = True
            for timing, items in conditions.items():
                kept = []
                for item in items:
                    tokens = item["atom"]
                    if tokens[0] == "=":
                        if len(tokens) != 3 or tokens[1] not in objects or tokens[2] not in objects:
                            raise InputError("Only equality between grounded objects is supported")
                        if (tokens[1] == tokens[2]) != item["value"]:
                            valid = False
                    else:
                        kept.append(item)
                conditions[timing] = kept
            if not valid:
                if allowed is not None:
                    raise InputError("Explicit grounding violates an equality constraint")
                continue
            action = {"name": name, "kind": "durative" if durative else "instantaneous",
                      "conditions": conditions, "effects": effects}
            if durative:
                action["duration"] = int(duration[2])
            spec["actions"].append(action)
    return spec


def load_pddl(domain_path, problem_path, deadline):
    """Internal deterministic fixture loader, used by differential tests."""
    return build_problem(pddl_spec(domain_path, problem_path, deadline))


def load_bundle(domain_path, problem_path, config_path):
    """Build one problem from domain.pddl + problem.pddl + config.json.

    Version 1 end_outcomes replaces complete deterministic END effects.
    Version 2 probabilistic_effects preserves deterministic effects and adds
    independent state-conditional groups, including instantaneous actions.
    Action keys refer to grounded action names (e.g. work_a).
    """
    config = read_json(config_path)
    keys(config, {"format", "deadline", "actions", "groundings", "symbols", "experiment"}, {"format", "deadline"})
    if config["format"] not in {"tp-mcts-extensions-1", "tp-mcts-extensions-2"}:
        raise InputError("Unsupported extensions format")
    if config["format"] == "tp-mcts-extensions-1" and ("groundings" in config or "symbols" in config):
        raise InputError("groundings and symbols require extensions-2")
    spec = pddl_spec(domain_path, problem_path, config["deadline"], config.get("groundings"))
    overrides = config.get("actions", {})
    if not isinstance(overrides, dict):
        raise InputError("Config actions must be an object keyed by grounded action name")
    actions = {action["name"]: action for action in spec["actions"]}
    unknown = set(overrides) - set(actions)
    if unknown:
        raise InputError(f"Config references unknown actions: {sorted(unknown)}")
    for name, extension in overrides.items():
        action = actions[name]
        if config["format"] == "tp-mcts-extensions-1":
            keys(extension, {"end_outcomes"}, {"end_outcomes"})
            action["effects"]["end"] = []
            action["outcomes"] = extension["end_outcomes"]
        else:
            keys(extension, {"probabilistic_effects"}, {"probabilistic_effects"})
            action["probabilistic_effects"] = extension["probabilistic_effects"]
    return build_problem(spec)
