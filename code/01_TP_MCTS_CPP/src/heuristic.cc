#include "heuristic.h"
#include <cmath>
#include "heuristic/evaluators.h"

namespace tp {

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
