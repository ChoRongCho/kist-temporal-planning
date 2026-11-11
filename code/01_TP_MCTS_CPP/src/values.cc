#include "values.h"
#include <algorithm>
#include <cstddef>

namespace tp {

double Values::value(bool interval) const { return interval ? maximum / count : mean; }

void Values::candidate(TimeBound lower, TimeBound upper, double reward) {
    if (maximum < reward) { maximum = reward; best_lower = lower; best_upper = upper; }
}

void Values::update(double reward, bool interval, TimeBound lower, TimeBound upper) {
    ++count;
    if (!interval) {
        // Intentionally preserve Node.update's reference arithmetic.
        mean = (mean * count + reward) / (count + 1);
        return;
    }
    if (intervals.empty()) { intervals.push_back({lower, upper, reward}); candidate(lower, upper, reward); return; }
    size_t i = 0;
    while (i < intervals.size()) {
        Interval current = intervals[i];
        if (current.lower > upper) {
            intervals.insert(intervals.begin() + i, {lower, upper, reward}); candidate(lower, upper, reward); return;
        }
        if (current.upper < lower) { ++i; continue; }
        if (current.lower == lower && current.upper == upper) {
            intervals[i].value += reward; candidate(lower, upper, intervals[i].value); return;
        }
        TimeBound lo = std::max(lower, current.lower), hi = std::min(upper, current.upper);
        Interval common{lo, hi, current.value + reward}; candidate(lo, hi, common.value);
        std::vector<Interval> replacement;
        if (current.lower < lo || lower < lo)
            replacement.push_back({std::min(current.lower, lower), lo - .001,
                                   current.lower < lo ? current.value : reward});
        replacement.push_back(common);
        if (current.upper > hi) replacement.push_back({hi + .001, current.upper, current.value});
        intervals.erase(intervals.begin() + i);
        intervals.insert(intervals.begin() + i, replacement.begin(), replacement.end());
        if (current.upper > hi || upper <= hi) return;
        i += replacement.size(); lower = hi + .001;
    }
    intervals.push_back({lower, upper, reward}); candidate(lower, upper, reward);
}

} // namespace tp
