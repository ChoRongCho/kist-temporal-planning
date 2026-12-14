// 과거 TIL 완화 평가에서 고정 순서를 만족하도록 조정할 최소 duration을 계산한다.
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
    order(start, end); // duration을 완화해도 종료는 시작보다 앞설 수 없다.
    constraints.push_back({start, end, lower, true});
    constraints.push_back({end, start, -upper, true});
}

// 순서를 만족하도록 시각을 배정하고 duration 범위를 벗어나는 데 필요한 조정량을 구한다.
double TemporalRelaxation::minimum_change() const {
    // t_v - t_u >= lag_e - delta_e를 만족하도록 조정량 delta_e의 합을 최소화한다.
    // 쌍대의 최대 비용 순환을 풀기 위해 조정 가능한 간선에 용량 1을 주고,
    // 고정 제약에는 무한 용량을 준다. 이득이 양수인 잔여 사이클을 찾아 유량을 보낸다.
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
                // 부동소수점 연산의 반올림 차이를 실제 제약 충돌로 보지 않도록 초 단위 허용 오차를 적용한다.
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
        if (!std::isfinite(amount)) return INF; // 고정 제약끼리 충돌했다.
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
