#include "til_relaxed.h"
#include "model.h"
#include <algorithm>
#include <cmath>

namespace tp::heuristics {
int TemporalRelaxation::vertex(double earliest) {
    int id = vertices++;
    order(0, id, earliest);
    return id;
}
void TemporalRelaxation::order(int from, int to, double lag) {
    constraints.push_back({from, to, lag, false});
}
void TemporalRelaxation::duration(int start, int end, double lower, double upper) {
    order(start, end); // even a fully relaxed action cannot end before it starts
    constraints.push_back({start, end, lower, true});
    constraints.push_back({end, start, -upper, true});
}

double TemporalRelaxation::minimum_change() const {
    // Dual of min sum(delta_e) subject to t_v-t_u >= lag_e-delta_e:
    // maximum-cost circulation, capacity 1 for a soft bound and infinity
    // for a hard bound. Cancel positive residual cycles until optimal.
    struct Edge { int from, to; double lag, capacity; };
    std::vector<Edge> edges;
    for (const auto& c : constraints) {
        edges.push_back({c.from, c.to, c.lag, c.soft ? 1. : INF});
        edges.push_back({c.to, c.from, -c.lag, 0.});
    }
    double cost = 0;
    for (;;) {
        std::vector<double> distance(vertices);
        std::vector<int> predecessor(vertices, -1);
        int changed = -1;
        for (int i = 0; i < vertices; ++i) {
            changed = -1;
            for (int j = 0; j < int(edges.size()); ++j) {
                const auto& e = edges[j];
                if (e.capacity <= 0) continue;
                double candidate = distance[e.from] + e.lag;
                // Roundoff tolerance for the LP objective, in seconds.
                if (candidate <= distance[e.to] + 1e-9) continue;
                distance[e.to] = candidate;
                predecessor[e.to] = j;
                changed = e.to;
            }
            if (changed < 0) return cost;
        }
        for (int i = 0; i < vertices; ++i) changed = edges[predecessor[changed]].from;
        int node = changed;
        double amount = INF, gain = 0;
        do {
            const auto& e = edges[predecessor[node]];
            amount = std::min(amount, e.capacity);
            gain += e.lag;
            node = e.from;
        } while (node != changed);
        if (!std::isfinite(amount)) return INF; // conflict consists entirely of hard bounds
        do {
            int j = predecessor[node];
            edges[j].capacity -= amount;
            edges[j ^ 1].capacity += amount;
            node = edges[j].from;
        } while (node != changed);
        cost += amount * gain;
    }
}
}
