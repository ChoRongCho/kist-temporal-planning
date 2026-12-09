#pragma once

#include <iosfwd>
#include <string>
namespace tp { struct Session; }

namespace tp::heuristics {
void write_leaf_model(const Session& session, std::ostream& out);
void use_pddl_replay(Session& session, const std::string& name, std::istream& input, std::ostream& output, bool sampled=false);
}
