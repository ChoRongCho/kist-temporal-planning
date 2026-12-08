#include "pomcp/tomato_rollout.h"
#include "pomcp/random.h"
#include <algorithm>
#include <iostream>
#include <stdexcept>

int main() {
    using namespace pomcp;
    try {
        auto input = read_temporal(std::cin);
        TemporalModel model(input.definition);
        TomatoRollout guide(model);
        OrderedTemporalModel ordered(model, guide);
        PythonRandom random(0);
        Action first;
        for (int i = 0; i < 64; ++i) {
            auto particle = model.initial_particle(random);
            guide.clear_cache();
            auto base_actions = model.actions(particle, {});
            auto ranked = ordered.actions(particle, {});
            const auto recommended = guide.choose(particle, base_actions);
            if (i == 0) first = recommended;
            if (recommended != first) throw std::runtime_error("Unobserved physical state changed rollout advice");
            std::sort(base_actions.begin(), base_actions.end());
            std::sort(ranked.begin(), ranked.end());
            if (base_actions != ranked) throw std::runtime_error("Action ordering changed the legal action set");
        }
        auto a = model.initial_particle(random), b = model.initial_particle(random);
        if (dynamic_cast<const TemporalState&>(*a).public_key() != dynamic_cast<const TemporalState&>(*b).public_key())
            throw std::runtime_error("Public cache key leaked hidden facts");
        PythonRandom ra(42), rb(42);
        if (model.rejuvenate(a, ra)->key() != model.rejuvenate(b, rb)->key())
            throw std::runtime_error("Conditional resampling depends on the old unobserved assignment");
        auto state = model.environment_initial(input.environment_hidden);
        double reward = 0;
        int steps = 0;
        for (; steps < 2000; ++steps) {
            auto actions = model.actions(state, {});
            auto chosen = guide.choose(state, actions);
            if (std::find(actions.begin(), actions.end(), chosen) == actions.end())
                throw std::runtime_error("Rollout recommended an illegal action: " + chosen);
            // At every visited state, changing unobserved physical truth must
            // leave the advice unchanged. Do not let a cache hide a dependency.
            auto other = std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*state));
            for (std::size_t id=0; id<other->known.size(); ++id)
                if (other->known[id] < 0) other->facts[id] = !other->facts[id];
            guide.clear_cache();
            if (guide.choose(other, actions) != chosen)
                throw std::runtime_error("Rollout used unobserved physical truth during execution");
            const auto step = model.sample(state, chosen, random);
            state = step.state;
            reward += step.reward;
            const auto& temporal = dynamic_cast<const TemporalState&>(*state);
            if (temporal.status == "running") {
                auto refreshed = model.rejuvenate(state, random);
                const auto& posterior = dynamic_cast<const TemporalState&>(*refreshed);
                if (posterior.public_key() != temporal.public_key())
                    throw std::runtime_error("Resampling modified public history/time/resources");
                for (std::size_t id = 0; id < temporal.known.size(); ++id)
                    if (temporal.known[id] >= 0 && posterior.facts[id] != temporal.known[id])
                        throw std::runtime_error("Resampling contradicted observed information");
            }
            if (temporal.status != "running") {
                std::cout << "{\"test\":\"policy_only\",\"status\":\"" << temporal.status << "\",\"steps\":" << steps+1
                          << ",\"reward\":" << reward << ",\"model_time\":" << double(temporal.now)/input.definition->scale << "}\n";
                return temporal.status == "solved" ? 0 : 1;
            }
        }
        std::cerr << "Rollout policy did not terminate in " << steps << " commands\n";
        return 1;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
