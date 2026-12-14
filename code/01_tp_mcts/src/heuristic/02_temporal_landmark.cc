// Temporal Landmarks는 목표에서 필요한 fact와 event를 거꾸로 찾아 STN에 담는다.
// 그 제약에서 구한 완료 시각의 하한으로 남은 시간을 평가한다.
namespace tp::heuristics::temporal_landmark {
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

Reachability propagate_reachability(const Task& task, int suppressed_fact = -1) {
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
                if (suppressed_fact >= 0 &&
                    has_literal(task.events[event.mate].effects, suppressed_fact)) {
                    continue;
                }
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
            // 최초 달성 후보를 찾을 때는 대상 literal을 만드는 event의 도달 시각만 기록한다.
            // 그 event의 효과는 전파하지 않아, 그 효과에 기대는 후보를 제외한다.
            if (suppressed_fact >= 0 && has_literal(event.effects, suppressed_fact)) {
                continue;
            }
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

Ids common(const Task& t, const Ids& events, Ids Event::* field) {
    Ids result = t.events.at(events.front()).*field;
    for (int e : events) {
        Ids overlap;
        const auto& next = t.events[e].*field;
        std::set_intersection(result.begin(), result.end(), next.begin(), next.end(),
                              std::back_inserter(overlap));
        result.swap(overlap);
    }
    return result;
}

// Karpas 등의 ICAPS 2015 규칙 I–V에 따라 fact와 event landmark를 역추론한다.
// 같은 요구를 다시 확장할 필요가 없어도 각 발생 시점의 제약은 따로 유지한다.
class Landmarks {
    const Task& task;
    const Reachability& reachability;
    Network network;
    int origin_point, finish_point;
    std::map<int, double> longest_requirement;
    std::set<int> ancestors;
    std::set<Ids> seen_event_sets;
    std::map<int, Reachability> first_achiever_reachability;
    bool unreachable = false;
    int new_timepoint() {
        int timepoint = network.add_timepoint();
        network.add_interval(origin_point, timepoint, 0, inf);
        network.add_interval(timepoint, finish_point, 0, inf);
        return timepoint;
    }
    void require_fact(int literal, int from_point, int until_point) {
        network.add_interval(origin_point, from_point, reachability.fact_times[literal], inf);
        network.add_interval(from_point, until_point, 0, inf);
        if (!std::isfinite(reachability.fact_times[literal])) {
            unreachable = true;
            return;
        }
        if (has_literal(task.initial, literal) || ancestors.count(literal) || unreachable) {
            return;
        }
        double duration = -network.upper_bound(until_point, from_point),
               latest = network.upper_bound(origin_point, from_point);
        if (duration == inf || latest == -inf) {
            unreachable = true;
            return;
        }
        const auto old = longest_requirement.find(literal);
        if (old != longest_requirement.end() && old->second >= duration) {
            return;
        }
        longest_requirement[literal] = duration;
        ancestors.insert(literal);
        // 대상 literal의 달성 효과를 막아도 적용할 수 있는 event를 최초 달성 후보로 찾는다.
        auto first_reach = first_achiever_reachability.find(literal);
        if (first_reach == first_achiever_reachability.end()) {
            first_reach =
                first_achiever_reachability.emplace(literal, propagate_reachability(task, literal))
                    .first;
        }
        // literal을 처음 성립시키는 event는 그 literal을 짧게만 유지해도 된다.
        // 필요한 구간을 직접 지원하는 event는 최소 유지 시간까지 충족해야 한다.
        Ids persistent_achievers;
        Ids first_achievers;
        double max_persistence = 0;
        for (int i = 0; i < int(task.events.size()); ++i) {
            const auto& op = task.events[i];
            if (!has_literal(op.effects, literal) || !std::isfinite(reachability.event_times[i]) ||
                reachability.event_times[i] > latest) {
                continue;
            }
            if (std::isfinite(first_reach->second.event_times[i]) &&
                first_reach->second.event_times[i] <= latest) {
                first_achievers.push_back(i);
            }
            bool temporary_effect =
                op.stage == 1 && has_literal(task.events[op.mate].effects, literal ^ 1);
            if (temporary_effect && op.hi < duration) {
                continue;
            }
            persistent_achievers.push_back(i);
            max_persistence = temporary_effect ? std::max(max_persistence, op.hi) : inf;
        }
        if (persistent_achievers.empty() || first_achievers.empty()) {
            unreachable = true;
            return;
        }
        network.add_interval(from_point, until_point, 0, max_persistence);
        require_event(persistent_achievers, from_point);
        if (first_achievers != persistent_achievers) {
            int event_point = new_timepoint();
            network.add_interval(event_point, from_point, 0, inf);
            require_event(first_achievers, event_point);
        }
        ancestors.erase(literal);
    }
    void require_event(const Ids& events, int event_point) {
        double earliest = inf, last = -inf;
        for (int i : events) {
            earliest = std::min(earliest, reachability.event_times[i]);
            last = std::max(last, task.events[i].fixed < 0 ? inf : task.events[i].fixed);
        }
        network.add_interval(origin_point, event_point, earliest, last);
        if (!seen_event_sets.insert(events).second || unreachable) {
            return;
        }
        // 후보 중 하나의 event가 발생하면 이 landmark가 성립한다.
        // 따라서 모든 후보에 공통인 조건과 효과만 필수 fact로 역추론한다.
        const auto common_preconditions = common(task, events, &Event::pre);
        const auto effects = common(task, events, &Event::effects);
        for (int literal : common_preconditions) {
            int from_point = new_timepoint();
            // 초기 literal은 첫 event 전에 이미 참이므로 별도의 선행 간격을 요구하지 않는다.
            network.add_interval(from_point, event_point,
                                 has_literal(task.initial, literal) ? 0 : task.gap, inf);
            require_fact(literal, from_point, event_point);
        }
        // 공통 전제조건과 효과가 서로 반대 부호라면 해당 event에서 그 literal의 값이 바뀐다.
        // 이때 효과의 시작 시점을 event 시각에 고정한다.
        for (int literal : effects) {
            if (!longest_requirement.count(literal)) {
                int from_point = new_timepoint(), until_point = new_timepoint();
                if (has_literal(common_preconditions, literal ^ 1)) {
                    network.add_interval(event_point, from_point, 0, 0);
                }
                network.add_interval(from_point, until_point, task.gap, inf);
                require_fact(literal, from_point, until_point);
            }
        }
        // 시작과 종료의 차이는 각 후보 action의 duration 범위에 들어야 한다.
        // 어느 후보가 실행될지 모르므로 모든 후보 범위를 포함하는 하한과 상한을 사용한다.
        Ids mates;
        bool all_starts = true, all_ends = true;
        double min_duration = inf, lower = inf, upper = -inf;
        for (int i : events) {
            const auto& op = task.events[i];
            if (op.mate < 0) {
                return;
            }
            mates.push_back(op.mate);
            all_starts &= op.stage == 1;
            all_ends &= op.stage == 2;
            min_duration = std::min(min_duration, op.lo);
            lower = std::min(lower, op.stage == 1 ? op.lo : -op.hi);
            upper = std::max(upper, op.stage == 1 ? op.hi : -op.lo);
        }
        std::sort(mates.begin(), mates.end());
        int mate_point = new_timepoint();
        network.add_interval(event_point, mate_point, lower, upper);
        // 모두 시작이거나 모두 종료인 후보라면 유지 구간의 양 끝을 연결할 수 있다.
        // 시작과 종료가 섞인 후보 집합에는 공통으로 보장되는 최소 유지 시간만 추가한다.
        for (int literal : common(task, events, &Event::invariant)) {
            int from_point = new_timepoint(), until_point = new_timepoint();
            if (all_starts || all_ends) {
                int begin = all_starts ? event_point : mate_point,
                    finish = all_starts ? mate_point : event_point;
                network.add_interval(from_point, begin, 0, inf);
                network.add_interval(until_point, finish, task.gap, task.gap);
            } else {
                network.add_interval(from_point, event_point, 0, inf);
                network.add_interval(from_point, mate_point, 0, inf);
                network.add_interval(from_point, until_point, min_duration, inf);
            }
            require_fact(literal, from_point, until_point);
        }
        require_event(mates, mate_point);
    }

public:
    Landmarks(const Task& task, const Reachability& reach) : task(task), reachability(reach) {}
    double cost() {
        origin_point = network.add_timepoint();
        finish_point = network.add_timepoint();
        network.add_interval(origin_point, finish_point, task.mandatory_remaining, inf);
        if (task.final_deadline >= 0) {
            network.add_interval(origin_point, finish_point, 0, task.final_deadline);
        }
        for (int literal : task.final_goals) {
            require_fact(literal, new_timepoint(), finish_point);
        }
        for (const auto& [literal, at] : task.checkpoints) {
            int checkpoint = network.add_timepoint();
            network.add_interval(origin_point, checkpoint, at, at);
            // 이 시각까지 fact가 유지되어야 한다. 작업 완료 시각은 이 검사 시각보다 앞설 수 있다.
            int start = new_timepoint();
            network.add_interval(origin_point, start, 0, at);
            require_fact(literal, start, checkpoint);
        }
        // 완료에서 원점으로 향하는 상한에 음수를 붙이면 완료 시각의 하한이 된다.
        // 여기서 leaf의 현재 시각을 빼 남은 시간으로 환산한다.
        return unreachable
                   ? inf
                   : std::max(0.0, -network.upper_bound(finish_point, origin_point) - task.now);
    }
};

double temporal_landmark(const Task& task, const Reachability& reach) {
    return Landmarks(task, reach).cost();
}

double cost(const TemporalInput& task) {
    const Reachability reach = propagate_reachability(task);
    for (int goal : task.goals) {
        if (!std::isfinite(reach.fact_times[goal])) {
            return inf;
        }
    }
    return temporal_landmark(task, reach);
}
} // 익명 네임스페이스

// 비용 h를 1/(1+h)로 바꿔 MCTS에 전달한다. 비용이 무한대면 점수는 0이다.
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"temporal_landmark", &cost}, score};
}
} // 네임스페이스 tp::heuristics::temporal_landmark
