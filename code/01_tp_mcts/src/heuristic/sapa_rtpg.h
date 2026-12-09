#pragma once

#include "heuristic.h"
#include <memory>

namespace tp::heuristics {
enum class SapaMetric { MaxSpan, SumDuration, MinSlack, DeadlineMinusMinSlack };
std::unique_ptr<LeafEvaluator> make_sapa_evaluator(const Model& model, SapaMetric metric);
std::unique_ptr<LeafEvaluator> make_pddl_sapa_evaluator(const Model& model, std::string_view name,
                                                       const Bits& pddl_facts);
}
