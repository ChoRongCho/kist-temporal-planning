// Sapa Sum-Duration은 목표를 지원하는 action들의 duration 합으로 남은 작업량을 평가한다.
namespace tp::heuristics::sapa_sumduration {
// 목표를 지원하는 action들을 역으로 찾아 각각의 duration을 합산한다.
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
    struct FactSupport {
        int reached_by = -1, scheduled_by = -1;
    };
    std::vector<FactSupport> supporters(leaf.fact_count);
    // 큐 항목은 효과 시각과 fact ID다. 같은 시각의 효과는 fact ID 순으로 처리한다.
    using ScheduledFact = std::pair<ExactTime, int>;
    std::priority_queue<ScheduledFact, std::vector<ScheduledFact>, std::greater<ScheduledFact>>
        pending_effects;
    std::vector<std::optional<ExactTime>> scheduled_at(leaf.fact_count);
    // 현재 시각의 효과는 즉시 반영한다. 나중에 발생하는 효과는 fact마다
    // 가장 이른 시각을 기록한다. 더 빠른 효과가 등록되면 이전 큐 항목은 무효가 된다.
    auto record_effects = [&](const Bits& effects, const ExactTime& at, int action_id) {
        for (int fact = 0; fact < leaf.fact_count; ++fact) {
            const int word = fact / 64;
            const uint64_t bit = uint64_t{1} << (fact % 64);
            if (!(effects[word] & bit) || (reached[word] & bit)) {
                continue;
            }
            if (at == time) {
                reached[word] |= bit;
                supporters[fact].reached_by = action_id;
                first_reached_at[fact] = time;
            } else if (!scheduled_at[fact] || at < *scheduled_at[fact]) {
                scheduled_at[fact] = at;
                supporters[fact].scheduled_by = action_id;
                pending_effects.emplace(at, fact);
            }
        }
    };
    // leaf에 이미 예약된 효과를 그래프에 넣는다. 과거 시각의 효과는 현재 시각에 반영한다.
    for (const auto& [at, effects] : leaf.pending) {
        record_effects(effects, std::max(leaf.now, at), -1);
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
            // 필요한 fact를 처음 만든 action을 따라간다.
            // 초기 상태나 이미 대기 중인 효과로 달성되는 fact에는 새 action의 비용을 더하지 않는다.
            std::vector<bool> counted_actions(leaf.actions.size());
            std::vector<int> required_facts;
            auto add_required_facts = [&](const Bits& facts) {
                for (std::size_t fact = 0; fact < static_cast<std::size_t>(leaf.fact_count);
                     ++fact) {
                    if (facts[fact / 64] & (uint64_t{1} << (fact % 64))) {
                        required_facts.push_back(fact);
                    }
                }
            };
            add_required_facts(leaf.targets);
            ExactTime total = 0;
            while (!required_facts.empty()) {
                const int id = supporters[required_facts.back()].reached_by;
                required_facts.pop_back();
                if (id < 0 || counted_actions[id]) {
                    continue;
                }
                counted_actions[id] = true;
                // 같은 action이 여러 fact를 지원하더라도 duration은 한 번만 더한다.
                total += leaf.actions[id].delay;
                add_required_facts(leaf.actions[id].preconditions);
            }
            return total;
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
            record_effects(action.immediate, time, id);
            record_effects(action.delayed, time + action.delay, id);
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
                supporters[fact].reached_by = supporters[fact].scheduled_by;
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
    return {{"sapa_sumduration", &cost}, score};
}
} // 네임스페이스 tp::heuristics::sapa_sumduration
