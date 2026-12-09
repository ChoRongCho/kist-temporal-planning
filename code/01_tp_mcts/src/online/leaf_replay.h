#pragma once

#include <iosfwd>
#include <string>
namespace tp { struct Session; }

namespace tp::heuristics {
struct PaperFormula;
void write_leaf_model(const Session& session, std::ostream& out);
void use_pddl_replay(Session& session, const std::string& name, const PaperFormula& formula,
                     std::istream& input, std::ostream& output, bool sampled);
}
