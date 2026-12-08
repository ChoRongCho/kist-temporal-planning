#include "pomcp/tree.h"
#include <limits>
#include <stdexcept>

namespace pomcp {
VNode* QNode::find(const Observation& observation) const {
    for (const auto& item : children) if (item.first == observation) return item.second.get();
    return nullptr;
}
QNode* VNode::find(const Action& action) const {
    for (const auto& item : children) if (item.first == action) return item.second.get();
    return nullptr;
}
Action VNode::argmax() const {
    const Action* best = nullptr;
    float value = -std::numeric_limits<float>::infinity();
    for (const auto& item : children) {
        if (item.second->value > value) { best = &item.first; value = item.second->value; }
    }
    if (!best) throw std::runtime_error("No argmax action in tree");
    return *best;
}
Agent::Agent(const Particles& initial)
    : belief(copy_particles(initial)), initial_belief(copy_particles(initial)) {}
void Agent::update_history(const Action& action, const Observation& observation) {
    history.emplace_back(action, observation);
}
} // namespace pomcp
