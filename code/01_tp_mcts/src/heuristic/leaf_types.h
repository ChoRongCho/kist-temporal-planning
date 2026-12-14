// 휴리스틱이 받는 Sapa·temporal 입력과 raw cost를 평가하는 함수의 타입을 정의한다.
#pragma once

#include "model.h"
#include <map>
#include <optional>
#include <string_view>
#include <variant>

namespace tp::heuristics {

// 시각 단위와 fact·action ID는 모델 어댑터가 전달한 값을 사용한다.
struct SapaAction {
    Bits preconditions, immediate, delayed;
    ExactTime delay;
    std::optional<ExactTime> latest_start;
};

// 목표별 deadline과 예약된 종료 효과의 시각은 정확한 시간 타입으로 전달한다.
struct SapaInput {
    int fact_count;
    const Bits& initial;
    const Bits& targets;
    const std::vector<std::optional<ExactTime>>& due;
    const std::vector<SapaAction>& actions;
    const std::vector<std::pair<ExactTime, Bits>>& pending;
    const ExactTime& now;
    const std::optional<ExactTime>& horizon;
};

// stage는 즉시 action(0), 시작(1), 종료(2)를 구분한다. mate는 짝이 되는 endpoint의 ID다.
struct TemporalEvent {
    int mate, stage;
    double lo, hi, fixed, earliest;
    std::vector<int> pre, effects, invariant;
};

struct TemporalInput {
    int n;
    double gap, now, final_deadline, mandatory_remaining;
    std::vector<int> initial, goals, final_goals;
    std::vector<std::pair<int, double>> checkpoints;
    std::vector<TemporalEvent> events;
    std::map<int, std::vector<std::pair<double, double>>> windows;
};

using SapaCost = std::optional<ExactTime> (*)(const SapaInput&);
using TemporalCost = double (*)(const TemporalInput&);

struct PaperComponent {
    std::string_view name;
    std::variant<SapaCost, TemporalCost> source;
};

// 두 비용을 쓰는 휴리스틱은 combine으로 합친 뒤 score 함수에 전달한다.
struct PaperFormula {
    PaperComponent first;
    double (*score)(double raw_cost);
    std::optional<PaperComponent> second{};
    double (*combine)(double first, double second) = nullptr;
};
} // 네임스페이스 tp::heuristics
