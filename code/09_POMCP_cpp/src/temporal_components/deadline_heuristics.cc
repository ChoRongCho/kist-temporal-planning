#include "deadline_heuristics.h"
#include "temporal_landmark.h"
#include <stdexcept>
#include "evaluators.h"
#include "trace.h"
#include <algorithm>
#include <cmath>
#include <map>
#include "til_relaxed.h"

namespace tp::heuristics {
namespace {
bool has(const Bits& bits, int fact) {
    return (bits[fact / 64] >> (fact % 64)) & 1;
}
}

void DeadlineStats::record(int task, double deadline, double required_time) {
    if (!std::isfinite(deadline)) return;
    min_slack = std::min(min_slack, deadline - required_time);
    if (required_time > deadline) threatened.insert(task);
}

DeadlineCalendar::DeadlineCalendar(const Model& model)
    : windows(2 * model.facts), deadline_literals(model.actions.size()),
      needs(model.actions.size()), task(model.actions.size()) {
    std::vector<bool> calendar(model.actions.size()), execution(model.facts);
    for (int start : model.initial_starts)
        calendar[start] = calendar[model.actions[start].pair] = true;
    Bits mutable_facts(model.words);
    for (size_t id = 0; id < model.actions.size(); ++id) {
        const auto& a = model.actions[id];
        if (a.execution >= 0) execution[a.execution] = true;
        if (calendar[id]) continue;
        for (int w = 0; w < model.words; ++w) {
            mutable_facts[w] |= a.add[w] | a.del[w];
            for (const auto& effect : a.probabilistic)
                mutable_facts[w] |= effect.affected[w];
        }
    }
    std::vector<std::map<double, bool>> events(model.facts);
    for (int start : model.initial_starts) {
        const auto& a = model.actions[start];
        const auto& end = model.actions[a.pair];
        const double due = ExactTime(a.stn_duration / model.stn_scale).convert_to<double>();
        for (int f = 0; f < model.facts; ++f) {
            if (execution[f]) continue; // compiler locks are not user deadlines
            if (has(end.pos, f)) deadline_literals[a.pair].push_back(2*f);
            if (has(end.neg, f)) deadline_literals[a.pair].push_back(2*f + 1);
            if (!has(mutable_facts, f) && (has(end.add, f) || has(end.del, f)))
                events[f][due] = has(end.add, f);
        }
    }
    std::vector<int> timed;
    for (int f = 0; f < model.facts; ++f) {
        if (events[f].empty()) continue;
        bool value = has(model.initial, f);
        double open = 0;
        for (const auto& [time, next] : events[f]) {
            if (next == value) continue;
            windows[2*f + !value].push_back({open, time});
            open = time;
            value = next;
        }
        windows[2*f + !value].push_back({open, INF});
        timed.push_back(f);
    }
    for (size_t id = 0; id < model.actions.size(); ++id) {
        const auto& a = model.actions[id];
        task[id] = a.kind == 1 ? a.pair : int(id);
        if (calendar[id]) continue;
        for (int f : timed) {
            if (!has(a.pos, f) && !has(a.neg, f)) continue;
            int lit = 2*f + has(a.neg, f);
            if (windows[lit].empty()) continue;
            double from = 0, to = 0;
            if (a.kind == 1 || a.kind == 2) {
                // The compiler protects an over-all condition by forbidding
                // its closing calendar endpoint while this execution is active.
                for (int start : model.initial_starts) {
                    const auto& close = model.actions[model.actions[start].pair];
                    if (!has(close.neg, a.execution) ||
                        !has(lit % 2 ? close.add : close.del, f)) continue;
                    const auto& begin = a.kind == 1 ? a : model.actions[a.pair];
                    double duration = ExactTime(begin.stn_duration / model.stn_scale).convert_to<double>();
                    if (a.kind == 1) to = duration; else from = -duration;
                    break;
                }
            }
            needs[id].push_back({lit, from, to});
        }
    }
}

// Try the earliest placement in a common window. If none fits, retain a
// relaxed placement with minimum total overrun among the candidate openings.
// A later reopening is therefore usable without paying an artificial penalty.
double DeadlineCalendar::fit(const std::vector<Need>& guards, int task_id, double earliest,
                             DeadlineStats* stats, double pending_start, TemporalRelaxation* network, int node) const {
    if (guards.empty()) return earliest;
    std::vector<double> candidates{earliest};
    for (const auto& g : guards)
        for (const auto& w : windows[g.literal])
            if (w.open - g.from > earliest) candidates.push_back(w.open - g.from);
    std::sort(candidates.begin(), candidates.end());
    double best = earliest, best_cost = INF;
    auto assess = [&](double at, DeadlineStats* report) {
        double cost = 0;
        for (const auto& g : guards) {
            const double begin = g.from < 0 && pending_start >= 0 ? pending_start : at + g.from;
            const double end = at + g.to;
            const auto& spans = windows[g.literal];
            const Window* chosen = nullptr;
            for (const auto& w : spans) {
                if (w.open > begin) break;
                chosen = &w;
                if (end <= w.close) break;
            }
            if (!chosen) return INF;
            cost += std::max(0., end - chosen->close);
            if (report) {
                report->record(task_id, chosen->close, end);
                if (network) {
                    network->order(0, node, chosen->open);
                    if (std::isfinite(chosen->close)) network->order(node, 0, -chosen->close);
                }
            }
        }
        return cost;
    };
    for (double at : candidates) {
        const double cost = assess(at, nullptr);
        if (cost < best_cost) { best_cost = cost; best = at; }
        if (cost == 0) break;
    }
    if (!std::isfinite(best_cost)) return INF;
    if (stats) assess(best, stats);
    return best;
}

double DeadlineCalendar::schedule(int endpoint, double earliest, DeadlineStats* stats,
                                  double pending_start, TemporalRelaxation* network, int node) const {
    return fit(needs[endpoint], task[endpoint], earliest, stats, pending_start, network, node);
}

double DeadlineCalendar::goal_time(const std::vector<int>& literals, double earliest, DeadlineStats& stats,
                                   TemporalRelaxation* network, int node) const {
    std::vector<Need> guards;
    for (int lit : literals)
        if (!windows[lit].empty()) guards.push_back({lit, 0, 0});
    return fit(guards, -1, earliest, &stats, -1, network, node);
}

double GoalSpanHeuristic::evaluate(const EvaluationContext& context) const {
    return 1. / (1. + graph.goal_span(context.state, context.stn, span));
}

std::unique_ptr<LeafEvaluator> make_evaluator(const Model& model, std::string_view name) {
    if (name == "ptrpg") return {};
    if (name == "temporal_landmark") return std::make_unique<TemporalLandmarks>(model);
    if (name == "optic") return std::make_unique<OpticRelaxedPlan>(model);
    if (name == "sapa_maxspan" || name == "sapa_sumspan")
        return std::make_unique<GoalSpanHeuristic>(model, name == "sapa_maxspan" ?
            OpticRelaxedPlan::Span::Maximum : OpticRelaxedPlan::Span::Sum);
    constexpr std::pair<std::string_view, DeadlineMetric> metrics[] = {
        {"sapa_min_slack", DeadlineMetric::MinSlack},
        {"lpg_time_threats", DeadlineMetric::TimeThreats},
        {"til_relaxed", DeadlineMetric::TilRelaxed},
        {"window_work", DeadlineMetric::WindowWork},
        {"duration_work", DeadlineMetric::DurationWork},
        {"work_slack", DeadlineMetric::WorkSlack},
        {"work_threats", DeadlineMetric::WorkThreats},
        {"work_til", DeadlineMetric::WorkTil},
    };
    for (const auto& [label, metric] : metrics)
        if (name == label) return std::make_unique<DeadlineHeuristic>(model, metric);
    throw std::runtime_error("Unknown heuristic: " + std::string(name));
}

double DeadlineHeuristic::evaluate(const EvaluationContext& context) const {
    DeadlineStats stats;
    stats.evaluate_til = metric == DeadlineMetric::TilRelaxed || metric == DeadlineMetric::WorkTil;
    const bool reached = graph.deadline_plan(context.state, context.stn, calendar, stats);
    const double scale = std::max(1., context.model.deadline);
    const double slack = std::isfinite(stats.min_slack)
        ? .5 + .5 * stats.min_slack / (scale + std::abs(stats.min_slack)) : 1.;
    const double threats = 1. / (1. + stats.threatened.size());
    const double til = 1. / (1. + stats.duration_change);
    const double work = 1. / (1. + stats.work);
    const char* name = nullptr;
    double score = 1;
    switch (metric) {
    case DeadlineMetric::MinSlack: name = "sapa_min_slack"; score = slack; break;
    case DeadlineMetric::TimeThreats: name = "lpg_time_threats"; score = threats; break;
    case DeadlineMetric::TilRelaxed: name = "til_relaxed"; score = til; break;
    case DeadlineMetric::WindowWork: name = "window_work"; score = work; break;
    case DeadlineMetric::DurationWork: name = "duration_work"; score = 1. / (1. + stats.duration_work); break;
    case DeadlineMetric::WorkSlack: name = "work_slack"; score = work * slack; break;
    case DeadlineMetric::WorkThreats: name = "work_threats"; score = work * threats; break;
    case DeadlineMetric::WorkTil: name = "work_til"; score = work * til; break;
    }
    if (!reached) score = 0;
    if (context.trace) context.trace->emit("deadline_heuristic_end", [&](std::ostream& out) {
        out << ",\"heuristic\":\"" << name << "\",\"relaxed_plan_found\":" << (reached ? "true" : "false")
            << ",\"min_slack_seconds\":"; trace_number(out, stats.min_slack);
        out << ",\"threatened_tasks\":" << stats.threatened.size()
            << ",\"duration_change_seconds\":";
        if (reached && stats.evaluate_til) trace_number(out, stats.duration_change); else out << "null";
        out << ",\"work\":" << stats.work << ",\"duration_work_seconds\":" << stats.duration_work;
        out << ",\"value\":" << score;
    });
    return score;
}
}
