#include "optic_relaxed_plan.h"
#include "evaluators.h"
#include "stn.h"
#include "trace.h"
#include <algorithm>
#include <queue>
#include <set>
#include <tuple>

namespace tp::heuristics {
namespace {
// Literal 2*f denotes f, literal 2*f+1 its negation. Both can be reached
// in the relaxation; neither deletes support already available.
std::vector<int> literals(const Bits& positives, const Bits& negatives) {
    std::vector<int> result;
    for (size_t w = 0; w < positives.size(); ++w) {
        auto bits = positives[w] | negatives[w];
        while (bits) {
            const int bit = __builtin_ctzll(bits);
            const int pos = 2 * (64 * w + bit);
            const uint64_t mask = uint64_t(1) << bit;
            if (positives[w] & mask) result.push_back(pos);
            if (negatives[w] & mask) result.push_back(pos + 1);
            bits &= bits - 1;
        }
    }
    return result;
}

// Each layer has a time and a causal ordering within that time. No
// artificial elapsed time is charged for a same-time causal dependency.
using Layer = std::pair<double, int>;
using Entry = std::pair<Layer, int>;
}

void OpticRelaxedPlan::add_rule(Rule rule) {
    if (rule.effects.empty() && rule.ready_end < 0) return;
    auto& needs = rule.requires_facts;
    std::sort(needs.begin(), needs.end());
    needs.erase(std::unique(needs.begin(), needs.end()), needs.end());
    const int id = rules.size();
    for (int p : needs) consumers[p].push_back(id);
    if (needs.empty()) empty_rules.push_back(id);
    rules.push_back(std::move(rule));
}

OpticRelaxedPlan::OpticRelaxedPlan(const Model& input)
    : model(input), consumers(2 * model.facts + model.actions.size()),
      calendar_end(model.actions.size(), false) {
    goals = literals(model.goals, Bits(model.words));
    for (int id : model.initial_starts) calendar_end[model.actions[id].pair] = true;
    for (int id = 0; id < int(model.actions.size()); ++id) {
        const auto& a = model.actions[id];
        if (a.kind == 3 || (a.kind == 1 && calendar_end[a.pair])) continue;
        auto pre = literals(a.pos, a.neg);
        if (a.kind == 2) pre.push_back(ready_fact(id));
        Rule base{id, pre, literals(a.add, a.del)};
        if (a.kind == 1) {
            base.ready_end = ready_fact(a.pair);
            base.duration = ExactTime(a.stn_duration / model.stn_scale).convert_to<double>();
        }
        add_rule(std::move(base));
        // Nominal projection for evaluation only, as in the offline paper
        // benchmark exporter. Preserve the conditions of each outcome table.
        for (const auto& group : a.probabilistic) {
            for (const auto& row : group.cases) {
                if (row.outcomes.empty()) continue;
                const auto& nominal = *std::max_element(row.outcomes.begin(), row.outcomes.end(),
                    [](const Outcome& lhs, const Outcome& rhs) { return lhs.probability < rhs.probability; });
                auto needs = literals(row.pos, row.neg);
                needs.insert(needs.end(), pre.begin(), pre.end());
                add_rule({id, std::move(needs), literals(nominal.add, nominal.del)});
            }
        }
    }
}

std::optional<int> OpticRelaxedPlan::length(const Bits& state, const STN& stn) const {
    if (model.terminal(state)) return 0;
    auto seconds = [&](int node) {
        return ExactTime(stn.exact_time(node) / model.stn_scale).convert_to<double>();
    };
    const double now = seconds(1);
    const double deadline = model.bounded_horizon ? model.deadline : INF;
    const Layer unreached{INF, 0};
    std::vector<Layer> first(consumers.size(), unreached), applied(rules.size(), unreached);
    std::vector<int> supporter(consumers.size(), -1), missing;
    std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> agenda;
    auto achieve = [&](int fact, Layer when, int rule) {
        if (when.first > deadline || when >= first[fact]) return;
        first[fact] = when;
        supporter[fact] = rule;
        agenda.emplace(when, fact);
    };

    for (int f = 0; f < model.facts; ++f) {
        const bool positive = (state[f / 64] >> (f % 64)) & 1;
        achieve(2*f + !positive, {now, 0}, -1);
    }
    std::vector<double> latest(model.actions.size(), INF);
    for (const auto& p : stn.pending) {
        const double due = seconds(p.end);
        achieve(ready_fact(p.action), {std::max(now, due), 0}, -1);
        if (calendar_end[p.action]) latest[p.action] = due;
    }

    auto apply = [&](int id, Layer when) {
        const Rule& rule = rules[id];
        if (when.first > latest[rule.endpoint]) return;
        applied[id] = when;
        const Layer next{when.first, when.second + 1};
        for (int effect : rule.effects) achieve(effect, next, id);
        if (rule.ready_end >= 0) {
            const Layer due = rule.duration > 0 ? Layer{when.first + rule.duration, 0} : next;
            achieve(rule.ready_end, due, id);
        }
    };
    missing.reserve(rules.size());
    for (const auto& rule : rules) missing.push_back(rule.requires_facts.size());
    for (int id : empty_rules) apply(id, {now, 0});

    int goals_left = goals.size();
    std::vector<bool> goal_fact(consumers.size());
    for (int g : goals) goal_fact[g] = true;
    while (!agenda.empty()) {
        const auto [when, fact] = agenda.top();
        agenda.pop();
        if (when != first[fact]) continue;
        if (goal_fact[fact] && --goals_left == 0) break;
        for (int id : consumers[fact])
            if (--missing[id] == 0) apply(id, when);
    }
    if (goals_left) return std::nullopt;

    // Regress from the last goal layer. Reuse co-effects already supplied
    // by a selected endpoint at or before the layer where a fact is needed.
    std::priority_queue<Entry> needed;
    for (int g : goals) needed.emplace(first[g], g);
    std::vector<Layer> covered(consumers.size(), unreached);
    std::set<std::pair<Layer, int>> steps;
    while (!needed.empty()) {
        const auto [when, fact] = needed.top();
        needed.pop();
        const int id = supporter[fact];
        if (id < 0 || covered[fact] <= when) continue;
        const auto& rule = rules[id];
        const Layer at = applied[id];
        steps.emplace(at, rule.endpoint);
        const Layer next{at.first, at.second + 1};
        for (int f : rule.effects) covered[f] = std::min(covered[f], next);
        if (rule.ready_end >= 0) {
            const Layer due = rule.duration > 0 ? Layer{at.first + rule.duration, 0} : next;
            covered[rule.ready_end] = std::min(covered[rule.ready_end], due);
        }
        for (int p : rule.requires_facts) needed.emplace(first[p], p);
    }
    return int(steps.size());
}

double OpticRelaxedPlan::evaluate(const EvaluationContext& context) const {
    auto count = length(context.state, context.stn);
    const double score = count ? 1.0 / (1.0 + *count) : 0.0;
    if (context.trace) context.trace->emit("optic_relaxed_plan_end", [&](std::ostream& out) {
        out << ",\"length\":";
        if (count) out << *count; else out << "null";
        out << ",\"value\":"; trace_number(out, score);
    });
    return score;
}
}
