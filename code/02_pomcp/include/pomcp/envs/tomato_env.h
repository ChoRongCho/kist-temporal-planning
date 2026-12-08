#pragma once
#include "pomcp/envs/domain_env.h"
namespace pomcp {
class TomatoEnv final : public DomainEnvironment {
public:
    static const EnvironmentProfile& domain_profile();
    TomatoEnv(std::shared_ptr<const TemporalModel>, const TemporalInput&, std::uint64_t seed = 0);
};
} // namespace pomcp
