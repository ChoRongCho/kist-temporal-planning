// Temporal relaxed planning graph (TRPG) leaf evaluation.
#pragma once

#include "model.h"

namespace tp {
struct STN;
double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent,
                 Random& random, bool use_lower_bounds=true, Trace* trace=nullptr);
} // namespace tp
