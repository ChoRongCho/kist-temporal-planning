#include "pomcp/envs/cafe_env.h"
namespace pomcp {
const EnvironmentProfile& CafeEnv::domain_profile() {
    static const EnvironmentProfile profile{"CafeEnv", {"cafe-po", "cafe-fo", "cafe-mdp"}};
    return profile;
}
CafeEnv::CafeEnv(std::shared_ptr<const TemporalModel> model, const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, domain_profile()) {}
} // namespace pomcp
