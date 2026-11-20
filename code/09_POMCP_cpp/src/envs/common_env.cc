#include "pomcp/temporal.h"
#include "pomcp/random.h"

namespace pomcp {
Environment::Environment(const TemporalModel& model, const std::vector<int>& hidden, std::uint64_t seed)
    : model_(model), state_(model.environment_initial(hidden)), random_(std::make_unique<PythonRandom>(seed)) {}
Feedback Environment::step(const Action& action) {
    std::map<int, bool> observed;
    std::vector<std::pair<int, std::string>> outcomes;
    const auto next = model_.transition(state_, action, &observed, random_.get(), nullptr, nullptr, &outcomes);
    state_ = next.state;
    const auto& s = dynamic_cast<const TemporalState&>(*state_);
    return {next.observation, next.reward, s.now, s.status, s.reason, std::move(observed), std::move(outcomes)};
}
Tick Environment::now() const { return dynamic_cast<const TemporalState&>(*state_).now; }
std::string Environment::status() const { return dynamic_cast<const TemporalState&>(*state_).status; }
std::vector<Action> Environment::available_actions() const { return model_.actions(state_, {}); }
} // namespace pomcp
