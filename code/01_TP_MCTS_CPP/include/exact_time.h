// Python Fraction's arbitrary-precision arithmetic, without a time grid.
#pragma once
#include <boost/multiprecision/cpp_int.hpp>
#include <string>
#include <cmath>

namespace tp {
using ExactTime = boost::multiprecision::cpp_rational;
using ExactInteger = boost::multiprecision::cpp_int;

inline ExactTime fraction_token(const std::string& value) {
    if (value.find('/') != std::string::npos || value.find_first_of(".eE") == std::string::npos)
        return ExactTime(value);
    // Legacy wire floats have the same meaning as Python Fraction(float).
    return ExactTime(std::stod(value));
}

// Python keeps Fraction/int bounds exact, but Fraction + float returns float.
// Preserve that distinction instead of forcing both through double.
class TimeBound {
    ExactTime exact_ = 0;
    double floating_ = 0;
    bool is_float_ = false;
public:
    TimeBound() = default;
    TimeBound(int value) : exact_(value) {}
    TimeBound(const ExactTime& value) : exact_(value) {}
    TimeBound(double value) : floating_(value), is_float_(true) {}
    double as_double() const { return is_float_ ? floating_ : exact_.convert_to<double>(); }
    ExactTime as_fraction() const { return is_float_ ? ExactTime(floating_) : exact_; }
    bool is_float() const { return is_float_; }
    friend bool operator<(const TimeBound& a, const TimeBound& b) {
        if (a.is_float_ && b.is_float_) return a.floating_ < b.floating_;
        if (a.is_float_ && !std::isfinite(a.floating_)) return a.floating_ < 0;
        if (b.is_float_ && !std::isfinite(b.floating_)) return b.floating_ > 0;
        return a.as_fraction() < b.as_fraction();
    }
    friend bool operator==(const TimeBound& a, const TimeBound& b) {
        if (a.is_float_ && b.is_float_) return a.floating_ == b.floating_;
        if ((a.is_float_ && !std::isfinite(a.floating_)) || (b.is_float_ && !std::isfinite(b.floating_))) return false;
        return a.as_fraction() == b.as_fraction();
    }
    friend bool operator>(const TimeBound& a,const TimeBound& b) { return b < a; }
    friend bool operator<=(const TimeBound& a,const TimeBound& b) { return a < b || a == b; }
    friend bool operator>=(const TimeBound& a,const TimeBound& b) { return b <= a; }
    friend TimeBound operator+(const TimeBound& a,double b) { return TimeBound(a.as_double()+b); }
    friend TimeBound operator-(const TimeBound& a,double b) { return TimeBound(a.as_double()-b); }
};
} // namespace tp
