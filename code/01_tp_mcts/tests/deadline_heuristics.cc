#include "deadline_heuristics.h"
#include "stn.h"
#include "../src/heuristic/legacy/til_relaxed.h"
#include "../src/heuristic/evaluators.h"
#include <cmath>
#include <iostream>
#include <stdexcept>
using namespace tp;
using namespace tp::heuristics;

namespace {
Bits fact(int f) { return Bits{uint64_t(1) << f}; }
Action endpoint() {
    Action a;
    a.pos = a.neg = a.add = a.del = Bits{0};
    return a;
}
int pair(Model& model, int seconds, int execution) {
    int id = model.actions.size();
    Action start = endpoint(), end = endpoint();
    start.kind = 1; end.kind = 2;
    start.execution = end.execution = execution;
    start.stn_duration = start.stn_duration_upper = seconds;
    start.duration = end.duration = seconds;
    start.pair = id + 1; end.pair = id;
    start.add = end.pos = end.del = fact(execution);
    model.actions.push_back(start); model.actions.push_back(end);
    return id;
}
void expect(double value, double target) {
    if (!(value == target || std::abs(value - target) < 1e-10))
        throw std::runtime_error("Expected " + std::to_string(target) + ", got " + std::to_string(value));
}
}

int main() {
    // Store is open 09–12 and 13–16. Collect takes 10 min, paying takes 1.
    Model m("TPMCTS1 16 0 36000 .95\n0\n0\n0\n");
    m.bounded_horizon = false;
    int collect = pair(m, 600, 3), pay = pair(m, 60, 4);
    m.actions[collect].pos = fact(0);
    m.actions[pay].pos[0] = fact(0)[0] | fact(1)[0];
    m.actions[collect+1].add = fact(1); m.actions[pay+1].add = fact(2);
    m.actions[collect+1].pos[0] |= fact(0)[0]; m.actions[pay+1].pos[0] |= fact(0)[0];
    m.goals = fact(2);
    bool open = true;
    int marker = 5;
    for (int t : {3600, 14400, 18000, 28800}) {
        int start = pair(m, t, marker++);
        m.initial_starts.push_back(start);
        auto& end = m.actions[start+1];
        if (open) end.add = fact(0);
        else {
            end.del[0] |= fact(0)[0];
            end.neg[0] |= fact(3)[0] | fact(4)[0];
        }
        open = !open;
    }
    auto graph = OpticRelaxedPlan(m);
    auto calendar = DeadlineCalendar(m);
    for (auto [time, slack] : {std::pair{27900, 240}, {28080, 60}, {28200, -60},
                                {14340, 10140}, {16000, 10140}}) {
        STN stn(36000);
        stn.fix(1, time);
        DeadlineStats stats;
        stats.evaluate_til = true;
        if (!graph.deadline_plan(Bits{0}, stn, calendar, stats))
            throw std::runtime_error("Missing relaxed shopping plan");
        expect(stats.min_slack, slack);
        expect(stats.threatened.size(), slack < 0 ? 1 : 0);
        expect(stats.duration_change, slack < 0 ? -slack : 0);
        Random random;
        EvaluationContext context{m, Bits{0}, stn, true, random, true, nullptr};
        expect(DeadlineHeuristic(m, DeadlineMetric::MinSlack).evaluate(context),
               .5 + .5 * slack / (36000. + std::abs(slack)));
        expect(DeadlineHeuristic(m, DeadlineMetric::TimeThreats).evaluate(context),
               slack < 0 ? .5 : 1.);
        expect(DeadlineHeuristic(m, DeadlineMetric::TilRelaxed).evaluate(context),
               1. / (1. + std::max(0, -slack)));
    }
    STN near_close(36000);
    near_close.fix(1, 28200);
    Bits empty{0};
    Random random;
    const EvaluationContext shopping{m, empty, near_close, true, random, true, nullptr};
    expect(make_evaluator(m, "legacy:window_work")->evaluate(shopping), 1. / 5);
    expect(make_evaluator(m, "legacy:duration_work")->evaluate(shopping), 1. / 661);
    expect(make_evaluator(m, "legacy:work_slack")->evaluate(shopping), (0.5 - 30. / 36060) / 5);
    expect(make_evaluator(m, "legacy:work_threats")->evaluate(shopping), 1. / 10);
    expect(make_evaluator(m, "legacy:work_til")->evaluate(shopping), 1. / 305);

    // While collecting, only the remaining duration counts. After payment
    // the store window is irrelevant to unrelated remaining goals.
    STN running(36000);
    int started = running.update(m, collect, -1);
    running.fix(started, 27900);
    running.fix(1, 28200);
    DeadlineStats active;
    active.evaluate_til = true;
    if (!graph.deadline_plan(fact(3), running, calendar, active))
        throw std::runtime_error("Lost ongoing collection");
    expect(active.min_slack, 240);
    expect(active.duration_change, 0);

    // Explicit goal checks at calendar endpoints may be earlier than the
    // final goal deadline. The intermediate fact need not be a final goal.
    Model timed("TPMCTS1 12 0 100 .95\n0\n0\n0\n");
    int prep = pair(timed, 12, 5);
    timed.actions[prep+1].add = fact(1);
    int store = pair(timed, 10, 6);
    timed.actions[store].pos = fact(1);
    timed.actions[store+1].add = fact(2);
    int check = pair(timed, 10, 7);
    timed.actions[check+1].pos[0] |= fact(1)[0];
    timed.initial_starts = {check};
    timed.goals = fact(2);
    STN prefix(100);
    prefix.fix(prefix.update(timed, check, -1), 0);
    DeadlineStats explicit_due;
    explicit_due.evaluate_til = true;
    if (!OpticRelaxedPlan(timed).deadline_plan(fact(7), prefix, DeadlineCalendar(timed), explicit_due))
        throw std::runtime_error("Missing intermediate deadline");
    expect(explicit_due.min_slack, -2);
    expect(explicit_due.threatened.size(), 1);
    expect(explicit_due.duration_change, 2);

    timed.initial_starts.clear();
    timed.goals[0] |= fact(1)[0];
    STN from_start(100);
    const EvaluationContext remaining{timed, empty, from_start, true, random, true, nullptr};
    expect(make_evaluator(timed, "legacy:sapa_maxspan")->evaluate(remaining), 1. / 23);
    expect(make_evaluator(timed, "legacy:sapa_sumspan")->evaluate(remaining), 1. / 35);
    // Sapa's event queue reaches the two goals at 12s and 22s.
    Model sapa_model = timed;
    sapa_model.actions.resize(check);
    auto sapa = make_evaluator(sapa_model, "sapa_maxspan");
    const EvaluationContext sapa_initial{sapa_model, empty, from_start, true, random, true, nullptr};
    expect(sapa->evaluate(sapa_initial), 1. / 23);
    STN sapa_running(100);
    sapa_running.fix(sapa_running.update(sapa_model, prep, -1), 0);
    sapa_running.fix(1, 7);
    const Bits preparing = fact(5);
    const EvaluationContext pending{sapa_model, preparing, sapa_running, true, random, true, nullptr};
    expect(sapa->evaluate(pending), 1. / 16);
    sapa_model.stn_deadline = 21;
    expect(sapa->evaluate(sapa_initial), 0);
    // Parallel achievers distinguish makespan from the duration of the plan.
    sapa_model.stn_deadline = 100;
    sapa_model.actions[store].pos = empty;
    auto parallel_span = make_evaluator(sapa_model, "sapa_maxspan");
    auto sum_duration = make_evaluator(sapa_model, "sapa_sumduration");
    expect(parallel_span->evaluate(sapa_initial), 1. / 13);
    expect(sum_duration->evaluate(sapa_initial), 1. / 23);
    expect(sum_duration->evaluate(pending), 1. / 11);

    // Goal one reaches at 12 with deadline 15, goal two at 10 with
    // deadline 30. The minimum slack is 3.
    Model with_deadline = sapa_model;
    with_deadline.goals = fact(2);
    with_deadline.stn_deadline = with_deadline.deadline = 30;
    const int check_first = pair(with_deadline, 15, 7);
    with_deadline.actions[check_first + 1].pos[0] |= fact(1)[0];
    with_deadline.initial_starts = {check_first};
    auto min_slack = make_evaluator(with_deadline, "sapa_min_slack");
    STN slack_stn(30);
    slack_stn.fix(slack_stn.update(with_deadline, check_first, -1), 0);
    const Bits calendar_running = fact(7);
    const EvaluationContext slack_context{with_deadline, calendar_running, slack_stn, true, random, true, nullptr};
    auto deadline_span = make_evaluator(with_deadline, "sapa_maxspan");
    auto deadline_duration = make_evaluator(with_deadline, "sapa_sumduration");
    expect(min_slack->paper_value(slack_context).raw, 3);
    expect(deadline_span->paper_value(slack_context).raw, 12);
    expect(deadline_duration->paper_value(slack_context).raw, 22);
    expect(deadline_span->evaluate(slack_context), 1. / 13);
    expect(deadline_duration->evaluate(slack_context), 1. / 23);
    expect(min_slack->evaluate(slack_context), 1. / 4);
    expect(make_evaluator(with_deadline, "legacy:sapa_deadline_minus_slack")->evaluate(slack_context), 1. / 28);
    slack_stn.fix(1, 4);
    expect(min_slack->evaluate(slack_context), 0);
    expect(deadline_span->paper_value(slack_context).raw, INF);
    expect(deadline_duration->paper_value(slack_context).raw, INF);
    timed.bounded_horizon = false;
    DeadlineStats untimed;
    untimed.evaluate_til = true;
    if (!OpticRelaxedPlan(timed).deadline_plan(Bits{0}, STN(100), DeadlineCalendar(timed), untimed))
        throw std::runtime_error("Missing plan in unbounded model");
    expect(untimed.min_slack, INF);
    expect(untimed.threatened.size(), 0);
    expect(untimed.duration_change, 0);

    // One shared precursor can be shortened by 2s to meet both deadlines.
    TemporalRelaxation network;
    int common = network.vertex(0);
    network.duration(0, common, 10, 10);
    for (int i = 0; i < 2; ++i) {
        int end = network.vertex(0);
        network.duration(common, end, 3, 3);
        network.order(end, 0, -11);
    }
    expect(network.minimum_change(), 2);
    int late = network.vertex(15);
    network.order(late, 0, -11);
    expect(network.minimum_change(), INF);
    std::cout << "Deadline heuristic regressions passed\n";
}
