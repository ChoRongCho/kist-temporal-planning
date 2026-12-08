#include "pomcp/temporal.h"
#include <algorithm>
#include <chrono>
#include <stdexcept>

namespace pomcp {
Particles TemporalModel::posterior(const StatePtr& source, const Action& action,
                                  const Feedback& feedback, std::size_t count,
                                  Random& random, double time_budget_seconds) const {
    if (has_stochastic_transitions())
        throw std::runtime_error("Initial-factor posterior does not support stochastic transitions");
    if (count == 0) throw std::runtime_error("Posterior particle count must be positive");
    using Clock = std::chrono::steady_clock;
    const auto started = Clock::now();
    auto budget = [&] {
        if (time_budget_seconds > 0 && std::chrono::duration<double>(Clock::now() - started).count() >= time_budget_seconds)
            throw std::runtime_error("Belief update response deadline exceeded");
    };
    const auto& before = dynamic_cast<const TemporalState&>(*source);
    auto conditioned = std::make_shared<TemporalState>(before);
    std::map<int, bool> predicted_values;
    const auto trial = transition(source, action, &predicted_values);
    const auto& after = dynamic_cast<const TemporalState&>(*trial.state);
    if (after.now != feedback.time || predicted_values.size() != feedback.observed_facts.size())
        throw std::runtime_error("Observation timing/shape contradicts the model");
    // In this adapter the observed fluents are exact Boolean values. Their
    // filters are public; observing a different set requires another model.
    for (const auto& item : predicted_values)
        if (!feedback.observed_facts.count(item.first))
            throw std::runtime_error("Observation filter is not determined by public history");

    for (const auto& evidence : feedback.observed_facts) {
        const int id = evidence.first;
        bool initial_factor = false;
        if (!after.modified.at(id)) {
            for (std::size_t g = 0; g < definition_->groups.size(); ++g) {
                const auto& group = definition_->groups[g];
                if (std::find(group.fluents.begin(), group.fluents.end(), id) == group.fluents.end()) continue;
                initial_factor = true;
                bool possible = false;
                for (std::size_t a = 0; a < group.alternatives.size(); ++a) {
                    const auto& truth = group.alternatives[a].truth;
                    const bool value = std::find(truth.begin(), truth.end(), id) != truth.end();
                    if (value != evidence.second) conditioned->support[g][a] = 0;
                    if (conditioned->support[g][a]) possible = true;
                }
                if (!possible) throw std::runtime_error("Observation contradicts prior/history support");
            }
        }
        if (!initial_factor && bool(after.facts.at(id)) != evidence.second)
            throw std::runtime_error("Observation contradicts a deterministic public effect");
    }

    Particles result;
    result.reserve(count);
    while (result.size() < count) {
        budget();
        // Reconstruct the PRE-action latent state from the original prior
        // conditioned on all evidence. Do not expose new knowledge before
        // executing the observed action in the generative model.
        auto particle = rejuvenate(conditioned, random, budget);
        auto next = transition(particle, action);
        // Also condition on the public running/terminal status and complete
        // observation packet, retaining any correlations this induces.
        if (next.observation == feedback.observation && next.reward == feedback.reward)
            result.push_back(std::move(next.state));
    }
    return result;
}
} // namespace pomcp
