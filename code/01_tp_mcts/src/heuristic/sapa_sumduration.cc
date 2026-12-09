namespace tp::heuristics::sapa_sumduration {
// Propagate first reach times on the Sapa relaxed temporal planning graph.
std::optional<ExactTime> cost(const SapaInput& leaf) {
    ExactTime time = leaf.now;
    Bits reached = leaf.initial;
    std::vector<bool> marked(leaf.actions.size());
    std::vector<std::optional<ExactTime>> reached_at(leaf.fact_count);
    const auto bit_at = [](int f) { return uint64_t{1} << (f % 64); };
    for (int f = 0; f < leaf.fact_count; ++f)
        if (reached[f / 64] & bit_at(f)) reached_at[f] = leaf.now;
    struct SapaSupport { int reached_by = -1, queued_by = -1; };
    std::vector<SapaSupport> supporters(leaf.fact_count);
    using Event = std::pair<ExactTime, int>;
    std::priority_queue<Event, std::vector<Event>, std::greater<Event>> events;
    std::vector<std::optional<ExactTime>> queued(leaf.fact_count);
    auto add = [&](const Bits& effects, const ExactTime& at, int action_id) {
        for (int fact = 0; fact < leaf.fact_count; ++fact) {
            const int word = fact / 64;
            const uint64_t bit = uint64_t{1} << (fact % 64);
            if (!(effects[word] & bit) || (reached[word] & bit)) continue;
            if (at == time) {
                reached[word] |= bit;
                supporters[fact].reached_by = action_id;
                reached_at[fact] = time;
            } else if (!queued[fact] || at < *queued[fact]) {
                queued[fact] = at;
                supporters[fact].queued_by = action_id;
                events.emplace(at, fact);
            }
        }
    };
    for (const auto& [at, effects] : leaf.pending)
        add(effects, std::max(leaf.now, at), -1);

    while (!leaf.horizon || time <= *leaf.horizon) {
        for (int f = 0; f < leaf.fact_count; ++f)
            if (leaf.due[f] && reached_at[f].value_or(time) > *leaf.due[f])
                return std::nullopt;
        if (subset(leaf.targets, reached)) {
            std::vector<bool> selected(leaf.actions.size());
            std::vector<int> needed;
            auto regress = [&](const Bits& facts) {
                for (std::size_t fact = 0; fact < static_cast<std::size_t>(leaf.fact_count); ++fact) {
                    if (facts[fact / 64] & (uint64_t{1} << (fact % 64)))
                        needed.push_back(fact);
                }
            };
            regress(leaf.targets);
            ExactTime total = 0;
            while (!needed.empty()) {
                const int id = supporters[needed.back()].reached_by;
                needed.pop_back();
                if (id < 0 || selected[id]) continue;
                selected[id] = true;
                total += leaf.actions[id].delay;
                regress(leaf.actions[id].preconditions);
            }
            return total;
        }
        bool fired = false;
        for (std::size_t id = 0; id < leaf.actions.size(); ++id) {
            const auto& action = leaf.actions[id];
            if (marked[id] || (action.latest_start && time > *action.latest_start) ||
                !subset(action.preconditions, reached)) continue;
            marked[id] = true;
            fired = true;
            add(action.immediate, time, id);
            add(action.delayed, time + action.delay, id);
        }
        if (fired) continue;
        while (!events.empty()) {
            const auto& [at, fact] = events.top();
            if (*queued[fact] == at && !(reached[fact / 64] & (uint64_t{1} << (fact % 64)))) break;
            events.pop();
        }
        if (events.empty()) break;
        time = events.top().first;
        while (!events.empty() && events.top().first == time) {
            const int fact = events.top().second;
            const uint64_t mask = uint64_t{1} << (fact % 64);
            if (!(reached[fact / 64] & mask)) {
                reached[fact / 64] |= mask;
                supporters[fact].reached_by = supporters[fact].queued_by;
                reached_at[fact] = time;
            }
            events.pop();
        }
    }
    return std::nullopt;
}

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"sapa_sumduration", &cost}, score};
}
} // namespace tp::heuristics::sapa_sumduration
