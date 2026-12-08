#pragma once
#include "pomcp/envs/domain_env.h"
namespace pomcp {
class MachineShopEnv final : public DomainEnvironment {
public:
    static const EnvironmentProfile& domain_profile();
    MachineShopEnv(std::shared_ptr<const TemporalModel>, const TemporalInput&, std::uint64_t seed);
};
}
