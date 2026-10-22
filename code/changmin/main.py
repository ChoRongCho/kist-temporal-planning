"""Load a declarative problem and optionally run the original TP-MCTS planner."""

import argparse
import json

from problem_io import InputError, compile_mdp, describe, load_json
from pddl_subset import load_pddl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--input", help="tp-mcts-1 JSON file")
    inputs.add_argument("--domain", help="PDDL domain file (limited subset)")
    parser.add_argument("--problem", help="PDDL problem file")
    parser.add_argument("--deadline", type=int, help="Required with PDDL; separate planning budget")
    parser.add_argument("--solve", action="store_true")
    parser.add_argument("--search-time", type=int, default=1)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.search_time <= 0:
        parser.error("--search-time must be positive")
    if args.domain and (not args.problem or args.deadline is None):
        parser.error("--domain requires --problem and --deadline")
    if args.input and (args.problem or args.deadline is not None):
        parser.error("JSON already contains the problem and deadline")
    try:
        problem = load_json(args.input) if args.input else load_pddl(args.domain, args.problem, args.deadline)
        mdp = compile_mdp(problem)
    except (InputError, OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(describe(mdp), ensure_ascii=False, default=str, indent=2))
    if args.solve:
        import numpy as np
        from unified_planning.engines.solvers.mcts import plan
        np.random.seed(args.seed)
        success, makespan = plan(mdp, 90, args.search_time, 20, 10, "rootInterval", 10)
        print(json.dumps({"success": success, "makespan": makespan}))
        return 0 if success else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
