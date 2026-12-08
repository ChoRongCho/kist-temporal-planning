#include "temporal_landmark.h"
#include "stn.h"
#include <stdexcept>

namespace {
using namespace tp;

Model fixture() {
    return Model("TPMCTS1 12 0 50 0.95\n0\n0\n0\n");
}
Bits fact(int id) { return {uint64_t(1) << id}; }

void durative(Model& model, Bits conditions, int goal, int execution, int seconds) {
    Action start, end;
    int id = int(model.actions.size());
    start.kind = 1;
    start.pair = id + 1;
    end.kind = 2;
    end.pair = id;
    start.execution = end.execution = execution;
    start.duration = end.duration = seconds;
    start.stn_duration = start.stn_duration_upper = seconds;
    start.pos = conditions;
    start.neg = start.del = end.neg = Bits{0};
    start.add = end.pos = end.del = fact(execution);
    end.add = fact(goal);
    model.actions.push_back(start);
    model.actions.push_back(end);
}
void expect(double actual, double wanted) {
    if (actual != wanted) throw std::runtime_error("Unexpected temporal landmark bound: "
            + std::to_string(actual) + " != " + std::to_string(wanted));
}
}

int main() {
    auto model = fixture();
    STN stn(50);
    durative(model, {0}, 0, 8, 5);
    durative(model, fact(0), 1, 9, 3);
    durative(model, {0}, 2, 10, 7);
    model.goals = {fact(1)[0] | fact(2)[0]};
    heuristics::TemporalLandmarks chain(model);
    expect(chain.earliest_goal_time({0}, stn), 8);  // max(5 + 3, 7)
    expect(chain.earliest_goal_time(model.goals, stn), 0);

    int start = stn.update(model, 0, -1);
    stn.fix(start, 0);
    stn.add(0, 1, -2);
    expect(chain.earliest_goal_time({fact(8)[0] | fact(2)[0]}, stn), 8);

    // A second way to achieve goal 1 omits condition 0 and takes 2 s.
    durative(model, {0}, 1, 11, 2);
    model.goals = fact(1);
    expect(heuristics::TemporalLandmarks(model).earliest_goal_time({0}, STN(50)), 2);

    // An outcome of probability zero cannot act as a shortcut.
    auto& end = model.actions.back();
    end.probabilistic = {{fact(3), {{{0}, {0}, {{0.0, fact(3), {0}}, {1.0, {0}, {0}}}}}}};
    model.goals = fact(3);
    expect(heuristics::TemporalLandmarks(model).earliest_goal_time({0}, STN(50)), INF);
    end.probabilistic[0].cases[0].outcomes[0].probability = 0.1;
    end.probabilistic[0].cases[0].outcomes[1].probability = 0.9;
    expect(heuristics::TemporalLandmarks(model).earliest_goal_time({0}, STN(50)), 2);
}
