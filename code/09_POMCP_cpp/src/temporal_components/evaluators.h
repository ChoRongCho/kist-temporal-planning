#pragma once

#include "model.h"

namespace tp {
struct STN;

namespace heuristics {
struct EvaluationContext {
    const Model& model;
    const Bits& state;
    const STN& stn;
    bool has_parent;
    Random& random;
    bool use_lower_bounds;
    Trace* trace;
};

double time_score(double time, double deadline);
double ptrpg(const EvaluationContext& context);
} // namespace heuristics
} // namespace tp
