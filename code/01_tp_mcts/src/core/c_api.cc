// C API를 통해 세션을 열고 다음 action을 선택·적용한다. 진단 응답에는 후보 통계와 상태를 담는다.
// 네이티브 세션의 C API, JSON 응답, 스레드별 오류 메시지를 관리한다.
#include "c_api.h"
#include "search.h"

#include <cmath>
#include <exception>
#include <iomanip>
#include <ostream>
#include <sstream>
#include <string>
#include <stdexcept>

namespace tp {
void number(std::ostream& out, double value) {
    if (std::isfinite(value)) out << std::setprecision(17) << value; else out << "null";
}
void number(std::ostream& out, const TimeBound& value) {
    if (!value.is_float() && denominator(value.as_fraction()) == 1)
        out << numerator(value.as_fraction());
    else number(out, value.as_double());
}
void bits(std::ostream& out, const Bits& state, int facts) {
    out << '['; bool first = true;
    for (int i = 0; i < facts; ++i) if (state[i / 64] & (uint64_t(1) << (i % 64))) {
        if (!first) out << ','; first = false; out << i;
    }
    out << ']';
}
// C API가 반환하는 문자열은 이 스레드의 버퍼에 보관된다.
// 호출자는 같은 버퍼를 갱신하는 다음 호출 전에 결과를 읽는다.
thread_local std::string output;
thread_local std::string error;
template<typename F> const char* respond(F operation) {
    try { std::ostringstream out; operation(out); output = out.str(); error.clear(); return output.c_str(); }
    catch (const std::exception& e) { error = e.what(); return nullptr; }
}
} // 네임스페이스 tp

extern "C" {
const char* tp_error() { return tp::error.c_str(); }
int tp_abi_version() { return 1; }
void* tp_create(const char* data) {
    try { auto* result = new tp::Session(data); tp::error.clear(); return result; }
    catch (const std::exception& e) { tp::error = e.what(); return nullptr; }
}
void tp_destroy(void* handle) { delete static_cast<tp::Session*>(handle); }
// 다음 action을 고르고, 요청 시 후보별 방문 수와 시간 구간도 반환한다.
const char* tp_decide(void* handle, int depth, double constant, int interval, int iterations, double seconds, int details) {
    return tp::respond([&](std::ostream& out) {
        auto& s = *static_cast<tp::Session*>(handle);
        auto decision = s.decide(depth, constant, interval, iterations, seconds);
        int chosen = decision.action, count = decision.iterations;
        double elapsed = decision.seconds;
        out << "{\"action\":" << chosen << ",\"iterations\":" << count << ",\"root_visits\":" << s.root->stats.count
            << ",\"decision_s\":"; tp::number(out, elapsed);
        out << ",\"state_nodes\":" << s.nodes << ",\"heuristic_evaluations\":" << s.evaluations;
        if (details) {
            out << ",\"actions\":["; bool first = true;
            for (const auto& a : s.root->actions) {
                if (!first) out << ','; first = false;
                out << "{\"id\":" << a->action << ",\"visits\":" << a->stats.count << ",\"value\":";
                if (a->stats.count) tp::number(out, a->stats.value(s.interval_mode, s.conditional_interval_mode)); else out << "null";
                const auto [lower, upper] = a->stats.bounds(s.conditional_interval_mode);
                out << ",\"lower\":"; if (a->stats.count && s.interval_mode) tp::number(out, lower); else out << "null";
                out << ",\"upper\":"; if (a->stats.count && s.interval_mode) tp::number(out, upper); else out << "null";
                if (s.conditional_interval_mode) {
                    const auto* best = a->stats.best_conditional_interval();
                    out << ",\"compatible_visits\":" << (best ? best->compatible_visits : 0);
                }
                out << ",\"outcome_states\":[";bool first_child=true;
                for(const auto& child:a->children){if(!first_child)out<<',';first_child=false;tp::bits(out,child->state,s.model.facts);}
                out << ']';
                out << '}';
            }
            out << ']';
        }
        out << '}';
    });
}
const char* tp_apply(void* handle, int action, int use_override, double override_time) {
    return tp::respond([&](std::ostream& out) {
        auto& s = *static_cast<tp::Session*>(handle);
        s.apply(action, use_override != 0, override_time);
        out << "{\"native_time\":"; tp::number(out, s.stn.time(s.previous));
        out << ",\"terminal\":" << (s.model.terminal(s.state) ? "true" : "false")
            << ",\"active\":" << s.stn.pending.size() << '}';
    });
}
// 상태 조회에 probe를 붙이면 후보를 STN으로 확인하고 결과 상태도 샘플링한다.
const char* tp_snapshot(void* handle, int probe) {
    return tp::respond([&](std::ostream& out) {
        auto& s = *static_cast<tp::Session*>(handle);
        out << "{\"state\":"; tp::bits(out, s.state, s.model.facts);
        out << ",\"terminal\":" << (s.model.terminal(s.state) ? "true" : "false") << ",\"active\":" << s.stn.pending.size()
            << ",\"end_time\":"; tp::number(out, s.stn.time(1));
        out << ",\"mdp_legal\":["; bool first = true;
        for (int id = 0; id < int(s.model.actions.size()); ++id) if (s.model.legal(s.state, id)) {
            if (!first) out << ','; first = false; out << id;
        }
        out << ']';
        if (probe) {
            auto root = s.node(s.state, 0, &s.stn, s.previous, false);
            out << ",\"candidates\":["; first = true;
            for (const auto& a : root->actions) {
                if (!first) out << ','; first = false;
                auto child = s.node(s.model.step(s.state, a->action,s.random), 1, &a->stn, a->event, true);
                auto bounds = a->stn.interval(a->event);
                out << "{\"id\":" << a->action << ",\"heuristic\":"; tp::number(out, s.estimate(*child));
                out << ",\"lower\":"; tp::number(out, bounds.first);
                out << ",\"upper\":"; tp::number(out, bounds.second); out << '}';
            }
            out << ']';
        }
        out << '}';
    });
}
const char* tp_set_heuristic(void* handle, const char* name) {
    return tp::respond([&](std::ostream& out) {
        auto& session = *static_cast<tp::Session*>(handle);
        const std::string choice(name);
        session.evaluator = tp::heuristics::make_evaluator(session.model, choice);
        out << "{\"heuristic\":\"" << choice << "\"}";
    });
}
static const char* evaluate(void* handle, bool score_only) {
    return tp::respond([&](std::ostream& out) {
        auto& s = *static_cast<tp::Session*>(handle);
        auto random = s.random; // 난수 상태 사본으로 진단해 다음 탐색의 난수열을 보존한다.
        tp::heuristics::EvaluationContext context{s.model, s.state, s.stn, s.execution_step != 0,
                                                   random, true, s.trace.compact_decision() ? &s.trace : nullptr};
        tp::heuristics::PaperValue value;
        if (score_only) {
            value = {tp::INF, tp::heuristic(s.model, s.state, s.stn, context.has_parent,
                                           random, true, context.trace, s.evaluator.get())};
        } else if (s.evaluator) value = s.evaluator->paper_value(context);
        else {
            const double raw = tp::heuristics::ptrpg(context);
            value = {raw, raw}; // PTRPG는 자체적으로 [0, 1] 범위의 score를 반환한다.
        }
        out << "{\"raw\":"; tp::number(out, value.raw);
        out << ",\"score\":"; tp::number(out, value.score); out << '}';
    });
}
const char* tp_evaluate(void* handle) { return evaluate(handle, false); }
// 선택한 휴리스틱이 MCTS에 전달하는 score를 요청하는 진입점이다.
const char* tp_evaluate_score(void* handle) { return evaluate(handle, true); }
const char* tp_configure(void* handle,unsigned long long seed,int k) {
    return tp::respond([&](std::ostream& out){
        auto& s=*static_cast<tp::Session*>(handle);
        s.random.seed(seed);s.k=k;out<<"{\"configured\":true}";
    });
}
} // C API 블록
