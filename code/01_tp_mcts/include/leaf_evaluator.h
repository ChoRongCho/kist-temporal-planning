// Leaf input, output and evaluator interface used by the search engine.
#pragma once

#include "model.h"
#include <stdexcept>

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
struct PaperValue {
    double raw;
    double score;
};
class LeafEvaluator {
public:
    virtual ~LeafEvaluator() = default;
    virtual double evaluate(const EvaluationContext& context) const = 0;
    virtual PaperValue paper_value(const EvaluationContext&) const {
        throw std::invalid_argument("The historical evaluator has no paper raw value");
    }
};
} // namespace heuristics
} // namespace tp
