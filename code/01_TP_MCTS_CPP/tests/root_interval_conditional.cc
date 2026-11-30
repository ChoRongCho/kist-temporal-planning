#include "values.h"

#include <stdexcept>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
}

int main() {
    tp::Values values;
    values.update(6, true, 0, 10);
    values.update(6, true, 0, 5);
    values.update(9, true, 20, 30);
    require(values.value(true) == 4 && values.bounds(false).first == 0,
            "Root-interval must use the largest sum and total visits");
    require(values.value(true, true) == 9 && values.bounds(true).first == 20,
            "Conditional root-interval must maximize the average at each time");
    for (const auto& interval : values.intervals) {
        if (interval.lower <= 5 && interval.upper >= 5)
            require(interval.compatible_visits == 2, "Overlapping intervals must add their visits");
        if (interval.lower <= 10 && interval.upper >= 10)
            require(interval.compatible_visits == 1, "Non-overlapping portions must retain their visits");
    }

    values.update(0, true, 20, 30);
    require(values.value(true, true) == 6 && values.bounds(true).first == 0,
            "A zero return must lower the interval average and invalidate its cached rank");

    tp::Values tied;
    tied.update(10, true, 30, 40);
    tied.update(10, true, 10, 20);
    require(tied.value(true) == 5 && tied.value(true, true) == 10 && tied.bounds(true).first == 10,
            "Tied conditional averages must select the earliest supported time");
}
