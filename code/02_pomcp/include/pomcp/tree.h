#pragma once
#include "pomcp/model.h"
#include <memory>

namespace pomcp {
struct VNode;
struct QNode {
    int visits = 0;
    float value = 0;
    std::vector<std::pair<Observation, std::unique_ptr<VNode>>> children;
    VNode* find(const Observation&) const;
};
struct VNode {
    int visits = 0;
    Particles belief;
    History history; // meaningful for the root, as in RootVNodeParticles
    std::vector<std::pair<Action, std::unique_ptr<QNode>>> children;
    QNode* find(const Action&) const;
    Action argmax() const;
};
struct Agent {
    explicit Agent(const Particles& initial);
    Particles belief;
    Particles initial_belief;
    History history;
    std::unique_ptr<VNode> tree;
    bool tree_initialized = false;
    void update_history(const Action& action, const Observation& observation);
};
} // namespace pomcp
