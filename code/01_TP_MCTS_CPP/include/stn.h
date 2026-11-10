// Incremental temporal constraints and pending durative action endpoints.
#pragma once

#include "model.h"
#include <utility>
#include <vector>

namespace tp {
struct Edge { int dst; double bound; };
struct Pending { int action, start, end; };

struct STN {
    std::vector<std::vector<Edge>> adjacency;
    std::vector<double> distances;
    std::vector<Pending> pending;
    bool consistent = true;
    double epsilon = 0;

    explicit STN(double deadline, double epsilon = 0);
    int update(const Model& model, int id, int previous);
    double time(int node) const;
    void fix(int node, double value);
    double upper(int target) const;
    std::pair<double, double> interval(int node) const;

private:
    int vertex();
    void add(int x, int y, double bound);
    void remove_end(int node);
    void chosen_after(int previous, int node);
};
} // namespace tp
