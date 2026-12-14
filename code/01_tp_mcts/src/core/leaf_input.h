// leaf 입력에서 비용을 계산하는 진입점과 네이티브 Sapa 평가기 생성 함수를 선언한다.
#pragma once

#include "../heuristic/leaf_types.h"
#include "leaf_evaluator.h"
#include <iosfwd>
#include <memory>

namespace tp::heuristics {
void read_leaf_cost(const PaperComponent& component, std::istream& input, std::ostream& output);
std::unique_ptr<LeafEvaluator> native_sapa_input(const Model& model, const PaperFormula& method,
    ExactTime (*adjust_cost)(const ExactTime& deadline, const ExactTime& value) = nullptr);
Model project_sapa_facts(const Model& model, const Bits& pddl_facts);
}
