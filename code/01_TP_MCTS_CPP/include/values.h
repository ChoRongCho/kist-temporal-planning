// Reference-compatible rootInterval and average reward statistics.
#pragma once

#include <limits>
#include <vector>

namespace tp {
struct Interval { double lower, upper, value; };

struct Values {
    int count = 0;
    double mean = 0, maximum = -std::numeric_limits<double>::infinity();
    double best_lower = 0, best_upper = std::numeric_limits<double>::infinity();
    std::vector<Interval> intervals;

    double value(bool interval) const;
    void update(double reward, bool interval, double lower = 0, double upper = 0);

private:
    void candidate(double lower, double upper, double reward);
};
} // namespace tp
