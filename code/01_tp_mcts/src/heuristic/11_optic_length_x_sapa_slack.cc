// OPTIC 길이 점수와 Sapa Minimum Slack 점수를 곱한다. 각 계산을 이 파일에 따로 둔다.
namespace tp::heuristics::optic_length_x_sapa_slack {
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

// Sapa 완화 그래프에서 목표별 최초 도달 시각을 구해 곱셈에 사용할 최소 slack을 계산한다.
std::optional<ExactTime> cost(const SapaInput& leaf) {
    ExactTime time = leaf.now;
    Bits reached = leaf.initial;
    std::vector<bool> action_applied(leaf.actions.size());
    std::vector<std::optional<ExactTime>> first_reached_at(leaf.fact_count);
    const auto fact_mask = [](int fact) {
        return uint64_t{1} << (fact % 64);
    };
    for (int fact = 0; fact < leaf.fact_count; ++fact) {
        if (reached[fact / 64] & fact_mask(fact)) {
            first_reached_at[fact] = leaf.now;
        }
    }
    // 큐 항목은 효과 시각과 fact ID다. 같은 시각의 효과는 fact ID 순으로 처리한다.
    using ScheduledFact = std::pair<ExactTime, int>;
    std::priority_queue<ScheduledFact, std::vector<ScheduledFact>, std::greater<ScheduledFact>>
        pending_effects;
    std::vector<std::optional<ExactTime>> scheduled_at(leaf.fact_count);
    // 현재 시각의 효과는 즉시 반영한다. 나중에 발생하는 효과는 fact마다
    // 가장 이른 시각을 기록한다. 더 빠른 효과가 등록되면 이전 큐 항목은 무효가 된다.
    auto record_effects = [&](const Bits& effects, const ExactTime& at) {
        for (int fact = 0; fact < leaf.fact_count; ++fact) {
            const int word = fact / 64;
            const uint64_t bit = uint64_t{1} << (fact % 64);
            if (!(effects[word] & bit) || (reached[word] & bit)) {
                continue;
            }
            if (at == time) {
                reached[word] |= bit;
                first_reached_at[fact] = time;
            } else if (!scheduled_at[fact] || at < *scheduled_at[fact]) {
                scheduled_at[fact] = at;
                pending_effects.emplace(at, fact);
            }
        }
    };
    // leaf에 이미 예약된 효과를 그래프에 넣는다. 과거 시각의 효과는 현재 시각에 반영한다.
    for (const auto& [at, effects] : leaf.pending) {
        record_effects(effects, std::max(leaf.now, at));
    }

    // 현재 시각에 더 적용할 action이 없어질 때까지 반복한 뒤 다음 효과 시각으로 진행한다.
    while (!leaf.horizon || time <= *leaf.horizon) {
        // 도달한 fact는 최초 도달 시각을, 아직 도달하지 못한 fact는 현재 계층 시각을
        // 각 deadline과 비교한다. 하나라도 deadline을 넘기면 평가를 중단한다.
        for (int fact = 0; fact < leaf.fact_count; ++fact) {
            if (leaf.due[fact] && first_reached_at[fact].value_or(time) > *leaf.due[fact]) {
                return std::nullopt;
            }
        }
        if (subset(leaf.targets, reached)) {
            std::optional<ExactTime> minimum_slack;
            for (std::size_t fact = 0; fact < leaf.due.size(); ++fact) {
                if (!leaf.due[fact]) {
                    continue;
                }
                const ExactTime slack = *leaf.due[fact] - *first_reached_at[fact];
                if (!minimum_slack || slack < *minimum_slack) {
                    minimum_slack = slack;
                }
            }
            return minimum_slack;
        }
        // 완화 그래프에서는 fact가 한 번 참이 되면 계속 남으므로 각 action의 효과는 한 번만 추가한다.
        bool action_applied_this_pass = false;
        for (std::size_t id = 0; id < leaf.actions.size(); ++id) {
            const auto& action = leaf.actions[id];
            if (action_applied[id] || (action.latest_start && time > *action.latest_start) ||
                !subset(action.preconditions, reached)) {
                continue;
            }
            action_applied[id] = true;
            action_applied_this_pass = true;
            record_effects(action.immediate, time);
            record_effects(action.delayed, time + action.delay);
        }
        if (action_applied_this_pass) {
            continue;
        }
        // 더 빠른 효과로 대체됐거나 이미 참인 fact를 만드는 큐 항목을 건너뛴다.
        while (!pending_effects.empty()) {
            const auto& [at, fact] = pending_effects.top();
            if (*scheduled_at[fact] == at && !(reached[fact / 64] & (uint64_t{1} << (fact % 64)))) {
                break;
            }
            pending_effects.pop();
        }
        if (pending_effects.empty()) {
            break;
        }
        time = pending_effects.top().first;
        while (!pending_effects.empty() && pending_effects.top().first == time) {
            const int fact = pending_effects.top().second;
            const uint64_t mask = uint64_t{1} << (fact % 64);
            if (!(reached[fact / 64] & mask)) {
                reached[fact / 64] |= mask;
                first_reached_at[fact] = time;
            }
            pending_effects.pop();
        }
    }
    return std::nullopt;
}

double combine(double plan_length, double min_slack) {
    if (std::isinf(plan_length) || std::isinf(min_slack)) {
        return INF;
    }
    // 두 비용을 a, b라 하면 결합 비용은 a + b + a*b다.
    // 1/(1 + 결합 비용)을 적용하면 각 점수 1/(1+a)와 1/(1+b)의 곱이 된다.
    const double combined_cost = plan_length + min_slack + plan_length * min_slack;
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
    return {{"optic", &optic_length}, score, PaperComponent{"sapa_min_slack", &cost}, combine};
}
} // 네임스페이스 tp::heuristics::optic_length_x_sapa_slack
