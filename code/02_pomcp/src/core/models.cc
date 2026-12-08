#include "pomcp/models.h"
#include <algorithm>
#include <stdexcept>

namespace pomcp {
int state_id(const StatePtr& state) { return dynamic_cast<const IndexState&>(*state).id; }
std::vector<Action> TigerModel::actions(const StatePtr&, const History&) const {
    return {"open-left", "open-right", "listen"};
}
Step TigerModel::sample(const StatePtr& state, const Action& action, Random& random) const {
    int current = state_id(state), next = current;
    float reward;
    if (action == "open-left" || action == "open-right") {
        next = static_cast<int>(random.below(2));
        reward = ((action == "open-left") == (current == 0)) ? -100.f : 10.f;
    } else if (action == "listen") reward = -1;
    else throw std::runtime_error("Unknown Tiger action");
    const double threshold = action == "listen" ? 1.0 - noise : 0.5;
    const int observation = random.uniform() < threshold ? next : 1 - next;
    return {std::make_shared<IndexState>(next), observation == 0 ? "tiger-left" : "tiger-right", reward, 1};
}
std::vector<Action> TableModel::actions(const StatePtr&, const History&) const { return action_order; }
Step TableModel::sample(const StatePtr& state, const Action& action, Random& random) const {
    auto it = std::find(action_order.begin(), action_order.end(), action);
    if (it == action_order.end()) throw std::runtime_error("Unknown table action");
    const auto& choices = outcomes.at(state_id(state)).at(std::size_t(it - action_order.begin()));
    const double draw = random.uniform();
    double cumulative = 0;
    for (const auto& choice : choices) {
        cumulative += choice.probability;
        if (draw < cumulative) return {std::make_shared<IndexState>(choice.next_state), choice.observation, choice.reward, choice.nsteps};
    }
    throw std::runtime_error("Outcome probabilities do not cover random draw");
}
} // namespace pomcp
