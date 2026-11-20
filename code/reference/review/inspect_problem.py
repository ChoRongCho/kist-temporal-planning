"""Print the original TP-MCTS problem construction stages, without searching.

Uses unified_planning's existing experiment arguments, e.g.:
  python3 code/reference/review/inspect_problem.py --domain prob_conc --garbage_amount 2 --deadline 12
"""

import json
import sys
from pathlib import Path

source = Path(__file__).resolve().parent.parent / "01_TP_MCTS"
if source.exists():
    sys.path.insert(0, str(source))

import unified_planning as up
import unified_planning.domains
from unified_planning.engines import Convert_problem, MDP
from unified_planning.engines.node import C_SNode
from unified_planning.engines.utils import create_init_stn


def emit(stage, **values):
    print(json.dumps({"stage": stage, **values}, ensure_ascii=False, default=str), flush=True)


def values(problem):
    return {str(key): value.bool_constant_value()
            for key, value in sorted(problem.initial_values.items(), key=lambda item: str(item[0]))}


def main():
    domains = {
        "prob_conc": up.domains.Prob_Conc,
        "nasa_rover": up.domains.Nasa_Rover,
        "simple": up.domains.Simple,
    }
    name = up.args.domain or "prob_conc"
    if name not in domains:
        raise SystemExit("This inspector supports prob_conc, nasa_rover, and simple.")
    if up.args.domain_type != "regular":
        raise SystemExit("This inspector follows the regular TP-MCTS construction path.")
    if up.args.deadline is None:
        raise SystemExit("Pass an explicit --deadline, e.g. --deadline 12.")

    model = domains[name](kind="regular", deadline=up.args.deadline,
                          object_amount=up.args.object_amount, garbage_amount=up.args.garbage_amount)
    problem = model.problem
    # Capture explicit assignments before initial_values materializes defaults.
    explicit = {str(k): v.bool_constant_value() for k, v in problem.explicit_initial_values.items()}
    emit("model", domain=name, objects=[str(o) for o in problem.all_objects],
         fluent_definitions=[str(f) for f in problem.fluents],
         explicit_initial_assignments=explicit, initial_values=values(problem),
         actions=[a.name for a in problem.actions], goals=sorted(map(str, problem.goals)),
         deadline=problem.deadline)

    grounder = up.engines.compilers.Grounder(model.grounding_map()) if name == "nasa_rover" else up.engines.compilers.Grounder()
    grounded = grounder._compile(problem).problem
    emit("grounded", action_count=len(grounded.actions), actions=[a.name for a in grounded.actions])

    converted = Convert_problem(grounded).converted_problem
    mdp = MDP(converted, discount_factor=0.95)
    state = mdp.initial_state()
    stn = create_init_stn(mdp)
    emit("initial_search_input", action_count=len(converted.actions),
         actions=[a.name for a in converted.actions], initial_values=values(converted),
         true_predicates=sorted(map(str, state.predicates)),
         stn_nodes=[str(n) for n in stn._stn.distances],
         stn_constraints=str(stn), pending_ends=len(stn._potential_end_actions),
         current_plan_time=stn.get_current_end_time())

    logical = mdp.legal_actions(state)
    root = C_SNode(state, 0, logical.copy(), stn, isInterval=True)
    emit("root_candidates", logical=[a.name for a in logical],
         temporal=[a.name for a in root.possible_actions],
         main_stn_nodes_after_candidate_creation=[str(n) for n in stn._stn.distances])


if __name__ == "__main__":
    main()
