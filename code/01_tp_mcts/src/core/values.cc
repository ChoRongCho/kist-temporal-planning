#include "values.h"
#include <algorithm>
#include <cstddef>

namespace tp {

double Values::value(bool interval, bool conditional) const {
    if (!interval) return mean;
    if (!conditional) return maximum / count;
    const auto* best = best_conditional_interval();
    return best ? best->value / best->compatible_visits : -std::numeric_limits<double>::infinity();
}

const Interval* Values::best_conditional_interval() const {
    if (conditional_cache_count != count) {
        conditional_cache_count = count;
        conditional_best_index = -1;
        double best_value = -std::numeric_limits<double>::infinity();
        for (int i = 0; i < int(intervals.size()); ++i) {
            const auto& interval = intervals[i];
            if (interval.upper < interval.lower) continue;
            const double value = interval.value / interval.compatible_visits;
            if (conditional_best_index < 0 || value > best_value ||
                (value == best_value && interval.lower < intervals[conditional_best_index].lower)) {
                conditional_best_index = i;
                best_value = value;
            }
        }
    }
    return conditional_best_index < 0 ? nullptr : &intervals[conditional_best_index];
}

std::pair<TimeBound, TimeBound> Values::bounds(bool conditional) const {
    if (conditional) {
        const auto* best = best_conditional_interval();
        if (best) return {best->lower, best->upper};
    }
    return {best_lower, best_upper};
}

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
            intervals[i].value += reward;
            ++intervals[i].compatible_visits;
            candidate(lower, upper, intervals[i].value);
            return;
        }
        TimeBound lo = std::max(lower, current.lower), hi = std::min(upper, current.upper);
        Interval common{lo, hi, current.value + reward, current.compatible_visits + 1};
        candidate(lo, hi, common.value);
        std::vector<Interval> replacement;
        if (current.lower < lo || lower < lo)
            replacement.push_back({std::min(current.lower, lower), lo - .001,
                                   current.lower < lo ? current.value : reward,
                                   current.lower < lo ? current.compatible_visits : 1});
        replacement.push_back(common);
        if (current.upper > hi)
            replacement.push_back({hi + .001, current.upper, current.value, current.compatible_visits});
        intervals.erase(intervals.begin() + i);
        intervals.insert(intervals.begin() + i, replacement.begin(), replacement.end());
        if (current.upper > hi || upper <= hi) return;
        i += replacement.size(); lower = hi + .001;
    }
    intervals.push_back({lower, upper, reward}); candidate(lower, upper, reward);
}

} // namespace tp
