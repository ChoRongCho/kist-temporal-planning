#include "sapa_rtpg.h"

#include "evaluators.h"
#include "stn.h"
#include "trace.h"

#include <algorithm>
#include <optional>
#include <queue>
#include <stdexcept>

namespace tp::heuristics {
namespace {

struct PositiveAction {
    Bits preconditions;
    Bits immediate;
    Bits delayed;
    ExactTime delay;
};

// Do and Kambhampati (ECP 2001), Figure 4, Max-span, Min-slack and Sum-duration heuristics.
// The paper's action representation checks preconditions before applying an
// action, then queues its delayed effects. Reject inputs that require changing
// this rule. Graph effects are positive under the paper's delete relaxation.
class SapaRTPG final : public LeafEvaluator {
public:
    SapaRTPG(const Model& model, SapaMetric metric) : metric(metric), goals(model.goals) {
        if (!model.automatic_starts.empty()) unsupported("automatic processes");
        deadline_end.resize(model.actions.size(), Bits(model.words));
        std::vector<bool> deadline_endpoint(model.actions.size());
        for (const int start_id : model.initial_starts) {
            const auto& start = model.actions[start_id];
            const auto& end = model.actions[start.pair];
            Bits execution(model.words);
            execution[end.execution / 64] = uint64_t{1} << (end.execution % 64);
            const Bits empty(model.words);
            if (start.add != execution || start.del != empty || !start.probabilistic.empty() ||
                end.add != empty || end.del != execution || end.neg != empty ||
                !end.probabilistic.empty() || start.stn_duration != start.stn_duration_upper)
                unsupported("timed effects or non-propositional goal deadlines");
            deadline_end[start.pair] = end.pos;
            deadline_end[start.pair][end.execution / 64] &= ~execution[end.execution / 64];
            deadline_endpoint[start_id] = deadline_endpoint[start.pair] = true;
            latest_deadline = std::max(latest_deadline, start.stn_duration);
        }
        if (model.bounded_horizon) latest_deadline = std::max(latest_deadline, model.stn_deadline);
        if (uses_slack() && !model.bounded_horizon && model.initial_starts.empty())
            unsupported("a finite goal deadline is required for Min-Slack");
        delayed.resize(model.actions.size(), Bits(model.words));
        const Bits empty(model.words);
        for (int id = 0; id < static_cast<int>(model.actions.size()); ++id) {
            if (deadline_endpoint[id]) continue;
            const auto& action = model.actions[id];
            if (action.kind == 3 || action.automatic || action.same_time_as_previous ||
                action.neg != empty || !action.probabilistic.empty())
                unsupported("negative guards, snap ordering, or outcome distributions");
        }
        for (int id = 0; id < static_cast<int>(model.actions.size()); ++id) {
            const auto& action = model.actions[id];
            if (deadline_endpoint[id] || action.kind == 2) continue;
            PositiveAction relaxed{action.pos, action.add, empty, 0};
            if (action.kind == 1) {
                const auto& end = model.actions[action.pair];
                Bits execution(model.words);
                execution[action.execution / 64] |= uint64_t{1} << (action.execution % 64);
                if (end.pos != execution || action.stn_duration != action.stn_duration_upper)
                    unsupported("end guards or flexible duration");
                relaxed.delayed = end.add;
                relaxed.delay = action.stn_duration;
                relaxed.immediate[action.execution / 64] &= ~execution[action.execution / 64];
                delayed[action.pair] = end.add;
            }
            actions.push_back(std::move(relaxed));
        }
    }

    double evaluate(const EvaluationContext& context) const override {
        return paper_value(context).score;
    }

    PaperValue paper_value(const EvaluationContext& context) const override {
        const auto& model = context.model;
        const auto& stn = context.stn;
        const ExactTime now = stn.exact_time(1);
        const auto raw_cost = cost(context, now);
        const auto seconds = [&](const ExactTime& value) {
            return ExactTime(value / model.stn_scale).convert_to<double>();
        };
        const bool inverted = metric == SapaMetric::DeadlineMinusMinSlack;
        const double h = raw_cost ? seconds(inverted ? ExactTime(latest_deadline - *raw_cost) : *raw_cost) : INF;
        const double score = 1. / (1. + h);
        if (context.trace) context.trace->emit("sapa_heuristic_end", [&](std::ostream& out) {
            const char* name = inverted ? "legacy:sapa_deadline_minus_slack" : uses_slack() ? "sapa_min_slack" :
                (metric == SapaMetric::MaxSpan ? "sapa_maxspan" : "sapa_sumduration");
            out << ",\"heuristic\":\"" << name << "\",\"raw_cost_seconds\":";
            trace_number(out, h);
            if (uses_slack()) {
                out << ",\"raw_slack_seconds\":";
                trace_number(out, raw_cost ? seconds(*raw_cost) : -INF);
            }
            out << ",\"value\":";
            trace_number(out, score);
        });
        return {raw_cost ? seconds(*raw_cost) : (uses_slack() ? -INF : INF), score};
    }

private:
    bool uses_slack() const {
        return metric == SapaMetric::MinSlack || metric == SapaMetric::DeadlineMinusMinSlack;
    }

    static void unsupported(const char* reason) {
        throw std::invalid_argument(std::string("Sapa RTPG input outside the supported paper model: ") + reason);
    }

    std::optional<ExactTime> cost(const EvaluationContext& context, const ExactTime& now) const {
        const auto& model = context.model;
        const auto& stn = context.stn;
        ExactTime time = now;
        Bits reached = context.state;
        std::vector<bool> marked(actions.size());
        const auto bit_at = [](int fact) { return uint64_t{1} << (fact % 64); };
        Bits targets = goals;
        std::vector<std::optional<ExactTime>> due(model.facts), reached_at(model.facts);
        auto add_deadline = [&](const Bits& facts, const ExactTime& deadline) {
            for (int f = 0; f < model.facts; ++f) {
                if (!(facts[f / 64] & bit_at(f))) continue;
                targets[f / 64] |= bit_at(f);
                if (!due[f] || deadline < *due[f]) due[f] = deadline;
            }
        };
        if (model.bounded_horizon) add_deadline(goals, model.stn_deadline);
        for (const auto& pending : stn.pending)
            add_deadline(deadline_end[pending.action], stn.exact_time(pending.end));
        for (int f = 0; f < model.facts; ++f)
            if (reached[f / 64] & bit_at(f)) reached_at[f] = now;
        struct Support {
            int reached_by = -1;
            int queued_by = -1;
        };
        std::vector<Support> supporters(model.facts);
        using Event = std::pair<ExactTime, int>;
        std::priority_queue<Event, std::vector<Event>, std::greater<Event>> events;
        std::vector<std::optional<ExactTime>> queued(model.facts);
        auto add = [&](const Bits& effects, const ExactTime& at, int action_id) {
            for (int fact = 0; fact < model.facts; ++fact) {
                const int word = fact / 64;
                const uint64_t bit = uint64_t{1} << (fact % 64);
                if (!(effects[word] & bit) || (reached[word] & bit)) continue;
                if (at == time) {
                    reached[word] |= bit;
                    supporters[fact].reached_by = action_id;
                    reached_at[fact] = time;
                } else if (!queued[fact] || at < *queued[fact]) {
                    queued[fact] = at;
                    supporters[fact].queued_by = action_id;
                    events.emplace(at, fact);
                }
            }
        };
        for (const auto& pending : stn.pending)
            add(delayed[pending.action], std::max(now, stn.exact_time(pending.end)), -1);

        while (!model.bounded_horizon || time <= model.stn_deadline) {
            for (int f = 0; f < model.facts; ++f)
                if (due[f] && reached_at[f].value_or(time) > *due[f])
                    return std::nullopt;
            if (subset(targets, reached)) {
                if (uses_slack()) {
                    std::optional<ExactTime> slack;
                    for (int f = 0; f < model.facts; ++f) {
                        if (!due[f]) continue;
                        const ExactTime remaining = *due[f] - *reached_at[f];
                        if (!slack || remaining < *slack) slack = remaining;
                    }
                    return slack.value_or(latest_deadline);
                }
                if (metric == SapaMetric::MaxSpan) return ExactTime(time - now);
                std::vector<bool> selected(actions.size());
                std::vector<int> needed;
                auto regress = [&](const Bits& facts) {
                    for (int fact = 0; fact < model.facts; ++fact) {
                        if (facts[fact / 64] & (uint64_t{1} << (fact % 64)))
                            needed.push_back(fact);
                    }
                };
                regress(targets);
                ExactTime total = 0;
                while (!needed.empty()) {
                    const int id = supporters[needed.back()].reached_by;
                    needed.pop_back();
                    if (id < 0 || selected[id]) continue;
                    selected[id] = true;
                    total += actions[id].delay;
                    regress(actions[id].preconditions);
                }
                return total;
            }
            bool fired = false;
            for (std::size_t id = 0; id < actions.size(); ++id) {
                const auto& action = actions[id];
                if (marked[id] || !subset(action.preconditions, reached)) continue;
                marked[id] = true;
                fired = true;
                add(action.immediate, time, id);
                add(action.delayed, time + action.delay, id);
            }
            if (fired) continue;
            while (!events.empty()) {
                const auto& [at, fact] = events.top();
                if (*queued[fact] == at && !(reached[fact / 64] & (uint64_t{1} << (fact % 64)))) break;
                events.pop();
            }
            if (events.empty()) break;
            time = events.top().first;
            while (!events.empty() && events.top().first == time) {
                const int fact = events.top().second;
                const uint64_t mask = uint64_t{1} << (fact % 64);
                if (!(reached[fact / 64] & mask)) {
                    reached[fact / 64] |= mask;
                    supporters[fact].reached_by = supporters[fact].queued_by;
                    reached_at[fact] = time;
                }
                events.pop();
            }
        }
        return std::nullopt;
    }

    const SapaMetric metric;
    const Bits goals;
    std::vector<PositiveAction> actions;
    std::vector<Bits> delayed, deadline_end;
    ExactTime latest_deadline = 0;
};
}

std::unique_ptr<LeafEvaluator> make_sapa_evaluator(const Model& model, SapaMetric metric) {
    return std::make_unique<SapaRTPG>(model, metric);
}
std::unique_ptr<LeafEvaluator> make_pddl_sapa_evaluator(const Model& model, std::string_view name,
                                                       const Bits& pddl_facts) {
    if (name != "sapa_sumduration" && name != "sapa_maxspan" && name != "sapa_min_slack")
        throw std::invalid_argument("Unknown Sapa RTPG metric");
    // Only the heuristic sees the source PDDL facts without the @idle or mutex
    // bits that the endpoint compiler introduced for search and execution.
    Model physical = model;
    for (int w = 0; w < model.words; ++w) physical.goals[w] &= pddl_facts[w];
    for (auto& action : physical.actions) {
        for (int w = 0; w < model.words; ++w) {
            action.pos[w] &= pddl_facts[w];
            action.neg[w] &= pddl_facts[w];
            action.add[w] &= pddl_facts[w];
            action.del[w] &= pddl_facts[w];
        }
        if (action.kind == 2) {
            const auto bit = uint64_t{1} << (action.execution % 64);
            action.pos[action.execution / 64] |= bit;
            action.del[action.execution / 64] |= bit;
        } else if (action.kind == 1) {
            action.add[action.execution / 64] |= uint64_t{1} << (action.execution % 64);
        }
    }
    return make_evaluator(physical, name);
}
} // namespace tp::heuristics
