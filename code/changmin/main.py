"""Load domain.pddl + problem.pddl + config.json as one TP-MCTS problem."""

import argparse
import json
import math

from problem_io import InputError, compile_mdp, describe, read_json
from pddl_subset import load_bundle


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
    args = parser.parse_args()
    if args.search_time <= 0:
        parser.error("--search-time must be positive")
    try:
        problem = load_bundle(args.domain, args.problem, args.config)
        mdp = compile_mdp(problem)
        settings = read_json(args.config).get("experiment", {})
        search_depth = args.search_depth if args.search_depth is not None else settings.get("search_depth", 30)
        exploration = args.exploration_constant if args.exploration_constant is not None else settings.get("exploration_constant", 10)
        if type(search_depth) is not int or search_depth <= 0 or not math.isfinite(exploration) or exploration < 0:
            raise InputError("Search depth must be positive and exploration constant finite/nonnegative")
    except (InputError, OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(describe(mdp), ensure_ascii=False, default=str, indent=2))
    if args.solve:
        import numpy as np
        from unified_planning.engines.solvers.mcts import plan
        np.random.seed(args.seed)
        success, makespan = plan(mdp, 90, args.search_time, search_depth, exploration, args.selection_type, 10)
        print(json.dumps({"success": success, "makespan": makespan if math.isfinite(makespan) else None}, allow_nan=False))
        return 0 if success else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
