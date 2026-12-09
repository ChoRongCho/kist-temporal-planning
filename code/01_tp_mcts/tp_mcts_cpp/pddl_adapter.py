"""Strict deterministic temporal PDDL subset -> reference TP-MCTS objects.

Grounding and static-condition filtering are independent of the reference
grounder. No installed upstream unified-planning package is required.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path
import re


# Numerical separation used by this planner's deterministic PDDL reference.
PDDL_ENDPOINT_SEPARATION = Fraction(1, 1000)


class InputError(ValueError):
    pass


class UnsupportedModel(InputError):
    """The model uses a feature the selected adapter or heuristic cannot represent."""


def sexpr(path):
    tokens = re.findall(r"\(|\)|[^\s()]+", re.sub(r";[^\n]*", "", Path(path).read_text()).lower())
    stack, roots = [], []
    for token in tokens:
        if token == "(":
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ")":
            if not stack:
                raise InputError(f"{path}: unexpected closing parenthesis")
            stack.pop()
        elif stack:
            stack[-1].append(token)
        else:
            raise InputError(f"{path}: token outside expression")
    if stack or len(roots) != 1:
        raise InputError(f"{path}: expected one balanced expression")
    return roots[0]


def typed(tokens):
    result, pending = [], []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if not isinstance(token, str):
            raise InputError("Only simple typed name lists are supported")
        if token == "-":
            if not pending or i + 1 >= len(tokens) or not isinstance(tokens[i + 1], str):
                raise InputError("Malformed typed name list")
            result.extend((name, tokens[i + 1]) for name in pending)
            pending = []
            i += 2
        else:
            pending.append(token)
            i += 1
    result.extend((name, "object") for name in pending)
    if len({name for name, _ in result}) != len(result):
        raise InputError("Duplicate name in typed declaration")
    return result


def conjunction(expr):
    if not isinstance(expr, list) or not expr:
        if expr == []:
            return []
        raise InputError(f"Expected expression, got {expr}")
    if expr[0] == "and":
        return [term for sub in expr[1:] for term in conjunction(sub)]
    return [expr]


def literal(expr):
    positive = True
    if expr and expr[0] == "not":
        if len(expr) != 2:
            raise InputError("Malformed negation")
        expr, positive = expr[1], False
    if not expr or any(not isinstance(t, str) for t in expr):
        raise InputError(f"Only atomic literals are supported: {expr}")
    return tuple(expr), positive


def timed(expr, effect=False):
    result = {"start": [], "overall": [], "end": []}
    for term in conjunction(expr):
        if len(term) != 3:
            raise InputError(f"Expected timed literal: {term}")
        if term[:2] == ["over", "all"] and not effect:
            stage = "overall"
        elif term[0] == "at" and term[1] in ("start", "end"):
            stage = term[1]
        else:
            raise InputError(f"Unsupported timed expression: {term}")
        result[stage].extend(literal(x) for x in conjunction(term[2]))
    return result


@dataclass
class GroundAction:
    name: str
    schema: str
    arguments: tuple
    duration: int
    conditions: dict
    effects: dict


class Benchmark:
    def __init__(self, domain_path, problem_path, max_groundings=200000):
        domain, problem = sexpr(domain_path), sexpr(problem_path)
        if domain[:1] != ["define"] or problem[:1] != ["define"]:
            raise InputError("Expected PDDL define forms")
        if domain[1][:1] != ["domain"] or problem[1][:1] != ["problem"]:
            raise InputError("Expected domain and problem headers")
        self.domain, self.name = domain[1][1], problem[1][1]
        ds, ps = {}, {}
        schemas = []
        for section in domain[2:]:
            if section[0] == ":durative-action":
                schemas.append(section)
            elif section[0] in (":requirements", ":types", ":constants", ":predicates"):
                if section[0] in ds:
                    raise InputError(f"Duplicate section {section[0]}")
                ds[section[0]] = section[1:]
            else:
                raise InputError(f"Unsupported domain section: {section[0]}")
        for section in problem[2:]:
            if section[0] not in (":domain", ":objects", ":init", ":goal", ":metric") or section[0] in ps:
                raise InputError(f"Unsupported or duplicate problem section: {section[0]}")
            ps[section[0]] = section[1:]
        if ps.get(":domain") != [self.domain]:
            raise InputError("Problem domain does not match domain.pddl")
        supported = {":strips", ":typing", ":equality", ":negative-preconditions", ":durative-actions"}
        if set(ds.get(":requirements", [])) - supported:
            raise InputError("Unsupported PDDL requirements")
        self.types = {"object": None}
        self.types.update(typed(ds.get(":types", [])))
        for t in self.types:
            seen, cursor = set(), t
            while cursor is not None:
                if cursor in seen or cursor not in self.types:
                    raise InputError(f"Unknown/cyclic type hierarchy: {t}")
                seen.add(cursor)
                cursor = self.types[cursor]
        self.objects = dict(typed(ds.get(":constants", []) + ps.get(":objects", [])))
        if any(t not in self.types for t in self.objects.values()):
            raise InputError("Object has unknown type")
        self.predicates = {}
        for declaration in ds.get(":predicates", []):
            if declaration[0] in self.predicates or declaration[0] == "=":
                raise InputError("Duplicate/reserved predicate")
            args = typed(declaration[1:])
            if any(t not in self.types or not p.startswith("?") for p, t in args):
                raise InputError("Invalid predicate signature")
            self.predicates[declaration[0]] = args
        self.initial = set()
        init_values = {}
        for node in ps.get(":init", []):
            fact, value = literal(node)
            self.check_fact(fact, {})
            if fact[0] == "=" or fact in init_values and init_values[fact] != value:
                raise InputError("Invalid/conflicting initial fact")
            init_values[fact] = value
            if value:
                self.initial.add(fact)
        if len(ps.get(":goal", [])) != 1:
            raise InputError("Expected a goal expression")
        self.goals = set()
        for node in conjunction(ps[":goal"][0]):
            fact, value = literal(node)
            self.check_fact(fact, {})
            if not value or fact[0] == "=":
                raise InputError("Only positive atomic final goals are supported")
            self.goals.add(fact)
        metric = ps.get(":metric")
        if metric is not None and metric != ["minimize", ["total-time"]]:
            raise InputError("Only minimize total-time is supported as objective metadata")
        self.metric = "minimize total-time" if metric else None
        parsed, dynamic = [], set()
        names = set()
        for node in schemas:
            if node[1] in names or len(node[2:]) % 2:
                raise InputError("Duplicate action or malformed action fields")
            names.add(node[1])
            fields = dict(zip(node[2::2], node[3::2]))
            if len(fields) != len(node[2::2]) or set(fields) != {":parameters", ":duration", ":condition", ":effect"}:
                raise InputError(f"Unsupported action fields in {node[1]}")
            params = typed(fields[":parameters"])
            if any(not p.startswith("?") or t not in self.types for p, t in params):
                raise InputError("Invalid action parameter")
            duration = fields[":duration"]
            if len(duration) != 3 or duration[:2] != ["=", "?duration"] or not re.fullmatch(r"[1-9][0-9]*", duration[2]):
                raise InputError("TP-MCTS adapter requires positive integer fixed durations")
            conditions, effects = timed(fields[":condition"]), timed(fields[":effect"], effect=True)
            for kind, stages in (("condition", conditions), ("effect", effects)):
                for terms in stages.values():
                    for fact, value in terms:
                        self.check_fact(fact, dict(params))
                        if kind == "effect":
                            if fact[0] == "=":
                                raise InputError("Equality cannot be an effect")
                            dynamic.add(fact[0])
            parsed.append((node[1], params, int(duration[2]), conditions, effects))
        self.actions = {}
        self.grounding_candidates = 0
        for name, params, duration, conditions, effects in parsed:
            choices = [[o for o, ot in self.objects.items() if self.subtype(ot, t)] for _, t in params]
            for values in product(*choices):
                self.grounding_candidates += 1
                if self.grounding_candidates > max_groundings:
                    raise InputError(f"Grounding budget exceeded ({max_groundings})")
                binding = dict(zip((p for p, _ in params), values))
                def ground(stages):
                    return {stage: [(tuple(binding.get(x, x) for x in fact), value) for fact, value in terms]
                            for stage, terms in stages.items()}
                gc, ge = ground(conditions), ground(effects)
                feasible = True
                for stage, terms in gc.items():
                    kept = []
                    for fact, value in terms:
                        if fact[0] == "=":
                            feasible &= (fact[1] == fact[2]) == value
                        elif fact[0] not in dynamic:
                            feasible &= (fact in self.initial) == value
                        else:
                            kept.append((fact, value))
                    gc[stage] = kept
                if not feasible:
                    continue
                for stages in (gc, ge):
                    for terms in stages.values():
                        if any((fact, not value) in terms for fact, value in terms):
                            raise InputError(f"Conflicting grounded literals in {name}{values}")
                key = f"pddl{len(self.actions)}"
                self.actions[key] = GroundAction(key, name, values, duration, gc, ge)

    def subtype(self, actual, expected):
        while actual is not None:
            if actual == expected:
                return True
            actual = self.types[actual]
        return False

    def check_fact(self, fact, parameters):
        if fact[0] == "=":
            if len(fact) != 3:
                raise InputError("Equality needs two object terms")
            expected = ["object", "object"]
        else:
            if fact[0] not in self.predicates:
                raise InputError(f"Unknown predicate {fact[0]}")
            expected = [t for _, t in self.predicates[fact[0]]]
            if len(fact) - 1 != len(expected):
                raise InputError(f"Wrong predicate arity: {fact}")
        for term, wanted in zip(fact[1:], expected):
            actual = parameters.get(term) if term.startswith("?") else self.objects.get(term)
            if actual is None or not self.subtype(actual, wanted):
                raise InputError(f"Unknown or mistyped term {term} in {fact}")

    def to_tp_mcts(self, deadline):
        # Import only after the runner has isolated the reference import-time CLI.
        from tp_mcts_cpp.vendor_model.model import Problem, Fluent, DurativeAction
        from tp_mcts_cpp.vendor_model.shortcuts import (BoolType,
            StartPreconditionTiming, OverallPreconditionTiming, EndPreconditionTiming,
            Timing, Timepoint, TimepointKind)
        problem = Problem(self.name)
        facts = set(self.initial) | self.goals
        for action in self.actions.values():
            for stages in (action.conditions, action.effects):
                for terms in stages.values():
                    facts.update(f for f, _ in terms)
        fluents = {fact: Fluent(f"fact{i}", BoolType()) for i, fact in enumerate(sorted(facts))}
        for fact, fluent in fluents.items():
            problem.add_fluent(fluent, default_initial_value=False)
            if fact in self.initial:
                problem.set_initial_value(fluent, True)
        timings = {"start": StartPreconditionTiming, "overall": OverallPreconditionTiming,
                   "end": EndPreconditionTiming}
        for action in self.actions.values():
            native = DurativeAction(action.name)
            native.set_fixed_duration(action.duration)
            for stage, terms in action.conditions.items():
                for fact, value in terms:
                    native.add_precondition(timings[stage](), fluents[fact], value)
            for stage in ("start", "end"):
                add = native.add_start_effect if stage == "start" else native.add_effect
                for fact, value in action.effects[stage]:
                    add(fluents[fact], value)
            problem.add_action(native)
        for fact in self.goals:
            problem.add_goal(fluents[fact])
        problem.set_deadline(Timing(delay=deadline, timepoint=Timepoint(TimepointKind.START)))
        return problem
