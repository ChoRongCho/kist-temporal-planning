#include "pomcp/envs/barman_env.h"
namespace pomcp {
const EnvironmentProfile& BarmanEnv::domain_profile() {
    static const EnvironmentProfile profile{"BarmanEnv", {"barman-po", "barman-fo", "barman-mdp"}};
    return profile;
}
BarmanEnv::BarmanEnv(std::shared_ptr<const TemporalModel> model, const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, domain_profile()) {}
} // namespace pomcp
