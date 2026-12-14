// OPTIC 길이 점수와 LPG-td Time Threats 점수를 곱한다. 각 계산을 이 파일에 따로 둔다.
namespace tp::heuristics::optic_length_x_lpg_threats {
namespace {
// 계층은 실제 시각과 같은 시각 안에서의 순서를 함께 기록한다.
// 별도 시간을 더하지 않고도 전제조건을 만드는 event가 그 조건을 읽는 event보다 앞서게 한다.
struct Layer {
    double time = INF;
    int order = 0;

    bool operator<(const Layer& rhs) const {
        return std::tie(time, order) < std::tie(rhs.time, rhs.order);
    }
};
bool contains_literal(const std::vector<int>& values, int fact) {
    return std::binary_search(values.begin(), values.end(), fact);
}

double optic_length(const TemporalInput& task) {
    std::vector<Layer> fact_layers(task.n);
    std::vector<Layer> event_layers(task.events.size());
    // 처음부터 참인 fact는 새로 실행할 지원 event가 없으므로 ID를 -1로 둔다.
    std::vector<int> fact_supporter(task.n, -1);
    for (int fact : task.initial) {
        fact_layers.at(fact) = {task.now, 0};
    }

    // 각 event와 효과의 가장 이른 계층을 갱신한다. 짝이 있는 종료 endpoint는
    // 시작 endpoint에 도달하고 최소 duration이 지나야 효과를 낼 수 있다.
    bool layers_changed;
    do {
        layers_changed = false;
        for (std::size_t event_id = 0; event_id < task.events.size(); ++event_id) {
            const auto& event = task.events[event_id];
            Layer candidate{event.earliest, 0};
            auto require_fact = [&](int fact) {
                const Layer layer = fact_layers.at(fact);
                if (candidate < layer) {
                    candidate = layer;
                }
            };
            for (int fact : event.pre) {
                require_fact(fact);
            }
            // 시작 효과 자체가 만드는 유지 조건은 시작 전에 요구하지 않는다.
            for (int fact : event.invariant) {
                if (event.stage != 1 || !contains_literal(event.effects, fact)) {
                    require_fact(fact);
                }
            }
            if (event.stage == 2 && event.mate >= 0) {
                const auto start_layer = event_layers.at(event.mate);
                const Layer earliest_end{start_layer.time + event.lo,
                                         event.lo > 0 ? 0 : start_layer.order + 1};
                if (candidate < earliest_end) {
                    candidate = earliest_end;
                }
            }
            // 고정 event의 전제조건은 지정 시각까지 준비되어야 한다. 효과도 그 시각에 반영한다.
            if (event.fixed >= 0) {
                if (candidate.time > event.fixed) {
                    continue;
                }
                candidate = {event.fixed, candidate.time == event.fixed ? candidate.order : 0};
            }
            if (!std::isfinite(candidate.time) || !(candidate < event_layers[event_id])) {
                continue;
            }
            event_layers[event_id] = candidate;
            layers_changed = true;
            // 같은 시각에 이어지는 다른 event가 이 효과를 읽을 수 있도록 순서만 하나 높인다.
            const Layer effect_layer{candidate.time, candidate.order + 1};
            for (int fact : event.effects) {
                if (!(effect_layer < fact_layers.at(fact))) {
                    continue;
                }
                fact_layers[fact] = effect_layer;
                fact_supporter[fact] = int(event_id);
            }
        }
    } while (layers_changed);

    // 목표에서 시작해 최초 지원 event를 역으로 추적한다.
    // 이미 시작한 action의 고정 종료는 목표를 직접 지원하지 않아도 추출 대상에 넣는다.
    std::vector<int> pending_events;
    for (int fact : task.goals) {
        if (!std::isfinite(fact_layers.at(fact).time)) {
            return INF;
        }
        pending_events.push_back(fact_supporter[fact]);
    }
    for (std::size_t event_id = 0; event_id < task.events.size(); ++event_id) {
        const auto& event = task.events[event_id];
        if (event.stage == 2 && event.mate < 0 && event.fixed >= 0) {
            if (!std::isfinite(event_layers[event_id].time)) {
                return INF;
            }
            pending_events.push_back(int(event_id));
        }
    }

    std::vector<bool> counted_events(task.events.size());
    int length = 0;
    while (!pending_events.empty()) {
        const int event_id = pending_events.back();
        pending_events.pop_back();
        // 공유된 지원 event는 여러 목표에서 참조하더라도 한 번만 센다.
        if (event_id < 0 || counted_events[event_id]) {
            continue;
        }
        counted_events[event_id] = true;
        if (!std::isfinite(event_layers[event_id].time)) {
            return INF;
        }
        const auto& event = task.events[event_id];
        // 모델이 정한 고정 순간 event는 길이에 포함하지 않는다.
        // 지속 action은 시작 효과가 목표를 달성했어도 짝이 되는 종료 endpoint까지 센다.
        if (event.stage != 0 || event.fixed < 0) {
            ++length;
        }
        if (event.mate >= 0) {
            pending_events.push_back(event.mate);
        }
        for (int fact : event.pre) {
            pending_events.push_back(fact_supporter.at(fact));
        }
        for (int fact : event.invariant) {
            if (event.stage != 1 || !contains_literal(event.effects, fact)) {
                pending_events.push_back(fact_supporter.at(fact));
            }
        }
    }
    return length;
}
} // 익명 네임스페이스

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

double combine(double plan_length, double time_threats) {
    if (std::isinf(plan_length) || std::isinf(time_threats)) {
        return INF;
    }
    // 두 비용을 a, b라 하면 결합 비용은 a + b + a*b다.
    // 1/(1 + 결합 비용)을 적용하면 각 점수 1/(1+a)와 1/(1+b)의 곱이 된다.
    const double combined_cost = plan_length + time_threats + plan_length * time_threats;
    if (!std::isfinite(combined_cost)) {
        throw std::runtime_error("Non-finite product of finite paper costs");
    }
    return combined_cost;
}

// 비용 h를 1/(1+h)로 바꿔 MCTS에 전달한다. 비용이 무한대면 점수는 0이다.
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", &optic_length}, score, PaperComponent{"lpg_time_threats", &cost}, combine};
}
} // 네임스페이스 tp::heuristics::optic_length_x_lpg_threats
