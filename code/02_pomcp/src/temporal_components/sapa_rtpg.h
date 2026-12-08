#pragma once

#include "heuristic.h"
#include <memory>

namespace tp::heuristics {
enum class SapaMetric { MaxSpan, SumDuration, MinSlack };
std::unique_ptr<LeafEvaluator> make_sapa_evaluator(const Model& model, SapaMetric metric);
}
