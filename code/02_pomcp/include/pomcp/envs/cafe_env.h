#pragma once
#include "pomcp/envs/domain_env.h"
namespace pomcp {
class CafeEnv final : public DomainEnvironment {
public:
    static const EnvironmentProfile& domain_profile();
    CafeEnv(std::shared_ptr<const TemporalModel>, const TemporalInput&, std::uint64_t seed = 0);
};
} // namespace pomcp
