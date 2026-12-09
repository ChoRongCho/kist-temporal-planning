#pragma once
#include "../heuristic/leaf_types.h"

namespace tp::heuristics::historical {
PaperFormula deadline_minus_slack();
ExactTime cost_from_slack(const ExactTime& deadline, const ExactTime& slack);
}
