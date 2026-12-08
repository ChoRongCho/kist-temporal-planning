#pragma once

#include <iosfwd>
#include <string_view>

namespace tp::heuristics {
int run_paper_metric(std::string_view name, std::istream& input, std::ostream& output);
}
