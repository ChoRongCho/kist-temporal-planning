// Reference-compiled Boolean model, including conditional outcome distributions.
#pragma once

#include <cstdint>
#include <istream>
#include <limits>
#include <vector>
#include <utility>
#include "random.h"
#include "exact_time.h"

namespace tp {
class Trace;
inline constexpr double INF = std::numeric_limits<double>::infinity();
using Bits = std::vector<uint64_t>;

bool subset(const Bits& a, const Bits& b);
bool disjoint(const Bits& a, const Bits& b);

using OutcomeChoices = std::vector<std::pair<int, int>>;
struct Outcome { double probability=0; Bits add,del; };
struct ProbabilityCase { Bits pos,neg; std::vector<Outcome> outcomes; };
struct ProbabilityEffect { Bits affected; std::vector<ProbabilityCase> cases; };
struct Action {
    int kind = 0, pair = -1, execution = -1;
    double duration = 0;
    ExactTime stn_duration = 0, stn_duration_upper = 0;
    Bits pos, neg, add, del, relevant_add;
    std::vector<ProbabilityEffect> probabilistic;
    // YAML input normalization only: deterministic equipment/timer starts
    // happen at the triggering endpoint, before the next controllable event.
    bool automatic = false, same_time_as_previous = false;
};

struct Model {
    int facts = 0, words = 0;
    double deadline = 0, discount = .95;
    double epsilon = 0;
    ExactTime stn_deadline = 0, stn_scale = 1, stn_gap = 0;
    std::vector<int> initial_starts;
    std::vector<int> automatic_starts;
    bool bounded_horizon = true;
    Bits initial_keys, initial, goals;
    std::vector<Action> actions;

    explicit Model(const char* data);
    bool terminal(const Bits& state) const;
    bool legal(const Bits& state, int id) const;
    Bits step(const Bits& state, int id, Random& random, Trace* trace=nullptr, const char* context="search",
              OutcomeChoices* realized=nullptr) const;
    void sample_effects(const Bits& state, int id, Random& random, Bits& add, Bits& del,
                        Trace* trace=nullptr, const char* context="search",
              OutcomeChoices* realized=nullptr) const;

private:
    Bits read_bits(std::istream& input) const;
};
} // namespace tp
