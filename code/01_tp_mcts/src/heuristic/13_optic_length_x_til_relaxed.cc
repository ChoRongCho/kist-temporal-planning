namespace tp::heuristics::optic_length_x_til_relaxed {
namespace {
// Search the qualitative relaxation with real positive and negative effects.
// TILs are applied in their original order; their dates are restored in the STN.
using Facts = std::vector<unsigned char>;

struct State {
    Facts facts;
    std::vector<unsigned char> running;
    std::size_t next_til = 0;

    bool operator<(const State& rhs) const {
        return std::tie(facts, running, next_til) < std::tie(rhs.facts, rhs.running, rhs.next_til);
    }
};

bool satisfied(const Facts& facts, const std::vector<int>& conditions) {
    return std::all_of(conditions.begin(), conditions.end(),
                       [&](int fact) { return facts.at(fact) != 0; });
}

struct Plan {
    std::vector<int> order;
    std::size_t finish = 0;
};

std::optional<Plan> qualitative_plan(const TemporalInput& task) {
    State initial{Facts(task.n), std::vector<unsigned char>(task.events.size())};
    for (int fact : task.initial) initial.facts.at(fact) = 1;
    std::vector<int> timed, controllable;
    std::vector<std::size_t> pending_positions;
    std::size_t required_timed = 0;
    for (std::size_t i = 0; i < task.events.size(); ++i) {
        if (task.events[i].fixed < 0) controllable.push_back(int(i));
        else timed.push_back(int(i));
    }
    std::stable_sort(timed.begin(), timed.end(), [&](int a, int b) {
        return task.events[a].fixed < task.events[b].fixed;
    });
    for (std::size_t i = 0; i < timed.size(); ++i) {
        const auto& event = task.events[timed[i]];
        if (!event.pre.empty() && event.stage == 0) required_timed = i + 1;
        if (event.stage == 2) {
            required_timed = i + 1;
            pending_positions.push_back(i);
        }
    }

    struct Node {
        const State* state;
        std::size_t parent;
        int event;
        std::size_t depth;
    };
    std::map<State, std::size_t> visited;
    auto start = visited.emplace(std::move(initial), 0).first;
    std::vector<Node> nodes{{&start->first, 0, -1, 0}};
    using QueueItem = std::pair<std::size_t, std::size_t>;
    std::priority_queue<QueueItem, std::vector<QueueItem>, std::greater<QueueItem>> queue;
    queue.emplace(0, 0);
    while (!queue.empty()) {
        const auto index = queue.top().second;
        queue.pop();
        const Node node = nodes[index];
        const auto& state = *node.state;
        const bool idle = std::none_of(state.running.begin(), state.running.end(), [](auto x) { return x; });
        if (state.next_til >= required_timed && idle && satisfied(state.facts, task.final_goals)) {
            Plan plan;
            for (auto at = index; at != 0; at = nodes[at].parent)
                plan.order.push_back(nodes[at].event);
            std::reverse(plan.order.begin(), plan.order.end());
            plan.finish = plan.order.size();
            plan.order.insert(plan.order.end(), timed.begin() + state.next_til, timed.end());
            return plan;
        }

        auto expand = [&](int id) {
            const auto& event = task.events[id];
            const int start_id = event.stage == 2 ? event.mate : id;
            if (event.stage == 1 && state.running[id]) return;
            if (event.stage == 2 && start_id >= 0 && !state.running[start_id]) return;
            if (!satisfied(state.facts, event.pre)) return;
            if (event.stage == 2 && !satisfied(state.facts, event.invariant)) return;
            State next = state;
            if (event.stage == 2 && start_id >= 0) next.running[start_id] = 0;
            if (event.fixed >= 0) ++next.next_til;
            for (int fact : event.effects) {
                next.facts.at(fact ^ 1) = 0;
                next.facts.at(fact) = 1;
            }
            if (event.stage == 1) next.running[id] = 1;
            for (const auto position : pending_positions) {
                if (position >= next.next_til && !satisfied(next.facts, task.events[timed[position]].invariant))
                    return;
            }
            for (std::size_t running = 0; running < next.running.size(); ++running) {
                if (next.running[running] && !satisfied(next.facts, task.events[running].invariant)) return;
            }
            const auto inserted = visited.emplace(std::move(next), nodes.size());
            if (!inserted.second) return;
            const State& successor = inserted.first->first;
            const auto remaining = std::count_if(task.final_goals.begin(), task.final_goals.end(),
                                                [&](int f) { return !successor.facts[f]; });
            const auto depth = node.depth + 1;
            queue.emplace(depth + remaining, nodes.size());
            nodes.push_back({&successor, index, id, depth});
        };
        if (state.next_til < timed.size()) expand(timed[state.next_til]);
        for (int id : controllable) expand(id);
    }
    return std::nullopt;
}

struct Constraint {
    int from, to;
    double lag;
    bool duration;
};

// The dual of minimum total duration adjustment is a maximum-cost
// circulation. Only duration bounds have a finite unit capacity.
double minimum_change(int vertices, const std::vector<Constraint>& constraints) {
    struct Edge { int from, to; double lag, capacity; };
    std::vector<Edge> edges;
    for (const auto& c : constraints) {
        edges.push_back({c.from, c.to, c.lag, c.duration ? 1.0 : INF});
        edges.push_back({c.to, c.from, -c.lag, 0.0});
    }
    double cost = 0;
    for (;;) {
        std::vector<double> distances(vertices);
        std::vector<int> predecessor(vertices, -1);
        int changed = -1;
        for (int pass = 0; pass < vertices; ++pass) {
            changed = -1;
            for (std::size_t i = 0; i < edges.size(); ++i) {
                const auto& edge = edges[i];
                if (edge.capacity <= 0) continue;
                const double next = distances[edge.from] + edge.lag;
                if (next <= distances[edge.to] + 1e-9) continue;
                distances[edge.to] = next;
                predecessor[edge.to] = int(i);
                changed = edge.to;
            }
            if (changed < 0) return cost;
        }
        for (int pass = 0; pass < vertices; ++pass) changed = edges.at(predecessor.at(changed)).from;
        int node = changed;
        double units = INF, gain = 0;
        do {
            const auto& edge = edges.at(predecessor.at(node));
            units = std::min(units, edge.capacity);
            gain += edge.lag;
            node = edge.from;
        } while (node != changed);
        if (!std::isfinite(units)) return INF;
        do {
            const int edge = predecessor.at(node);
            edges[edge].capacity -= units;
            edges[edge ^ 1].capacity += units;
            node = edges[edge].from;
        } while (node != changed);
        cost += units * gain;
    }
}

double til_cost(const TemporalInput& task) {
    const auto plan = qualitative_plan(task);
    if (!plan) return INF;

    // Keep causal links and protect reads and invariants from deletes. Future
    // TIL effects after goal achievement can still threaten a causal link.
    const int finish = int(plan->order.size()) + 1;
    std::vector<Constraint> constraints;
    std::vector<int> producer(task.n), start(task.events.size());
    std::vector<std::vector<int>> readers(task.n);
    auto order = [&](int from, int to, double lag) {
        if (from != to) constraints.push_back({from, to, lag, false});
    };
    auto need = [&](int fact, int node) {
        order(producer.at(fact), node, producer.at(fact) ? task.gap : 0);
        readers.at(fact).push_back(node);
    };
    for (std::size_t k = 0; k <= plan->order.size(); ++k) {
        if (k == plan->finish) {
            order(0, finish, task.now);
            if (task.final_deadline >= 0) order(finish, 0, -task.final_deadline);
            for (int fact : task.final_goals) need(fact, finish);
        }
        if (k == plan->order.size()) break;
        const int id = plan->order[k], node = int(k) + 1;
        const auto& event = task.events[id];
        order(0, node, event.fixed >= 0 ? event.fixed : event.earliest);
        if (event.fixed >= 0) order(node, 0, -event.fixed);
        if (k < plan->finish && event.stage == 2) order(node, finish, 0);
        for (int fact : event.pre) need(fact, node);
        if (event.stage == 2) {
            for (int fact : event.invariant) need(fact, node);
            if (event.mate >= 0) {
                const int begin = start.at(event.mate);
                order(begin, node, 0);
                constraints.push_back({begin, node, event.lo, true});
                if (std::isfinite(event.hi)) constraints.push_back({node, begin, -event.hi, true});
            }
        }
        for (int fact : event.effects) {
            for (int reader : readers.at(fact ^ 1)) order(reader, node, task.gap);
            readers[fact ^ 1].clear();
            // Preserve the order of opposite writes even without a read.
            if (producer.at(fact ^ 1)) order(producer[fact ^ 1], node, task.gap);
            producer[fact ^ 1] = 0;
            producer[fact] = node;
        }
        if (event.stage == 1) {
            start[id] = node;
            for (int fact : event.invariant)
                if (!std::binary_search(event.effects.begin(), event.effects.end(), fact)) need(fact, node);
        }
    }
    const double adjustment = minimum_change(finish + 1, constraints);
    // The author evaluator uses its separation as the nonterminal floor.
    return adjustment == 0.0 && plan->finish != 0 ? task.gap : adjustment;
}
} // namespace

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

double combine(double plan_length, double til_cost) {
    if (std::isinf(plan_length) || std::isinf(til_cost)) return INF;
    // 1 / (1 + h) is the product of the two component scores.
    const double h = plan_length + til_cost + plan_length * til_cost;
    if (!std::isfinite(h)) throw std::runtime_error("Non-finite product of finite paper costs");
    return h;
}

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", &optic_length}, score,
            PaperComponent{"til_relaxed", &til_cost}, combine};
}
} // namespace tp::heuristics::optic_length_x_til_relaxed
