#pragma once
#include <functional>
#include <memory>
#include <string>
#include <utility>
#include <vector>

namespace pomcp {
using Action = std::string;
using Observation = std::string;
using History = std::vector<std::pair<Action, Observation>>;

struct State;
using StatePtr = std::shared_ptr<const State>;
struct State {
    virtual ~State() = default;
    virtual StatePtr clone() const = 0;
    virtual std::string key() const = 0;
};
using Particles = std::vector<StatePtr>;

class Random {
public:
    virtual ~Random() = default;
    virtual std::size_t below(std::size_t n) = 0;
    virtual double uniform() = 0;
};

// Same contract as framework.basics.sample_generative_model: (s', o, r, nsteps).
// The model supplies nsteps; this is not a temporal-duration interpretation.
struct Step {
    StatePtr state;
    Observation observation;
    double reward = 0;
    int nsteps = 1;
};
class Model {
public:
    virtual ~Model() = default;
    // Preserve policy-model iteration order: it decides ties in the reference.
    virtual std::vector<Action> actions(const StatePtr&, const History&) const = 0;
    virtual Step sample(const StatePtr&, const Action&, Random&) const = 0;
    virtual bool is_terminal(const StatePtr&) const { return false; }
};
using RolloutPolicy = std::function<Action(const StatePtr&, const History&, Random&)>;
using LeafEvaluator = std::function<double(const StatePtr&, const History&, Random&)>;
struct Preference {
    Action action;
    int visits;
    float value;
};
using ActionPrior = std::function<std::vector<Preference>(const StatePtr&, const History&)>;
using StateTransform = std::function<StatePtr(const StatePtr&)>;

Particles copy_particles(const Particles& particles);
Particles reinvigorate(const Particles& particles, std::size_t minimum,
                      Random& random, const StateTransform& transform = {});
RolloutPolicy random_rollout(const Model& model);
} // namespace pomcp
