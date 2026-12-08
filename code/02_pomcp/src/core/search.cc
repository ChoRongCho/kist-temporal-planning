#include "pomcp/search.h"
#include <chrono>
#include <iostream>
#include <limits>
#include <stdexcept>

namespace pomcp {
POMCP::POMCP(const Model& model, Random& random, Config config,
             RolloutPolicy rollout_policy, ActionPrior prior, LeafEvaluator leaf)
    : model_(model), random_(random), config_(config),
      rollout_(rollout_policy ? std::move(rollout_policy) : random_rollout(model)),
      prior_(std::move(prior)), leaf_(std::move(leaf)) {
    if (config_.num_sims < 0 && config_.planning_time < 0) config_.planning_time = 1;
}
void POMCP::clear_agent() { agent_ = nullptr; last_sims_ = -1; }
void POMCP::set_rollout_policy(RolloutPolicy rollout_policy) { rollout_ = std::move(rollout_policy); }
Action POMCP::plan(Agent& agent) {
    if (!rollout_) throw std::runtime_error("rollout_policy unset");
    agent_ = &agent;
    agent.tree_initialized = true;
    using Clock = std::chrono::steady_clock;
    const auto start = Clock::now();
    auto elapsed = [&] { return std::chrono::duration<double>(Clock::now() - start).count(); };
    int sims = 0;
    while (!(config_.num_sims > 0 ? sims >= config_.num_sims
                               : static_cast<float>(elapsed()) > config_.planning_time)) {
        if (agent.belief.empty()) throw std::runtime_error("Cannot sample an empty particle belief");
        const auto state = agent.belief.at(random_.below(agent.belief.size()));
        simulate(state, agent.history, agent.tree.get(), nullptr, {}, 0);
        ++sims;
    }
    if (!agent.tree) throw std::runtime_error("Search has no root tree");
    const auto action = agent.tree->argmax();
    last_time_ = static_cast<float>(elapsed());
    last_sims_ = sims;
    return action;
}
void POMCP::expand(VNode& node, const History& history, const StatePtr& state) {
    for (const auto& action : model_.actions(state, history)) {
        if (!node.find(action)) {
            auto q = std::make_unique<QNode>();
            q->visits = config_.num_visits_init;
            q->value = config_.value_init;
            node.children.emplace_back(action, std::move(q));
        }
    }
    if (prior_) for (const auto& preference : prior_(state, history)) {
        auto q = std::make_unique<QNode>();
        q->visits = preference.visits;
        q->value = preference.value;
        bool replaced = false;
        for (auto& item : node.children) if (item.first == preference.action) {
            item.second = std::move(q); replaced = true; break;
        }
        if (!replaced) node.children.emplace_back(preference.action, std::move(q));
    }
}
Action POMCP::ucb(const VNode& node) const {
    const Action* best = nullptr;
    float best_value = -std::numeric_limits<float>::infinity();
    for (const auto& item : node.children) {
        const auto& q = *item.second;
        const double value = q.visits == 0 ? std::numeric_limits<double>::infinity()
            : q.value + config_.exploration_const * std::sqrt(std::log(node.visits + 1.0) / q.visits);
        // Cython's best_value is float, whereas val is a Python float (double).
        if (value > best_value) { best = &item.first; best_value = static_cast<float>(value); }
    }
    if (!best) throw std::runtime_error("No UCB action in tree");
    return *best;
}
double POMCP::simulate(const StatePtr& state, const History& history, VNode* node,
                      QNode* parent, const Observation& observation, int depth) {
    const auto reward = simulate_base(state, history, node, parent, observation, depth);
    // Deliberately checks the incoming pointer: the first simulation creating a
    // node does NOT append a particle. Also deliberately depth == 1, not >= 1.
    if (depth == 1 && node) node->belief.push_back(state);
    return reward;
}
double POMCP::simulate_base(const StatePtr& state, const History& history, VNode* node,
                           QNode* parent, const Observation& observation, int depth) {
    if (leaf_ && model_.is_terminal(state)) return leaf_(state, history, random_);
    if (depth > config_.max_depth) return leaf_ ? leaf_(state, history, random_) : 0;
    if (!node) {
        auto created = std::make_unique<VNode>();
        created->visits = config_.num_visits_init;
        node = created.get();
        if (!agent_->tree) {
            node->history = agent_->history;
            node->belief = copy_particles(agent_->belief);
            agent_->tree = std::move(created);
        } else {
            if (!parent) throw std::runtime_error("Non-root node without parent");
            parent->children.emplace_back(observation, std::move(created));
        }
        expand(*node, history, state);
        if (leaf_ && node->children.empty()) return 0;
        return leaf_ ? leaf_(state, history, random_) : rollout(state, history, depth);
    }
    if (leaf_ && node->children.empty()) return 0;
    const auto action = ucb(*node);
    auto* q = node->find(action);
    const auto step = model_.sample(state, action, random_);
    if (step.nsteps == 0) return leaf_ ? leaf_(step.state, history, random_) : step.reward;
    auto next_history = history;
    next_history.emplace_back(action, step.observation);
    const double total = (leaf_ ? 0 : step.reward) + std::pow(double(config_.discount_factor), step.nsteps)
        * simulate(step.state, next_history, q->find(step.observation), q, step.observation, depth + step.nsteps);
    ++node->visits;
    ++q->visits;
    q->value = static_cast<float>(q->value + (total - q->value) / q->visits);
    return total;
}
float POMCP::rollout(const StatePtr& initial, History history, int depth) {
    auto state = initial;
    float discount = 1, total = 0;
    while (depth < config_.max_depth) {
        const auto action = rollout_(state, history, random_);
        const auto step = model_.sample(state, action, random_);
        history.emplace_back(action, step.observation);
        depth += step.nsteps;
        const float reward = static_cast<float>(step.reward);
        total += reward * discount;
        discount = static_cast<float>(discount * std::pow(double(config_.discount_factor), step.nsteps));
        state = step.state;
    }
    return total;
}
void POMCP::update(Agent& agent, const Action& action, const Observation& observation,
                   const StateTransform& transform) {
    if (!agent.tree_initialized) {
        std::cerr << "Warning: agent does not have tree. Have you planned yet?\n";
        return;
    }
    if (!agent.tree) throw std::runtime_error("Cannot index a null tree");
    auto* q = agent.tree->find(action);
    if (!q) throw std::runtime_error("Cannot index a missing action node");
    auto* child = q->find(observation);
    if (!child) throw std::runtime_error("Particle deprivation.");
    std::unique_ptr<VNode> next_root;
    for (auto& item : q->children) if (item.first == observation) {
        next_root = std::move(item.second); break;
    }
    next_root->history = agent.history;
    // Upstream replaces the tree before reinvigoration can raise an exception.
    agent.tree = std::move(next_root);
    agent.belief = reinvigorate(agent.tree->belief, agent.initial_belief.size(), random_, transform);
    agent.tree->belief = copy_particles(agent.belief);
}
} // namespace pomcp
