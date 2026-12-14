// STN으로 시작·종료 시각의 차이를 관리한다. 후보를 추가하면 시간 제약의 일관성과 시각 범위를 계산한다.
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

// 원본 DeltaSimpleTemporalNetwork의 add와 _inc_check처럼 새 제약만 반영한다.
// 시각 차이 계산에는 Python Fraction과 대응하는 ExactTime을 쓴다.
void STN::add(int x, int y, const ExactTime& bound) {
    if (!consistent) return;
    for (const auto& edge : adjacency[x]) if (edge.dst == y) {
        if (edge.bound <= bound) return;
        break;
    }
    adjacency[x].insert(adjacency[x].begin(), {y, bound});
    // 새 제약으로 경로의 상한이 더 작아질 때만 그 값을 연결된 시각으로 전파한다.
    ExactTime candidate = distances[x] + bound;
    if (candidate >= distances[y]) return;
    distances[y] = candidate;
    std::deque<int> queue{y};
    while (!queue.empty()) {
        int node = queue.front(); queue.pop_front();
        for (const auto& edge : adjacency[node]) {
            ExactTime next = distances[node] + edge.bound;
            if (next < distances[edge.dst]) {
                // 원본 DeltaSTN의 비교 허용 오차 기본값은 0이므로 여기서도 엄격한 부등식을 쓴다.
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
        // 시작과 짝이 되는 종료점을 미리 만들고 두 시각의 차이를 duration 범위로 제한한다.
        int end = vertex();
        add(start, end, -a.stn_duration); add(end, start, a.stn_duration_upper);
        pending.push_back({a.pair, start, end});
        return remember(start);
    }
    // 종료를 선택하면 해당 시작에서 예약해 둔 종료점을 찾는다.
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
    // 원본 시각 조회는 Fraction의 분자를 반환한다. 시간 단위가 스케일링된 입력은
    // 내부 시각을 time_scale로 나눠 초로 변환한다.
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
    // 기준 시각 0으로부터의 차이에 같은 하한과 상한을 부여해 시각을 고정한다.
    add(0, node, -fixed); add(node, 0, fixed);
}
ExactTime STN::exact_upper(int target, bool* reachable) const {
    // 원본 nx.DiGraph와 맞춰 간선을 처음 삽입한 순서는 유지하고, 중복 간선의 가중치는 마지막 값으로 둔다.
    std::vector<std::vector<Edge>> reverse(adjacency.size());
    for (int x = 0; x < int(adjacency.size()); ++x) {
        for (const auto& edge : adjacency[x]) {
            auto& row = reverse[edge.dst];
            auto found = std::find_if(row.begin(), row.end(), [x](const Edge& e) { return e.dst == x; });
            if (found == row.end()) row.push_back({x, edge.bound});
            else found->bound = edge.bound;
        }
    }
    // 원본에서 사용한 NetworkX 2.8.8의 Bellman–Ford 변형으로 시각 상한을 구한다.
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
// 기준 시각에서 양방향으로 얻은 제약을 시각의 하한과 상한으로 읽는다.
std::pair<TimeBound, TimeBound> STN::interval(int node) const {
    bool reachable;ExactTime value = exact_upper(node,&reachable);
    if(!reachable)return {current_bound(node),TimeBound(INF)};
    return {current_bound(node), time_scale == 1 ? TimeBound(ExactTime(numerator(value))) : TimeBound(ExactTime(value / time_scale))};
}
} // 네임스페이스 tp
