// 실행 ID에 휴리스틱을 연결하고 모델과 leaf 평가 요청을 각 구현으로 전달한다.
// CLI는 이 관리 파일을 main.cc에서 포함한다. 라이브러리 쪽은 이 파일을 별도로 컴파일해 링크한다.
#include "leaf_types.h"
#include "c_api.h"
#include "deadline_heuristics.h"
#include "search.h"
#include "../core/leaf_input.h"
#include "../diagnostics/paper_metrics.h"
#include "../legacy_heuristics/deadline_minus_slack.h"
#include "../online/leaf_replay.h"

#include <algorithm>
#include <cmath>
#include <deque>
#include <iterator>
#include <queue>
#include <set>
#include <sstream>
#include <stdexcept>
#include <tuple>

#include "01_ptrpg.cc"
#include "02_temporal_landmark.cc"
#include "03_optic.cc"
#include "04_sapa_min_slack.cc"
#include "05_lpg_time_threats.cc"
#include "06_til_relaxed.cc"
#include "07_sapa_maxspan.cc"
#include "08_sapa_sumduration.cc"
#include "09_sapa_goal_time_sum.cc"
#include "10_optic_length_control.cc"
#include "11_optic_length_x_sapa_slack.cc"
#include "12_optic_length_x_lpg_threats.cc"
#include "13_optic_length_x_til_relaxed.cc"
#include "14_til_relaxed_mod.cc"
#include "15_temporal_merge_and_shrink.cc"

namespace tp::heuristics {
namespace {
// 여기서는 leaf 입력을 변환해 평가하는 휴리스틱을 등록한다. PTRPG는 확률 모델에서 직접 평가한다.
const PaperFormula* find_paper_method(std::string_view name) {
    static const std::pair<std::string_view, PaperFormula> methods[] = {
        {"temporal_landmark", temporal_landmark::method()},
        {"optic", optic::method()},
        {"sapa_min_slack", sapa_min_slack::method()},
        {"lpg_time_threats", lpg_time_threats::method()},
        {"til_relaxed", til_relaxed::method()},
        {"sapa_maxspan", sapa_maxspan::method()},
        {"sapa_sumduration", sapa_sumduration::method()},
        {"variant:sapa_goal_time_sum", sapa_goal_time_sum::method()},
        {"variant:optic_length_control", optic_length_control::method()},
        {"variant:optic_length_x_sapa_slack", optic_length_x_sapa_slack::method()},
        {"variant:optic_length_x_lpg_threats", optic_length_x_lpg_threats::method()},
        {"variant:optic_length_x_til_relaxed", optic_length_x_til_relaxed::method()},
        {"til_relaxed_mod", til_relaxed_mod::method()},
        {"temporal_merge_and_shrink", temporal_merge_and_shrink::method()},
    };
    for (const auto& [id, method] : methods)
        if (name == id) return &method;
    return nullptr;
}

const PaperFormula* native_sapa_method(std::string_view name) {
    const auto* method = find_paper_method(name);
    return method && !method->second && std::holds_alternative<SapaCost>(method->first.source) ? method : nullptr;
}

// h가 leaf부터 목표까지 남은 시간인 휴리스틱만 root부터 흐른 시간을 더할 수 있다.
bool estimates_remaining_time(std::string_view name) {
    return name == "temporal_landmark" || name == "sapa_maxspan" || name == "temporal_merge_and_shrink";
}

void finish_arguments(std::istream& input) {
    std::string extra;
    if (!input || input >> extra) throw std::runtime_error("Invalid command arguments");
}
} // 익명 네임스페이스

std::unique_ptr<LeafEvaluator> make_evaluator(const Model& model, std::string_view name) {
    if (!std::isfinite(model.deadline) &&
        (name == "ptrpg" || name == "legacy:temporal_landmark" ||
         name == "legacy:sapa_min_slack" || name == "legacy:work_slack"))
        throw std::invalid_argument("Heuristic requires a finite deadline: " + std::string(name));
    // PTRPG는 별도 LeafEvaluator 객체 없이 탐색 코어의 직접 평가 경로를 사용한다.
    if (name == "ptrpg") return {};
    if (const auto* method = native_sapa_method(name)) return native_sapa_input(model, *method);
    if (name == "legacy:sapa_deadline_minus_slack")
        return native_sapa_input(model, historical::deadline_minus_slack(), historical::cost_from_slack);
    constexpr std::string_view prefix = "legacy:";
    if (name.substr(0, prefix.size()) == prefix)
        return make_legacy_evaluator(model, name.substr(prefix.size()));
    throw std::invalid_argument("Unknown reference evaluator. "
                                "Use legacy:<name> for a historical evaluator: " + std::string(name));
}

bool handle_command(void* handle, std::string_view command, std::istream& args,
                    std::istream& input, std::ostream& output) {
    auto& session = *static_cast<Session*>(handle);
    // leaf 어댑터가 사용할 모델과 평가 함수를 세션에 연결하는 명령을 처리한다.
    if (command == "LEAF_MODEL") {
        finish_arguments(args);
        write_leaf_model(session, output);
    } else if (command == "PDDL_REPLAY" || command == "PAPER_LEAF") {
        std::string name, option;
        args >> name;
        const bool include_elapsed = command == "PAPER_LEAF" && args && !(args >> std::ws).eof();
        if (include_elapsed && (!(args >> option) || option != "elapsed"))
            throw std::invalid_argument("Unknown PAPER_LEAF option: " + option);
        if (include_elapsed && !estimates_remaining_time(name))
            throw std::invalid_argument("Elapsed time can only be added to a remaining-time heuristic: " + name);
        if (!include_elapsed) args.clear();
        finish_arguments(args);
        const auto* method = find_paper_method(name);
        if (!method) throw std::invalid_argument("Unknown paper leaf heuristic: " + name);
        use_pddl_replay(session, name, *method, input, output, command == "PAPER_LEAF",
                        include_elapsed);
    } else if (command == "SAPA_PDDL") {
        std::string name;
        int count;
        if (!(args >> name >> count) || count < 0 || count > session.model.facts)
            throw std::invalid_argument("Invalid PDDL fact list for Sapa");
        Bits facts(session.model.words);
        for (int i = 0; i < count; ++i) {
            int fact;
            if (!(args >> fact) || fact < 0 || fact >= session.model.facts)
                throw std::invalid_argument("Invalid PDDL fact ID for Sapa");
            facts[fact / 64] |= uint64_t{1} << (fact % 64);
        }
        finish_arguments(args);
        const auto* method = native_sapa_method(name);
        if (!method) throw std::invalid_argument("Unknown Sapa RTPG metric");
        // 컴파일된 fact 가운데 어댑터가 지정한 PDDL fact만 Sapa 평가에 남긴다.
        session.evaluator = native_sapa_input(project_sapa_facts(session.model, facts), *method);
        output << "{\"heuristic\":\"" << name << "\"}" << std::endl;
    } else if (command == "HEURISTIC" || command == "EVALUATE" || command == "EVALUATE_SCORE") {
        std::string name;
        if (command == "HEURISTIC") args >> name;
        finish_arguments(args);
        const char* response;
        if (command == "HEURISTIC") response = tp_set_heuristic(handle, name.c_str());
        else if (command == "EVALUATE_SCORE") response = tp_evaluate_score(handle);
        else response = tp_evaluate(handle);
        if (!response) throw std::runtime_error(tp_error());
        output << response << std::endl;
    } else {
        return false;
    }
    return true;
}
} // 네임스페이스 tp::heuristics

namespace tp {
double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent,
                 Random& random, bool use_lower_bounds, Trace* trace,
                 const heuristics::LeafEvaluator* evaluator) {
    const heuristics::EvaluationContext context{model, state, stn, has_parent, random,
                                               use_lower_bounds, trace};
    return evaluator ? evaluator->evaluate(context) : heuristics::ptrpg(context);
}
} // 네임스페이스 tp
