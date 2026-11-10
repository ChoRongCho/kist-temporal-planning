#include "stn.h"
#include <algorithm>
#include <cmath>
#include <deque>
#include <stdexcept>

namespace tp {

STN::STN(double deadline, double gap) : adjacency(2), distances(2, 0), epsilon(gap) {
    add(0, 1, 0); // global end >= global start
    add(1, 0, deadline);
}

int STN::vertex() { adjacency.emplace_back(); distances.push_back(0); return int(distances.size()) - 1; }

// Exact sign convention of DeltaSTN: x-y <= b, distance is negative time.
void STN::add(int x, int y, double bound) {
    if (!consistent) return;
    for (const auto& edge : adjacency[x]) if (edge.dst == y) {
        if (edge.bound <= bound) return;
        break;
    }
    adjacency[x].insert(adjacency[x].begin(), {y, bound});
    if (distances[x] + bound >= distances[y]) return;
    distances[y] = distances[x] + bound;
    std::deque<int> queue{y};
    // Preserve the reference incremental check and traversal order.
    while (!queue.empty()) {
        int node = queue.front(); queue.pop_front();
        for (const auto& edge : adjacency[node]) if (distances[node] + edge.bound < distances[edge.dst]) {
            if (edge.dst == y && edge.bound == bound) { consistent = false; return; }
            distances[edge.dst] = distances[node] + edge.bound;
            queue.push_back(edge.dst);
        }
    }
}

void STN::remove_end(int node) {
    auto& edges = adjacency[node];
    edges.erase(std::remove_if(edges.begin(), edges.end(), [](const Edge& e) { return e.dst == 1; }), edges.end());
    // remove_endPlan_constraint rebuilds the reference linked list backwards.
    std::reverse(edges.begin(), edges.end());
}

void STN::chosen_after(int previous, int node) {
    remove_end(previous);
    add(node, 1, 0); add(previous, node, -epsilon);
    for (const auto& p : pending) add(node, p.end, -epsilon);
}

int STN::update(const Model& model, int id, int previous) {
    const auto& a = model.actions[id];
    if(a.kind==0 || a.kind==3) {
        int instant=vertex();
        if(previous>=0)chosen_after(previous,instant);
        else{remove_end(0);add(0,instant,0);add(instant,1,0);}
        return instant;
    }
    if (a.kind == 1) {
        int start = vertex();
        if (previous >= 0) chosen_after(previous, start);
        else { remove_end(0); add(0, start, 0); add(start, 1, 0); }
        int end = vertex();
        add(start, end, -a.duration); add(end, start, a.duration);
        pending.push_back({a.pair, start, end});
        return start;
    }
    auto found = std::find_if(pending.begin(), pending.end(), [id](const Pending& p) { return p.action == id; });
    if (found == pending.end()) throw std::runtime_error("End without a pending start");
    int start = found->start, end = found->end;
    pending.erase(found);
    add(end, 1, 0);
    for (const auto& p : pending) add(end, p.end, -epsilon);
    if (start != previous) chosen_after(previous, end);
    return end;
}

double STN::time(int node) const { return -distances.at(node); }

void STN::fix(int node, double value) {
    double whole;
    double fraction = std::modf(value, &whole);
    if (epsilon == 0 && fraction < .002) value = whole;
    add(0, node, -value); add(node, 0, value);
}

double STN::upper(int target) const {
    // The reference builds a DiGraph from newest-to-oldest adjacency lists;
    // duplicate edges are overwritten by the oldest. Keep that behavior.
    std::vector<std::vector<Edge>> reverse(adjacency.size());
    for (int x = 0; x < int(adjacency.size()); ++x) {
        std::vector<Edge> unique;
        for (const auto& edge : adjacency[x]) {
            auto found = std::find_if(unique.begin(), unique.end(), [&](const Edge& e) { return e.dst == edge.dst; });
            if (found == unique.end()) unique.push_back(edge); else found->bound = edge.bound;
        }
        for (const auto& edge : unique) reverse[edge.dst].push_back({x, edge.bound});
    }
    std::vector<double> distance(adjacency.size(), INF);
    std::vector<bool> queued(adjacency.size(), false);
    std::deque<int> queue{0}; distance[0] = 0; queued[0] = true;
    while (!queue.empty()) {
        int node = queue.front(); queue.pop_front(); queued[node] = false;
        for (const auto& edge : reverse[node]) if (distance[node] + edge.bound < distance[edge.dst]) {
            distance[edge.dst] = distance[node] + edge.bound;
            if (!queued[edge.dst]) { queue.push_back(edge.dst); queued[edge.dst] = true; }
        }
    }
    if (!std::isfinite(distance[target])) throw std::runtime_error("Disconnected STN upper bound");
    return distance[target];
}

std::pair<double, double> STN::interval(int node) const { return {time(node), upper(node)}; }

} // namespace tp
