#pragma once
#include "pomcp/model.h"
#include "pomcp/search.h"
#include <cstdint>
#include <iosfwd>
#include <map>
#include <unordered_map>

namespace pomcp {
using Tick = std::int64_t;
struct TemporalState;
struct Feedback;
struct FilterDiagnostics {
    std::size_t sources = 0, candidates = 0, retained = 0, unique = 0;
    std::size_t propagated_without_refresh = 0;
    double effective_samples = 0, evidence_probability = 0;
};
struct Expr {
    std::string op;
    int index = 0;
    double value = 0;
    std::vector<Expr> children;
};
struct Effect {
    std::string op;
    int index = 0;
    Expr amount;
    std::vector<Expr> conditions;
};
struct DelayedEffects { Tick delay; std::vector<Effect> effects; };
struct TransitionOutcome {
    std::string name;
    double probability = 1;
    double reward = 0;
    std::vector<Effect> effects;
    bool restore_start = false;
    std::vector<DelayedEffects> delayed;
    std::vector<Effect> completion_effects;
    // A failed initiation may end immediately; successful holds retain duration.
    bool finish_at_start = false;
};
struct TemporalAction {
    std::string name;
    Tick duration;
    double reward;
    std::vector<Expr> start, invariant, end;
    std::vector<Effect> start_effects, end_effects;
    std::vector<TransitionOutcome> outcomes;
    std::vector<std::pair<Expr, int>> observations;
    bool observe_outcome = false;
    bool transition_at_start = false;
    // Deterministic equipment process: starts when its trigger is enabled,
    // without becoming an agent decision or occupying the robot by itself.
    bool automatic = false;
};
struct Alternative { double probability; std::vector<int> truth; };
struct PriorGroup { std::vector<int> fluents; std::vector<Alternative> alternatives; };
struct PriorPopulation { std::vector<int> groups, counts; };
class CountedPrior;
struct CalendarEvent { Tick time; Effect effect; };
struct RewardMilestone { std::string name; Expr condition; double reward; };
struct GoalDeadline { std::string name; Tick time; Expr condition; };
struct TemporalDefinition {
    Tick scale;
    double failure_penalty = 0;
    bool fully_observed = false;
    bool goal_requires_idle = true;
    std::vector<std::string> facts, numeric_names;
    std::vector<double> numeric_initial;
    std::vector<int> public_initial;
    std::vector<PriorGroup> groups;
    std::vector<PriorPopulation> populations;
    std::vector<TemporalAction> actions;
    std::vector<CalendarEvent> calendar;
    std::vector<Expr> goals;
    std::vector<RewardMilestone> reward_milestones;
    std::vector<GoalDeadline> goal_deadlines;
};
struct TemporalInput {
    std::shared_ptr<TemporalDefinition> definition;
    // Used only by Environment construction. Not stored in the model definition.
    std::vector<int> environment_hidden;
    // Public identity, separate from transition rules and private world state.
    // Empty for legacy, untagged native inputs.
    std::string domain_name, instance_name;
};
struct RestoreFact { int index; unsigned char truth, modified; signed char known; };
struct RestoreNumber { int index; double adjustment; };
struct Pending {
    int action; Tick start, end;
    std::vector<RestoreFact> restore_facts;
    std::vector<RestoreNumber> restore_numbers;
    int start_outcome = -1; // Already sampled, observed branch; its cleanup occurs at end.
};
struct ScheduledEffects { Tick time; std::vector<Effect> effects; };
struct TemporalState final : State {
    Tick now = 0;
    std::size_t calendar_cursor = 0;
    std::vector<unsigned char> facts, modified;
    std::vector<signed char> known; // -1 unknown, 0 false, 1 true
    std::vector<double> numbers;
    std::vector<std::vector<unsigned char>> support;
    // Each clause records a past observed nonterminal goal check: at least one
    // listed INITIAL hidden goal fluent was false. Keeps rejuvenation causal.
    std::vector<std::vector<int>> nonterminal_goal_constraints;
    std::vector<Pending> pending;
    std::vector<ScheduledEffects> scheduled;
    // Episode bookkeeping, copied with a particle; never an action guard.
    std::vector<unsigned char> rewarded_milestones;
    std::string status = "running", reason;
    StatePtr clone() const override;
    std::string key() const override;
    std::string public_key() const;
};
TemporalInput read_temporal(std::istream&);
struct SearchDiagnostics {
    std::uint64_t samples = 0, terminal_samples = 0, positive_reward_events = 0;
    double reward_sum = 0;
    std::map<std::string, std::uint64_t> failures;
};
class TemporalModel final : public Model {
public:
    explicit TemporalModel(std::shared_ptr<const TemporalDefinition> definition);
    const TemporalDefinition& definition() const { return *definition_; }
    StatePtr initial_particle(Random&) const;
    StatePtr environment_initial(const std::vector<int>& hidden) const;
    StatePtr rejuvenate(const StatePtr&, Random&, const std::function<void()>& check_budget = {}) const;
    Particles posterior(const StatePtr&, const Action&, const Feedback&, std::size_t count,
                        Random&, double time_budget_seconds = 0) const;
    void validate_reachable_filter() const;
    double counted_prior_mass(const TemporalState&, const std::function<void()>& budget = {}) const;
    Particles reachable_posterior(const Particles&, const Action&, const Feedback&,
                                 std::size_t count, Random&, FilterDiagnostics&,
                                 double time_budget_seconds = 0) const;
    std::vector<Action> actions(const StatePtr&, const History&) const override;
    Step sample(const StatePtr&, const Action&, Random&) const override;
    Step transition(const StatePtr&, const Action&, std::map<int, bool>* observed_facts = nullptr,
                    Random* random = nullptr,
                    const std::map<int, std::string>* forced_outcomes = nullptr,
                    double* transition_probability = nullptr,
                    std::vector<std::pair<int, std::string>>* completed_outcomes = nullptr) const;
    bool has_stochastic_transitions() const;
    bool goal(const TemporalState&) const;
    void configure_public_cache(bool enabled) const;
    void reset_diagnostics(bool enabled) const;
    const SearchDiagnostics& diagnostics() const { return diagnostics_; }
private:
    std::shared_ptr<const TemporalDefinition> definition_;
    mutable bool diagnostics_enabled_ = false;
    mutable SearchDiagnostics diagnostics_;
    mutable bool cache_enabled_ = false;
    mutable bool reachable_validated_ = false;
    mutable std::unordered_map<std::string, std::vector<Action>> action_cache_;
    mutable std::unordered_map<std::string, std::shared_ptr<CountedPrior>> counted_prior_cache_;
    const CountedPrior& counted_prior(const TemporalState&) const;
    TemporalState initial_common() const;
    void initialize_milestones(TemporalState&) const;
    void infer(TemporalState&) const;
    void record_goal_feedback(TemporalState&) const;
    bool can_start(const TemporalState&, int action) const;
    std::string activate_automatic(TemporalState&) const;
    Tick next_time(const TemporalState&) const;
};
struct Feedback {
    Observation observation;
    double reward;
    Tick time;
    std::string status, reason;
    std::map<int, bool> observed_facts;
    std::vector<std::pair<int, std::string>> outcomes;
};
class Environment {
public:
    Environment(const TemporalModel&, const std::vector<int>& hidden, std::uint64_t seed = 0);
    Feedback step(const Action&);
    Tick now() const;
    std::string status() const;
    // Public information only; safe to use for replay diagnostics.
    std::vector<Action> available_actions() const;
private:
    const TemporalModel& model_;
    StatePtr state_;
    std::unique_ptr<Random> random_;
};
int run_temporal(std::istream&, std::ostream&, Config, int steps, int particles,
                 std::uint64_t seed, double decision_limit, bool check_only, bool replay, bool trace_search = false,
                 const std::string& rollout_mode = "random", int guide_prior_visits = 0,
                 const std::string& belief_update = "tree", std::uint64_t environment_seed = 0,
                 bool ptrpg_stn = false, const std::string& heuristic = {});
} // namespace pomcp
