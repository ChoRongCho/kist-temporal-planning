// Reference-compatible rootInterval and average reward statistics.
#pragma once

#include <limits>
#include <utility>
#include <vector>
#include "exact_time.h"

namespace tp {
struct Interval { TimeBound lower, upper; double value; int compatible_visits = 1; };

struct Values {
    int count = 0;
    double mean = 0, maximum = -std::numeric_limits<double>::infinity();
    TimeBound best_lower = 0, best_upper = std::numeric_limits<double>::infinity();
    std::vector<Interval> intervals;

    double value(bool interval, bool conditional = false) const;
    std::pair<TimeBound, TimeBound> bounds(bool conditional) const;
    const Interval* best_conditional_interval() const;
    void update(double reward, bool interval, TimeBound lower = 0, TimeBound upper = 0);

private:
    mutable int conditional_cache_count = -1;
    mutable int conditional_best_index = -1;
    void candidate(TimeBound lower, TimeBound upper, double reward);
};
} // namespace tp
