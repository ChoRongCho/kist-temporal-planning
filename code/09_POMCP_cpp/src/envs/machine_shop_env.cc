#include "pomcp/envs/machine_shop_env.h"
namespace pomcp {
const EnvironmentProfile& MachineShopEnv::domain_profile() {
    static const EnvironmentProfile profile{"MachineShopEnv", {"machine-shop-po"}};
    return profile;
}
MachineShopEnv::MachineShopEnv(std::shared_ptr<const TemporalModel> model, const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, domain_profile()) {}
}
