// 과거 Temporal Landmark 평가다. 목표에 공통으로 필요한 literal과 선행 시간을 추정한다.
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

// 2*f는 fact f, 2*f+1은 그 부정을 뜻한다.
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
        // 확률이 양수인 outcome은 모두 달성 후보에 포함한다. 분포의 조건을 생략해
        // 후보가 늘어나면 그 교집합에서 추론하는 필수 조건은 줄어든다.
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
            // 해당 literal을 전제조건으로 요구하는 event는 그 literal을 처음으로 성립시킬 수 없다.
            if (contains(adds, f) && !contains(action.pos, f)) achievers[2*f].push_back(id);
            if (contains(dels, f) && !contains(action.neg, f)) achievers[2*f+1].push_back(id);
        }
    }
}

// 현재 상태와 진행 중인 action에서 얻을 수 있는 시각을 바탕으로 목표의 하한을 계산한다.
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
        // 아직 참이 아닌 필수 선행 literal만 따라가다 순환하면 최초 달성 후보가 없다.
        // 각 대안에 공통으로 필요한 조건만 필수 선행 조건으로 취급한다.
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
            // 종료 endpoint는 실행 중인 action의 시작을 이용하거나 action을 다시 시작해서 도달할 수 있다.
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
        // 필수 선행 조건 중 가장 늦게 충족되는 시각을 사용한다. 독립된 조건은 동시에 준비할 수 있다.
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
} // 네임스페이스 tp::heuristics
