#include "pomcp/model.h"
#include <stdexcept>

namespace pomcp {
Particles copy_particles(const Particles& particles) {
    Particles copied;
    copied.reserve(particles.size());
    for (const auto& state : particles) copied.push_back(state->clone());
    return copied;
}
Particles reinvigorate(const Particles& particles, std::size_t minimum,
                      Random& random, const StateTransform& transform) {
    auto result = copy_particles(particles);
    if (result.empty()) throw std::runtime_error("Particle deprivation.");
    // The reference retains excess particles, and samples from the original set.
    while (result.size() < minimum) {
        auto state = particles.at(random.below(particles.size()))->clone();
        if (transform) state = transform(state);
        result.push_back(std::move(state));
    }
    return result;
}
RolloutPolicy random_rollout(const Model& model) {
    return [&model](const StatePtr& state, const History& history, Random& random) {
        const auto actions = model.actions(state, history);
        return actions.at(random.below(actions.size()));
    };
}
} // namespace pomcp
