"""Counters observed during search; collecting them never samples the model."""

from dataclasses import asdict, dataclass


@dataclass
class SearchStatistics:
    iterations: int = 0
    simulated_transitions: int = 0
    heuristic_evaluations: int = 0
    heuristic_seconds: float = 0.0
    heuristic_values_recorded: int = 0
    heuristic_value_sum: float = 0.0
    heuristic_value_min: float = None
    heuristic_value_max: float = None
    state_nodes_created: int = 0
    action_nodes_created: int = 0
    stn_checks: int = 0
    temporal_prunes: int = 0
    max_depth: int = 0
    search_seconds: float = 0.0

    def to_dict(self):
        result = asdict(self)
        result["heuristic_value_mean"] = (self.heuristic_value_sum / self.heuristic_values_recorded
                                          if self.heuristic_values_recorded else None)
        return result

    def record_heuristic(self, value):
        self.heuristic_values_recorded += 1
        self.heuristic_value_sum += value
        self.heuristic_value_min = value if self.heuristic_value_min is None else min(self.heuristic_value_min, value)
        self.heuristic_value_max = value if self.heuristic_value_max is None else max(self.heuristic_value_max, value)
