#pragma once
#include "pomcp/envs/domain_env.h"
namespace pomcp {
class ProbMatchCellarEnv final : public DomainEnvironment {
public:
    static const EnvironmentProfile& domain_profile();
    ProbMatchCellarEnv(std::shared_ptr<const TemporalModel>, const TemporalInput&, std::uint64_t seed);
};
}
