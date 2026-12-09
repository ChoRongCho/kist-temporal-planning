#include "stn.h"
#include <algorithm>
#include <cmath>
#include <deque>
#include <stdexcept>

namespace tp {
STN::STN(const ExactTime& deadline, const ExactTime& gap, const ExactTime& scale, bool bounded)
    : adjacency(2), distances(2, 0), epsilon(gap), time_scale(scale) {
    add(0, 1, 0);
    if(bounded)add(1, 0, deadline);
}
int STN::vertex() { adjacency.emplace_back(); distances.emplace_back(0); return int(distances.size()) - 1; }

// DeltaSimpleTemporalNetwork.add/_inc_check, with Python Fraction arithmetic.
void STN::add(int x, int y, const ExactTime& bound) {
    if (!consistent) return;
    for (const auto& edge : adjacency[x]) if (edge.dst == y) {
        if (edge.bound <= bound) return;
        break;
    }
    adjacency[x].insert(adjacency[x].begin(), {y, bound});
    ExactTime candidate = distances[x] + bound;
    if (candidate >= distances[y]) return;
    distances[y] = candidate;
    std::deque<int> queue{y};
    while (!queue.empty()) {
        int node = queue.front(); queue.pop_front();
        for (const auto& edge : adjacency[node]) {
            ExactTime next = distances[node] + edge.bound;
            if (next < distances[edge.dst]) {
                // The upstream DeltaSTN's epsilon defaults to zero.
                if (edge.dst == y && edge.bound == bound) { consistent = false; return; }
                distances[edge.dst] = next;
                queue.push_back(edge.dst);
            }
        }
    }
}
void STN::remove_end(int node) {
    auto& edges = adjacency[node];
    edges.erase(std::remove_if(edges.begin(), edges.end(), [](const Edge& e) { return e.dst == 1; }), edges.end());
    std::reverse(edges.begin(), edges.end());
}
void STN::chosen_after(int previous, int node) {
    remove_end(previous);
    add(node, 1, 0); add(previous, node, -epsilon);
    for (const auto& p : pending) add(node, p.end, -epsilon);
}
int STN::update(const Model& model, int id, int previous) {
    const auto& a = model.actions[id];
    const auto remember = [&](int vertex) {
        if (record_prefix && consistent)
            prefix = std::make_shared<PrefixEndpoint>(PrefixEndpoint{id, vertex, prefix});
        return vertex;
    };
    if (a.kind == 0 || a.kind == 3) {
        int instant = vertex();
        if (previous >= 0) chosen_after(previous, instant);
        else { remove_end(0); add(0, instant, 0); add(instant, 1, 0); }
        if(a.same_time_as_previous)add(instant,previous>=0?previous:0,0);
        return remember(instant);
    }
    if (a.kind == 1) {
        int start = vertex();
        if (previous >= 0) chosen_after(previous, start);
        else { remove_end(0); add(0, start, 0); add(start, 1, 0); }
        if(a.same_time_as_previous)add(start,previous>=0?previous:0,0);
        int end = vertex();
        add(start, end, -a.stn_duration); add(end, start, a.stn_duration_upper);
        pending.push_back({a.pair, start, end});
        return remember(start);
    }
    auto found = std::find_if(pending.begin(), pending.end(), [id](const Pending& p) { return p.action == id; });
    if (found == pending.end()) throw std::runtime_error("End without a pending start");
    int start = found->start, end = found->end;
    pending.erase(found);
    add(end, 1, 0);
    for (const auto& p : pending) add(end, p.end, -epsilon);
    if (start != previous) chosen_after(previous, end);
    return remember(end);
}
ExactTime STN::exact_time(int node) const { return -distances.at(node); }
double STN::time(int node) const {
    return current_bound(node).as_double();
}
TimeBound STN::current_bound(int node) const {
    ExactTime value = exact_time(node);
    // The source getter returns .numerator; the FO adapter converts Fraction
    // values back to seconds from the original compiler's time units.
    if (time_scale == 1) return TimeBound(ExactTime(numerator(value)));
    return TimeBound(ExactTime(value / time_scale));
}
void STN::fix(int node, const TimeBound& seconds) {
    ExactTime fixed;
    if (time_scale == 1) {
        double whole;
        if (std::modf(seconds.as_double(), &whole) < .002) fixed = ExactTime(whole);
        else fixed = seconds.as_fraction();
    } else {
        fixed = seconds.as_fraction() * time_scale;
    }
    add(0, node, -fixed); add(node, 0, fixed);
}
ExactTime STN::exact_upper(int target, bool* reachable) const {
    // nx.DiGraph retains first insertion order and overwrites duplicate weights.
    std::vector<std::vector<Edge>> reverse(adjacency.size());
    for (int x = 0; x < int(adjacency.size()); ++x) {
        for (const auto& edge : adjacency[x]) {
            auto& row = reverse[edge.dst];
            auto found = std::find_if(row.begin(), row.end(), [x](const Edge& e) { return e.dst == x; });
            if (found == row.end()) row.push_back({x, edge.bound});
            else found->bound = edge.bound;
        }
    }
    // NetworkX 2.8.8 _inner_bellman_ford(heuristic=True), called by upstream.
    const int n = int(adjacency.size());
    std::vector<ExactTime> distance(n);
    std::vector<bool> reached(n, false), queued(n, false);
    std::vector<std::vector<int>> pred(n);
    std::vector<int> pred_edge(n, -1), count(n, 0);
    std::vector<std::pair<int,int>> recent_update(n, {-1, -1});
    std::deque<int> queue{0}; reached[0] = true; queued[0] = true;
    while (!queue.empty()) {
        int u = queue.front(); queue.pop_front(); queued[u] = false;
        if (std::any_of(pred[u].begin(), pred[u].end(), [&](int p) { return queued[p]; })) continue;
        ExactTime dist_u = distance[u];
        for (const auto& edge : reverse[u]) {
            int v = edge.dst;
            ExactTime next = dist_u + edge.bound;
            if (!reached[v] || next < distance[v]) {
                if (v == recent_update[u].first || v == recent_update[u].second)
                    throw std::runtime_error("Negative cycle detected.");
                recent_update[v] = pred_edge[v] == u ? recent_update[u] : std::make_pair(u, v);
                if (!queued[v]) {
                    queue.push_back(v); queued[v] = true;
                    if (++count[v] == n) throw std::runtime_error("Negative cycle detected.");
                }
                reached[v] = true; distance[v] = next; pred[v] = {u}; pred_edge[v] = u;
            } else if (next == distance[v]) pred[v].push_back(u);
        }
    }
    if(reachable)*reachable=reached[target];
    if (!reached[target]) {
        if(reachable)return 0;
        throw std::runtime_error("Node not reachable from source.");
    }
    return distance[target];
}
double STN::upper(int target) const {
    bool reachable;ExactTime value = exact_upper(target,&reachable);
    if(!reachable)return INF;
    if (time_scale == 1) return numerator(value).convert_to<double>();
    return ExactTime(value / time_scale).convert_to<double>();
}
std::pair<TimeBound, TimeBound> STN::interval(int node) const {
    bool reachable;ExactTime value = exact_upper(node,&reachable);
    if(!reachable)return {current_bound(node),TimeBound(INF)};
    return {current_bound(node), time_scale == 1 ? TimeBound(ExactTime(numerator(value))) : TimeBound(ExactTime(value / time_scale))};
}
} // namespace tp
