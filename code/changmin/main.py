"""Load domain.pddl + problem.pddl + config.json as one TP-MCTS problem."""

import argparse
import json
import math

from problem_io import InputError, compile_mdp, describe
from pddl_subset import load_bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", required=True, help="PDDL domain file")
    parser.add_argument("--problem", required=True, help="PDDL problem file")
    parser.add_argument("--config", required=True, help="JSON probabilities and deadline")
    parser.add_argument("--solve", action="store_true")
    parser.add_argument("--search-time", type=int, default=1)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.search_time <= 0:
        parser.error("--search-time must be positive")
    try:
        problem = load_bundle(args.domain, args.problem, args.config)
        mdp = compile_mdp(problem)
    except (InputError, OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(describe(mdp), ensure_ascii=False, default=str, indent=2))
    if args.solve:
        import numpy as np
        from unified_planning.engines.solvers.mcts import plan
        np.random.seed(args.seed)
        success, makespan = plan(mdp, 90, args.search_time, 20, 10, "rootInterval", 10)
        print(json.dumps({"success": success, "makespan": makespan if math.isfinite(makespan) else None}, allow_nan=False))
        return 0 if success else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
