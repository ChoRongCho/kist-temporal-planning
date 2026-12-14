// 표준 입출력으로 논문 지표를 계산하는 진단 명령의 진입점을 선언한다.
#pragma once

#include <iosfwd>
#include <string_view>

namespace tp::heuristics {
int run_paper_metric(std::string_view name, std::istream& input, std::ostream& output);
}
