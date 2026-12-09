#include "optic_relaxed_plan.h"
#include "leaf_evaluator.h"
#include "deadline_heuristics.h"
#include "til_relaxed.h"
#include <map>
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

struct OpticRelaxedPlan::Graph {
    std::vector<Layer> first, applied;
    std::vector<int> supporter;
    std::vector<double> running_start, latest;
    std::vector<std::pair<int, double>> milestones;

    double pending_start(int endpoint, int ready) const {
        return supporter[ready] < 0 ? running_start[endpoint] : -1;
    }
};

bool OpticRelaxedPlan::expand(Graph& graph, const Bits& state, const STN& stn,
                              const DeadlineCalendar* calendar) const {
    auto seconds = [&](int node) {
        return ExactTime(stn.exact_time(node) / model.stn_scale).convert_to<double>();
    };
    const double now = seconds(1);
    const double deadline = !calendar && model.bounded_horizon ? model.deadline : INF;
    const Layer unreached{INF, 0};
    auto& first = graph.first;
    auto& applied = graph.applied;
    auto& supporter = graph.supporter;
    first.assign(consumers.size(), unreached);
    applied.assign(rules.size(), unreached);
    supporter.assign(consumers.size(), -1);
    std::vector<int> missing;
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
    // Availability is checked at each selected action in the deadline modes.
    // Even an expired window remains eligible for measuring an overrun.
    if (calendar) {
        for (int lit = 0; lit < int(calendar->windows.size()); ++lit)
            if (!calendar->windows[lit].empty()) achieve(lit, {now, 0}, -1);
    }
    auto targets = goals;
    auto& latest = graph.latest;
    if (calendar) graph.running_start.assign(model.actions.size(), -1);
    latest.assign(model.actions.size(), INF);
    for (const auto& p : stn.pending) {
        const double due = seconds(p.end);
        achieve(ready_fact(p.action), {std::max(now, due), 0}, -1);
        if (calendar) graph.running_start[p.action] = seconds(p.start);
        if (calendar_end[p.action]) {
            latest[p.action] = due;
            if (calendar) {
                for (int lit : calendar->deadline_literals[p.action]) {
                    targets.push_back(lit);
                    graph.milestones.emplace_back(lit, due);
                }
            }
        }
    }

    if (calendar) {
        std::sort(targets.begin(), targets.end());
        targets.erase(std::unique(targets.begin(), targets.end()), targets.end());
    }
    auto apply = [&](int id, Layer when) {
        const Rule& rule = rules[id];
        if (when.first > latest[rule.endpoint]) return;
        if (calendar && !calendar_end[rule.endpoint]) {
            const double at = calendar->schedule(rule.endpoint, when.first, nullptr,
                                                 graph.pending_start(rule.endpoint, ready_fact(rule.endpoint)));
            if (at == INF) return;
            if (at > when.first) when = {at, 0};
        }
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

    int goals_left = targets.size();
    std::vector<bool> goal_fact(consumers.size());
    for (int g : targets) goal_fact[g] = true;
    while (!agenda.empty()) {
        const auto [when, fact] = agenda.top();
        agenda.pop();
        if (when != first[fact]) continue;
        if (goal_fact[fact] && --goals_left == 0) break;
        for (int id : consumers[fact])
            if (--missing[id] == 0) apply(id, when);
    }
    return goals_left == 0;
}


std::optional<int> OpticRelaxedPlan::length(const Bits& state, const STN& stn) const {
    if (model.terminal(state)) return 0;
    Graph graph;
    if (!expand(graph, state, stn, nullptr)) return std::nullopt;
    // Regress from the last goal layer. Reuse co-effects already supplied
    // by a selected endpoint at or before the layer where a fact is needed.
    std::priority_queue<Entry> needed;
    for (int g : goals) needed.emplace(graph.first[g], g);
    std::vector<Layer> covered(consumers.size(), Layer{INF, 0});
    std::set<std::pair<Layer, int>> steps;
    while (!needed.empty()) {
        const auto [when, fact] = needed.top();
        needed.pop();
        const int id = graph.supporter[fact];
        if (id < 0 || covered[fact] <= when) continue;
        const auto& rule = rules[id];
        const Layer at = graph.applied[id];
        steps.emplace(at, rule.endpoint);
        const Layer next{at.first, at.second + 1};
        for (int f : rule.effects) covered[f] = std::min(covered[f], next);
        if (rule.ready_end >= 0) {
            const Layer due = rule.duration > 0 ? Layer{at.first + rule.duration, 0} : next;
            covered[rule.ready_end] = std::min(covered[rule.ready_end], due);
        }
        for (int p : rule.requires_facts) needed.emplace(graph.first[p], p);
    }
    return int(steps.size());
}

double OpticRelaxedPlan::goal_span(const Bits& state, const STN& stn, Span aggregate) const {
    Graph graph;
    if (!expand(graph, state, stn, nullptr)) return INF;
    const double now = ExactTime(stn.exact_time(1) / model.stn_scale).convert_to<double>();
    double span = 0;
    for (int goal : goals) {
        const double delay = graph.first[goal].first - now;
        if (aggregate == Span::Maximum) span = std::max(span, delay);
        else span += delay;
    }
    return span;
}

bool OpticRelaxedPlan::deadline_plan(const Bits& state, const STN& stn,
                                     const DeadlineCalendar& calendar, DeadlineStats& stats) const {
    if (model.terminal(state)) return true;
    Graph graph;
    if (!expand(graph, state, stn, &calendar)) return false;
    const double now = ExactTime(stn.exact_time(1) / model.stn_scale).convert_to<double>();
    TemporalRelaxation network;
    auto* net = stats.evaluate_til ? &network : nullptr;
    std::map<std::pair<Layer, int>, int> nodes;
    std::vector<int> work;
    std::vector<bool> selected(rules.size());
    auto support = [&](int lit) {
        int id = graph.supporter[lit];
        if (id < 0) return 0;
        if (!selected[id]) {
            work.push_back(id);
            selected[id] = true;
        }
        auto [it, inserted] = nodes.emplace(std::make_pair(graph.applied[id], rules[id].endpoint), 0);
        if (net && inserted) it->second = net->vertex(now);
        return it->second;
    };
    double finish = now;
    for (int lit : goals) finish = std::max(finish, graph.first[lit].first);
    const int final = net ? net->vertex(now) : 0;
    // Positive clock facts in the final conjunction must hold together.
    finish = calendar.goal_time(goals, finish, stats, net, final);
    if (!std::isfinite(finish)) return false;
    for (int lit : goals) {
        int parent = support(lit);
        if (net) net->order(parent, final);
    }
    if (model.bounded_horizon) {
        stats.record(-1, model.deadline, finish);
        if (net) net->order(final, 0, -model.deadline);
    }
    for (auto [lit, due] : graph.milestones) {
        int parent = support(lit);
        bool positive = (state[(lit/2)/64] >> ((lit/2)%64)) & 1;
        if (positive == (lit % 2 == 0)) continue;
        int milestone = net ? net->vertex(now) : 0;
        double at = calendar.goal_time({lit}, graph.first[lit].first, stats, net, milestone);
        stats.record(-2 - lit, due, at);
        if (net) {
            net->order(parent, milestone);
            net->order(milestone, 0, -due);
        }
    }
    std::set<int> duration_added;
    std::set<std::pair<Layer, int>> work_durations;
    while (!work.empty()) {
        int id = work.back();
        work.pop_back();
        const auto& rule = rules[id];
        const auto& action = model.actions[rule.endpoint];
        double at = graph.applied[id].first;
        int node = nodes.at({graph.applied[id], rule.endpoint});
        if (!calendar_end[rule.endpoint])
            calendar.schedule(rule.endpoint, at, &stats, graph.pending_start(rule.endpoint, ready_fact(rule.endpoint)), net, node);
        else if (net) {
            net->order(0, node, graph.latest[rule.endpoint]);
            net->order(node, 0, -graph.latest[rule.endpoint]);
        }
        if (action.kind == 2 && !calendar_end[rule.endpoint] &&
            work_durations.emplace(graph.applied[id], rule.endpoint).second) {
            const double started = graph.pending_start(rule.endpoint, ready_fact(rule.endpoint));
            stats.duration_work += started < 0 ? action.duration : std::max(0., started + action.duration - now);
        }
        for (int lit : rule.requires_facts) {
            int parent = support(lit);
            if (!net) continue;
            if (action.kind != 2 || lit != ready_fact(rule.endpoint) || calendar_end[rule.endpoint]) {
                net->order(parent, node);
                continue;
            }
            if (!duration_added.insert(node).second) continue;
            // End readiness is the duration edge. A start in the executed
            // prefix has a fixed time, even if it precedes this leaf.
            if (graph.supporter[lit] < 0) {
                double started = graph.pending_start(rule.endpoint, ready_fact(rule.endpoint));
                parent = net->vertex(started);
                net->order(parent, 0, -started);
            }
            const auto& begin = model.actions[action.pair];
            net->duration(parent, node,
                ExactTime(begin.stn_duration / model.stn_scale).convert_to<double>(),
                ExactTime(begin.stn_duration_upper / model.stn_scale).convert_to<double>());
        }
    }
    stats.work = nodes.size();
    if (net) stats.duration_change = net->minimum_change();
    return true;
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
