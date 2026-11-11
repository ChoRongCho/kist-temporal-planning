// Reference-compatible rootInterval and average reward statistics.
#pragma once

#include <limits>
#include <vector>
#include "exact_time.h"

namespace tp {
struct Interval { TimeBound lower, upper; double value; };

struct Values {
    int count = 0;
    double mean = 0, maximum = -std::numeric_limits<double>::infinity();
    TimeBound best_lower = 0, best_upper = std::numeric_limits<double>::infinity();
    std::vector<Interval> intervals;

    double value(bool interval) const;
    void update(double reward, bool interval, TimeBound lower = 0, TimeBound upper = 0);

private:
    void candidate(TimeBound lower, TimeBound upper, double reward);
};
} // namespace tp
