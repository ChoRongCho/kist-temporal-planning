// Leaf evaluation entry point shared by all search modes.
#pragma once

#include "model.h"
#include <memory>
#include <string_view>

namespace tp {
struct STN;
namespace heuristics {
struct EvaluationContext;
class LeafEvaluator {
public:
    virtual ~LeafEvaluator() = default;
    virtual double evaluate(const EvaluationContext& context) const = 0;
};
std::unique_ptr<LeafEvaluator> make_evaluator(const Model& model, std::string_view name);
}
double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent,
                 Random& random, bool use_lower_bounds=true, Trace* trace=nullptr,
                 const heuristics::LeafEvaluator* evaluator=nullptr);
} // namespace tp
