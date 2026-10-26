"""Read-only snapshots of a completed search and of accepted execution state."""

import math

from scripts.model.action import InstantaneousStartAction, InstantaneousEndAction


def event_description(action):
    if isinstance(action, InstantaneousStartAction):
        kind, base, duration = "start", action.name[6:], action.duration.lower.constant_value()
    elif isinstance(action, InstantaneousEndAction):
        kind, base, duration = "end", action.name[4:], action.start_action.duration.lower.constant_value()
    else:
        kind, base, duration = "instantaneous", action.name, 0
    return {"event": action.name, "kind": kind, "action": base, "duration": duration}


def search_snapshot(search, selected, selection_type, decision_seconds):
    root = search.root_node
    candidates = []
    for action in root.logical_root_actions:
        node = root.children.get(action)
        row = {**event_description(action), "temporally_feasible": node is not None,
               "selected": selected != -1 and action is selected}
        if node is not None:
            visited = node.count > 0
            value = node.value if visited else None
            exploitation = value / node.count if visited else None
            bonus = (search.exploration_constant * math.sqrt(math.log(root.count) / node.count)
                     if visited and root.count > 0 else None)
            interval = node.stn.get_legal_interval(node.STNNode)
            best_interval = node.max_interval() if node.isInterval and visited else None
            segments = []
            if node.isInterval:
                cursor = node._linkList.head
                while cursor is not None:
                    segments.append({"lower": cursor.lower_bound, "upper": cursor.upper_bound,
                                     "value_sum": cursor.value})
                    cursor = cursor.next
            row.update(visits=node.count, value=value, uct_exploitation=exploitation,
                       uct_exploration=bonus,
                       uct_score=exploitation + bonus if bonus is not None else None,
                       legal_time_interval=interval, best_value_interval=best_interval,
                       suggested_time=best_interval[0] if best_interval is not None else interval[0],
                       value_intervals=segments, outcome_children=len(node.children))
        candidates.append(row)
    return {"selection_type": selection_type, "decision_seconds": decision_seconds,
            "selected_event": selected.name if selected != -1 else None,
            "statistics": search.statistics.to_dict(), "root_visits": root.count,
            "root_value": root.value if root.count else None,
            "logical_candidates": len(root.logical_root_actions),
            "feasible_candidates": len(root.children), "candidates": candidates}


def environment_snapshot(environment):
    goals = environment.mdp.problem.goals
    predicates = environment.state.predicates
    return {"plan_time": environment.current_time, "state_true": sorted(map(str, predicates)),
            "goals_satisfied": sorted(map(str, goals & predicates)),
            "goals_remaining": sorted(map(str, goals - predicates)),
            "pending_ends": {action.name: lower for action, lower in
                             environment.stn.get_lower_bound_potential_end_action().items()},
            "stn_nodes": len(environment.stn._stn.distances), "stn_constraints": str(environment.stn)}
