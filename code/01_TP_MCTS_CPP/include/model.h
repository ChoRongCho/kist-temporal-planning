// Reference-compiled Boolean model, including conditional outcome distributions.
#pragma once

#include <cstdint>
#include <istream>
#include <limits>
#include <vector>
#include "random.h"

namespace tp {
inline constexpr double INF = std::numeric_limits<double>::infinity();
using Bits = std::vector<uint64_t>;

bool subset(const Bits& a, const Bits& b);
bool disjoint(const Bits& a, const Bits& b);

struct Outcome { double probability=0; Bits add,del; };
struct ProbabilityCase { Bits pos,neg; std::vector<Outcome> outcomes; };
struct ProbabilityEffect { Bits affected; std::vector<ProbabilityCase> cases; };
struct Action {
    int kind = 0, pair = -1, execution = -1;
    double duration = 0;
    Bits pos, neg, add, del, relevant_add;
    std::vector<ProbabilityEffect> probabilistic;
};

struct Model {
    int facts = 0, words = 0;
    double deadline = 0, discount = .95;
    double epsilon = 0;
    std::vector<int> initial_starts;
    Bits initial_keys, initial, goals;
    std::vector<Action> actions;

    explicit Model(const char* data);
    bool terminal(const Bits& state) const;
    bool legal(const Bits& state, int id) const;
    Bits step(const Bits& state, int id, Random& random) const;
    void sample_effects(const Bits& state, int id, Random& random, Bits& add, Bits& del) const;

private:
    Bits read_bits(std::istream& input) const;
};
} // namespace tp
