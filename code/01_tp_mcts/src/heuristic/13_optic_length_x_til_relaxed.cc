// OPTIC 길이 점수와 TIL-Relaxed 점수를 곱한다. 각 계산을 이 파일에 따로 둔다.
namespace tp::heuristics::optic_length_x_til_relaxed {
namespace {
// 고정 event의 절대 시각을 풀어 후속 계획을 탐색한다.
// 추가·삭제 효과는 그대로 적용하고, 찾은 순서에서 STN을 구성해 절대 시각을 복원한다.
using Facts = std::vector<unsigned char>;

struct QualitativeState {
    Facts facts;
    std::vector<unsigned char> running_starts;
    std::size_t next_fixed_event = 0;

    bool operator<(const QualitativeState& rhs) const {
        return std::tie(facts, running_starts, next_fixed_event) <
               std::tie(rhs.facts, rhs.running_starts, rhs.next_fixed_event);
    }
};

bool satisfied(const Facts& facts, const std::vector<int>& conditions) {
    return std::all_of(conditions.begin(), conditions.end(),
                       [&](int fact) { return facts.at(fact) != 0; });
}

struct QualitativePlan {
    std::vector<int> order;
    // 목표를 검사하는 위치다. 그 뒤에는 탐색이 끝난 뒤에 남은 고정 event가 들어간다.
    std::size_t goal_position = 0;
};

std::optional<QualitativePlan> qualitative_plan(const TemporalInput& task) {
    QualitativeState initial{Facts(task.n), std::vector<unsigned char>(task.events.size())};
    for (int fact : task.initial) {
        initial.facts.at(fact) = 1;
    }
    std::vector<int> fixed_events, controllable_events;
    std::vector<std::size_t> pending_end_positions;
    std::size_t required_fixed_events = 0;
    for (std::size_t i = 0; i < task.events.size(); ++i) {
        if (task.events[i].fixed < 0) {
            controllable_events.push_back(int(i));
        } else {
            fixed_events.push_back(int(i));
        }
    }
    // 탐색에서는 고정 event를 원래 시각 순으로 적용한다.
    // 시각을 고정하는 제약은 후속 계획을 찾은 뒤에 추가한다.
    std::stable_sort(fixed_events.begin(), fixed_events.end(),
                     [&](int a, int b) { return task.events[a].fixed < task.events[b].fixed; });
    // 전제조건을 검사하는 고정 순간 event와 이미 실행 중인 action의 종료는
    // 계획을 끝내기 전에 반드시 소비해야 하는 고정 event다.
    for (std::size_t i = 0; i < fixed_events.size(); ++i) {
        const auto& event = task.events[fixed_events[i]];
        if (!event.pre.empty() && event.stage == 0) {
            required_fixed_events = i + 1;
        }
        if (event.stage == 2) {
            required_fixed_events = i + 1;
            pending_end_positions.push_back(i);
        }
    }

    struct Node {
        const QualitativeState* state;
        std::size_t parent;
        int event;
        std::size_t events_so_far;
    };
    // 같은 사실 집합과 실행 중인 action, 다음 고정 event를 가진 상태는 한 번만 저장한다.
    // 탐색 노드는 삽입 후에도 주소가 유지되는 std::map의 키를 가리킨다.
    std::map<QualitativeState, std::size_t> visited;
    auto start = visited.emplace(std::move(initial), 0).first;
    std::vector<Node> nodes{{&start->first, 0, -1, 0}};
    // 지금까지 거친 event 수와 미달성 목표 수의 합이 작은 노드를 먼저 꺼낸다.
    // 합이 같으면 노드 번호가 작은 쪽이 앞선다.
    using QueueItem = std::pair<std::size_t, std::size_t>;
    std::priority_queue<QueueItem, std::vector<QueueItem>, std::greater<QueueItem>> queue;
    queue.emplace(0, 0);
    while (!queue.empty()) {
        const auto index = queue.top().second;
        queue.pop();
        const Node node = nodes[index];
        const auto& state = *node.state;
        const bool idle = std::none_of(state.running_starts.begin(), state.running_starts.end(),
                                       [](auto x) { return x; });
        if (state.next_fixed_event >= required_fixed_events && idle &&
            satisfied(state.facts, task.final_goals)) {
            QualitativePlan plan;
            for (auto at = index; at != 0; at = nodes[at].parent) {
                plan.order.push_back(nodes[at].event);
            }
            std::reverse(plan.order.begin(), plan.order.end());
            plan.goal_position = plan.order.size();
            // 목표 이후의 고정 event도 보관한다. 그 효과가 목표를 지원하는 fact를 지우면
            // 목표 검사와 해당 event 사이에 순서 제약이 필요하다.
            plan.order.insert(plan.order.end(), fixed_events.begin() + state.next_fixed_event,
                              fixed_events.end());
            return plan;
        }

        auto expand_endpoint = [&](int id) {
            const auto& event = task.events[id];
            const int start_id = event.stage == 2 ? event.mate : id;
            if (event.stage == 1 && state.running_starts[id]) {
                return;
            }
            if (event.stage == 2 && start_id >= 0 && !state.running_starts[start_id]) {
                return;
            }
            if (!satisfied(state.facts, event.pre)) {
                return;
            }
            if (event.stage == 2 && !satisfied(state.facts, event.invariant)) {
                return;
            }
            QualitativeState next = state;
            if (event.stage == 2 && start_id >= 0) {
                next.running_starts[start_id] = 0;
            }
            if (event.fixed >= 0) {
                ++next.next_fixed_event;
            }
            // literal과 반대 부호의 literal은 인접한 ID를 쓴다.
            // 새 값을 적용할 때 XOR 1로 반대 부호를 찾아 기존 값을 지운다.
            for (int fact : event.effects) {
                next.facts.at(fact ^ 1) = 0;
                next.facts.at(fact) = 1;
            }
            if (event.stage == 1) {
                next.running_starts[id] = 1;
            }
            // 현재 leaf에서 이미 실행 중인 action과 후속 계획에서 새로 시작한 action 모두에 대해
            // 전이 후에도 실행 중 유지 조건이 참인지 검사한다.
            for (const auto position : pending_end_positions) {
                if (position >= next.next_fixed_event &&
                    !satisfied(next.facts, task.events[fixed_events[position]].invariant)) {
                    return;
                }
            }
            for (std::size_t running_id = 0; running_id < next.running_starts.size();
                 ++running_id) {
                if (next.running_starts[running_id] &&
                    !satisfied(next.facts, task.events[running_id].invariant)) {
                    return;
                }
            }
            const auto inserted = visited.emplace(std::move(next), nodes.size());
            if (!inserted.second) {
                return;
            }
            const QualitativeState& successor = inserted.first->first;
            const auto unmet_goals = std::count_if(task.final_goals.begin(), task.final_goals.end(),
                                                   [&](int f) { return !successor.facts[f]; });
            const auto events_so_far = node.events_so_far + 1;
            queue.emplace(events_so_far + unmet_goals, nodes.size());
            nodes.push_back({&successor, index, id, events_so_far});
        };
        // 고정 event는 순서상 다음 하나를 후보에 넣는다. 실행 시점을 선택할 수 있는 endpoint도 이어서 검사한다.
        if (state.next_fixed_event < fixed_events.size()) {
            expand_endpoint(fixed_events[state.next_fixed_event]);
        }
        for (int id : controllable_events) {
            expand_endpoint(id);
        }
    }
    return std::nullopt;
}

struct Constraint {
    int from, to;
    double lag;
    bool relaxable;
};

// duration 조정량의 합을 최소화하는 문제를 최대 비용 순환 문제로 푼다.
// 조정할 수 있는 duration 제약의 순방향 간선에만 용량 1을 준다.
double minimum_duration_adjustment(int vertices, const std::vector<Constraint>& constraints) {
    struct Edge {
        int from, to;
        double lag, capacity;
    };
    std::vector<Edge> edges;
    // 순방향과 역방향 잔여 간선을 연달아 저장해 간선 번호에 XOR 1을 하면 반대 간선을 얻는다.
    for (const auto& constraint : constraints) {
        edges.push_back(
            {constraint.from, constraint.to, constraint.lag, constraint.relaxable ? 1.0 : INF});
        edges.push_back({constraint.to, constraint.from, -constraint.lag, 0.0});
    }
    double total_cost = 0;
    for (;;) {
        std::vector<double> path_gains(vertices);
        std::vector<int> incoming_edge(vertices, -1);
        int updated_vertex = -1;
        // 시점 개수만큼 반복한 마지막 순회에서도 경로 이득이 늘면, 이득 합이 양수인 사이클이 있다.
        for (int pass = 0; pass < vertices; ++pass) {
            updated_vertex = -1;
            for (std::size_t i = 0; i < edges.size(); ++i) {
                const auto& edge = edges[i];
                if (edge.capacity <= 0) {
                    continue;
                }
                const double candidate_gain = path_gains[edge.from] + edge.lag;
                if (candidate_gain <= path_gains[edge.to] + 1e-9) {
                    continue;
                }
                path_gains[edge.to] = candidate_gain;
                incoming_edge[edge.to] = int(i);
                updated_vertex = edge.to;
            }
            if (updated_vertex < 0) {
                return total_cost;
            }
        }
        // 갱신된 시점에서 선행 간선을 충분히 거슬러 올라가 사이클 내부의 시점을 찾는다.
        for (int pass = 0; pass < vertices; ++pass) {
            updated_vertex = edges.at(incoming_edge.at(updated_vertex)).from;
        }
        int node = updated_vertex;
        double cycle_capacity = INF, cycle_gain = 0;
        do {
            const auto& edge = edges.at(incoming_edge.at(node));
            cycle_capacity = std::min(cycle_capacity, edge.capacity);
            cycle_gain += edge.lag;
            node = edge.from;
        } while (node != updated_vertex);
        // 사이클의 모든 간선 용량이 무한하면 조정 가능한 제약이 없다.
        // duration만 바꿔서는 충돌을 해소할 수 없으므로 무한대 비용을 반환한다.
        if (!std::isfinite(cycle_capacity)) {
            return INF;
        }
        do {
            const int edge = incoming_edge.at(node);
            edges[edge].capacity -= cycle_capacity;
            edges[edge ^ 1].capacity += cycle_capacity;
            node = edges[edge].from;
        } while (node != updated_vertex);
        // 사이클로 보낸 유량과 사이클의 이득을 곱해 총 duration 조정량에 반영한다.
        total_cost += cycle_capacity * cycle_gain;
    }
}

double til_cost(const TemporalInput& task) {
    const auto plan = qualitative_plan(task);
    if (!plan) {
        return INF;
    }

    // 찾은 순서에서 fact를 만든 event와 그 fact를 쓰는 event를 연결한다.
    // 반대 효과를 가진 event는 전제조건 검사와 유지 조건을 침해하지 않도록 순서를 제한한다.
    const int goal_timepoint = int(plan->order.size()) + 1;
    std::vector<Constraint> constraints;
    // 시점 번호 0을 STN의 원점으로 두고 초기 fact는 이 시점에서 제공된 것으로 본다.
    std::vector<int> literal_producer(task.n);
    std::vector<int> start_timepoints(task.events.size());
    std::vector<std::vector<int>> literal_readers(task.n);
    auto add_precedence = [&](int from, int to, double lag) {
        if (from != to) {
            constraints.push_back({from, to, lag, false});
        }
    };
    // fact를 쓰는 event는 가장 최근에 그 fact를 만든 event 뒤에 둔다.
    // 나중에 반대 효과가 나타나면 여기서 기록한 읽기 순서도 보호한다.
    auto require_literal = [&](int fact, int timepoint) {
        add_precedence(literal_producer.at(fact), timepoint,
                       literal_producer.at(fact) ? task.gap : 0);
        literal_readers.at(fact).push_back(timepoint);
    };
    for (std::size_t position = 0; position <= plan->order.size(); ++position) {
        if (position == plan->goal_position) {
            add_precedence(0, goal_timepoint, task.now);
            if (task.final_deadline >= 0) {
                add_precedence(goal_timepoint, 0, -task.final_deadline);
            }
            for (int fact : task.final_goals) {
                require_literal(fact, goal_timepoint);
            }
        }
        if (position == plan->order.size()) {
            break;
        }
        const int event_id = plan->order[position], timepoint = int(position) + 1;
        const auto& event = task.events[event_id];
        add_precedence(0, timepoint, event.fixed >= 0 ? event.fixed : event.earliest);
        // 원점으로부터의 하한과 상한을 같은 값으로 두어 원래 시각에 고정한다.
        if (event.fixed >= 0) {
            add_precedence(timepoint, 0, -event.fixed);
        }
        if (position < plan->goal_position && event.stage == 2) {
            add_precedence(timepoint, goal_timepoint, 0);
        }
        for (int fact : event.pre) {
            require_literal(fact, timepoint);
        }
        if (event.stage == 2) {
            for (int fact : event.invariant) {
                require_literal(fact, timepoint);
            }
            if (event.mate >= 0) {
                const int start_timepoint = start_timepoints.at(event.mate);
                add_precedence(start_timepoint, timepoint, 0);
                // 시작이 종료보다 늦어질 수 없다는 순서는 고정한다.
                // 시간 충돌을 해소할 때는 duration의 하한과 상한만 조정한다.
                constraints.push_back({start_timepoint, timepoint, event.lo, true});
                if (std::isfinite(event.hi)) {
                    constraints.push_back({timepoint, start_timepoint, -event.hi, true});
                }
            }
        }
        for (int fact : event.effects) {
            for (int reader : literal_readers.at(fact ^ 1)) {
                add_precedence(reader, timepoint, task.gap);
            }
            literal_readers[fact ^ 1].clear();
            // 중간에 fact를 읽는 event가 없어도 반대 값을 쓰는 두 event의 순서는 유지한다.
            if (literal_producer.at(fact ^ 1)) {
                add_precedence(literal_producer[fact ^ 1], timepoint, task.gap);
            }
            literal_producer[fact ^ 1] = 0;
            literal_producer[fact] = timepoint;
        }
        if (event.stage == 1) {
            start_timepoints[event_id] = timepoint;
            for (int fact : event.invariant) {
                if (!std::binary_search(event.effects.begin(), event.effects.end(), fact)) {
                    require_literal(fact, timepoint);
                }
            }
        }
    }
    const double adjustment = minimum_duration_adjustment(goal_timepoint + 1, constraints);
    // 후속 event가 하나 이상이고 조정량이 0이면 모델의 최소 시각 간격을 비용으로 반환한다.
    return adjustment == 0.0 && plan->goal_position != 0 ? task.gap : adjustment;
}
} // 익명 네임스페이스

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

double combine(double plan_length, double til_cost) {
    if (std::isinf(plan_length) || std::isinf(til_cost)) {
        return INF;
    }
    // 두 비용을 a, b라 하면 결합 비용은 a + b + a*b다.
    // 1/(1 + 결합 비용)을 적용하면 각 점수 1/(1+a)와 1/(1+b)의 곱이 된다.
    const double combined_cost = plan_length + til_cost + plan_length * til_cost;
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
    return {{"optic", &optic_length}, score, PaperComponent{"til_relaxed", &til_cost}, combine};
}
} // 네임스페이스 tp::heuristics::optic_length_x_til_relaxed
