#pragma once

#include "model.h"
#include <map>
#include <optional>
#include <string_view>
#include <variant>

namespace tp::heuristics {

// Inputs use the units, fact IDs and action IDs supplied by the model adapter.
struct SapaAction {
    Bits preconditions, immediate, delayed;
    ExactTime delay;
    std::optional<ExactTime> latest_start;
};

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

struct ReferencePlanner {
    std::string_view executable;
    std::string_view subplanner{};
};

struct PaperComponent {
    std::string_view name;
    std::variant<ReferencePlanner, SapaCost, TemporalCost> source;
};

struct PaperFormula {
    PaperComponent first;
    double (*score)(double raw_cost);
    std::optional<PaperComponent> second{};
    double (*combine)(double first, double second) = nullptr;
};
} // namespace tp::heuristics
