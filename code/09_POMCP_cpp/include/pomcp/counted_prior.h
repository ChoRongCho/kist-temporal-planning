#pragma once
#include "pomcp/temporal.h"

namespace pomcp {
// Model distribution, not a search policy. Conditions independent categorical
// assignments on declared population counts and observed initial-state support.
class CountedPrior {
public:
    CountedPrior(const TemporalDefinition&, const TemporalState&);
    double mass(const std::function<void()>& budget = {}) const;
    std::vector<int> sample(Random&, const std::function<void()>& budget = {}) const;
private:
    const TemporalDefinition& definition_;
    std::vector<std::vector<unsigned char>> support_;
    std::vector<std::vector<int>> clauses_;
    std::vector<int> offsets_, counts_;
    std::vector<double> suffix_;
    mutable std::map<std::vector<int>, double> memo_;
    double sum(std::size_t, const std::vector<int>&, const std::vector<int>&,
               const std::function<void()>&) const;
    std::vector<int> satisfied_after(std::size_t, std::size_t, std::vector<int>) const;
};
} // namespace pomcp
