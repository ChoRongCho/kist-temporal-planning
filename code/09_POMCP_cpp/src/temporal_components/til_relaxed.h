#pragma once
#include <vector>

namespace tp::heuristics {
// t[to] >= t[from] + lag. Hard edges stay fixed, duration edges may
// be weakened at unit cost per second. Vertex zero is the time origin.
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
