#pragma once
#include "pomcp/model.h"
#include <array>
#include <cstdint>

namespace pomcp {
// Integer seeds, random(), getrandbits/_randbelow compatible with CPython Random.
// Derived from the project's already verified TP-MCTS MT19937 implementation.
class PythonRandom final : public Random {
public:
    explicit PythonRandom(std::uint64_t seed = 0);
    std::uint32_t next();
    std::size_t below(std::size_t n) override;
    double uniform() override;
private:
    std::array<std::uint32_t, 624> state_{};
    int index_ = 624;
};
} // namespace pomcp
