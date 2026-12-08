#include "optic_relaxed_plan.h"
#include "stn.h"
#include <iostream>
#include <stdexcept>

namespace {
using namespace tp;
using heuristics::OpticRelaxedPlan;
Bits bits(std::initializer_list<int> facts) {
    Bits result(1, 0);
    for (int f : facts) result[0] |= uint64_t(1) << f;
    return result;
}
Model fixture() { return Model("TPMCTS1 12 0 50 .95\n0\n0\n0\n"); }
Action instant(Bits pre, Bits add) {
    Action a;
    a.pos = pre;
    a.add = add;
    a.neg = a.del = bits({});
    return a;
}
void durative(Model& m, Bits pre, Bits end_pre, Bits effects, int execution, int seconds) {
    int index = m.actions.size();
    auto start = instant(pre, bits({execution}));
    auto end = instant(end_pre, effects);
    start.kind = 1; end.kind = 2;
    start.pair = index + 1; end.pair = index;
    start.execution = end.execution = execution;
    start.stn_duration = start.stn_duration_upper = seconds;
    end.pos[0] |= bits({execution})[0];
    end.del = bits({execution});
    m.actions.push_back(start);
    m.actions.push_back(end);
}
void check(const Model& m, Bits state, const STN& stn, std::optional<int> expected) {
    const auto result = OpticRelaxedPlan(m).length(state, stn);
    if (result != expected)
        throw std::runtime_error("Expected " + (expected ? std::to_string(*expected) : "unreachable")
            + ", got " + (result ? std::to_string(*result) : "unreachable"));
}
}

int main() {
    const STN root(50);
    auto m = fixture();
    // a's two co-effects are shared by both goals; b also needs aux at end.
    durative(m, bits({0}), bits({}), bits({1,2}), 8, 5);
    durative(m, bits({1}), bits({2}), bits({3}), 9, 2);
    m.goals = bits({2,3});
    check(m, bits({0}), root, 4);
    STN running(50);
    running.update(m, 0, -1);
    check(m, bits({8}), running, 3);
    check(m, bits({1,2}), root, 2);
    check(m, bits({2,3}), root, 0);
    check(m, bits({}), root, std::nullopt);

    // Reach both independent goals by 5 seconds using concurrent actions.
    auto parallel = fixture();
    durative(parallel, bits({}), bits({}), bits({0}), 8, 5);
    durative(parallel, bits({}), bits({}), bits({1}), 9, 5);
    parallel.goals = bits({0,1});
    parallel.deadline = 5;
    check(parallel, bits({}), root, 4);
    parallel.deadline = 4;
    check(parallel, bits({}), root, std::nullopt);
    parallel.bounded_horizon = false;
    check(parallel, bits({}), root, 4);

    auto guarded = fixture();
    guarded.goals = bits({3});
    auto fill = instant(bits({0}), bits({}));
    ProbabilityCase row{bits({1}), bits({2}), {
        {.1, bits({}), bits({})}, {.9, bits({3}), bits({})}
    }};
    fill.probabilistic.push_back({bits({3}), {row}});
    guarded.actions = {fill, instant(bits({0}), bits({1}))};
    check(guarded, bits({0}), root, 2);
    check(guarded, bits({0,2}), root, std::nullopt);
    guarded.actions[1].del = bits({2});
    check(guarded, bits({0,2}), root, 2);
    guarded.actions[0].probabilistic[0].cases[0].outcomes[0].probability = .9;
    guarded.actions[0].probabilistic[0].cases[0].outcomes[1].probability = .1;
    check(guarded, bits({0}), root, std::nullopt);

    // A calendar check at t=3 cannot be supported by an effect at t=5.
    auto calendar = fixture();
    durative(calendar, bits({}), bits({1}), bits({0}), 8, 3);
    calendar.initial_starts = {0};
    durative(calendar, bits({}), bits({}), bits({1}), 9, 5);
    calendar.goals = bits({0});
    STN timed(50);
    int start = timed.update(calendar, 0, -1);
    timed.fix(start, 0);
    check(calendar, bits({8}), timed, std::nullopt);
    check(calendar, bits({8,1}), timed, 1);
    std::cout << "Temporal relaxed-plan length regression passed\n";
}
