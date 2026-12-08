#include "pomcp/envs/tomato_env.h"
namespace pomcp {
const EnvironmentProfile& TomatoEnv::domain_profile() {
    static const EnvironmentProfile profile{"TomatoEnv", {"tomato-po", "tomato-fo"}};
    return profile;
}
TomatoEnv::TomatoEnv(std::shared_ptr<const TemporalModel> model, const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, domain_profile()) {}
} // namespace pomcp
