#include "pomcp/envs/butler_env.h"
namespace pomcp {
const EnvironmentProfile& ButlerEnv::domain_profile() {
    static const EnvironmentProfile profile{"ButlerEnv", {"butler-po", "butler-fo"}};
    return profile;
}
ButlerEnv::ButlerEnv(std::shared_ptr<const TemporalModel> model, const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, domain_profile()) {}
} // namespace pomcp
