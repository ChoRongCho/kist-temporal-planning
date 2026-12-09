// Incremental temporal constraints and pending durative action endpoints.
#pragma once

#include "model.h"
#include <memory>
#include <utility>
#include <vector>

namespace tp {
struct Edge { int dst; ExactTime bound; };
struct Pending { int action, start, end; };
// Retain endpoint identity on branches only when evaluating a PDDL prefix.
// Vertices refer to this branch's STN, so later temporal tightening is visible.
struct PrefixEndpoint {
    int action, vertex;
    std::shared_ptr<const PrefixEndpoint> previous;
    // Bound on each visit to this edge, before recursing down that outcome branch.
    mutable OutcomeChoices realized;
};

struct STN {
    std::vector<std::vector<Edge>> adjacency;
    std::vector<ExactTime> distances;
    std::vector<Pending> pending;
    bool record_prefix = false;
    bool record_outcomes = false;
    OutcomeChoices* outcome_log() const {
        return record_outcomes && prefix ? &prefix->realized : nullptr;
    }
    std::shared_ptr<const PrefixEndpoint> prefix;
    bool consistent = true;
    ExactTime epsilon = 0;

    explicit STN(const ExactTime& deadline, const ExactTime& epsilon = 0, const ExactTime& scale = 1, bool bounded = true);
    int update(const Model& model, int id, int previous);
    double time(int node) const;
    void fix(int node, const TimeBound& value);
    double upper(int target) const;
    std::pair<TimeBound, TimeBound> interval(int node) const;
    TimeBound current_bound(int node) const;
    ExactTime exact_time(int node) const;
    ExactTime exact_upper(int node, bool* reachable = nullptr) const;
    void add(int x, int y, const ExactTime& bound);

private:
    ExactTime time_scale = 1;
    int vertex();
    void remove_end(int node);
    void chosen_after(int previous, int node);
};
} // namespace tp
