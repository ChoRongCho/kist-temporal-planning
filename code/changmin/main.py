"""Load domain.pddl + problem.pddl + config.json as one TP-MCTS problem."""

import argparse
import json
import math
from pathlib import Path
import random
import sys

from scripts.input.config import InputError, read_json
from scripts.input.loader import load_bundle
from scripts.model.compiler import compile_mdp
from scripts.temporal.inspection import describe
from scripts._bootstrap import PROJECT_ROOT
from scripts.execution.recorder import RunRecorder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", required=True, help="PDDL domain file")
    parser.add_argument("--problem", required=True, help="PDDL problem file")
    parser.add_argument("--config", required=True, help="JSON probabilities and deadline")
    parser.add_argument("--solve", action="store_true")
    parser.add_argument("--search-time", type=int, default=1)
    parser.add_argument("--search-depth", type=int)
    parser.add_argument("--exploration-constant", type=float)
    parser.add_argument("--selection-type", choices=["rootInterval", "max"], default="rootInterval")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--log-dir", type=Path, default=PROJECT_ROOT / "logs",
                        help="Run log root (default: changmin/logs)")
    args = parser.parse_args()
    if args.search_time <= 0:
        parser.error("--search-time must be positive")
    label = Path(args.problem).resolve().parent.name
    with RunRecorder(args.log_dir, label, {"cli": vars(args), "command": sys.argv,
                     "working_directory": str(Path.cwd()),
                     "mode": "solve" if args.solve else "initialize"}) as recorder:
        try:
            recorder.capture_inputs({"domain": args.domain, "problem": args.problem, "config": args.config})
            # Read the saved copies so the recorded input bytes are the actual inputs.
            problem = load_bundle(recorder.input_paths["domain"], recorder.input_paths["problem"], recorder.input_paths["config"])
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
        recorder.update_metadata(problem=description, planner={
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
            success, makespan = plan(mdp, 90, args.search_time, search_depth, exploration,
                                     args.selection_type, 10, recorder=recorder)
            print(json.dumps({"success": success, "makespan": makespan if math.isfinite(makespan) else None,
                              "log_dir": str(recorder.run_dir)}, allow_nan=False))
            return 0 if success else 1
        from scripts.execution.environment import SimulatedEnvironment
        from scripts.search.reporting import environment_snapshot
        recorder.initial_state(environment_snapshot(SimulatedEnvironment(mdp)))
        recorder.finish("initialized", reason="initialization_only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
