#pragma once
#include "pomcp/tree.h"
#include <iosfwd>

namespace pomcp {
void write_json_string(std::ostream&, const std::string&);
void write_snapshot(std::ostream&, const Agent&);
int serve(std::istream&, std::ostream&);
} // namespace pomcp
