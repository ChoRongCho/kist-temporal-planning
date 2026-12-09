// Temporal relaxed-plan length on the compiled Boolean snap-action model.
#pragma once
#include "leaf_evaluator.h"
#include <optional>

namespace tp::heuristics {
class DeadlineCalendar;
struct DeadlineStats;
class OpticRelaxedPlan final : public LeafEvaluator {
public:
    explicit OpticRelaxedPlan(const Model& model);
    std::optional<int> length(const Bits& state, const STN& stn) const;
    enum class Span { Maximum, Sum };
    double goal_span(const Bits& state, const STN& stn, Span aggregate) const;
    bool deadline_plan(const Bits& state, const STN& stn, const DeadlineCalendar& calendar,
                       DeadlineStats& stats) const;
    double evaluate(const EvaluationContext& context) const override;

private:
    struct Graph;
    bool expand(Graph& graph, const Bits& state, const STN& stn, const DeadlineCalendar* calendar) const;
    struct Rule {
        int endpoint;
        std::vector<int> requires_facts, effects;
        int ready_end = -1;
        double duration = 0;
    };
    const Model& model;
    std::vector<Rule> rules;
    std::vector<std::vector<int>> consumers;
    std::vector<int> empty_rules, goals;
    std::vector<bool> calendar_end;
    int ready_fact(int end) const { return 2 * model.facts + end; }
    void add_rule(Rule rule);
};
}
