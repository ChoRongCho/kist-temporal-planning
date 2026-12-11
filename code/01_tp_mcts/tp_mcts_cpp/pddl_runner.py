"""Independent PDDL runner for the prebuilt C++ TP-MCTS executable."""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import random
import sys
import time

from .pddl_adapter import Benchmark, InputError
from .experiment_selection import PDDL_HEURISTICS
from .leaf_evaluation import COMPONENTS
from .pddl_schedule import RETIMING_POLICY, retime, validate


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem", type=Path, required=True)
    parser.add_argument("--domain", type=Path, help="Defaults to domain.pddl beside the problem")
    parser.add_argument("--config", type=Path, help="extensions-2 metadata; auto-detected beside problem.pddl")
    parser.add_argument("--deadline", type=int, help="Explicit deadline in seconds. With --online, a task without a deadline stays unbounded.")
    parser.add_argument("--search-time", "--search_time", type=float, default=1, help="Seconds per MCTS decision")
    parser.add_argument("--search-depth", "--search_depth", type=int, help="Bundle experiment depth; otherwise 40")
    parser.add_argument("--selection-type", "--selection_type", choices=("avg", "rootInterval", "max"), default="rootInterval")
    parser.add_argument("--backend", choices=("cpp",), default="cpp", help="Prebuilt C++ executable")
    parser.add_argument("--search-iterations", type=int, help="Fixed MCTS iterations per decision; overrides --search-time for parity/speed comparisons")
    parser.add_argument("--trace-search", action="store_true", help="Save candidate visits and values for each decision")
    parser.add_argument("--native-trace", action="store_true", help="FO --online: record every explored C++ branch and PTRPG layer to native_trace.jsonl")
    parser.add_argument("--heuristic", choices=PDDL_HEURISTICS,
                        help="Leaf heuristic for deterministic PDDL with --online")
    parser.add_argument("--optic-binary", type=Path, help="Debug OPTIC with -r replay support (or set OPTIC_REPLAY_BINARY)")
    parser.add_argument("--trh-binary", type=Path, help="COLIN-TRH with the committed-prefix replay interface")
    parser.add_argument("--colin-binary", type=Path, help="Standard COLIN for TIL-Relaxed's relaxed subproblem")
    parser.add_argument("--evaluate-initial", action="store_true", help="Report raw h and its TP-MCTS score at the initial PDDL state")
    parser.add_argument("--exploration-constant", type=float, help="Bundle experiment constant; otherwise 10")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-steps", type=int, default=200)
    time_limit = parser.add_mutually_exclusive_group()
    time_limit.add_argument("--time-limit", type=float, default=60, help="Wall-clock solver limit in seconds")
    time_limit.add_argument("--no-episode-limit", action="store_true", help="With --online, use the decision time and event limits only")
    parser.add_argument("--max-groundings", type=int, default=200000)
    parser.add_argument("--check-input", action="store_true", help="Parse, ground and compile without planning")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--online", action="store_true", help="Reference TP-MCTS start/end + STN + PTRPG, with finite numeric input adapter")
    mode.add_argument("--experimental-online", action="store_true", help="Historical custom UCT/progress-reward prototype; not reference TP-MCTS")
    parser.add_argument("--decision-limit", type=float, default=5, help="Online: hard whole-call response limit in seconds")
    parser.add_argument("--memory-gb", type=int, default=12, help="Online: native virtual address-space limit in GiB")
    parser.add_argument("--cpu-cores", type=int, default=2, help="Online: native CPU affinity count")
    parser.add_argument("--output", type=Path, help="Result directory; existing files are replaced")
    args = parser.parse_args(argv)
    if args.no_episode_limit:
        if not args.online:
            parser.error("--no-episode-limit requires --online")
        args.time_limit = None
    if any(v is not None and v <= 0 for v in (args.deadline, args.search_time, args.search_depth,
            args.exploration_constant, args.max_steps, args.time_limit, args.max_groundings)):
        parser.error("Time, depth, grounding and step limits must be positive")
    if args.search_iterations is not None and args.search_iterations <= 0:
        parser.error("--search-iterations must be positive")
    if min(args.decision_limit, args.memory_gb, args.cpu_cores) <= 0:
        parser.error("Online decision/memory/CPU limits must be positive")
    if args.seed < 0:
        parser.error("--seed must be nonnegative")
    if args.config is None and args.problem.name == 'problem.pddl':
        candidate = args.problem.with_name('config.json')
        if candidate.is_file():
            args.config = candidate
    if args.config and (args.online or args.experimental_online):
        parser.error("Use bundle input without --online/--experimental-online")
    if args.native_trace and not args.online:
        parser.error("--native-trace requires --online")
    if args.heuristic and not args.online:
        parser.error("--heuristic requires --online for PDDL inputs")
    if args.evaluate_initial and (not args.online or args.check_input):
        parser.error("--evaluate-initial needs --online and evaluates the state after input checking")
    parts=COMPONENTS.get(args.heuristic,(args.heuristic,))
    if args.optic_binary and 'optic' not in parts:
        parser.error("--optic-binary requires --heuristic optic")
    if (args.trh_binary or args.colin_binary) and not {'til_relaxed', 'til_relaxed_mod'}.intersection(parts):
        parser.error("--trh-binary and --colin-binary require a COLIN-TRH heuristic")
    if args.config is None:
        if not args.online and args.deadline is None:
            args.deadline = 200
        args.search_depth = args.search_depth if args.search_depth is not None else 40
        args.exploration_constant = args.exploration_constant if args.exploration_constant is not None else 10
    return args


def compile_problem(benchmark, deadline):
    from .model_compiler import compile_problem as compile_model
    return compile_model(benchmark, deadline)


def solve(benchmark, converted, args, reference=None):
    from .cpp_backend import CppPlanner
    import numpy as np
    random.seed(args.seed)
    np.random.seed(args.seed % 2**32)
    events, decisions = [], []
    started = time.monotonic()
    backend = "cpp"
    def done(result):
        result["search_statistics"] = {"backend": backend, "decisions": decisions,
            "total_iterations": sum(d["iterations"] for d in decisions),
            "total_decision_s": sum(d["decision_s"] for d in decisions),
            "fixed_iterations_per_decision": getattr(args, "search_iterations", None)}
        return result

    with CppPlanner(converted,seed=args.seed) as planner:
        # Process initialization is setup, outside the solver time budget.
        started = time.monotonic()
        for step in range(args.max_steps + 1):
            remaining = args.time_limit - (time.monotonic() - started)
            if remaining <= 0:
                return done({"status": "time_limit", "events": events})
            state = planner.snapshot()
            if state["terminal"] and not state["active"]:
                try:
                    schedule, timed_events = retime(events, benchmark, args.deadline)
                except InputError as error:
                    return done({"status": "invalid_schedule", "reason": str(error), "events": events})
                validation = validate(timed_events, benchmark)
                return done({"status": "solved" if validation["valid"] else "invalid_schedule",
                        "plan": schedule, "events": timed_events, "validation": validation,
                        "makespan": max((p["end"] for p in schedule), default=0)})
            if step == args.max_steps:
                break
            if not state["mdp_legal"]:
                return done({"status": "search_failed", "events": events})
            decision = planner.decide(depth=args.search_depth, constant=args.exploration_constant,
                selection=args.selection_type, iterations=getattr(args, "search_iterations", None),
                seconds=min(args.search_time, remaining), details=getattr(args, "trace_search", False))
            decisions.append(decision)
            if decision["action"] == -1:
                return done({"status": "search_failed", "events": events})
            action = planner.actions[decision["action"]]
            stage, key = action.name.split("_", 1)
            if key not in benchmark.actions:
                raise RuntimeError(f"Unexpected compiled action {action.name}")
            try:
                applied = planner.apply(decision["action"])
            except RuntimeError as error:
                if "STN inconsistent" in str(error):
                    return done({"status": "inconsistent_stn", "events": events})
                raise
            events.append({"action": key, "stage": stage, "native_time": applied["native_time"]})
            original = benchmark.actions[key]
            print(f"{step:03d} {stage:5s} ({original.schema} {' '.join(original.arguments)})", flush=True)
        return done({"status": "step_limit", "events": events})


def main(argv=None):
    args = arguments(sys.argv[1:] if argv is None else argv)
    if args.config is not None:
        from .bundle_runner import run
        return run(args)
    if args.experimental_online:
        from .online_runner import run
        return run(args)
    if args.online:
        from .reference_runner import run
        return run(args)
    args.problem = args.problem.resolve()
    args.domain = (args.domain or args.problem.with_name("domain.pddl")).resolve()
    root = Path(__file__).resolve().parents[3]
    output = args.output or root / "asset/results/tp_mcts" / args.problem.parent.name / args.problem.stem / ("input_check" if args.check_input else f"seed_{args.seed}")
    output.mkdir(parents=True, exist_ok=True)
    # Remove only this runner's obsolete plan artifact when reusing an output.
    plan_path = output / "plan.txt"
    for artifact in (plan_path, output / "search.log"):
        if artifact.exists():
            artifact.unlink()
    started = time.monotonic()
    report = {"backend": "native C++ TP-MCTS C_MCTS",
              "settings": {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()},
              "retiming_policy": RETIMING_POLICY,
              "objective": "feasibility under deadline; makespan reported, not optimized or proven optimal"}
    try:
        benchmark = Benchmark(args.domain, args.problem, args.max_groundings)
        report.update({"domain": benchmark.domain, "problem": benchmark.name,
                       "source_sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (args.domain, args.problem)},
                       "ground_actions": len(benchmark.actions), "grounding_candidates": benchmark.grounding_candidates,
                       "pddl_metric": benchmark.metric})
        converted = compile_problem(benchmark, args.deadline)
        report["compiled_actions"] = len(converted.actions)
        from .cpp_backend import binary_info
        _, report["native_build"] = binary_info()
        if args.check_input:
            report["status"] = "input_checked"
        else:
            with (output / "search.log").open("w") as log, contextlib.redirect_stdout(log):
                report.update(solve(benchmark, converted, args))
        if report["status"] == "solved":
            plan_path.write_text("".join(f"{p['start']:.3f}: ({p['action']} {' '.join(p['arguments'])}) [{p['duration']}]\n" for p in report["plan"]))
    except (InputError, OSError, ValueError) as error:
        report.update(status="input_error", reason=str(error))
    except Exception as error:
        import traceback
        report.update(status="backend_error", reason=f"{type(error).__name__}: {error}", traceback=traceback.format_exc())
    report["elapsed_wall_clock_s"] = time.monotonic() - started
    (output / "result.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"{report['status']}: {args.problem}")
    if "reason" in report:
        print(report["reason"], file=sys.stderr)
    print(f"Result: {output / 'result.json'}")
    if report["status"] == "solved":
        print(f"Validated makespan: {report['makespan']}; plan: {plan_path}")
    return 0 if report["status"] in ("solved", "input_checked") else (1 if report["status"] in ("input_error", "backend_error") else 2)


if __name__ == "__main__":
    raise SystemExit(main())
