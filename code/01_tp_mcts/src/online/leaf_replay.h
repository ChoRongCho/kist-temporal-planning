// 컴파일된 모델을 내보내고 실행 경로를 사용하는 leaf 평가기를 세션에 설치한다.
#pragma once

#include <iosfwd>
#include <string>
namespace tp { struct Session; }

namespace tp::heuristics {
struct PaperFormula;
void write_leaf_model(const Session& session, std::ostream& out);
void use_pddl_replay(Session& session, const std::string& name, const PaperFormula& formula,
                     std::istream& input, std::ostream& output, bool sampled, bool include_elapsed = false);
}
