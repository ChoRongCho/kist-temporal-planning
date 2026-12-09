#include "temporal_landmark.h"
#include "leaf_evaluator.h"
#include "stn.h"
#include "trace.h"

#include <algorithm>
#include <functional>
#include <map>
#include <optional>

namespace tp::heuristics {
namespace {
double time_score(double t, double deadline) {
    if (t > deadline) return 0;
    if (t == 0) return 1;
    const double z = std::log(t / (deadline + 1 - t));
    return 1 / (1 + std::exp(-(-.5 * z + 1)));
}

bool contains(const Bits& bits, int fact) {
    return bits[fact / 64] & (uint64_t(1) << (fact % 64));
}

// Literal 2*f is f, literal 2*f+1 is its negation.
std::vector<int> conditions(const Action& action, int facts) {
    std::vector<int> result;
    for (int f = 0; f < facts; ++f) {
        if (contains(action.pos, f)) result.push_back(2 * f);
        if (contains(action.neg, f)) result.push_back(2 * f + 1);
    }
    return result;
}
}

TemporalLandmarks::TemporalLandmarks(const Model& input)
    : model(input), events(model.actions.size()), achievers(2 * model.facts) {
    for (int f = 0; f < model.facts; ++f)
        if (contains(model.goals, f)) goals.push_back(2 * f);
    for (int id = 0; id < int(events.size()); ++id) {
        const auto& action = model.actions[id];
        if (action.kind == 3) continue;
        auto& event = events[id];
        event.conditions = conditions(action, model.facts);
        if (action.kind == 2) {
            const auto& start = model.actions[action.pair];
            event.start_conditions = conditions(start, model.facts);
            event.duration = ExactTime(start.stn_duration / model.stn_scale).convert_to<double>();
        }
        Bits adds = action.add, dels = action.del;
        // All outcomes of positive probability are possible achievers. Ignoring
        // case guards enlarges this set and weakens the necessary conditions.
        for (const auto& effect : action.probabilistic)
            for (const auto& row : effect.cases)
                for (const auto& outcome : row.outcomes) {
                    if (outcome.probability <= 0) continue;
                    for (int w = 0; w < model.words; ++w) {
                        adds[w] |= outcome.add[w];
                        dels[w] |= outcome.del[w];
                    }
                }
        for (int f = 0; f < model.facts; ++f) {
            // An event requiring the literal cannot make it true for the first time.
            if (contains(adds, f) && !contains(action.pos, f)) achievers[2*f].push_back(id);
            if (contains(dels, f) && !contains(action.neg, f)) achievers[2*f+1].push_back(id);
        }
    }
}

double TemporalLandmarks::earliest_goal_time(const Bits& state, const STN& stn) const {
    auto seconds = [&](int vertex) {
        return ExactTime(stn.exact_time(vertex) / model.stn_scale).convert_to<double>();
    };
    const double now = seconds(1);
    std::vector<double> pending(events.size(), INF);
    for (const auto& p : stn.pending)
        pending[p.action] = std::min(pending[p.action], std::max(0., seconds(p.end) - now));

    std::vector<std::optional<double>> memo(achievers.size());
    std::function<double(int)> remaining = [&](int literal) -> double {
        if (contains(state, literal / 2) == (literal % 2 == 0)) return 0;
        if (memo[literal]) return *memo[literal];
        // A cycle consisting solely of missing, mandatory predecessors has
        // no first achiever. Alternative achievers are intersected below.
        memo[literal] = INF;
        std::map<int, double> common;
        double delay = INF;
        bool first = true;
        for (int id : achievers[literal]) {
            const auto& event = events[id];
            std::map<int, double> required;
            for (int p : event.conditions) required[p] = 0;
            if (pending[id] == INF) {
                for (int p : event.start_conditions) required[p] = event.duration;
            }
            // A pending end may use its existing start, or a later execution.
            delay = std::min(delay, std::min(pending[id], event.duration));
            if (first) {
                common = std::move(required);
                first = false;
            } else {
                for (auto it = common.begin(); it != common.end();) {
                    auto found = required.find(it->first);
                    if (found == required.end()) it = common.erase(it);
                    else {
                        it->second = std::min(it->second, found->second);
                        ++it;
                    }
                }
            }
        }
        // Longest required chain. Independent landmarks can overlap in time.
        for (const auto& [p, lag] : common)
            delay = std::max(delay, remaining(p) + lag);
        memo[literal] = delay;
        return delay;
    };
    double bound = 0;
    for (int goal : goals) bound = std::max(bound, remaining(goal));
    return now + bound;
}

double TemporalLandmarks::evaluate(const EvaluationContext& context) const {
    const double time = earliest_goal_time(context.state, context.stn);
    const double value = time_score(time, model.deadline);
    if (context.trace) context.trace->emit("temporal_landmark_end", [&](std::ostream& out) {
        out << ",\"earliest_goal_time\":"; trace_number(out, time);
        out << ",\"value\":"; trace_number(out, value);
    });
    return value;
}
} // namespace tp::heuristics
