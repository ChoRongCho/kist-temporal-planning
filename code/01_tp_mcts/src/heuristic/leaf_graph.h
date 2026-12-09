#pragma once
#include <iosfwd>
#include <string_view>

namespace tp::heuristics {
// The caller provides the grounded, determinized events and the current leaf.
void evaluate_leaf_graph(std::string_view metric, std::istream& input, std::ostream& output);
}
