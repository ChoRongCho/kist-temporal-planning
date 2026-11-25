#pragma once
#include "optic_relaxed_plan.h"

#include <set>

namespace tp::heuristics {
class TemporalRelaxation;
enum class DeadlineMetric { MinSlack, TimeThreats, TilRelaxed };

struct DeadlineStats {
    double min_slack = INF;
    std::set<int> threatened;
    bool evaluate_til = false;
    double duration_change = 0;
    void record(int task, double deadline, double required_time);
};

class DeadlineCalendar {
public:
    explicit DeadlineCalendar(const Model& model);
    // A nonempty list denotes a literal whose availability is set only by TILs.
    struct Window { double open, close; };
    std::vector<std::vector<Window>> windows;
    std::vector<std::vector<int>> deadline_literals;
    double schedule(int endpoint, double earliest, DeadlineStats* stats = nullptr,
                    double pending_start = -1, TemporalRelaxation* network = nullptr, int node = 0) const;
    double goal_time(const std::vector<int>& literals, double earliest, DeadlineStats& stats,
                     TemporalRelaxation* network = nullptr, int node = 0) const;
private:
    struct Need { int literal; double from, to; };
    std::vector<std::vector<Need>> needs;
    std::vector<int> task;
    double fit(const std::vector<Need>& guards, int task, double earliest,
               DeadlineStats* stats, double pending_start, TemporalRelaxation* network, int node) const;
};

class DeadlineHeuristic final : public LeafEvaluator {
public:
    DeadlineHeuristic(const Model& model, DeadlineMetric metric)
        : graph(model), calendar(model), metric(metric) {}
    double evaluate(const EvaluationContext& context) const override;
private:
    OpticRelaxedPlan graph;
    DeadlineCalendar calendar;
    DeadlineMetric metric;
};
}
