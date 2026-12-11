namespace tp::heuristics::optic_length_control {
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

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", &optic_length}, score};
}
} // namespace tp::heuristics::optic_length_control
