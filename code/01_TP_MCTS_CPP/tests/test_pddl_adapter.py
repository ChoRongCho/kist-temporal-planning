"""Contract and temporal-semantic tests for the project PDDL adapter."""
from pathlib import Path
import contextlib
import io
import sys
import tempfile
from types import SimpleNamespace
import unittest

PLANNER = Path(__file__).resolve().parents[1]
ROOT = PLANNER.parents[1]
sys.path.insert(0, str(PLANNER))
from tp_mcts_cpp.pddl_adapter import Benchmark, InputError
from tp_mcts_cpp.pddl_runner import solve
from reference_support import load_reference
from tp_mcts_cpp.pddl_schedule import retime, validate


class AdapterTests(unittest.TestCase):
    def test_all_benchmark_inputs_compile_through_reference_backend(self):
        reference = load_reference()
        paths = sorted((ROOT / "benchmark").glob("*/p[0-9]*.pddl"))
        self.assertTrue(paths, "No benchmark problem files found")
        for path in paths:
            with self.subTest(problem=path):
                benchmark = Benchmark(path.with_name("domain.pddl"), path)
                native = benchmark.to_tp_mcts(200)
                compiled = reference[1](native).converted_problem
                self.assertEqual(len(compiled.actions), 2 * len(benchmark.actions))
                self.assertGreater(len(compiled.actions), 0)

    def test_equality_static_pruning_and_subtypes(self):
        path = ROOT / "benchmark/barman"
        benchmark = Benchmark(path / "domain.pddl", path / "p1.pddl")
        fills = [a for a in benchmark.actions.values() if a.schema == "fill-shot"]
        self.assertTrue(fills)
        for action in fills:
            self.assertNotEqual(action.arguments[0], action.arguments[1])
            self.assertIn(action.arguments[2], ("shot1", "shot2"))
        self.assertLess(len(benchmark.actions), benchmark.grounding_candidates)

    def changed_domain(self, before, after):
        path = ROOT / "benchmark/matchcellar"
        with tempfile.TemporaryDirectory() as directory:
            domain = Path(directory) / "domain.pddl"
            domain.write_text((path / "domain.pddl").read_text().replace(before, after))
            return Benchmark(domain, path / "p1.pddl")

    def test_unsupported_requirement_is_not_silently_dropped(self):
        with self.assertRaises(InputError):
            self.changed_domain(":durative-actions)", ":durative-actions :conditional-effects)")

    def test_fractional_duration_rejected_for_integer_reference_heuristic(self):
        with self.assertRaises(InputError):
            self.changed_domain("(= ?duration 6)", "(= ?duration 6.5)")

    def test_unknown_variable_rejected_before_grounding(self):
        with self.assertRaises(InputError):
            self.changed_domain("(at start (unused ?m))", "(at start (unused ?missing))")

    def match_events(self):
        path = ROOT / "benchmark/matchcellar"
        benchmark = Benchmark(path / "domain.pddl", path / "p1.pddl")
        light = next(k for k, a in benchmark.actions.items() if a.schema == "light-match" and a.arguments[0] == "left")
        mend = next(k for k, a in benchmark.actions.items() if a.schema == "mend-fuse" and a.arguments[0] == "right")
        events = [{"action": k, "stage": s} for k, s in
                  [(light, "start"), (mend, "start"), (mend, "end"), (light, "end")]]
        return benchmark, events

    def test_retiming_preserves_overlap_durations_and_separates_causal_events(self):
        benchmark, events = self.match_events()
        plan, timed = retime(events, benchmark, 20)
        self.assertEqual(plan[0]["duration"], 6)
        self.assertGreater(plan[1]["start"], plan[0]["start"])
        self.assertLess(plan[1]["end"], plan[0]["end"])
        self.assertTrue(validate(timed, benchmark)["valid"])

    def test_replay_rejects_same_time_causal_read_write(self):
        benchmark, events = self.match_events()
        for event, time in zip(events, [0, 0, 2, 6]):
            event["time"] = time
        self.assertFalse(validate(events, benchmark)["valid"])

    def test_replay_rejects_work_outside_light_interval(self):
        benchmark, events = self.match_events()
        for event, time in zip(events, [0, 5, 7, 6]):
            event["time"] = time
        self.assertFalse(validate(events, benchmark)["valid"])

    def test_retiming_honors_original_deadline(self):
        benchmark, events = self.match_events()
        with self.assertRaises(InputError):
            retime(events, benchmark, 5)

    def test_independent_tied_endpoints_can_commute_without_serializing_hands(self):
        path = ROOT / "benchmark/barman"
        benchmark = Benchmark(path / "domain.pddl", path / "p1.pddl")
        benchmark.initial.difference_update({("handempty", "left"), ("handempty", "right"),
                                             ("ontable", "shot1"), ("ontable", "shot2")})
        benchmark.initial.update({("holding", "left", "shot1"), ("holding", "right", "shot2")})
        benchmark.goals = {("ontable", "shot1"), ("handempty", "left"), ("holding", "right", "shot2"),
                           ("hand-idle", "left"), ("hand-idle", "right")}
        keys = {(a.schema, a.arguments): k for k, a in benchmark.actions.items()}
        left = keys["leave", ("left", "shot1")]
        right = keys["leave", ("right", "shot2")]
        grasp = keys["grasp", ("right", "shot2")]
        events = [{"action": key, "stage": stage, "native_time": native} for key, stage, native in
                  [(left, "start", 0), (right, "start", 0), (right, "end", 2),
                   (grasp, "start", 2), (left, "end", 2), (grasp, "end", 4)]]
        plan, timed = retime(events, benchmark, 5)
        self.assertTrue(validate(timed, benchmark)["valid"])
        self.assertLess(timed[4]["time"], timed[3]["time"])
        self.assertEqual(plan[0]["start"], plan[1]["start"])
        self.assertEqual(plan[0]["end"], plan[1]["end"])
        self.assertGreater(plan[2]["start"], plan[1]["end"])
        with self.assertRaises(InputError):
            retime([{k: v for k, v in e.items() if k != "native_time"} for e in events], benchmark, 5)

    def test_tied_event_commutation_still_rejects_three_repairs_in_one_match(self):
        path = ROOT / "benchmark/matchcellar"
        benchmark = Benchmark(path / "domain.pddl", path / "p3.pddl")
        keys = {(a.schema, a.arguments): k for k, a in benchmark.actions.items()}
        light = keys["light-match", ("left", "match1")]
        events = [{"action": light, "stage": "start", "native_time": 0}]
        for index in range(3):
            key = keys["mend-fuse", ("right", f"fuse{index + 1}", "match1")]
            events.extend([{"action": key, "stage": "start", "native_time": 2 * index},
                           {"action": key, "stage": "end", "native_time": 2 * index + 2}])
        events.append({"action": light, "stage": "end", "native_time": 6})
        with self.assertRaises(InputError):
            retime(events, benchmark, 20)


class CustomDomainTests(unittest.TestCase):
    def benchmark(self, domain, problem):
        if domain == 'cafe':
            path = ROOT / 'benchmark/01_offline/04_cafe'
            return Benchmark(path / 'domain.pddl', path / f'instance/p{problem}.pddl')
        path = ROOT / "benchmark" / domain
        return Benchmark(path / "domain.pddl", path / f"p{problem}.pddl")

    def action(self, benchmark, name, arguments):
        return next(key for key, action in benchmark.actions.items()
                    if action.schema == name and action.arguments == tuple(arguments))

    def events(self, benchmark, specification):
        return [{"action": self.action(benchmark, name, args), "stage": stage}
                for name, args, stage in specification]

    def test_barman_independent_hands_can_start_while_same_hand_is_busy(self):
        benchmark = self.benchmark("barman", 1)
        reference = load_reference()
        converted = reference[1](benchmark.to_tp_mcts(200)).converted_problem
        mdp = reference[2](converted, .95)
        key = self.action(benchmark, "grasp", ["left", "shot1"])
        actions = {a.name: a for a in converted.actions}
        _, state, _ = mdp.step(mdp.initial_state(), actions[f"start_{key}"])
        allowed = mdp.legal_actions(state)
        other = self.action(benchmark, "grasp", ["right", "shot2"])
        conflicting = self.action(benchmark, "grasp", ["left", "shot2"])
        self.assertIn(actions[f"start_{other}"], allowed)
        self.assertNotIn(actions[f"start_{conflicting}"], allowed)
        stn = reference[4](mdp)
        previous = reference[5](stn, actions[f"start_{key}"])
        reference[5](stn, actions[f"start_{other}"], previous)
        self.assertTrue(stn.is_consistent())

    def test_barman_solver_overlaps_grasps_when_deadline_requires_concurrency(self):
        directory = ROOT / "benchmark/barman"
        text = (directory / "p1.pddl").read_text()
        for hand, container in (("left", "shot2"), ("left", "shaker1"),
                                ("right", "shot1"), ("right", "shaker1")):
            text = text.replace(f"(can-grasp {hand} {container})", "")
        text = text[:text.index("(:goal")] + "(:goal (and (holding left shot1) (holding right shot2))))"
        with tempfile.TemporaryDirectory() as temporary:
            problem = Path(temporary) / "concurrent_grasps.pddl"
            problem.write_text(text)
            benchmark = Benchmark(directory / "domain.pddl", problem)
        reference = load_reference()
        converted = reference[1](benchmark.to_tp_mcts(2)).converted_problem
        args = SimpleNamespace(seed=0, max_steps=6, time_limit=5, search_depth=20,
                               exploration_constant=10, selection_type="rootInterval", search_time=.01, deadline=2)
        with contextlib.redirect_stdout(io.StringIO()):
            result = solve(benchmark, converted, args, reference)
        self.assertEqual(result["status"], "solved", result)
        self.assertTrue(result["validation"]["valid"])
        self.assertEqual(len(result["plan"]), 2)
        self.assertEqual(result["makespan"], 2)
        first, second = result["plan"]
        self.assertLess(max(first["start"], second["start"]), min(first["end"], second["end"]))

    def test_barman_can_recover_when_both_shots_receive_the_second_ingredient_first(self):
        benchmark = self.benchmark("barman", 1)
        specification = []

        def complete(name, args):
            specification.extend((name, args, stage) for stage in ("start", "end"))

        # Both shots contain tonic before the first ingredient gin is added.
        # Without empty-shot neither shot can be emptied or cleaned in this state.
        for hand, other, shot in (("left", "right", "shot1"), ("right", "left", "shot2")):
            complete("grasp", [hand, shot])
            complete("fill-shot", [hand, other, shot, "tonic"])
            complete("leave", [hand, shot])
        complete("grasp", ["left", "shot1"])
        complete("empty-shot", ["left", "shot1", "tonic"])
        complete("clean-shot", ["left", "right", "shot1"])
        complete("fill-shot", ["left", "right", "shot1", "gin"])
        complete("pour-first", ["left", "shot1", "shaker1", "gin", "drink1"])
        complete("clean-shot", ["left", "right", "shot1"])
        complete("leave", ["left", "shot1"])
        complete("grasp", ["right", "shot2"])
        complete("pour-second", ["right", "shot2", "shaker1", "tonic", "drink1"])
        complete("leave", ["right", "shot2"])
        complete("grasp", ["left", "shaker1"])
        complete("shake", ["left", "right", "shaker1", "drink1"])
        complete("serve", ["left", "right", "shaker1", "shot1", "drink1"])
        complete("leave", ["left", "shaker1"])
        events = self.events(benchmark, specification)
        reference = load_reference()
        converted = reference[1](benchmark.to_tp_mcts(200)).converted_problem
        mdp = reference[2](converted, .95)
        state = mdp.initial_state()
        actions = {a.name: a for a in converted.actions}
        for event in events:
            action = actions[f"{event['stage']}_{event['action']}"]
            self.assertIn(action, mdp.legal_actions(state))
            _, state, _ = mdp.step(state, action)
        self.assertTrue(mdp.is_terminal(state))
        _, timed = retime(events, benchmark, 200)
        self.assertTrue(validate(timed, benchmark)["valid"])

    def cafe_reference_events(self, benchmark):
        # Complete test-only witness for integrated p1; never supplied to MCTS.
        return self.events(benchmark, [
            ("pick-spoon", ["right", "spoon1"], "start"),
            ("pick-spoon", ["right", "spoon1"], "end"),
            ("hold-cup", ["left", "cup1"], "start"),
            ("stir-fast-held", ["right", "spoon1", "cup1"], "start"),
            ("stir-fast-held", ["right", "spoon1", "cup1"], "end"),
            ("hold-cup", ["left", "cup1"], "end"),
            ("stir-slow-task", ["right", "spoon1", "cup1"], "start"),
            ("prepare-napkin", ["left", "cup1"], "start"),
            ("prepare-napkin", ["left", "cup1"], "end"),
            ("stir-slow-task", ["right", "spoon1", "cup1"], "end"),
            ("return-spoon", ["right", "spoon1"], "start"),
            ("return-spoon", ["right", "spoon1"], "end"),
        ])

    def test_each_cafe_problem_requires_both_stir_jobs(self):
        for problem in (1, 2, 3):
            benchmark = self.benchmark("cafe", problem)
            self.assertEqual(sum(f[0] == 'cup' for f in benchmark.initial), problem)
            self.assertEqual(sum(f[0] == 'spoon' for f in benchmark.initial), 1)
            self.assertEqual({a.schema for a in benchmark.actions.values() if a.schema.startswith('stir-')},
                             {'stir-fast-held', 'stir-slow-task'})
            for kind in ("fast-held", "slow-task"):
                cups = {f[1] for f in benchmark.initial if f[0] == f"{kind}-requested"}
                self.assertTrue(cups)
                for cup in cups:
                    self.assertIn((f"stirred-{kind}", cup), benchmark.goals)
                    if kind == "fast-held":
                        self.assertIn(("hand-supportable", cup), benchmark.initial)
                        self.assertNotIn(("cup-held", cup), benchmark.initial)
                    if kind == "slow-task":
                        self.assertIn(("napkin-ready", cup), benchmark.goals)

    def test_cafe_fast_stirring_fits_inside_other_hand_support(self):
        benchmark = self.benchmark("cafe", 1)
        schedule, timed = retime(self.cafe_reference_events(benchmark), benchmark, 100)
        self.assertTrue(validate(timed, benchmark)["valid"])
        hold = next(a for a in schedule if a["action"] == "hold-cup")
        stir = next(a for a in schedule if a["action"] == "stir-fast-held")
        self.assertLess(hold["start"], stir["start"])
        self.assertGreater(hold["end"], stir["end"])

    def test_cafe_napkin_uses_another_hand_when_overlapping_slow_stirring(self):
        benchmark = self.benchmark("cafe", 1)
        schedule, timed = retime(self.cafe_reference_events(benchmark), benchmark, 100)
        self.assertTrue(validate(timed, benchmark)["valid"])
        stir = next(a for a in schedule if a["action"] == "stir-slow-task")
        prep = next(a for a in schedule if a["action"] == "prepare-napkin")
        self.assertLess(stir["start"], prep["start"])
        self.assertGreater(stir["end"], prep["end"])
        same_hand = self.action(benchmark, "prepare-napkin", ["right", "cup1"])
        for event in timed:
            if benchmark.actions[event["action"]].schema == "prepare-napkin":
                event["action"] = same_hand
        rejection = validate(timed, benchmark)
        self.assertFalse(rejection["valid"])
        self.assertIn("precondition false", rejection["reason"])

    def test_custom_requested_speed_modes_and_slow_synonyms(self):
        for problem in (1, 2, 3):
            benchmark = self.benchmark("cafe", problem)
            for action in benchmark.actions.values():
                if action.schema.startswith("stir-"):
                    mode = action.schema.removeprefix("stir-")
                    self.assertIn((f"{mode}-requested", action.arguments[-1]), benchmark.initial)
        for problem in (1, 2):
            benchmark = self.benchmark("walk", problem)
            actual = {a.schema for a in benchmark.actions.values() if a.schema.startswith("move-")}
            self.assertEqual(actual, {"move-slow"})

    def test_walk_rejects_forbidden_waypoint_and_blocked_shortcut(self):
        benchmark = self.benchmark("walk", 3)
        moves = [a for a in benchmark.actions.values() if a.schema.startswith("move-")]
        self.assertTrue(moves)
        for move in moves:
            self.assertNotEqual(move.arguments[1], "restricted")
            self.assertNotIn(move.arguments[:2], (("pickup", "delivery"), ("delivery", "pickup")))
        self.assertTrue(any(move.arguments[:2] == ("pickup", "safe-a") for move in moves))

    def test_walk_fast_requires_same_item_in_both_hands(self):
        benchmark = self.benchmark("walk", 3)
        actual = {a.schema for a in benchmark.actions.values() if a.schema.startswith("move-")}
        self.assertEqual(actual, {"move-fast", "move-middle", "move-slow"})
        for picks in ([], [("left", "parcel1")], [("left", "parcel1"), ("right", "parcel2")]):
            with self.subTest(picks=picks):
                specification = []
                for hand, item in picks:
                    specification.extend(("pick", [hand, item, "pickup"], stage) for stage in ("start", "end"))
                specification.append(("move-fast", ["pickup", "safe-a", "left", "right", "parcel1"], "start"))
                events = self.events(benchmark, specification)
                for index, event in enumerate(events):
                    event["time"] = index
                rejection = validate(events, benchmark)
                self.assertFalse(rejection["valid"])
                self.assertIn("Invariant false", rejection["reason"])

    def test_walk_bimanual_fast_delivery_and_empty_middle_return(self):
        benchmark = self.benchmark("walk", 3)
        specification = []

        def complete(name, args):
            specification.extend((name, args, stage) for stage in ("start", "end"))

        forward = [("pickup", "safe-a"), ("safe-a", "safe-b"), ("safe-b", "delivery")]
        for index, item in enumerate(("parcel1", "parcel2")):
            complete("pick-both", ["left", "right", item, "pickup"])
            for source, target in forward:
                complete("move-fast", [source, target, "left", "right", item])
            complete("deliver-both", ["left", "right", item, "delivery"])
            if index == 0:
                for source, target in reversed(forward):
                    complete("move-middle", [target, source])
        plan, timed = retime(self.events(benchmark, specification), benchmark, 200)
        self.assertTrue(validate(timed, benchmark)["valid"])
        self.assertEqual(sum(a["action"] == "move-fast" for a in plan), 6)

    def test_walk_middle_and_slow_allow_empty_and_independent_loads(self):
        benchmark = self.benchmark("walk", 3)
        forward = [("pickup", "safe-a"), ("safe-a", "safe-b"), ("safe-b", "delivery")]
        for mode in ("move-middle", "move-slow"):
            with self.subTest(mode=mode):
                specification = []

                def complete(name, args):
                    specification.extend((name, args, stage) for stage in ("start", "end"))

                complete(mode, ["pickup", "safe-a"])
                complete(mode, ["safe-a", "pickup"])
                for hand, item in (("left", "parcel1"), ("right", "parcel2")):
                    complete("pick", [hand, item, "pickup"])
                for source, target in forward:
                    complete(mode, [source, target])
                for hand, item in (("left", "parcel1"), ("right", "parcel2")):
                    complete("deliver", [hand, item, "delivery"])
                _, timed = retime(self.events(benchmark, specification), benchmark, 200)
                self.assertTrue(validate(timed, benchmark)["valid"])

    def test_walk_bimanual_item_cannot_be_delivered_by_one_hand(self):
        benchmark = self.benchmark("walk", 3)
        events = self.events(benchmark, [
            ("pick-both", ["left", "right", "parcel1", "pickup"], "start"),
            ("pick-both", ["left", "right", "parcel1", "pickup"], "end"),
            ("deliver", ["left", "parcel1", "pickup"], "start"),
        ])
        for event, time in zip(events, (0, 1, 2)):
            event["time"] = time
        rejection = validate(events, benchmark)
        self.assertFalse(rejection["valid"])
        self.assertIn("deliver start precondition false", rejection["reason"])

    def test_walk_cannot_pick_third_item_with_both_hands_full(self):
        benchmark = self.benchmark("walk", 2)
        events = self.events(benchmark, [
            ("pick", ["left", "parcel1", "pickup"], "start"),
            ("pick", ["right", "parcel2", "pickup"], "start"),
            ("pick", ["left", "parcel1", "pickup"], "end"),
            ("pick", ["right", "parcel2", "pickup"], "end"),
            ("pick", ["left", "parcel3", "pickup"], "start"),
        ])
        for event, time in zip(events, (0, 0, 1, 1, 2)):
            event["time"] = time
        rejection = validate(events, benchmark)
        self.assertFalse(rejection["valid"])
        self.assertIn("pick start precondition false", rejection["reason"])


class BarmanSimpleTests(unittest.TestCase):
    def benchmark(self, domain, number):
        path = ROOT / "benchmark" / domain
        return Benchmark(path / "domain.pddl", path / f"p{number}.pddl")

    def key(self, benchmark, schema, args):
        return next(k for k, a in benchmark.actions.items() if a.schema == schema and a.arguments == tuple(args))

    def test_paired_problems_keep_objects_initial_goals_and_durations(self):
        for number in (1, 2, 3):
            original = self.benchmark("barman", number)
            simple = self.benchmark("barman_simple", number)
            self.assertEqual(original.objects, simple.objects)
            self.assertEqual(original.initial, simple.initial)
            self.assertEqual(original.goals, simple.goals)
            self.assertEqual({a.schema: a.duration for a in original.actions.values()},
                             {a.schema: a.duration for a in simple.actions.values()})

    def test_occupied_other_hand_allows_fill_and_independent_fills_overlap(self):
        reference = load_reference()
        for domain in ("barman", "barman_simple"):
            benchmark = self.benchmark(domain, 1)
            mdp = reference[2](reference[1](benchmark.to_tp_mcts(200)).converted_problem, .95)
            actions = {a.name: a for a in mdp.problem.actions}
            state = mdp.initial_state()
            events = []

            def apply(schema, args, stage):
                nonlocal state
                key = self.key(benchmark, schema, args)
                action = actions[f"{stage}_{key}"]
                self.assertIn(action, mdp.legal_actions(state))
                _, state, _ = mdp.step(state, action)
                events.append({"action": key, "stage": stage})

            for stage in ("start", "end"):
                apply("grasp", ["left", "shot1"], stage)
                apply("grasp", ["right", "shot2"], stage)
            args = ["left", "right", "shot1", "gin"] if domain == "barman" else ["left", "shot1", "gin"]
            fill = actions[f"start_{self.key(benchmark, 'fill-shot', args)}"]
            if domain == "barman":
                self.assertNotIn(fill, mdp.legal_actions(state))
                continue
            apply("fill-shot", ["left", "shot1", "gin"], "start")
            leave = actions[f"start_{self.key(benchmark, 'leave', ['left', 'shot1'])}"]
            self.assertNotIn(leave, mdp.legal_actions(state), "The acting hand must remain busy")
            apply("fill-shot", ["right", "shot2", "tonic"], "start")
            apply("fill-shot", ["left", "shot1", "gin"], "end")
            apply("fill-shot", ["right", "shot2", "tonic"], "end")
            # Test-only goal projection; never an easier goal passed to MCTS.
            benchmark.goals = {("contains", "shot1", "gin"), ("contains", "shot2", "tonic")}
            plan, timed = retime(events, benchmark, 6)
            self.assertTrue(validate(timed, benchmark)["valid"])
            fills = [a for a in plan if a["action"] == "fill-shot"]
            self.assertLess(max(a["start"] for a in fills), min(a["end"] for a in fills))

    def test_complete_reference_traces_keep_cleaning_recipe_and_handover(self):
        for number in (1, 2, 3):
            benchmark = self.benchmark("barman_simple", number)
            events = []

            def complete(schema, args):
                key = self.key(benchmark, schema, args)
                events.extend({"action": key, "stage": stage} for stage in ("start", "end"))

            drinks = [("shot1", "tonic", "drink1")]
            if number == 2:
                drinks.append(("shot2", "juice", "drink2"))
            for shot, second, drink in drinks:
                complete("grasp", ["left", shot])
                complete("fill-shot", ["left", shot, "gin"])
                complete("pour-first", ["left", shot, "shaker1", "gin", drink])
                complete("clean-shot", ["left", shot])
                complete("fill-shot", ["left", shot, second])
                complete("pour-second", ["left", shot, "shaker1", second, drink])
                complete("clean-shot", ["left", shot])
                complete("leave", ["left", shot])
                complete("grasp", ["left", "shaker1"])
                complete("shake", ["left", "shaker1", drink])
                serving_hand = "right" if number == 3 else "left"
                if number == 3:
                    complete("handover", ["left", "right", "shaker1"])
                complete("serve", [serving_hand, "shaker1", shot, drink])
                complete("leave", [serving_hand, "shaker1"])
            _, timed = retime(events, benchmark, 200)
            self.assertTrue(validate(timed, benchmark)["valid"])


if __name__ == "__main__":
    unittest.main()
