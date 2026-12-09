#include "heuristic.h"
#include "deadline_heuristics.h"
#include "sapa_rtpg.h"
#include <stdexcept>
#include <cmath>
#include "evaluators.h"

namespace tp {

std::unique_ptr<heuristics::LeafEvaluator> heuristics::make_evaluator(
        const Model& model, std::string_view name) {
    if (!std::isfinite(model.deadline) &&
        (name == "ptrpg" || name == "legacy:temporal_landmark" ||
         name == "legacy:sapa_min_slack" || name == "legacy:work_slack"))
        throw std::invalid_argument("Heuristic requires a finite deadline: " + std::string(name));
    if (name == "ptrpg") return {};
    if (name == "sapa_maxspan") return make_sapa_evaluator(model, SapaMetric::MaxSpan);
    if (name == "variant:sapa_goal_time_sum") return make_sapa_evaluator(model, SapaMetric::SumGoalTimes);
    if (name == "sapa_min_slack") return make_sapa_evaluator(model, SapaMetric::MinSlack);
    if (name == "legacy:sapa_deadline_minus_slack")
        return make_sapa_evaluator(model, SapaMetric::DeadlineMinusMinSlack);
    if (name == "sapa_sumduration") return make_sapa_evaluator(model, SapaMetric::SumDuration);
    constexpr std::string_view prefix = "legacy:";
    if (name.substr(0, prefix.size()) == prefix)
        return make_legacy_evaluator(model, name.substr(prefix.size()));
    throw std::invalid_argument("Unknown reference evaluator. "
                                "Use legacy:<name> for a historical evaluator: " + std::string(name));
}

double heuristics::time_score(double t, double deadline) {
    if (t > deadline) return 0;
    if (t == 0) return 1;
    const double z = std::log(t / (deadline + 1 - t));
    return 1 / (1 + std::exp(-(-.5 * z + 1)));
}

double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent,
                 Random& random, bool use_lower_bounds, Trace* trace,
                 const heuristics::LeafEvaluator* evaluator) {
    const heuristics::EvaluationContext context{model, state, stn, has_parent, random,
                                               use_lower_bounds, trace};
    if (evaluator) return evaluator->evaluate(context);
    return heuristics::ptrpg(context);
}

} // namespace tp
