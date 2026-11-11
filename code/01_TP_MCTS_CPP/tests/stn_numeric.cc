// Differential arithmetic properties of upstream fractions.Fraction/DeltaSTN.
#include "stn.h"
#include <cmath>
#include <iostream>
#include <stdexcept>
namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
}
int main() {
    try {
        using tp::ExactTime;
        using tp::ExactInteger;
        ExactTime seventh = ExactTime(1) / 7;
        tp::STN fraction(seventh);
        require(fraction.exact_upper(1) == seventh, "Fraction 1/7 lost");
        fraction.add(0, 1, -seventh);
        require(fraction.exact_time(1) == seventh, "Exact rational lower bound changed");
        require(fraction.upper(1) == 1, "Source .numerator getter changed");
        ExactInteger huge = 1;
        for (int i = 0; i < 1000; ++i) huge *= 10;
        tp::STN unbounded_precision{ExactTime(huge)};
        require(unbounded_precision.exact_upper(1) == ExactTime(huge), "Arbitrary precision limited");
        ExactTime tiny = ExactTime(1) / huge;
        fraction.add(1, 0, seventh - tiny);
        require(!fraction.consistent, "Real rational violation was relaxed");
        tp::STN decimal(10);
        decimal.fix(1, .1234567);
        require(decimal.consistent && decimal.exact_time(1) == ExactTime(.1234567), "Fraction(float) changed");
        tp::STN adapter(10000, 1, 1000);
        adapter.fix(1, .1234567);
        require(adapter.consistent && adapter.exact_time(1) == ExactTime(.1234567) * 1000, "Sub-millisecond adapter time rejected or rounded");
        tp::STN source_floor(10);
        source_floor.fix(1, .001);
        require(source_floor.exact_time(1) == 0, "Upstream math.modf rule changed");
        tp::STN duplicate(10);
        duplicate.add(1, 0, 5);
        require(duplicate.exact_upper(1) == 10, "Source DiGraph duplicate overwrite changed");
        tp::STN negative(10);
        negative.add(0, 1, -11);
        require(!negative.consistent, "Negative cycle accepted");
        // A graph supplied directly to DeltaSTN/NetworkX, without duplicate
        // edges (the source DiGraph deliberately keeps oldest duplicates).
        negative.adjacency[0] = {{1, ExactTime(-11)}};
        negative.adjacency[1] = {{0, ExactTime(10)}};
        bool source_error = false;
        try { negative.exact_upper(1); }
        catch (const std::runtime_error& e) { source_error = std::string(e.what()) == "Negative cycle detected."; }
        require(source_error, "NetworkX negative-cycle outcome changed");
        require(ExactTime(.1) == ExactTime(3602879701896397LL) / ExactInteger("36028797018963968"), "Python Fraction(0.1) differs");
        tp::TimeBound exact_tenth(ExactTime(1) / 10), float_tenth(.1);
        require(exact_tenth < float_tenth && !(exact_tenth == float_tenth), "Fraction/float comparison changed");
        require((exact_tenth + .001).is_float(), "Fraction + float must return float");
        require(tp::TimeBound(ExactTime(huge)) < tp::TimeBound(tp::INF), "Unbounded integer/float comparison changed");
        std::cout << "Fraction/DeltaSTN source arithmetic regression passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
