#include "pomcp/envs/prob_match_cellar_env.h"
namespace pomcp {
const EnvironmentProfile& ProbMatchCellarEnv::domain_profile() {
    static const EnvironmentProfile profile{"ProbMatchCellarEnv", {"prob-match-cellar-po"}};
    return profile;
}
ProbMatchCellarEnv::ProbMatchCellarEnv(std::shared_ptr<const TemporalModel> model, const TemporalInput& input, std::uint64_t seed)
    : DomainEnvironment(std::move(model), input, seed, domain_profile()) {}
}
