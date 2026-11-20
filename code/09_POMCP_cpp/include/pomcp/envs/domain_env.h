#pragma once
#include "pomcp/temporal.h"
#include <string_view>

namespace pomcp {
struct EnvironmentProfile {
    std::string type;
    std::vector<std::string> domains;
};

// Owns the shared model and one independent actual world. A profile binds the
// domain identity only; all physical/observation/reward rules come from YAML.
class DomainEnvironment {
public:
    // Compatibility path for native fixtures without environment metadata.
    DomainEnvironment(std::shared_ptr<const TemporalModel>, const TemporalInput&, std::uint64_t seed);
    virtual ~DomainEnvironment() = default;
    DomainEnvironment(const DomainEnvironment&) = delete;
    DomainEnvironment& operator=(const DomainEnvironment&) = delete;

    const TemporalModel& model() const { return *model_; }
    const EnvironmentProfile& profile() const { return profile_; }
    const std::string& domain_name() const { return domain_; }
    const std::string& instance_name() const { return instance_; }
    Feedback step(const Action& action) { return engine_.step(action); }
    Tick now() const { return engine_.now(); }
    std::string status() const { return engine_.status(); }
    std::vector<Action> available_actions() const { return engine_.available_actions(); }

protected:
    DomainEnvironment(std::shared_ptr<const TemporalModel>, const TemporalInput&,
                      std::uint64_t seed, const EnvironmentProfile&);
private:
    EnvironmentProfile profile_;
    std::string domain_, instance_;
    // Declaration order preserves model lifetime through engine destruction.
    std::shared_ptr<const TemporalModel> model_;
    Environment engine_;
};

// Unknown identities are errors; only genuinely untagged inputs use the legacy
// generic profile. Domain identity is never guessed from facts or action names.
const EnvironmentProfile& environment_profile(std::string_view domain);
std::unique_ptr<DomainEnvironment> make_environment(std::shared_ptr<const TemporalModel>,
                                                  const TemporalInput&, std::uint64_t seed = 0);
} // namespace pomcp
