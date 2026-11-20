#pragma once
#include "pomcp/model.h"

namespace pomcp {
struct IndexState final : State {
    explicit IndexState(int id) : id(id) {}
    int id;
    StatePtr clone() const override { return std::make_shared<IndexState>(id); }
    std::string key() const override { return std::to_string(id); }
};
int state_id(const StatePtr&);
class TigerModel final : public Model {
public:
    explicit TigerModel(double noise = 0.15) : noise(noise) {}
    double noise;
    std::vector<Action> actions(const StatePtr&, const History&) const override;
    Step sample(const StatePtr&, const Action&, Random&) const override;
};
struct Outcome {
    double probability;
    int next_state;
    Observation observation;
    double reward;
    int nsteps;
};
// Small finite generative-model adapter for differential fixtures, not a YAML loader.
class TableModel final : public Model {
public:
    std::vector<Action> action_order;
    std::vector<std::vector<std::vector<Outcome>>> outcomes; // state/action/outcome
    std::vector<Action> actions(const StatePtr&, const History&) const override;
    Step sample(const StatePtr&, const Action&, Random&) const override;
};
} // namespace pomcp
