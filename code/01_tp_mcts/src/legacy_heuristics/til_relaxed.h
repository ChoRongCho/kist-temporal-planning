// 과거 TIL 완화 평가에서 사용하는 시간 제약과 duration 조정 함수를 선언한다.
#pragma once
#include <vector>

namespace tp::heuristics {
// 간선은 t[to] >= t[from] + lag를 뜻한다. 시점 0은 원점이다.
// 고정 제약은 그대로 두고, duration 제약은 초당 단위 비용으로 완화할 수 있다.
class TemporalRelaxation {
public:
    int vertex(double earliest);
    void order(int from, int to, double lag = 0);
    void duration(int start, int end, double lower, double upper);
    double minimum_change() const;
private:
    struct Constraint { int from, to; double lag; bool soft; };
    std::vector<Constraint> constraints;
    int vertices = 1;
};
}
