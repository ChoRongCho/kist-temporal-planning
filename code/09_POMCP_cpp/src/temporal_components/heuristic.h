// Leaf evaluation entry point shared by all search modes.
#pragma once

#include "model.h"

namespace tp {
struct STN;
namespace heuristics {
struct EvaluationContext;
class LeafEvaluator {
public:
    virtual ~LeafEvaluator() = default;
    virtual double evaluate(const EvaluationContext& context) const = 0;
};
}
double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent,
                 Random& random, bool use_lower_bounds=true, Trace* trace=nullptr,
                 const heuristics::LeafEvaluator* evaluator=nullptr);
} // namespace tp
