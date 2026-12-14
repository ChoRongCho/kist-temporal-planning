// 과거 실험용 Sapa slack 비용 변환과 실행 ID를 선언한다.
#pragma once
#include "../heuristic/leaf_types.h"

namespace tp::heuristics::historical {
PaperFormula deadline_minus_slack();
ExactTime cost_from_slack(const ExactTime& deadline, const ExactTime& slack);
}
