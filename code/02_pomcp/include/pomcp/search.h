#pragma once
#include "pomcp/tree.h"
#include <cmath>

namespace pomcp {
struct Config {
    int max_depth = 5;
    float planning_time = -1;
    int num_sims = -1;
    float discount_factor = 0.9f;
    float exploration_const = static_cast<float>(std::sqrt(2.0));
    int num_visits_init = 0;
    float value_init = 0;
};
class POMCP {
public:
    POMCP(const Model& model, Random& random, Config config = {},
          RolloutPolicy rollout = {}, ActionPrior prior = {}, LeafEvaluator leaf = {});
    Action plan(Agent& agent);
    // Call agent.update_history first, matching pomdp-py's API.
    void update(Agent& agent, const Action&, const Observation&,
                const StateTransform& transform = {});
    void clear_agent();
    void set_rollout_policy(RolloutPolicy rollout);
    int last_num_sims() const { return last_sims_; }
    float last_planning_time() const { return last_time_; }
    const Config& config() const { return config_; }
private:
    const Model& model_;
    Random& random_;
    Config config_;
    RolloutPolicy rollout_;
    ActionPrior prior_;
    LeafEvaluator leaf_;
    Agent* agent_ = nullptr;
    int last_sims_ = -1;
    float last_time_ = -1;
    double simulate(const StatePtr&, const History&, VNode*, QNode*,
                    const Observation&, int depth);
    double simulate_base(const StatePtr&, const History&, VNode*, QNode*,
                         const Observation&, int depth);
    float rollout(const StatePtr&, History, int depth);
    void expand(VNode&, const History&, const StatePtr&);
    Action ucb(const VNode&) const;
};
} // namespace pomcp
