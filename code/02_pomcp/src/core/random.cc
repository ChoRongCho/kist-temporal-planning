#include "pomcp/random.h"
#include <stdexcept>

namespace pomcp {
PythonRandom::PythonRandom(std::uint64_t seed) {
    state_[0] = 19650218U;
    for (std::uint32_t i = 1; i < 624; ++i)
        state_[i] = 1812433253U * (state_[i-1] ^ (state_[i-1] >> 30)) + i;
    const std::uint32_t key[] = {std::uint32_t(seed), std::uint32_t(seed >> 32)};
    const int length = key[1] ? 2 : 1;
    int i = 1, j = 0;
    for (int k = 624; k; --k) {
        state_[i] = (state_[i] ^ ((state_[i-1] ^ (state_[i-1] >> 30)) * 1664525U)) + key[j] + std::uint32_t(j);
        if (++i >= 624) { state_[0] = state_[623]; i = 1; }
        if (++j >= length) j = 0;
    }
    for (int k = 623; k; --k) {
        state_[i] = (state_[i] ^ ((state_[i-1] ^ (state_[i-1] >> 30)) * 1566083941U)) - std::uint32_t(i);
        if (++i >= 624) { state_[0] = state_[623]; i = 1; }
    }
    state_[0] = 0x80000000U;
}
std::uint32_t PythonRandom::next() {
    if (index_ >= 624) {
        for (int i = 0; i < 624; ++i) {
            const auto y = (state_[i] & 0x80000000U) | (state_[(i+1)%624] & 0x7fffffffU);
            state_[i] = state_[(i+397)%624] ^ (y >> 1) ^ ((y & 1) ? 0x9908b0dfU : 0U);
        }
        index_ = 0;
    }
    auto y = state_[index_++];
    y ^= y >> 11; y ^= (y << 7) & 0x9d2c5680U;
    y ^= (y << 15) & 0xefc60000U; y ^= y >> 18;
    return y;
}
double PythonRandom::uniform() {
    const auto a = next() >> 5, b = next() >> 6;
    return (a * 67108864.0 + b) / 9007199254740992.0;
}
std::size_t PythonRandom::below(std::size_t n) {
    if (!n) throw std::runtime_error("Empty random range");
    unsigned bits = 0;
    for (auto value = n; value; value >>= 1) ++bits;
    std::uint64_t value;
    do {
        if (bits <= 32) value = next() >> (32 - bits);
        else {
            const auto low = next();
            const auto high = next() >> (64 - bits);
            value = std::uint64_t(low) | (std::uint64_t(high) << 32);
        }
    } while (value >= n);
    return static_cast<std::size_t>(value);
}
} // namespace pomcp
