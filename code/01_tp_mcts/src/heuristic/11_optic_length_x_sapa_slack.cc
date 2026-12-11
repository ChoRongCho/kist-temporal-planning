namespace tp::heuristics::optic_length_x_sapa_slack {
namespace {
// Build the relaxed temporal reachability graph, then regress from its goals.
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
    std::vector<Layer> reachable(task.n), applied(task.events.size());
    std::vector<int> support(task.n, -1);
    for (int fact : task.initial) reachable.at(fact) = {task.now, 0};

    bool changed;
    do {
        changed = false;
        for (std::size_t i = 0; i < task.events.size(); ++i) {
            const auto& event = task.events[i];
            Layer at{event.earliest, 0};
            auto require = [&](int fact) {
                const Layer layer = reachable.at(fact);
                if (at < layer) at = layer;
            };
            for (int fact : event.pre) require(fact);
            for (int fact : event.invariant)
                if (event.stage != 1 || !contains_literal(event.effects, fact)) require(fact);
            if (event.stage == 2 && event.mate >= 0) {
                const auto start = applied.at(event.mate);
                const Layer end{start.time + event.lo, event.lo > 0 ? 0 : start.order + 1};
                if (at < end) at = end;
            }
            if (event.fixed >= 0) {
                if (at.time > event.fixed) continue;
                at = {event.fixed, at.time == event.fixed ? at.order : 0};
            }
            if (!std::isfinite(at.time) || !(at < applied[i])) continue;
            applied[i] = at;
            changed = true;
            const Layer effect{at.time, at.order + 1};
            for (int fact : event.effects) {
                if (!(effect < reachable.at(fact))) continue;
                reachable[fact] = effect;
                support[fact] = int(i);
            }
        }
    } while (changed);

    std::vector<int> todo;
    for (int fact : task.goals) {
        if (!std::isfinite(reachable.at(fact).time)) return INF;
        todo.push_back(support[fact]);
    }
    for (std::size_t i = 0; i < task.events.size(); ++i) {
        const auto& event = task.events[i];
        if (event.stage == 2 && event.mate < 0 && event.fixed >= 0) {
            if (!std::isfinite(applied[i].time)) return INF;
            todo.push_back(int(i));
        }
    }

    std::vector<bool> selected(task.events.size());
    int length = 0;
    while (!todo.empty()) {
        const int i = todo.back();
        todo.pop_back();
        if (i < 0 || selected[i]) continue;
        selected[i] = true;
        if (!std::isfinite(applied[i].time)) return INF;
        const auto& event = task.events[i];
        // TILs are imposed by the model. A durative action contributes an
        // endpoint at each end, even if its start already achieved the goal.
        if (event.stage != 0 || event.fixed < 0) ++length;
        if (event.mate >= 0) todo.push_back(event.mate);
        for (int fact : event.pre) todo.push_back(support.at(fact));
        for (int fact : event.invariant)
            if (event.stage != 1 || !contains_literal(event.effects, fact)) todo.push_back(support.at(fact));
    }
    return length;
}
} // namespace

// Propagate first reach times on the Sapa relaxed temporal planning graph.
std::optional<ExactTime> cost(const SapaInput& leaf) {
    ExactTime time = leaf.now;
    Bits reached = leaf.initial;
    std::vector<bool> marked(leaf.actions.size());
    std::vector<std::optional<ExactTime>> reached_at(leaf.fact_count);
    const auto bit_at = [](int f) { return uint64_t{1} << (f % 64); };
    for (int f = 0; f < leaf.fact_count; ++f)
        if (reached[f / 64] & bit_at(f)) reached_at[f] = leaf.now;
    using Event = std::pair<ExactTime, int>;
    std::priority_queue<Event, std::vector<Event>, std::greater<Event>> events;
    std::vector<std::optional<ExactTime>> queued(leaf.fact_count);
    auto add = [&](const Bits& effects, const ExactTime& at) {
        for (int fact = 0; fact < leaf.fact_count; ++fact) {
            const int word = fact / 64;
            const uint64_t bit = uint64_t{1} << (fact % 64);
            if (!(effects[word] & bit) || (reached[word] & bit)) continue;
            if (at == time) {
                reached[word] |= bit;
                reached_at[fact] = time;
            } else if (!queued[fact] || at < *queued[fact]) {
                queued[fact] = at;
                events.emplace(at, fact);
            }
        }
    };
    for (const auto& [at, effects] : leaf.pending)
        add(effects, std::max(leaf.now, at));

    while (!leaf.horizon || time <= *leaf.horizon) {
        for (int f = 0; f < leaf.fact_count; ++f)
            if (leaf.due[f] && reached_at[f].value_or(time) > *leaf.due[f])
                return std::nullopt;
        if (subset(leaf.targets, reached)) {
            std::optional<ExactTime> minimum;
            for (std::size_t fact = 0; fact < leaf.due.size(); ++fact) {
                if (!leaf.due[fact]) continue;
                const ExactTime slack = *leaf.due[fact] - *reached_at[fact];
                if (!minimum || slack < *minimum) minimum = slack;
            }
            return minimum;
        }
        bool fired = false;
        for (std::size_t id = 0; id < leaf.actions.size(); ++id) {
            const auto& action = leaf.actions[id];
            if (marked[id] || (action.latest_start && time > *action.latest_start) ||
                !subset(action.preconditions, reached)) continue;
            marked[id] = true;
            fired = true;
            add(action.immediate, time);
            add(action.delayed, time + action.delay);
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
                reached_at[fact] = time;
            }
            events.pop();
        }
    }
    return std::nullopt;
}

double combine(double plan_length, double min_slack) {
    if (std::isinf(plan_length) || std::isinf(min_slack)) return INF;
    // 1 / (1 + h) is the product of the two component scores.
    const double h = plan_length + min_slack + plan_length * min_slack;
    if (!std::isfinite(h)) throw std::runtime_error("Non-finite product of finite paper costs");
    return h;
}

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", &optic_length}, score,
            PaperComponent{"sapa_min_slack", &cost}, combine};
}
} // namespace tp::heuristics::optic_length_x_sapa_slack
