#include "pomcp/temporal.h"
#include "pomcp/counted_prior.h"
#include "pomcp/protocol.h"
#include "pomcp/random.h"
#include <algorithm>
#include <cmath>
#include <limits>
#include <iomanip>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>

namespace pomcp {
namespace {
const Tick infinity = Tick(1) << 60;
const TemporalState& temporal(const StatePtr& state) { return dynamic_cast<const TemporalState&>(*state); }
double number(const Expr& e, const TemporalState& s) {
    if (e.op == "CONST") return e.value;
    if (e.op == "NUM") return s.numbers.at(e.index);
    if (e.op == "ADD") {
        double result = 0;
        for (const auto& child : e.children) result += number(child, s);
        return result;
    }
    if (e.op == "SUB" && e.children.size() == 2) return number(e.children[0], s) - number(e.children[1], s);
    throw std::runtime_error("Unsupported numeric expression: " + e.op);
}
int truth(const Expr& e, const TemporalState& s, bool knowledge) {
    if (e.op == "TRUE") return 1;
    if (e.op == "FACT") return knowledge ? s.known.at(e.index) : s.facts.at(e.index);
    if (e.op == "NOT") {
        int t = truth(e.children.at(0), s, knowledge);
        return t < 0 ? -1 : 1 - t;
    }
    if (e.op == "AND") {
        int result = 1;
        for (const auto& child : e.children) {
            int t = truth(child, s, knowledge);
            if (t == 0) return 0;
            if (t < 0) result = -1;
        }
        return result;
    }
    double left = number(e.children.at(0), s), right = number(e.children.at(1), s);
    if (e.op == "EQ") return left == right;
    if (e.op == "LT") return left < right;
    if (e.op == "LE") return left <= right;
    if (e.op == "GT") return left > right;
    if (e.op == "GE") return left >= right;
    throw std::runtime_error("Unsupported Boolean expression: " + e.op);
}
bool all(const std::vector<Expr>& list, const TemporalState& s, bool knowledge) {
    for (const auto& e : list) if (truth(e, s, knowledge) != 1) return false;
    return true;
}
void read_ids(const Expr& e, std::set<int>& ids, int offset) {
    if (e.op == "FACT") ids.insert(e.index);
    if (e.op == "NUM") ids.insert(offset + e.index);
    for (const auto& child : e.children) read_ids(child, ids, offset);
}
struct Batch {
    std::set<int> reads, writes;
    std::vector<Effect> effects;
};
Batch batch(const std::vector<Expr>& conditions, const std::vector<Effect>& effects, int offset) {
    Batch result; result.effects = effects;
    for (const auto& c : conditions) read_ids(c, result.reads, offset);
    for (const auto& e : effects) {
        for (const auto& c : e.conditions) read_ids(c, result.reads, offset);
        if (e.op == "INC" || e.op == "DEC") {
            result.writes.insert(offset + e.index);
            result.reads.insert(offset + e.index);
            read_ids(e.amount, result.reads, offset);
        } else result.writes.insert(e.index);
    }
    return result;
}
bool intersects(const std::set<int>& a, const std::set<int>& b) {
    for (int x : a) if (b.count(x)) return true;
    return false;
}
const TransitionOutcome* choose_outcome(const TemporalAction& action, Random* random) {
    const TransitionOutcome* only = nullptr;
    int count = 0;
    for (const auto& outcome : action.outcomes) if (outcome.probability > 0) { only = &outcome; ++count; }
    if (count <= 1) return only;
    if (!random) throw std::runtime_error("Stochastic transition requires a random stream");
    const double draw = random->uniform();
    double cumulative = 0;
    for (const auto& outcome : action.outcomes) {
        cumulative += outcome.probability;
        if (draw < cumulative) return &outcome;
    }
    return only; // Categorical mass was validated; absorb floating-point roundoff.
}
std::set<int> outcome_facts(const TemporalAction& action) {
    std::set<int> result;
    for (const auto& o : action.outcomes) if (o.probability > 0)
        for (const auto& e : o.effects) if (e.op == "SET" || e.op == "CLEAR") result.insert(e.index);
    return result;
}
int outcome_value(const TransitionOutcome& outcome, int id, const TemporalState& common,
                  const TemporalState& before) {
    int value = common.known.at(id);
    for (const char* op : {"CLEAR", "SET"})
        for (const auto& e : outcome.effects) if (e.index == id && e.op == op) {
            int guard=1;
            for(const auto& c:e.conditions) {
                int known=truth(c,before,true);
                if(known==0){guard=0;break;}
                if(known<0)guard=-1;
            }
            const int assigned=e.op=="SET"?1:0;
            if(guard==1)value=assigned;
            else if(guard<0 && value!=assigned)value=-1;
        }
    return value;
}
void infer_outcome_knowledge(const TemporalAction& action, const TemporalState& common, const TemporalState& before,
                             const std::map<int, bool>& observed, const std::map<int, int>& writers,
                             TemporalState& state) {
    if (action.observe_outcome) return; // Declared completion feedback identifies the result.
    if (std::count_if(action.outcomes.begin(), action.outcomes.end(), [](const auto& o) { return o.probability > 0; }) <= 1) return;
    const auto footprint = outcome_facts(action);
    std::vector<const TransitionOutcome*> possible;
    for (const auto& outcome : action.outcomes) if (outcome.probability > 0) {
        bool compatible = true;
        for (const auto& item : observed) {
            if (!footprint.count(item.first) || writers.at(item.first) > 1) continue;
            const int value = outcome_value(outcome, item.first, common, before);
            if (value >= 0 && value != int(item.second)) { compatible = false; break; }
        }
        if (compatible) possible.push_back(&outcome);
    }
    if (possible.empty()) throw std::runtime_error("Observation inconsistent with transition outcomes");
    for (int id : footprint) {
        state.modified.at(id) = 1; // Initial-factor inference is no longer valid for this fluent.
        int value = outcome_value(*possible.front(), id, common, before);
        for (const auto* o : possible) if (outcome_value(*o, id, common, before) != value) value = -1;
        state.known.at(id) = writers.at(id) > 1 ? -1 : value;
    }
}
void apply_effects(const std::vector<Batch>& batches, TemporalState& state) {
    const TemporalState before = state;
    auto guard = [&](const Effect& e, bool knowledge) {
        int result = 1;
        for (const auto& c : e.conditions) {
            const int value = truth(c, before, knowledge);
            if (value == 0) return 0;
            if (value < 0) result = -1;
        }
        return result;
    };
    for (const auto& b : batches) for (const auto& e : b.effects) {
        if (e.op == "CLEAR" && guard(e, false) == 1) state.facts.at(e.index) = 0;
    }
    for (const auto& b : batches) {
        for (const auto& e : b.effects) {
            const int known = guard(e, true);
            const bool physical = guard(e, false) == 1;
            if (e.op == "SET" && physical) state.facts.at(e.index) = 1;
            if (e.op == "SET" || e.op == "CLEAR") {
                if (known != 0) {
                    state.modified.at(e.index) = 1;
                    state.known.at(e.index) = known < 0 ? -1 : int(e.op == "SET");
                }
            } else if (e.op == "INC" || e.op == "DEC") {
                if (known < 0) throw std::runtime_error("Unobserved conditional numeric effect is unsupported");
                if (physical) state.numbers.at(e.index) += (e.op == "INC" ? 1 : -1) * number(e.amount, before);
            }
        }
    }
}
Observation observe(const TemporalDefinition& d, const TemporalState& state,
                    const std::vector<int>& completed, const std::map<int, bool>& values,
                    const std::vector<std::pair<int, std::string>>& outcomes = {}) {
    std::ostringstream out;
    out << "{\"time_ticks\":" << state.now << ",\"status\":";
    write_json_string(out, state.status);
    out << ",\"completed\":[";
    for (std::size_t i = 0; i < completed.size(); ++i) {
        if (i) out << ',';
        write_json_string(out, d.actions.at(completed[i]).name);
    }
    out << "],\"values\":[";
    bool first = true;
    std::map<int, bool> full_values;
    if (d.fully_observed)
        for (std::size_t i = 0; i < state.facts.size(); ++i) full_values[int(i)] = state.facts[i];
    for (const auto& item : (d.fully_observed ? full_values : values)) {
        if (!first) out << ',';
        first = false;
        out << '['; write_json_string(out, d.facts.at(item.first));
        out << ',' << (item.second ? "true" : "false") << ']';
    }
    out << "],\"outcomes\":[";
    for (std::size_t i = 0; i < outcomes.size(); ++i) {
        if (i) out << ',';
        out << '['; write_json_string(out, d.actions.at(outcomes[i].first).name); out << ',';
        write_json_string(out, outcomes[i].second); out << ']';
    }
    out << ']';
    if (d.fully_observed) {
        out << ",\"numeric_values\":[";
        for (std::size_t i = 0; i < state.numbers.size(); ++i) {
            if (i) out << ',';
            out << '['; write_json_string(out, d.numeric_names[i]); out << ',' << state.numbers[i] << ']';
        }
        out << "],\"active_actions\":[";
        for (std::size_t i = 0; i < state.pending.size(); ++i) {
            if (i) out << ',';
            const auto& p = state.pending[i];
            out << "{\"action\":"; write_json_string(out, d.actions[p.action].name);
            out << ",\"start_ticks\":" << p.start << ",\"end_ticks\":" << p.end;
            if (p.start_outcome >= 0) {
                out << ",\"start_outcome\":";
                write_json_string(out, d.actions[p.action].outcomes[p.start_outcome].name);
            }
            out << '}';
        }
        out << ']';
    }
    out << '}';
    return out.str();
}
} // namespace

StatePtr TemporalState::clone() const { return std::make_shared<TemporalState>(*this); }
std::string TemporalState::public_key() const {
    std::string result;
    auto scalar = [&](const auto& value) { result.append(reinterpret_cast<const char*>(&value), sizeof(value)); };
    auto vector = [&](const auto& values) {
        scalar(values.size());
        if (!values.empty()) result.append(reinterpret_cast<const char*>(values.data()), values.size()*sizeof(values[0]));
    };
    auto string = [&](const std::string& value) { scalar(value.size()); result += value; };
    std::function<void(const Expr&)> expression = [&](const Expr& e) {
        string(e.op); scalar(e.index); scalar(e.value); scalar(e.children.size());
        for (const auto& child : e.children) expression(child);
    };
    scalar(now); scalar(calendar_cursor);
    vector(known); vector(numbers); vector(modified);
    scalar(pending.size());
    for (const auto& p : pending) {
        scalar(p.action); scalar(p.start); scalar(p.end); scalar(p.start_outcome);
        scalar(p.restore_facts.size());
        for (const auto& f : p.restore_facts) { scalar(f.index); scalar(f.known); scalar(f.modified); }
        scalar(p.restore_numbers.size());
        for (const auto& n : p.restore_numbers) { scalar(n.index); scalar(n.adjustment); }
    }
    scalar(scheduled.size());
    for (const auto& future : scheduled) {
        scalar(future.time); scalar(future.effects.size());
        for (const auto& e : future.effects) {
            string(e.op); scalar(e.index); expression(e.amount); scalar(e.conditions.size());
            for (const auto& c : e.conditions) expression(c);
        }
    }
    scalar(support.size()); for (const auto& g : support) vector(g);
    scalar(nonterminal_goal_constraints.size()); for (const auto& c : nonterminal_goal_constraints) vector(c);
    scalar(status.size()); result += status;
    return result;
}
std::string TemporalState::key() const {
    // Public cache keys exclude hidden truth. Full state identity includes it,
    // including the saved truth needed to undo this action's reservations.
    std::string result = public_key();
    result.append(reinterpret_cast<const char*>(facts.data()), facts.size());
    if (!rewarded_milestones.empty())
        result.append(reinterpret_cast<const char*>(rewarded_milestones.data()), rewarded_milestones.size());
    for (const auto& p : pending) for (const auto& f : p.restore_facts)
        result.push_back(char(f.truth));
    result += reason;
    return result;
}
TemporalModel::TemporalModel(std::shared_ptr<const TemporalDefinition> definition)
    : definition_(std::move(definition)) {}
TemporalState TemporalModel::initial_common() const {
    const auto& d = *definition_;
    TemporalState s;
    s.facts.resize(d.facts.size(), 0);
    s.modified.resize(d.facts.size(), 0);
    s.known.resize(d.facts.size(), 0);
    s.numbers = d.numeric_initial;
    for (int id : d.public_initial) { s.facts.at(id) = 1; s.known.at(id) = 1; }
    for (const auto& group : d.groups) {
        s.support.emplace_back(group.alternatives.size(), 1);
        for (int id : group.fluents) s.known.at(id) = -1;
    }
    for (const auto& population : d.populations)
        for (int g : population.groups)
            for (std::size_t a=0; a<population.counts.size(); ++a)
                if (population.counts[a]==0) s.support[g][a]=0;
    infer(s);
    return s;
}
void TemporalModel::initialize_milestones(TemporalState& state) const {
    // Existing initial achievements earn nothing. In particular, sensing an
    // already-clean hidden room must not manufacture a task-completion reward.
    for (const auto& milestone : definition_->reward_milestones)
        state.rewarded_milestones.push_back(truth(milestone.condition, state, false) == 1);
}
void TemporalModel::infer(TemporalState& state) const {
    for (std::size_t g = 0; g < definition_->groups.size(); ++g) {
        const auto& group = definition_->groups[g];
        for (int id : group.fluents) {
            if (state.modified.at(id)) continue;
            int common = -2;
            for (std::size_t a = 0; a < group.alternatives.size(); ++a) if (state.support[g][a]) {
                const auto& t = group.alternatives[a].truth;
                int value = std::find(t.begin(), t.end(), id) != t.end();
                if (common == -2) common = value;
                else if (common != value) { common = -1; break; }
            }
            if (common == -2) throw std::runtime_error("Observation inconsistent with prior support");
            state.known.at(id) = static_cast<signed char>(common);
        }
    }
}
StatePtr TemporalModel::initial_particle(Random& random) const {
    auto state = std::make_shared<TemporalState>(initial_common());
    if (!definition_->populations.empty()) {
        const auto assignment=counted_prior(*state).sample(random);
        for (std::size_t g=0; g<assignment.size(); ++g)
            for (int id : definition_->groups[g].alternatives[assignment[g]].truth) state->facts.at(id)=1;
        if (auto reason=activate_automatic(*state); !reason.empty()) throw std::runtime_error(reason);
        initialize_milestones(*state);
        return state;
    }
    for (const auto& group : definition_->groups) {
        const double draw = random.uniform();
        double cumulative = 0;
        bool selected = false;
        for (const auto& a : group.alternatives) {
            cumulative += a.probability;
            if (draw < cumulative) {
                for (int id : a.truth) state->facts.at(id) = 1;
                selected = true; break;
            }
        }
        if (!selected) throw std::runtime_error("Prior probabilities do not cover random draw");
    }
    if (auto reason = activate_automatic(*state); !reason.empty()) throw std::runtime_error(reason);
    initialize_milestones(*state);
    return state;
}
StatePtr TemporalModel::environment_initial(const std::vector<int>& hidden) const {
    auto state = std::make_shared<TemporalState>(initial_common());
    for (int id : hidden) state->facts.at(id) = 1;
    if (auto reason = activate_automatic(*state); !reason.empty()) throw std::runtime_error(reason);
    initialize_milestones(*state);
    return state;
}
StatePtr TemporalModel::rejuvenate(const StatePtr& source, Random& random, const std::function<void()>& check_budget) const {
    const auto& original = temporal(source);
    if (!definition_->populations.empty()) {
        if (check_budget) check_budget();
        const auto assignment=counted_prior(original).sample(random,check_budget);
        auto state=std::make_shared<TemporalState>(original);
        for (std::size_t g=0; g<assignment.size(); ++g) {
            for (int id : definition_->groups[g].fluents) if (!state->modified.at(id)) state->facts.at(id)=0;
            for (int id : definition_->groups[g].alternatives[assignment[g]].truth)
                if (!state->modified.at(id)) state->facts.at(id)=1;
        }
        if ((original.status=="running" && goal(*state)) || (original.status=="solved" && !goal(*state)))
            throw std::runtime_error("Counted initial prior conflicts with recorded goal feedback");
        return state;
    }
    for (;;) {
        if (check_budget) check_budget();
        auto state = std::make_shared<TemporalState>(original);
        std::vector<unsigned char> initial_truth(definition_->facts.size(), 0);
        for (std::size_t g = 0; g < definition_->groups.size(); ++g) {
            const auto& group = definition_->groups[g];
            double mass = 0;
            for (std::size_t a = 0; a < group.alternatives.size(); ++a)
                if (original.support[g][a]) mass += group.alternatives[a].probability;
            if (!(mass > 0)) throw std::runtime_error("Empty conditional prior support");
            const double draw = random.uniform() * mass;
            double cumulative = 0;
            const Alternative* chosen = nullptr;
            for (std::size_t a = 0; a < group.alternatives.size(); ++a) if (original.support[g][a]) {
                cumulative += group.alternatives[a].probability;
                if (draw < cumulative) { chosen = &group.alternatives[a]; break; }
            }
            if (!chosen) throw std::runtime_error("Conditional prior probabilities do not cover draw");
            for (int id : group.fluents) if (!state->modified.at(id)) state->facts.at(id) = 0;
            for (int id : chosen->truth) {
                initial_truth.at(id) = 1;
                if (!state->modified.at(id)) state->facts.at(id) = 1;
            }
        }
        bool consistent = true;
        for (const auto& clause : original.nonterminal_goal_constraints) {
            bool some_false = false;
            for (int id : clause) if (!initial_truth.at(id)) some_false = true;
            if (!some_false) { consistent = false; break; }
        }
        if (!consistent) continue;
        // The observed terminal/running status is part of O as well. Preserve it.
        if (original.status == "running" && goal(*state)) continue;
        if (original.status == "solved" && !goal(*state)) continue;
        return state;
    }
}
void TemporalModel::record_goal_feedback(TemporalState& state) const {
    if (state.status != "running" || !state.pending.empty()) return;
    std::vector<int> unknown_goals;
    for (const auto& g : definition_->goals) {
        int known = truth(g, state, true);
        if (known == 0) return;
        if (known < 0) {
            if (g.op != "FACT" || state.modified.at(g.index)) return;
            unknown_goals.push_back(g.index);
        }
    }
    if (!unknown_goals.empty() && std::find(state.nonterminal_goal_constraints.begin(),
            state.nonterminal_goal_constraints.end(), unknown_goals) == state.nonterminal_goal_constraints.end())
        state.nonterminal_goal_constraints.push_back(std::move(unknown_goals));
}
bool TemporalModel::goal(const TemporalState& state) const {
    return (!definition_->goal_requires_idle || state.pending.empty()) && all(definition_->goals, state, false);
}
bool TemporalModel::can_start(const TemporalState& s, int id) const {
    const auto& d = *definition_;
    const auto& a = d.actions.at(id);
    // over_all holds over the running interval, after start effects. An action
    // may establish its own invariant at start (e.g. a vacuum pass token).
    if (!all(a.start, s, true)) return false;
    for (const auto& p : s.pending) if (p.action == id) return false;
    auto b = batch(a.start, a.start_effects, int(d.facts.size()));
    for (const auto& e : a.invariant) read_ids(e, b.reads, int(d.facts.size()));
    auto after = s;
    apply_effects({b}, after);
    for (const auto& p : s.pending)
        if (!all(d.actions[p.action].invariant, after, true)) return false;
    return all(a.invariant, after, true);
}
std::string TemporalModel::activate_automatic(TemporalState& state) const {
    const auto& d = *definition_;
    bool started;
    do {
        started = false;
        for (std::size_t id = 0; id < d.actions.size(); ++id) {
            const auto& a = d.actions[id];
            if (!a.automatic || !all(a.start, state, true) ||
                std::any_of(state.pending.begin(), state.pending.end(),
                            [&](const auto& p) { return p.action == int(id); })) continue;
            if (!can_start(state, int(id))) return "automatic process start conflicts with invariant: " + a.name;
            if (!all(a.start, state, false)) throw std::runtime_error("Inconsistent automatic process trigger: " + a.name);
            apply_effects({batch(a.start, a.start_effects, int(d.facts.size()))}, state);
            state.pending.push_back({int(id), state.now, state.now + a.duration, {}, {}});
            started = true;
        }
    } while (started);
    return {};
}
Tick TemporalModel::next_time(const TemporalState& s) const {
    const auto& d = *definition_;
    Tick next = infinity;
    for (const auto& p : s.pending) if (p.end > s.now) next = std::min(next, p.end);
    if (s.calendar_cursor < d.calendar.size()) next = std::min(next, d.calendar[s.calendar_cursor].time);
    for (const auto& future : s.scheduled) if (future.time > s.now) next = std::min(next, future.time);
    for (const auto& deadline : d.goal_deadlines)
        if (deadline.time > s.now) next = std::min(next, deadline.time);
    return next;
}
std::vector<Action> TemporalModel::actions(const StatePtr& state, const History&) const {
    const auto& s = temporal(state);
    if (s.status != "running") return {"__terminal__"};
    std::string key;
    if (cache_enabled_) {
        key = s.public_key();
        auto it = action_cache_.find(key);
        if (it != action_cache_.end()) return it->second;
    }
    std::vector<Action> result;
    for (std::size_t i = 0; i < definition_->actions.size(); ++i)
        if (!definition_->actions[i].automatic && can_start(s, int(i)))
            result.push_back("start:" + definition_->actions[i].name);
    if (next_time(s) != infinity) result.push_back("__advance__");
    if (result.empty()) result.push_back("__dead_end__");
    if (cache_enabled_) action_cache_.emplace(std::move(key), result);
    return result;
}
void TemporalModel::configure_public_cache(bool enabled) const {
    cache_enabled_ = enabled;
    action_cache_.clear();
    counted_prior_cache_.clear();
}
const CountedPrior& TemporalModel::counted_prior(const TemporalState& state) const {
    // Only observed support and public history clauses enter this cache key;
    // the simulator's hidden assignment is never used to construct the prior.
    std::string key;
    for (const auto& group : state.support) {
        key.append(reinterpret_cast<const char*>(group.data()),group.size());
        key.push_back(char(2));
    }
    for (const auto& clause : state.nonterminal_goal_constraints) {
        key.append(reinterpret_cast<const char*>(clause.data()),clause.size()*sizeof(int));
        key.append("clause;");
    }
    auto& distribution=counted_prior_cache_[key];
    if (!distribution) distribution=std::make_shared<CountedPrior>(*definition_,state);
    return *distribution;
}
double TemporalModel::counted_prior_mass(const TemporalState& state, const std::function<void()>& budget) const {
    return counted_prior(state).mass(budget);
}
void TemporalModel::reset_diagnostics(bool enabled) const {
    diagnostics_enabled_ = enabled;
    diagnostics_ = {};
}
bool TemporalModel::has_stochastic_transitions() const {
    for (const auto& a : definition_->actions)
        if (std::count_if(a.outcomes.begin(), a.outcomes.end(), [](const auto& o) { return o.probability > 0; }) > 1) return true;
    return false;
}
Step TemporalModel::sample(const StatePtr& state, const Action& action, Random& random) const {
    auto result = transition(state, action, nullptr, &random);
    if (diagnostics_enabled_) {
        ++diagnostics_.samples;
        if (temporal(state).status != "running") ++diagnostics_.terminal_samples;
        else if (temporal(result.state).status == "constraint_violation") ++diagnostics_.failures[temporal(result.state).reason];
        if (result.reward > 0) ++diagnostics_.positive_reward_events;
        diagnostics_.reward_sum += result.reward;
    }
    return result;
}
Step TemporalModel::transition(const StatePtr& source, const Action& command, std::map<int, bool>* observed_facts, Random* random,
                              const std::map<int, std::string>* forced_outcomes, double* transition_probability,
                              std::vector<std::pair<int, std::string>>* completed_outcomes) const {
    const auto& before = temporal(source);
    if (transition_probability) *transition_probability = 1;
    if (completed_outcomes) completed_outcomes->clear();
    if (before.status != "running") {
        if (observed_facts) observed_facts->clear();
        if (command != "__terminal__") throw std::runtime_error("Action requested after episode termination");
        return {source, observe(*definition_, before, {}, {}), 0, 1};
    }
    auto state = std::make_shared<TemporalState>(before);
    const auto& d = *definition_;
    std::vector<int> completed;
    std::map<int, bool> observed;
    std::vector<std::pair<int, std::string>> observed_outcomes;
    double reward = 0;
    auto result = [&] {
        if (d.fully_observed) {
            observed.clear();
            for (std::size_t i = 0; i < state->facts.size(); ++i) {
                observed[int(i)] = state->facts[i];
                state->known[i] = state->facts[i];
            }
        }
        if (observed_facts) *observed_facts = observed;
        if (completed_outcomes) *completed_outcomes = observed_outcomes;
        return Step{state, observe(d, *state, completed, observed, observed_outcomes), reward, 1};
    };
    auto fail = [&](const std::string& reason) {
        state->status = "constraint_violation"; state->reason = reason;
        reward = d.failure_penalty; completed.clear(); observed.clear(); observed_outcomes.clear();
    };
    auto learn_observations = [&] {
        for (const auto& item : observed) {
            state->known.at(item.first) = item.second;
            for (std::size_t g = 0; g < d.groups.size(); ++g) {
                const auto& group = d.groups[g];
                if (state->modified.at(item.first) || std::find(group.fluents.begin(), group.fluents.end(), item.first) == group.fluents.end()) continue;
                for (std::size_t a = 0; a < group.alternatives.size(); ++a) {
                    const auto& t = group.alternatives[a].truth;
                    bool value = std::find(t.begin(), t.end(), item.first) != t.end();
                    if (value != item.second) state->support[g][a] = 0;
                }
            }
        }
        infer(*state);
    };
    if (command == "__dead_end__") {
        if (actions(source, {}) != std::vector<Action>{"__dead_end__"}) throw std::runtime_error("Not a dead end");
        state->status = "dead_end";
        reward = d.failure_penalty;
        return result();
    }
    if (command.rfind("start:", 0) == 0) {
        int id = -1;
        for (std::size_t i = 0; i < d.actions.size(); ++i) if ("start:" + d.actions[i].name == command) { id = int(i); break; }
        if (id < 0 || d.actions[id].automatic || !can_start(before, id))
            throw std::runtime_error("Action is not enabled by public knowledge/time: " + command);
        const auto& a = d.actions[id];
        // Physical validation is separate from knowledge-based action enumeration.
        if (!all(a.start, before, false)) throw std::runtime_error("Particle inconsistent with observed action preconditions");
        auto b = batch(a.start, a.start_effects, int(d.facts.size()));
        for (const auto& e : a.invariant) read_ids(e, b.reads, int(d.facts.size()));
        Pending pending{id, state->now, state->now + a.duration, {}, {}};
        for (int written : b.writes) {
            const bool active = std::any_of(b.effects.begin(), b.effects.end(), [&](const auto& e) {
                const int target = (e.op == "INC" || e.op == "DEC") ? int(d.facts.size()) + e.index : e.index;
                return target == written && all(e.conditions, before, false);
            });
            if (!active) continue;
            if (written < int(d.facts.size())) pending.restore_facts.push_back({written, before.facts.at(written), before.modified.at(written), before.known.at(written)});
            else {
                const int index = written - int(d.facts.size());
                double adjustment = 0;
                for (const auto& e : b.effects) if ((e.op == "INC" || e.op == "DEC") && e.index == index && all(e.conditions, before, false))
                    adjustment += (e.op == "INC" ? -1 : 1) * number(e.amount, before);
                pending.restore_numbers.push_back({index, adjustment});
            }
        }
        const TransitionOutcome* start_outcome = nullptr;
        if (a.transition_at_start) {
            const TransitionOutcome* outcome = nullptr;
            if (forced_outcomes) {
                auto found = forced_outcomes->find(id);
                if (found == forced_outcomes->end()) throw std::runtime_error("Missing start outcome");
                for (const auto& candidate : a.outcomes)
                    if (candidate.name == found->second && candidate.probability > 0) outcome = &candidate;
                if (!outcome) throw std::runtime_error("Start outcome outside transition support");
            } else outcome = choose_outcome(a, random);
            if (!outcome) throw std::runtime_error("Start transition has no outcome");
            start_outcome = outcome;
            pending.start_outcome = int(outcome - a.outcomes.data());
            apply_effects({b, batch({}, outcome->effects, int(d.facts.size()))}, *state);
            reward += outcome->reward;
            if (transition_probability) *transition_probability *= outcome->probability;
            if (a.observe_outcome) observed_outcomes.push_back({id, outcome->name});
        } else apply_effects({b}, *state);
        if (start_outcome && start_outcome->finish_at_start) {
            // An unsuccessful initiation has no continuing interval. Finish in
            // this same response, without a pending timer or an epsilon delay.
            if (!all(a.invariant, *state, false)) {
                fail("invariant after stochastic start: " + a.name); return result();
            }
            if (!all(a.end, *state, false)) {
                fail("end condition: " + a.name); return result();
            }
            auto cleanup = a.end_effects;
            cleanup.insert(cleanup.end(), start_outcome->completion_effects.begin(), start_outcome->completion_effects.end());
            apply_effects({batch(a.end, cleanup, int(d.facts.size()))}, *state);
            completed.push_back(id);
            for (const auto& item : a.observations) if (truth(item.first, *state, false) == 1)
                observed[item.second] = state->facts.at(item.second);
            learn_observations();
        } else state->pending.push_back(std::move(pending));
        for (const auto& p : state->pending)
            if (!all(d.actions[p.action].invariant, *state, false)) {
                fail("invariant after start: " + d.actions[p.action].name); return result();
            }
    } else if (command == "__advance__") {
        Tick next = next_time(before);
        if (next == infinity || next <= before.now) throw std::runtime_error("No future event to advance to");
        state->now = next;
        std::vector<Batch> batches;
        std::vector<Batch> common_batches;
        std::vector<const TransitionOutcome*> outcomes;
        std::vector<Pending> completed_pending;
        std::vector<Pending> remaining;
        for (const auto& p : before.pending) {
            const auto& a = d.actions[p.action];
            if (!all(a.invariant, before, false)) { fail("invariant before event: " + a.name); return result(); }
            if (p.end == next) {
                if (!all(a.end, before, false)) { fail("end condition: " + a.name); return result(); }
                const TransitionOutcome* outcome = nullptr;
                if (a.transition_at_start) {
                    if (p.start_outcome < 0) throw std::runtime_error("Missing sampled start outcome");
                } else if (forced_outcomes && a.observe_outcome) {
                    auto observed_result = forced_outcomes->find(p.action);
                    if (observed_result == forced_outcomes->end()) throw std::runtime_error("Missing declared completion outcome");
                    for (const auto& o : a.outcomes)
                        if (o.name == observed_result->second && o.probability > 0) outcome = &o;
                    if (!outcome) throw std::runtime_error("Completion outcome is outside transition support");
                } else outcome = choose_outcome(a, random);
                if (transition_probability && outcome) *transition_probability *= outcome->probability;
                auto effects = outcome && outcome->restore_start ? std::vector<Effect>{} : a.end_effects;
                if (a.transition_at_start) {
                    const auto& cleanup = a.outcomes.at(p.start_outcome).completion_effects;
                    effects.insert(effects.end(), cleanup.begin(), cleanup.end());
                }
                if (outcome && outcome->restore_start) {
                    for (const auto& f : p.restore_facts) {
                        Effect e; e.op = f.truth ? "SET" : "CLEAR"; e.index = f.index; effects.push_back(e);
                    }
                    for (const auto& n : p.restore_numbers) {
                        Effect e; e.op = "INC"; e.index = n.index; e.amount.op = "CONST"; e.amount.value = n.adjustment; effects.push_back(e);
                    }
                }
                if (outcome) effects.insert(effects.end(), outcome->effects.begin(), outcome->effects.end());
                batches.push_back(batch(a.end, effects, int(d.facts.size())));
                auto common_effects = a.end_effects;
                if (outcome && std::count_if(a.outcomes.begin(), a.outcomes.end(), [](const auto& o) { return o.probability > 0; }) == 1)
                    common_effects.insert(common_effects.end(), outcome->effects.begin(), outcome->effects.end());
                common_batches.push_back(batch(a.end, common_effects, int(d.facts.size())));
                outcomes.push_back(outcome);
                completed_pending.push_back(p);
                completed.push_back(p.action);
            } else remaining.push_back(p);
        }
        while (state->calendar_cursor < d.calendar.size() && d.calendar[state->calendar_cursor].time == next) {
            batches.push_back(batch({}, {d.calendar[state->calendar_cursor].effect}, int(d.facts.size())));
            common_batches.push_back(batches.back());
            ++state->calendar_cursor;
        }
        state->scheduled.clear();
        for (const auto& future : before.scheduled) {
            if (future.time == next) {
                batches.push_back(batch({}, future.effects, int(d.facts.size())));
                common_batches.push_back(batches.back());
            } else state->scheduled.push_back(future);
        }
        for (std::size_t i = 0; i < batches.size(); ++i) {
            for (std::size_t j = 0; j < i; ++j) {
                if (intersects(batches[i].reads, batches[j].writes) || intersects(batches[j].reads, batches[i].writes) ||
                    intersects(batches[i].writes, batches[j].writes)) { fail("simultaneous endpoint interference"); return result(); }
            }
        }
        apply_effects(batches, *state);
        state->pending = std::move(remaining);
        for (const auto& p : state->pending) if (!all(d.actions[p.action].invariant, *state, false)) {
            fail("invariant after event: " + d.actions[p.action].name); return result();
        }
        for (std::size_t k = 0; k < completed.size(); ++k) {
            const int id = completed[k];
            const auto& a = d.actions[id];
            reward += outcomes[k] ? outcomes[k]->reward : (a.transition_at_start ? 0 : a.reward);
            if (outcomes[k]) {
                for (const auto& future : outcomes[k]->delayed) state->scheduled.push_back({next + future.delay, future.effects});
                if (a.observe_outcome) observed_outcomes.push_back({id, outcomes[k]->name});
            }
            for (const auto& item : a.observations) if (truth(item.first, *state, false) == 1)
                observed[item.second] = state->facts.at(item.second);
        }
        // Infer only what declared completion feedback and fluent observations
        // imply. A sampled branch without declared feedback remains hidden.
        TemporalState common = before;
        apply_effects(common_batches, common);
        std::map<int, int> writers;
        for (int id : completed) for (int fact : outcome_facts(d.actions[id])) ++writers[fact];
        for (int id : completed) infer_outcome_knowledge(d.actions[id], common, before, observed, writers, *state);
        for (std::size_t k = 0; k < outcomes.size(); ++k) if (outcomes[k] && outcomes[k]->restore_start)
            for (const auto& f : completed_pending[k].restore_facts) {
                state->known.at(f.index) = f.known;
                state->modified.at(f.index) = f.modified;
            }
        learn_observations();
    } else throw std::runtime_error("Unknown temporal command: " + command);
    if (auto reason = activate_automatic(*state); !reason.empty()) {
        fail(reason);
        return result();
    }
    // A deadline is checked at its actual happening, after simultaneous end
    // effects. It constrains the condition at that time, not at every later step.
    for (const auto& deadline : d.goal_deadlines)
        if (before.now < deadline.time && state->now >= deadline.time &&
            truth(deadline.condition, *state, false) != 1) {
            fail("goal deadline missed: " + deadline.name);
            return result();
        }
    if (goal(*state)) state->status = "solved";
    else {
        auto shift = std::find(d.facts.begin(), d.facts.end(), "(shift-open)");
        if (shift != d.facts.end() && !state->facts[std::size_t(shift - d.facts.begin())]) fail("shift closed before goal");
    }
    if (state->status == "running" || state->status == "solved") {
        for (std::size_t i = 0; i < d.reward_milestones.size(); ++i) {
            const auto& milestone = d.reward_milestones[i];
            if (!state->rewarded_milestones[i] && truth(milestone.condition, *state, false) == 1) {
                reward += milestone.reward;
                state->rewarded_milestones[i] = 1;
            }
        }
    }
    record_goal_feedback(*state);
    return result();
}
} // namespace pomcp
