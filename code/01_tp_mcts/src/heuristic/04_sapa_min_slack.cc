// Sapa Minimum Slack은 deadline이 지정된 목표 중 여유가 가장 적은 목표를 찾는다.
namespace tp::heuristics::sapa_min_slack {
// deadline이 있는 목표마다 slack = deadline - 최초 도달 시각을 구하고 그 최솟값을 반환한다.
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

// 비용 h를 1/(1+h)로 바꿔 MCTS에 전달한다. 비용이 무한대면 점수는 0이다.
double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"sapa_min_slack", &cost}, score};
}
} // 네임스페이스 tp::heuristics::sapa_min_slack
