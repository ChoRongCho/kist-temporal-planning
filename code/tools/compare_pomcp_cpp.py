#!/usr/bin/env python3
"""Differential audit against compiled pomdp-py, without rewriting its search."""
import argparse
import contextlib
import hashlib
import importlib.metadata
import io
import json
import math
from pathlib import Path
import random
import select
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "code/09_POMCP_cpp"
sys.path.insert(0, str(BASE))
from pomcp_cpp.cpp_backend import binary_path


def fixtures():
    return [
        {"name": "tiger", "kind": "TIGER", "depth": 5, "sims": 256},
        {"name": "first_expansion", "kind": "TABLE", "depth": 2, "sims": 1,
         "actions": ["a"], "outcomes": [[[(1, 0, "o", 1, 1)]]]},
        {"name": "two_simulations_empty_child", "kind": "TABLE", "depth": 2, "sims": 2,
         "actions": ["a"], "outcomes": [[[(1, 0, "o", 1, 1)]]]},
        {"name": "stochastic", "kind": "TABLE", "depth": 5, "sims": 160,
         "actions": ["a", "b", "sense"],
         "outcomes": [
             [[(.7, 0, "x", 1.3, 1), (.3, 1, "y", -.2, 1)],
              [(.4, 1, "x", 2.1, 1), (.6, 0, "y", -3.7, 1)],
              [(.8, 0, "x", -.1, 1), (.2, 0, "y", -.1, 1)]],
             [[(.6, 0, "x", -2.6, 1), (.4, 1, "y", 5.4, 1)],
              [(.2, 0, "x", .7, 1), (.8, 1, "y", 1.1, 1)],
              [(.1, 1, "x", -.1, 1), (.9, 1, "y", -.1, 1)]],
         ]},
        {"name": "prior_and_fixed_rollout", "kind": "TABLE", "depth": 4, "sims": 128,
         "visits": 2, "value": .25, "prior": [("b", 7, 3.5)], "rollout": "a",
         "actions": ["a", "b"],
         "outcomes": [[[(.4, 0, "x", .1, 1), (.6, 1, "y", -.2, 1)], [(1, 1, "z", 1.2, 1)]],
                      [[(1, 0, "x", 2.2, 1)], [(1, 1, "z", -.7, 1)]]]},
        {"name": "depth_zero", "kind": "TABLE", "depth": 0, "sims": 6,
         "actions": ["a", "b"], "outcomes": [[[(1, 0, "x", 1.1, 1)], [(1, 0, "y", -.4, 1)]]]},
        {"name": "multi_step", "kind": "TABLE", "depth": 5, "sims": 64,
         "actions": ["a"], "outcomes": [[[(1, 0, "x", 1.1, 2)]]]},
        {"name": "zero_step_tree", "kind": "TABLE", "depth": 0, "sims": 8,
         "actions": ["a"], "outcomes": [[[(1, 0, "x", 2.1, 0)]]]},
        {"name": "discount_one_ties", "kind": "TABLE", "depth": 3, "sims": 80,
         "discount": 1, "exploration": 0,
         "actions": ["first", "second"], "outcomes": [[[(1, 0, "x", 1, 1)], [(1, 0, "x", 1, 1)]]]},
    ]


def setup_text(case, seed):
    config = [case["depth"], -1, case["sims"], case.get("discount", .9),
              case.get("exploration", math.sqrt(2)), case.get("visits", 0), case.get("value", 0), seed]
    lines = ["POMCP1", " ".join(map(str, config)), case["kind"]]
    if case["kind"] == "TIGER":
        lines.append("0.15")
        particles = [0] * 50 + [1] * 50
    else:
        outcomes = case["outcomes"]
        lines.append(f"{len(outcomes)} {len(case['actions'])}")
        lines.append(" ".join(json.dumps(a) for a in case["actions"]))
        for row in outcomes:
            for choices in row:
                lines.append(str(len(choices)))
                for probability, state, observation, reward, steps in choices:
                    lines.append(f"{probability} {state} {json.dumps(observation)} {reward} {steps}")
        particles = list(range(len(outcomes))) * 16
    lines.append(str(len(particles)) + " " + " ".join(map(str, particles)))
    preferences = case.get("prior", [])
    lines.append(str(len(preferences)))
    for action, visits, value in preferences:
        lines.append(f"{json.dumps(action)} {visits} {value}")
    lines.append(json.dumps(case.get("rollout", "")))
    return "\n".join(lines) + "\n", particles


class Native:
    def __init__(self, binary, setup):
        self.process = subprocess.Popen([str(binary), "--server"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.process.stdin.write(setup)
        self.process.stdin.flush()
        assert self.read() == {"protocol": "POMCP1"}

    def read(self):
        if not select.select([self.process.stdout], [], [], 20)[0]:
            raise TimeoutError("Native response exceeded 20 seconds")
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("Native process terminated: " + self.process.stderr.read())
        return json.loads(line)

    def command(self, command):
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()
        return self.read()

    def close(self):
        if self.process.poll() is None:
            self.process.stdin.write("CLOSE\n")
            self.process.stdin.flush()
            self.process.wait(timeout=10)
        self.process.stdin.close()
        self.process.stdout.close()
        self.process.stderr.close()


def make_reference(case, particles):
    import pomdp_py as p
    from pomdp_py.problems.tiger import tiger_problem as tiger

    if case["kind"] == "TIGER":
        # Both sets have arbitrary Python hash iteration order. Fix only that
        # representation order; upstream model probabilities/search stay intact.
        class Transition(tiger.TransitionModel):
            def get_all_states(self):
                return [tiger.TigerState("tiger-left"), tiger.TigerState("tiger-right")]
        class Policy(tiger.PolicyModel):
            ACTIONS = [tiger.TigerAction(a) for a in ["open-left", "open-right", "listen"]]
            def get_all_actions(self, state=None, history=None):
                return self.ACTIONS
        policy = Policy()
        initial = [tiger.TigerState("tiger-left" if i == 0 else "tiger-right") for i in particles]
        agent = p.Agent(p.Particles(initial), policy, Transition(), tiger.ObservationModel(.15), tiger.RewardModel())
        action_factory = tiger.TigerAction
        observation_factory = tiger.TigerObservation
        state_key = lambda state: "0" if state.name == "tiger-left" else "1"
    else:
        class IdState(p.State):
            def __init__(self, value): self.value = value
            def __hash__(self): return hash(self.value)
            def __eq__(self, other): return isinstance(other, IdState) and self.value == other.value
        class LabelAction(p.Action):
            def __init__(self, name): self.name = name
            def __hash__(self): return hash(self.name)
            def __eq__(self, other): return isinstance(other, LabelAction) and self.name == other.name
        class LabelObservation(p.Observation):
            def __init__(self, name): self.name = name
            def __hash__(self): return hash(self.name)
            def __eq__(self, other): return isinstance(other, LabelObservation) and self.name == other.name
        class Policy(p.RolloutPolicy):
            def get_all_actions(self, state=None, history=None):
                return [LabelAction(a) for a in case["actions"]]
            def rollout(self, state, history=None):
                if case.get("rollout"): return LabelAction(case["rollout"])
                return random.sample(self.get_all_actions(state, history), 1)[0]
        class Model(p.BlackboxModel):
            def sample(self, state, action):
                draw = random.random()
                total = 0
                for probability, next_state, obs, reward, nsteps in case["outcomes"][state.value][case["actions"].index(action.name)]:
                    total += probability
                    if draw < total: return IdState(next_state), LabelObservation(obs), reward, nsteps
                raise ValueError("Invalid probabilities")
        policy = Policy()
        agent = p.Agent(p.Particles([IdState(i) for i in particles]), policy, blackbox_model=Model())
        action_factory, observation_factory = LabelAction, LabelObservation
        state_key = lambda state: str(state.value)
    class Prior(p.ActionPrior):
        def get_preferred_actions(self, state, history):
            return [(action_factory(action), visits, value) for action, visits, value in case.get("prior", [])]
    planner = p.POMCP(max_depth=case["depth"], num_sims=case["sims"], planning_time=-1,
                      discount_factor=case.get("discount", .9), exploration_const=case.get("exploration", math.sqrt(2)),
                      num_visits_init=case.get("visits", 0), value_init=case.get("value", 0),
                      rollout_policy=policy, action_prior=Prior() if case.get("prior") else None)
    return agent, planner, action_factory, observation_factory, state_key


def reference_snapshot(agent, key):
    def node(vnode):
        if vnode is None: return None
        return {"visits": vnode.num_visits,
                "particles": [key(s) for s in vnode.belief.particles],
                "children": [{"action": action.name, "visits": q.num_visits, "value": q.value,
                              "children": [{"observation": obs.name, "node": node(child)}
                                           for obs, child in q.children.items()]}
                             for action, q in vnode.children.items()]}
    return {"belief": [key(s) for s in agent.belief.particles],
            "history": [[a.name, o.name] for a, o in agent.history],
            "tree": node(getattr(agent, "tree", None))}


def assert_same(expected, actual, path="root"):
    if type(expected) != type(actual):
        # JSON may serialize integer-valued floats as integers.
        if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
            pass
        else: raise AssertionError(f"{path}: type {type(expected)} != {type(actual)}")
    if isinstance(expected, dict):
        if expected.keys() != actual.keys(): raise AssertionError(f"{path}: differing keys")
        for key in expected: assert_same(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list):
        if len(expected) != len(actual): raise AssertionError(f"{path}: lengths {len(expected)} != {len(actual)}")
        for i, (left, right) in enumerate(zip(expected, actual)): assert_same(left, right, f"{path}[{i}]")
    elif expected != actual:
        raise AssertionError(f"{path}: {expected!r} != {actual!r}")


def compare_case(case, seed, binary, steps=4):
    setup, particles = setup_text(case, seed)
    native = Native(binary, setup)
    agent, planner, action_factory, observation_factory, key = make_reference(case, particles)
    random.seed(seed)
    decisions = 0
    updates = 0
    failure = None
    try:
        for _ in range(steps):
            actual = native.command("PLAN")
            action = planner.plan(agent)
            expected = {"action": action.name, "num_sims": planner.last_num_sims,
                        "snapshot": reference_snapshot(agent, key)}
            assert_same(expected, actual)
            decisions += 1
            branches = actual["snapshot"]["tree"]["children"]
            chosen = next(q for q in branches if q["action"] == action.name)
            # This is an execution observation selected only for the audit. The
            # planner receives no artificial observation or fallback internally.
            if not chosen["children"]: observation = "never-observed"
            else: observation = chosen["children"][0]["observation"]
            obs = observation_factory(observation)
            actual = native.command("UPDATE " + json.dumps(action.name) + " " + json.dumps(observation))
            agent.update_history(action, obs)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    planner.update(agent, action, obs)
                expected = {"updated": True, "snapshot": reference_snapshot(agent, key)}
            except ValueError as error:
                failure = str(error)
                expected = {"error": failure, "snapshot": reference_snapshot(agent, key)}
            assert_same(expected, actual)
            updates += 1
            if failure: break
        return {"case": case["name"], "seed": seed, "matched_decisions": decisions,
                "matched_updates": updates, "matching_reference_failure": failure, "passed": True}
    finally:
        native.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 7, 42])
    parser.add_argument("--steps", type=int, default=4)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try: version = importlib.metadata.version("pomdp-py")
    except importlib.metadata.PackageNotFoundError:
        parser.error("원본 참조 설치 필요: python3 -m pip install -r code/09_POMCP_cpp/requirements-test.txt")
    if version != "1.3.5.1": parser.error("Reference must be pomdp-py==1.3.5.1")
    binary = args.binary or binary_path()
    results = []
    start = time.monotonic()
    for case in fixtures():
        for seed in args.seeds:
            try: result = compare_case(case, seed, binary, args.steps)
            except Exception as error:
                result = {"case": case["name"], "seed": seed, "passed": False, "error": str(error)}
            results.append(result)
            print(f"{case['name']}/seed={seed}: {'PASS' if result['passed'] else result['error']}", flush=True)
    report = {"reference_version": version, "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
              "comparison": "Exact full-tree values, visits, ordered particles and updates; fixed simulations",
              "elapsed_seconds": time.monotonic() - start,
              "passed": all(r["passed"] for r in results), "cases": results}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"{sum(r['passed'] for r in results)}/{len(results)} passed")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
