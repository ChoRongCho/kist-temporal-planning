#include "pomcp/temporal.h"
#include <iomanip>
#include <istream>
#include <stdexcept>
#include <cmath>
#include <algorithm>
#include <set>
#include <numeric>

namespace pomcp {
static Expr expression(std::istream& in) {
    Expr e; in >> e.op;
    if (e.op == "FACT" || e.op == "NUM") in >> e.index;
    else if (e.op == "CONST") in >> e.value;
    else if (e.op != "TRUE") {
        if (e.op != "NOT" && e.op != "AND" && e.op != "ADD" && e.op != "SUB" &&
            e.op != "EQ" && e.op != "LT" && e.op != "LE" && e.op != "GT" && e.op != "GE")
            throw std::runtime_error("Unknown expression opcode: " + e.op);
        int count; in >> count;
        if (count < 0 || count > 10000) throw std::runtime_error("Invalid expression arity");
        for (int i = 0; i < count; ++i) e.children.push_back(expression(in));
    }
    return e;
}
static Effect effect(std::istream& in) {
    Effect e; in >> e.op;
    if (e.op == "WHEN") {
        auto condition = expression(in);
        auto nested = effect(in);
        nested.conditions.insert(nested.conditions.begin(), std::move(condition));
        return nested;
    }
    in >> e.index;
    if (e.op == "INC" || e.op == "DEC") e.amount = expression(in);
    else if (e.op != "SET" && e.op != "CLEAR") throw std::runtime_error("Unknown effect opcode");
    return e;
}
static std::vector<int> indices(std::istream& in) {
    std::size_t count; in >> count;
    std::vector<int> result(count);
    for (auto& x : result) in >> x;
    return result;
}
TemporalInput read_temporal(std::istream& in) {
    std::string magic; in >> magic;
    if (magic != "TOMATO_PO5" && magic != "TEMPORAL_MDP1" && magic != "TEMPORAL_PO1" &&
        magic != "TEMPORAL_MDP2" && magic != "TEMPORAL_PO2" &&
        magic != "TEMPORAL_MDP3" && magic != "TEMPORAL_PO3" &&
        magic != "TEMPORAL_MDP4" && magic != "TEMPORAL_PO4")
        throw std::runtime_error("Expected TOMATO_PO5 or TEMPORAL_MDP/PO version 1 to 4 input");
    const bool extended = magic != "TOMATO_PO5";
    const bool automatic_processes = magic == "TEMPORAL_MDP4" || magic == "TEMPORAL_PO4";
    const bool task_annotations = automatic_processes || magic == "TEMPORAL_MDP3" || magic == "TEMPORAL_PO3";
    const bool immediate_outcomes = task_annotations || magic == "TEMPORAL_MDP2" || magic == "TEMPORAL_PO2";
    TemporalInput input;
    input.definition = std::make_shared<TemporalDefinition>();
    auto& d = *input.definition;
    d.fully_observed = magic == "TEMPORAL_MDP1" || magic == "TEMPORAL_MDP2" || magic == "TEMPORAL_MDP3" || magic == "TEMPORAL_MDP4";
    in >> std::ws;
    if (in.peek() == 'E') {
        std::string tag;
        in >> tag >> std::quoted(input.domain_name) >> std::quoted(input.instance_name);
        if (tag != "ENVIRONMENT_V1" || input.domain_name.empty() || input.instance_name.empty())
            throw std::runtime_error("Invalid environment identity header");
    }
    in >> std::ws;
    if(in.peek()=='G') {
        std::string tag;int idle;
        if(!(in>>tag>>idle) || tag!="GOAL_POLICY_V1" || idle<0 || idle>1)
            throw std::runtime_error("Invalid goal termination policy");
        d.goal_requires_idle=idle;
    }
    in >> std::ws;
    if (in.peek() == 'P') {
        std::string tag; std::size_t n;
        in >> tag >> n;
        if (tag != "PRIOR_POPULATIONS_V1") throw std::runtime_error("Unknown prior population header");
        for (std::size_t i=0; i<n; ++i) d.populations.push_back({indices(in),indices(in)});
    }
    in >> d.scale >> d.failure_penalty;
    if (d.scale <= 0) throw std::runtime_error("Invalid time scale");
    if (!std::isfinite(d.failure_penalty) || d.failure_penalty > 0) throw std::runtime_error("Invalid failure penalty");
    std::size_t count; in >> count;
    d.facts.resize(count);
    for (auto& f : d.facts) in >> std::quoted(f);
    in >> count; d.numeric_names.resize(count); d.numeric_initial.resize(count);
    for (std::size_t i = 0; i < count; ++i) in >> std::quoted(d.numeric_names[i]) >> d.numeric_initial[i];
    d.public_initial = indices(in);
    input.environment_hidden = indices(in);
    in >> count; d.groups.resize(count);
    for (auto& group : d.groups) {
        group.fluents = indices(in);
        std::size_t n; in >> n; group.alternatives.resize(n);
        for (auto& alternative : group.alternatives) {
            in >> alternative.probability;
            alternative.truth = indices(in);
        }
    }
    std::set<int> counted_groups;
    for (const auto& population : d.populations) {
        if (population.groups.empty() || population.counts.empty() ||
            std::any_of(population.counts.begin(),population.counts.end(),[](int n){return n<0;}) ||
            std::accumulate(population.counts.begin(),population.counts.end(),0)!=int(population.groups.size()))
            throw std::runtime_error("Invalid prior population counts");
        std::vector<int> actual(population.counts.size(),0);
        for (int g : population.groups) {
            if (g<0 || g>=int(d.groups.size()) || !counted_groups.insert(g).second ||
                d.groups[g].alternatives.size()!=population.counts.size())
                throw std::runtime_error("Invalid/overlapping prior population groups");
            int matched=-1;
            for (std::size_t a=0; a<d.groups[g].alternatives.size(); ++a) {
                const auto& alternative=d.groups[g].alternatives[a];
                bool equal=true;
                for (int id : d.groups[g].fluents)
                    if ((std::find(input.environment_hidden.begin(),input.environment_hidden.end(),id)!=input.environment_hidden.end()) !=
                        (std::find(alternative.truth.begin(),alternative.truth.end(),id)!=alternative.truth.end())) {equal=false;break;}
                if (equal) {matched=int(a);break;}
            }
            if (matched<0) throw std::runtime_error("Environment outside declared population support");
            ++actual[matched];
        }
        if (actual!=population.counts) throw std::runtime_error("Environment violates declared population counts");
    }
    in >> count; d.actions.resize(count);
    for (auto& action : d.actions) {
        in >> std::quoted(action.name) >> action.duration >> action.reward >> action.observe_outcome;
        if (extended) in >> action.transition_at_start;
        if (automatic_processes) in >> action.automatic;
        if (action.transition_at_start && !action.observe_outcome)
            throw std::runtime_error("Start-time outcomes must be observed");
        for (auto* list : {&action.start, &action.invariant, &action.end}) {
            std::size_t n; in >> n;
            for (std::size_t i = 0; i < n; ++i) list->push_back(expression(in));
        }
        for (auto* list : {&action.start_effects, &action.end_effects}) {
            std::size_t n; in >> n;
            for (std::size_t i = 0; i < n; ++i) list->push_back(effect(in));
        }
        std::size_t outcomes; in >> outcomes;
        double mass = 0;
        for (std::size_t i = 0; i < outcomes; ++i) {
            TransitionOutcome outcome;
            in >> std::quoted(outcome.name) >> outcome.probability >> outcome.reward >> outcome.restore_start;
            if (immediate_outcomes) in >> outcome.finish_at_start;
            if (!std::isfinite(outcome.probability) || outcome.probability < 0 || !std::isfinite(outcome.reward))
                throw std::runtime_error("Invalid transition outcome probability/reward");
            mass += outcome.probability;
            std::size_t effects; in >> effects;
            for (std::size_t k = 0; k < effects; ++k) outcome.effects.push_back(effect(in));
            std::size_t delayed; in >> delayed;
            for (std::size_t k = 0; k < delayed; ++k) {
                DelayedEffects future;
                std::size_t n; in >> future.delay >> n;
                if (future.delay <= 0) throw std::runtime_error("Delayed effects require a positive delay");
                for (std::size_t j = 0; j < n; ++j) future.effects.push_back(effect(in));
                outcome.delayed.push_back(std::move(future));
            }
            if (extended) {
                std::size_t n; in >> n;
                for (std::size_t k = 0; k < n; ++k) outcome.completion_effects.push_back(effect(in));
            }
            if (action.transition_at_start && (outcome.restore_start || !outcome.delayed.empty()))
                throw std::runtime_error("Start transitions require explicit completion cleanup");
            if (outcome.finish_at_start && !action.transition_at_start)
                throw std::runtime_error("Immediate completion requires a start-time outcome");
            if (!action.transition_at_start && !outcome.completion_effects.empty())
                throw std::runtime_error("Completion cleanup requires a start-time outcome");
            action.outcomes.push_back(std::move(outcome));
        }
        if (outcomes == 0 || std::abs(mass - 1) > 1e-12)
            throw std::runtime_error("Transition outcome probabilities must sum to one");
        if (action.automatic && (action.transition_at_start || action.outcomes.size() != 1 ||
                                action.outcomes[0].probability != 1 || action.outcomes[0].restore_start))
            throw std::runtime_error("Automatic processes require a deterministic end transition without rollback");
        std::size_t n; in >> n;
        for (std::size_t i = 0; i < n; ++i) {
            auto filter = expression(in);
            int id; in >> id;
            action.observations.emplace_back(std::move(filter), id);
        }
    }
    in >> count;
    for (std::size_t i = 0; i < count; ++i) {
        Tick t; in >> t;
        d.calendar.push_back({t, effect(in)});
    }
    in >> count;
    for (std::size_t i = 0; i < count; ++i) d.goals.push_back(expression(in));
    if (task_annotations) {
        in >> count;
        for (std::size_t i = 0; i < count; ++i) {
            RewardMilestone milestone;
            in >> std::quoted(milestone.name) >> milestone.reward;
            milestone.condition = expression(in);
            if (!std::isfinite(milestone.reward) || milestone.reward <= 0)
                throw std::runtime_error("Milestone reward must be finite and positive");
            d.reward_milestones.push_back(std::move(milestone));
        }
        in >> count;
        for (std::size_t i = 0; i < count; ++i) {
            GoalDeadline deadline;
            in >> std::quoted(deadline.name) >> deadline.time;
            deadline.condition = expression(in);
            if (deadline.time <= 0) throw std::runtime_error("Goal deadline must be positive");
            d.goal_deadlines.push_back(std::move(deadline));
        }
    }
    if (!in) throw std::runtime_error("Truncated temporal model input");
    if (d.fully_observed && (!d.groups.empty() || !input.environment_hidden.empty()))
        throw std::runtime_error("Fully observed MDP cannot contain hidden initial facts or belief groups");
    return input;
}
} // namespace pomcp
