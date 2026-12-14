// OPTIC 길이 대조군이다. 동일한 endpoint 추출과 길이 계산을 별도 실행 ID로 제공한다.
namespace tp::heuristics::optic_length_control {
// 실험 대조군으로 OPTIC의 길이 계산을 이 파일 안에서 같은 방식으로 수행한다.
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

// 비용 h를 1/(1+h)로 바꿔 MCTS에 전달한다. 비용이 무한대면 점수는 0이다.
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", &optic_length}, score};
}
} // 네임스페이스 tp::heuristics::optic_length_control
