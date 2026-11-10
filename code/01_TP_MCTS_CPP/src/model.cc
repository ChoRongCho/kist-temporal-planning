#include "model.h"
#include <cstddef>
#include <sstream>
#include <stdexcept>
#include <string>

namespace tp {

bool subset(const Bits& a, const Bits& b) {
    for (size_t i = 0; i < a.size(); ++i) if (a[i] & ~b[i]) return false;
    return true;
}

bool disjoint(const Bits& a, const Bits& b) {
    for (size_t i = 0; i < a.size(); ++i) if (a[i] & b[i]) return false;
    return true;
}

Bits Model::read_bits(std::istream& input) const {
    int count;
    if (!(input >> count) || count < 0 || count > facts) throw std::runtime_error("Invalid fact count");
    Bits result(words, 0);
    for (int i = 0, id; i < count; ++i) {
        if (!(input >> id) || id < 0 || id >= facts) throw std::runtime_error("Invalid fact id");
        result[id / 64] |= uint64_t(1) << (id % 64);
    }
    return result;
}

Model::Model(const char* data) {
    std::istringstream input(data);
    std::string version;
    int count;
    if (!(input >> version >> facts >> count >> deadline >> discount) || version != "TPMCTS1"
        || facts <= 0 || facts > 1000000 || count <= 0 || count > 1000000 || deadline <= 0)
        throw std::runtime_error("Invalid native model header");
    words = (facts + 63) / 64;
    initial_keys = read_bits(input); initial = read_bits(input); goals = read_bits(input);
    actions.resize(count);
    for (auto& a : actions) {
        if (!(input >> a.kind >> a.pair >> a.duration >> a.execution)
            || (a.kind != 1 && a.kind != 2) || a.pair < 0 || a.pair >= count
            || a.execution < 0 || a.execution >= facts || a.duration <= 0)
            throw std::runtime_error("Invalid durative action header");
        a.pos = read_bits(input); a.neg = read_bits(input);
        a.add = read_bits(input); a.del = read_bits(input); a.relevant_add = read_bits(input);
    }
    std::string extra;
    if (input >> extra) throw std::runtime_error("Trailing native model data");
}

bool Model::terminal(const Bits& state) const { return subset(goals, state); }

bool Model::legal(const Bits& state, int id) const {
    const auto& a = actions[id];
    if (!subset(a.pos, state) || !disjoint(a.neg, state)) return false;
    if (a.kind == 2) return true;
    const auto& end = actions[a.pair];
    return !(subset(a.relevant_add, state) && subset(end.add, state) && disjoint(end.del, state));
}

Bits Model::step(const Bits& state, int id) const {
    Bits result(words);
    const auto& a = actions[id];
    for (int i = 0; i < words; ++i) result[i] = (state[i] | a.add[i]) & ~a.del[i];
    return result;
}

} // namespace tp
