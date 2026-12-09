#pragma once

#include "heuristic.h"
#include <memory>
#include <optional>

namespace tp::heuristics {
enum class SapaMetric { MaxSpan, SumGoalTimes, SumDuration, MinSlack, DeadlineMinusMinSlack };
struct SapaAction {
    Bits preconditions, immediate, delayed;
    ExactTime delay;
    std::optional<ExactTime> latest_start;
};

// Figure 4 takes the marked facts P and the queue Q of already scheduled additions.
// All absolute times, including goal deadlines and queued effects, use the caller's unit.
std::optional<ExactTime> sapa_rtpg_cost(SapaMetric metric, int fact_count, const Bits& initial,
    const Bits& targets, const std::vector<std::optional<ExactTime>>& due,
    const std::vector<SapaAction>& actions, const std::vector<std::pair<ExactTime, Bits>>& pending,
    const ExactTime& now, const std::optional<ExactTime>& horizon);
void evaluate_sampled_sapa(std::string_view metric, std::istream& input, std::ostream& output);

std::unique_ptr<LeafEvaluator> make_sapa_evaluator(const Model& model, SapaMetric metric);
std::unique_ptr<LeafEvaluator> make_pddl_sapa_evaluator(const Model& model, std::string_view name,
                                                       const Bits& pddl_facts);
}
