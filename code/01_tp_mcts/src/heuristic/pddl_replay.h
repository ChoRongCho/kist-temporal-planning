#pragma once

#include <iosfwd>
#include <string>
namespace tp { struct Session; }

namespace tp::heuristics {
void use_pddl_replay(Session& session, const std::string& name, std::istream& input, std::ostream& output);
}
