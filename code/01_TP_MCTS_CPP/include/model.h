// Compiled deterministic model shared with Python's reference converter.
#pragma once

#include <cstdint>
#include <istream>
#include <limits>
#include <vector>

namespace tp {
inline constexpr double INF = std::numeric_limits<double>::infinity();
using Bits = std::vector<uint64_t>;

bool subset(const Bits& a, const Bits& b);
bool disjoint(const Bits& a, const Bits& b);

struct Action {
    int kind = 0, pair = -1, execution = -1;
    double duration = 0;
    Bits pos, neg, add, del, relevant_add;
};

struct Model {
    int facts = 0, words = 0;
    double deadline = 0, discount = .95;
    Bits initial_keys, initial, goals;
    std::vector<Action> actions;

    explicit Model(const char* data);
    bool terminal(const Bits& state) const;
    bool legal(const Bits& state, int id) const;
    Bits step(const Bits& state, int id) const;

private:
    Bits read_bits(std::istream& input) const;
};
} // namespace tp
