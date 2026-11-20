#pragma once
#include "pomcp/temporal.h"
#include <map>

namespace pomcp {
// Domain-specific rollout knowledge. Uses only public/observed knowledge, never
// environment truth or the particle's unobserved physical facts.
class TomatoRollout {
public:
    explicit TomatoRollout(const TemporalModel&);
    Action choose(const StatePtr&, const std::vector<Action>& available) const;
    RolloutPolicy policy() const;
    float optimistic_value(const StatePtr&) const;
    void clear_cache() const { cache_.clear(); }
private:
    const TemporalModel& model_;
    std::map<std::string, int> facts_, numbers_, action_ids_;
    std::map<std::string, std::vector<std::string>> objects_;
    bool yes(const TemporalState&, const std::string&) const;
    bool unknown(const TemporalState&, const std::string&) const;
    double value(const TemporalState&, const std::string&) const;
    Action choose_uncached(const StatePtr&, const std::vector<Action>&) const;
    mutable std::unordered_map<std::string, Action> cache_;
};

// Same legal action set and transition model. Only insertion/tie order is guided.
class OrderedTemporalModel final : public Model {
public:
    OrderedTemporalModel(const TemporalModel& model, const TomatoRollout& rollout)
        : model_(model), rollout_(rollout) {}
    std::vector<Action> actions(const StatePtr&, const History&) const override;
    Step sample(const StatePtr&, const Action&, Random&) const override;
private:
    const TemporalModel& model_;
    const TomatoRollout& rollout_;
};
} // namespace pomcp
