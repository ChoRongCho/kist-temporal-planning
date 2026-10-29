"""Load domain.pddl + problem.pddl + config.json as one TP-MCTS problem."""

import argparse
import json
import math
from pathlib import Path
import random
import sys
import time

from baseline_runtime.paths import DATA_ROOT, bundle_paths
from scripts.input.config import InputError, read_json
from scripts.input.loader import load_bundle
from scripts.model.compiler import compile_mdp
from scripts.temporal.inspection import describe
from scripts._bootstrap import PROJECT_ROOT
from scripts.execution.recorder import RunRecorder


def main(*, reference=False):
    project = PROJECT_ROOT.parent / "01_TP_MCTS" if reference else PROJECT_ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", help="PDDL domain file")
    parser.add_argument("--problem", help="PDDL problem file")
    parser.add_argument("--config", help="JSON probabilities and deadline")
    parser.add_argument("--instance", help="Directory relative to code/data (default: paper/03_hosting_1)")
    parser.add_argument("--output", type=Path, help="Optional compact result JSON")
    parser.add_argument("--solve", action="store_true")
    parser.add_argument("--search-time", type=float, default=1)
    parser.add_argument("--search-depth", type=int)
    parser.add_argument("--exploration-constant", type=float)
    parser.add_argument("--selection-type", choices=["rootInterval", "max"], default="rootInterval")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--log-dir", type=Path, default=project / "logs",
                        help="Run log root (default: selected project/logs)")
    args = parser.parse_args()
    if not math.isfinite(args.search_time) or args.search_time <= 0:
        parser.error("--search-time must be positive")
    try:
        args.domain, args.problem, args.config = bundle_paths(args.domain, args.problem, args.config, args.instance)
    except ValueError as error:
        parser.error(str(error))
    label = Path(args.problem).resolve().parent.name
    with RunRecorder(args.log_dir, label, {"cli": vars(args), "command": sys.argv,
                     "working_directory": str(Path.cwd()),
                     "mode": "solve" if args.solve else "initialize"}) as recorder:
        try:
            recorder.capture_inputs({"domain": args.domain, "problem": args.problem, "config": args.config})
            # Read the saved copies so the recorded input bytes are the actual inputs.
            problem = load_bundle(recorder.input_paths["domain"], recorder.input_paths["problem"], recorder.input_paths["config"])
            if reference:
                from unified_planning.engines.compilers import Grounder
                from unified_planning.engines.convert_problem import Convert_problem
                from unified_planning.engines.mdp import MDP
                grounded = Grounder()._compile(problem).problem
                mdp = MDP(Convert_problem(grounded).converted_problem, discount_factor=0.95)
            else:
                mdp = compile_mdp(problem)
            settings = read_json(recorder.input_paths["config"]).get("experiment", {})
            search_depth = args.search_depth if args.search_depth is not None else settings.get("search_depth", 30)
            exploration = args.exploration_constant if args.exploration_constant is not None else settings.get("exploration_constant", 10)
            if type(search_depth) is not int or search_depth <= 0 or not math.isfinite(exploration) or exploration < 0:
                raise InputError("Search depth must be positive and exploration constant finite/nonnegative")
        except (InputError, OSError, KeyError, TypeError, ValueError) as error:
            recorder.finish("error", reason=str(error))
            parser.error(str(error))
        description = describe(mdp)
        recorder.update_metadata(backend="reference" if reference else "modular", data_root=str(DATA_ROOT), problem=description, planner={
            "selection_type": args.selection_type, "search_time_seconds": args.search_time,
            "search_depth": search_depth, "exploration_constant": exploration, "k": 10,
            "discount_factor": mdp.discount_factor, "numpy_seed": args.seed, "python_random_seed": args.seed,
        })
        print(json.dumps({**description, "log_dir": str(recorder.run_dir)}, ensure_ascii=False, default=str, indent=2))
        if args.solve:
            import numpy as np
            from scripts.execution.planner import plan
            np.random.seed(args.seed)
            random.seed(args.seed)
            native_searches = []
            if reference:
                from unified_planning.engines.solvers import mcts as original
                original_search = original.C_MCTS.search
                def measured_search(search, *params, **options):
                    started = time.perf_counter()
                    action = original_search(search, *params, **options)
                    native_searches.append({"decision_seconds": time.perf_counter() - started,
                                            "event": action.name if action != -1 else None})
                    return action
                original.C_MCTS.search = measured_search
                try:
                    success, makespan = original.plan(mdp, 90, args.search_time, search_depth,
                                                      exploration, args.selection_type, 10)
                finally:
                    original.C_MCTS.search = original_search
                recorder.update_metadata(reference_searches=native_searches)
                recorder.finish("succeeded" if success else "failed", success=bool(success),
                                makespan=makespan if math.isfinite(makespan) else None,
                                reason="reference_plan_finished")
                decisions = len(native_searches)
                search_seconds = sum(row["decision_seconds"] for row in native_searches)
            else:
                success, makespan = plan(mdp, 90, args.search_time, search_depth, exploration,
                                         args.selection_type, 10, recorder=recorder)
                decisions = recorder.summary["search_decisions"]
                search_seconds = sum(json.loads(line)["decision_seconds"] for line in
                    (recorder.run_dir / "search.jsonl").read_text().splitlines())
            result = {"algorithm": "TP-MCTS-reference" if reference else "TP-MCTS-modular",
                      "scenario": label, "seed": args.seed, "success": bool(success),
                      "time": makespan if math.isfinite(makespan) else None,
                      "failure": "" if success else recorder.summary.get("reason"),
                      "decisions": decisions, "interruptions": 0, "search_seconds": search_seconds,
                      "execution_model": "native-STN", "log_dir": str(recorder.run_dir),
                      "input_sha256": {k:v["sha256"] for k,v in recorder.metadata["inputs"].items()}}
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n")
            print(json.dumps({**result, "makespan": result["time"]}, allow_nan=False))
            return 0 if success else 1
        from scripts.execution.environment import SimulatedEnvironment
        from scripts.search.reporting import environment_snapshot
        recorder.initial_state(environment_snapshot(SimulatedEnvironment(mdp)))
        recorder.finish("initialized", reason="initialization_only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
