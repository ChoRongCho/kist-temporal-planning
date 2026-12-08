#include "pomcp/envs/domain_env.h"
#include "pomcp/envs/tomato_env.h"
#include "pomcp/envs/butler_env.h"
#include "pomcp/envs/barman_env.h"
#include "pomcp/envs/cafe_env.h"
#include "pomcp/envs/machine_shop_env.h"
#include "pomcp/envs/prob_match_cellar_env.h"
#include <algorithm>
#include <stdexcept>

namespace pomcp {
namespace {
const EnvironmentProfile& generic_profile() {
    static const EnvironmentProfile profile{"Environment", {}};
    return profile;
}
bool accepts(const EnvironmentProfile& profile, std::string_view name) {
    return std::any_of(profile.domains.begin(), profile.domains.end(),
                       [&](const auto& domain) { return std::string_view(domain) == name; });
}
using Factory = std::unique_ptr<DomainEnvironment>(*)(std::shared_ptr<const TemporalModel>,
                                                   const TemporalInput&, std::uint64_t);
template<class T>
std::unique_ptr<DomainEnvironment> construct(std::shared_ptr<const TemporalModel> model,
                                           const TemporalInput& input, std::uint64_t seed) {
    return std::make_unique<T>(std::move(model), input, seed);
}
struct Registration { const EnvironmentProfile& (*profile)(); Factory factory; };
const Registration registry[] = {
    {TomatoEnv::domain_profile, construct<TomatoEnv>},
    {ButlerEnv::domain_profile, construct<ButlerEnv>},
    {BarmanEnv::domain_profile, construct<BarmanEnv>},
    {CafeEnv::domain_profile, construct<CafeEnv>},
    {MachineShopEnv::domain_profile, construct<MachineShopEnv>},
    {ProbMatchCellarEnv::domain_profile, construct<ProbMatchCellarEnv>},
};
std::shared_ptr<const TemporalModel> validate_model_binding(std::shared_ptr<const TemporalModel> model,
                                        const TemporalInput& input, const EnvironmentProfile& profile) {
    if (!model || !input.definition || &model->definition() != input.definition.get())
        throw std::invalid_argument("Environment model and input definition do not match");
    if (profile.domains.empty()) {
        if (!input.domain_name.empty() || !input.instance_name.empty())
            throw std::invalid_argument("Tagged inputs require their registered domain environment");
    } else if (!accepts(profile, input.domain_name) || input.instance_name.empty()) {
        throw std::invalid_argument(profile.type + " cannot bind domain: " + input.domain_name);
    }
    return model;
}
} // namespace

DomainEnvironment::DomainEnvironment(std::shared_ptr<const TemporalModel> model,
                                     const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, generic_profile()) {}
DomainEnvironment::DomainEnvironment(std::shared_ptr<const TemporalModel> model,
                                     const TemporalInput& input, std::uint64_t seed,
                                     const EnvironmentProfile& profile)
    : profile_(profile), domain_(input.domain_name), instance_(input.instance_name),
      model_(validate_model_binding(std::move(model), input, profile_)),
      engine_(*model_, input.environment_hidden, seed) {}

const EnvironmentProfile& environment_profile(std::string_view domain) {
    if (domain.empty()) return generic_profile();
    for (const auto& entry : registry) if (accepts(entry.profile(), domain)) return entry.profile();
    throw std::invalid_argument("Unknown environment domain: " + std::string(domain));
}
std::unique_ptr<DomainEnvironment> make_environment(std::shared_ptr<const TemporalModel> model,
                                                   const TemporalInput& input, std::uint64_t seed) {
    if (input.domain_name.empty())
        return std::make_unique<DomainEnvironment>(std::move(model), input, seed);
    for (const auto& entry : registry)
        if (accepts(entry.profile(), input.domain_name)) return entry.factory(std::move(model), input, seed);
    throw std::invalid_argument("Unknown environment domain: " + input.domain_name);
}
} // namespace pomcp
