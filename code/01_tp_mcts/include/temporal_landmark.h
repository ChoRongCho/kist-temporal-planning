// Grounded achiever index for temporal landmark backchaining.
#pragma once

#include "leaf_evaluator.h"
#include <vector>

namespace tp {
struct STN;
namespace heuristics {
struct EvaluationContext;

class TemporalLandmarks final : public LeafEvaluator {
public:
    explicit TemporalLandmarks(const Model& model);
    double earliest_goal_time(const Bits& state, const STN& stn) const;
    double evaluate(const EvaluationContext& context) const override;

private:
    struct Event {
        std::vector<int> conditions, start_conditions;
        double duration = 0;
    };
    const Model& model;
    std::vector<Event> events;
    std::vector<std::vector<int>> achievers;
    std::vector<int> goals;
};
} // namespace heuristics
} // namespace tp
