// LPG-td Time Threats는 실행 가능 구간을 이미 배정받은 후속 action 중
// 새 인과 제약 때문에 그 구간을 놓치는 action의 개수를 평가한다.
namespace tp::heuristics::lpg_time_threats {
namespace {
using Ids = std::vector<int>;
using Event = TemporalEvent;
using Task = TemporalInput;
constexpr double inf = std::numeric_limits<double>::infinity();

bool has_literal(const Ids& literals, int fact) {
    return std::binary_search(literals.begin(), literals.end(), fact);
}

struct Reachability {
    std::vector<double> fact_times;
    std::vector<double> event_times;
    Ids supporter;
};

Reachability propagate_reachability(const Task& task) {
    Reachability reachability{std::vector<double>(task.n, inf),
                              std::vector<double>(task.events.size(), inf), Ids(task.n, -1)};
    for (int fact : task.initial) {
        reachability.fact_times.at(fact) = 0;
    }
    // event나 fact의 최초 도달 시각이 더 빨라지지 않을 때까지 반복한다.
    // 효과를 반영할 시각에는 event의 고정 시각과 action의 최소 duration을 적용한다.
    bool changed;
    do {
        changed = false;
        for (size_t event_id = 0; event_id < task.events.size(); ++event_id) {
            const auto& event = task.events[event_id];
            double event_time = event.earliest;
            for (int fact : event.pre) {
                event_time = std::max(event_time, reachability.fact_times.at(fact));
            }
            for (int fact : event.invariant) {
                if (event.stage != 1 || !has_literal(event.effects, fact)) {
                    event_time = std::max(event_time, reachability.fact_times.at(fact));
                }
            }
            if (event.stage == 2 && event.mate >= 0) {
                event_time = std::max(event_time, reachability.event_times[event.mate] + event.lo);
            }
            if (event.fixed >= 0) {
                if (event_time > event.fixed) {
                    continue;
                }
                event_time = event.fixed;
            }
            if (event_time >= reachability.event_times[event_id]) {
                continue;
            }
            reachability.event_times[event_id] = event_time;
            changed = true;
            for (int fact : event.effects) {
                if (event_time < reachability.fact_times.at(fact)) {
                    reachability.fact_times[fact] = event_time;
                    reachability.supporter[fact] = int(event_id);
                }
            }
        }
    } while (changed);
    return reachability;
}

// STN에서 간선 (i, j, w)는 t_j - t_i <= w를 뜻한다.
// 시각 차이의 하한은 반대 방향 간선의 상한으로 저장한다.
class Network {
    std::vector<std::vector<std::pair<int, double>>> edges;

public:
    int add_timepoint();
    void add_interval(int from, int to, double lower, double upper);
    double upper_bound(int from, int to) const;

private:
    void add_upper_bound(int from, int to, double weight);
};

int Network::add_timepoint() {
    edges.emplace_back();
    return int(edges.size()) - 1;
}
void Network::add_upper_bound(int from, int to, double weight) {
    edges.at(from).emplace_back(to, weight);
}
void Network::add_interval(int from, int to, double lower, double upper) {
    if (std::isfinite(lower)) {
        add_upper_bound(to, from, -lower);
    }
    if (std::isfinite(upper)) {
        add_upper_bound(from, to, upper);
    }
}
double Network::upper_bound(int from, int to) const {
    std::vector<double> distances(edges.size(), inf);
    std::vector<bool> queued(edges.size());
    std::vector<size_t> path_lengths(edges.size());
    // 두 시점 사이의 최단 경로 비용이 그 시각 차이의 가장 타이트한 상한이다.
    // 출발점에서 도달 가능한 음수 사이클을 찾으면 불일치를 뜻하는 -inf를 반환한다.
    distances[from] = 0;
    std::deque<int> pending_vertices{from};
    queued[from] = true;
    while (!pending_vertices.empty()) {
        const int source = pending_vertices.front();
        pending_vertices.pop_front();
        queued[source] = false;
        for (const auto& [destination, weight] : edges[source]) {
            if (distances[source] + weight < distances[destination] - 1e-10) {
                distances[destination] = distances[source] + weight;
                path_lengths[destination] = path_lengths[source] + 1;
                if (path_lengths[destination] >= edges.size()) {
                    return -inf;
                }
                if (!queued[destination]) {
                    queued[destination] = true;
                    pending_vertices.push_back(destination);
                }
            }
        }
    }
    return distances[to];
}

std::set<int> support_plan(const Task& task, const Reachability& reachability) {
    std::set<int> selected_events;
    Ids pending_supporters;
    for (int fact : task.goals) {
        pending_supporters.push_back(reachability.supporter[fact]);
    }
    while (!pending_supporters.empty()) {
        int event_id = pending_supporters.back();
        pending_supporters.pop_back();
        if (event_id < 0 || !selected_events.insert(event_id).second) {
            continue;
        }
        const auto& event = task.events[event_id];
        if (event.stage == 2 && event.mate >= 0) {
            pending_supporters.push_back(event.mate);
        }
        for (int fact : event.pre) {
            pending_supporters.push_back(reachability.supporter[fact]);
        }
        for (int fact : event.invariant) {
            if (event.stage != 1 || !has_literal(event.effects, fact)) {
                pending_supporters.push_back(reachability.supporter[fact]);
            }
        }
    }
    return selected_events;
}

// 샘플링한 효과에서 고른 완화 계획을 부분 일정으로 쓴다. 삽입할 action으로 들어오는
// 인과 제약을 뺀 일정과 복원한 일정을 비교해 그 action의 시작이 얼마나 늦어지는지 계산한다.
// 이 지연으로 실행 가능 구간을 놓치는 후속 action을 센다. Gerevini 등의 JAIR 논문 정의 6을 따른다.
double lpg_time_threats(const Task& task, const Reachability& reachability) {
    auto selected_events = support_plan(task, reachability);
    for (int i : std::set<int>(selected_events)) {
        if (task.events[i].mate >= 0) {
            selected_events.insert(task.events[i].mate);
        }
    }
    if (task.windows.empty() || selected_events.empty()) {
        return 0;
    }
    std::map<int, int> timepoints;
    int timepoint_count = 0;
    for (int i : selected_events) {
        timepoints[i] = ++timepoint_count;
    }
    struct Link {
        int from, to;
        double minimum_lag;
        bool is_causal;
    };
    std::vector<Link> links;
    auto add_support = [&](int event_id, int fact) {
        int supporter_id = reachability.supporter[fact];
        if (supporter_id >= 0 && supporter_id != event_id && timepoints.count(supporter_id)) {
            links.push_back({supporter_id, event_id, task.gap, true});
        }
    };
    for (int event_id : selected_events) {
        const auto& event = task.events[event_id];
        if (event.stage == 2 && event.mate >= 0) {
            links.push_back({event.mate, event_id, event.lo, false});
        }
        for (int fact : event.pre) {
            add_support(event_id, fact);
        }
        for (int fact : event.invariant) {
            if (event.stage != 1 || !has_literal(event.effects, fact)) {
                add_support(event_id, fact);
            }
        }
    }
    // 지정한 후보로 들어가는 인과 링크만 생략한다. 고정 시각, duration, 다른 인과 링크는 유지한다.
    auto build_network = [&](int omit_support_for) {
        Network network;
        for (int event_id = 0; event_id <= timepoint_count; ++event_id) {
            network.add_timepoint();
        }
        for (int event_id : selected_events) {
            const auto& event = task.events[event_id];
            const auto point = timepoints.at(event_id);
            network.add_interval(0, point, event.fixed >= 0 ? event.fixed : 0,
                                 event.fixed >= 0 ? event.fixed : inf);
            if (event.stage == 2 && event.mate >= 0) {
                network.add_interval(timepoints.at(event.mate), point, event.lo, event.hi);
            }
        }
        for (const auto& edge : links) {
            if (!edge.is_causal || edge.to != omit_support_for) {
                network.add_interval(timepoints.at(edge.from), timepoints.at(edge.to),
                                     edge.minimum_lag, inf);
            }
        }
        return network;
    };
    const auto full_schedule = build_network(-1);
    // 여러 삽입이 같은 후속 action을 위협해도 그 시작 endpoint는 한 번만 센다.
    std::set<int> threatened;
    for (int inserted_start : selected_events) {
        const auto& inserted_event = task.events[inserted_start];
        if (inserted_event.stage != 1 || inserted_event.mate < 0) {
            continue;
        }
        auto schedule_without_support = build_network(inserted_start);
        const int inserted_point = timepoints.at(inserted_start);
        const double start_without_support =
            -schedule_without_support.upper_bound(inserted_point, 0);
        const double delay = -full_schedule.upper_bound(inserted_point, 0) - start_without_support;
        if (!(delay > 0) || !std::isfinite(delay)) {
            continue;
        }
        // 두 endpoint의 최소 간격이 0이어도 인과 순서는 남는다.
        // 시작 효과와 종료 효과 모두 후속 action의 전제조건이 될 수 있어 링크를 따라 후속 후보를 찾는다.
        std::set<int> downstream{inserted_start};
        Ids pending_successors{inserted_start};
        while (!pending_successors.empty()) {
            int predecessor = pending_successors.back();
            pending_successors.pop_back();
            for (const auto& link : links) {
                if (link.from == predecessor && downstream.insert(link.to).second) {
                    pending_successors.push_back(link.to);
                }
            }
        }
        for (int target_start : selected_events) {
            const auto& target = task.events[target_start];
            if (target_start == inserted_start || target.stage != 1 || target.mate < 0 ||
                !downstream.count(target_start)) {
                continue;
            }
            const int target_start_point = timepoints.at(target_start),
                      target_end_point = timepoints.at(target.mate);
            const double target_earliest_start =
                -schedule_without_support.upper_bound(target_start_point, 0);
            // 시작·종료 조건은 해당 endpoint만 구간에 들어가면 된다.
            // 실행 중 유지 조건은 시작과 종료가 함께 같은 구간에 들어가야 한다.
            std::vector<std::pair<int, std::pair<int, int>>> guards;
            for (int fact : target.pre) {
                guards.push_back({fact, {target_start_point, target_start_point}});
            }
            for (int fact : target.invariant) {
                guards.push_back({fact, {target_start_point, target_end_point}});
            }
            for (int fact : task.events[target.mate].pre) {
                guards.push_back({fact, {target_end_point, target_end_point}});
            }
            // 각 timed fact의 가능한 구간을 대입해 나가며 서로 양립할 수 있는 조합을 남긴다.
            std::vector<Network> window_schedules{schedule_without_support};
            bool has_window = false;
            for (const auto& [fact, extent] : guards) {
                auto windows = task.windows.find(fact);
                if (windows == task.windows.end()) {
                    continue;
                }
                has_window = true;
                std::vector<Network> compatible_schedules;
                for (const auto& window_schedule : window_schedules) {
                    for (const auto& [open, close] : windows->second) {
                        if (close < target_earliest_start) {
                            continue;
                        }
                        auto trial = window_schedule;
                        trial.add_interval(0, extent.first, open, inf);
                        trial.add_interval(0, extent.second, 0, close);
                        if (trial.upper_bound(inserted_point, 0) != -inf) {
                            compatible_schedules.push_back(std::move(trial));
                        }
                    }
                }
                window_schedules = std::move(compatible_schedules);
            }
            if (!has_window || window_schedules.empty()) {
                continue;
            }
            // endpoint에서 원점으로 가는 상한에 음수를 붙이면 최초 시작 시각이 된다.
            // 가능한 구간 조합 중 후속 action을 가장 일찍 시작할 수 있는 일정을 고른다.
            auto chosen_schedule =
                std::min_element(window_schedules.begin(), window_schedules.end(),
                                 [&](const Network& left, const Network& right) {
                                     return left.upper_bound(target_start_point, 0) >
                                            right.upper_bound(target_start_point, 0);
                                 });
            // 이 일정에서 삽입 action의 시작을 얼마나 미뤄도 되는지 구한다.
            // 인과 링크를 복원하는 데 필요한 지연이 그 여유보다 클 때 후속 action을 위협으로 센다.
            const double slack =
                chosen_schedule->upper_bound(0, inserted_point) - start_without_support;
            if (delay > slack) {
                threatened.insert(target_start);
            }
        }
    }
    return double(threatened.size());
}

double cost(const TemporalInput& task) {
    const Reachability reach = propagate_reachability(task);
    for (int goal : task.goals) {
        if (!std::isfinite(reach.fact_times[goal])) {
            return inf;
        }
    }
    return lpg_time_threats(task, reach);
}
} // 익명 네임스페이스

// 비용 h를 1/(1+h)로 바꿔 MCTS에 전달한다. 비용이 무한대면 점수는 0이다.
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"lpg_time_threats", &cost}, score};
}
} // 네임스페이스 tp::heuristics::lpg_time_threats
