// 실제 탐색 모델에서 Sapa 평가에 필요한 fact와 예약된 효과, 목표 deadline을 구성한다.
#include "leaf_input.h"
#include "stn.h"
#include "trace.h"

#include <algorithm>
#include <stdexcept>

namespace tp::heuristics {
namespace {
// 선택한 Sapa 비용 함수에 넘길 결정론적 모델을 준비한다.
// 함수가 돌려준 값은 이 파일에서 초 단위로 바꾼다.
class NativeSapaInput final : public LeafEvaluator {
public:
    NativeSapaInput(const Model& model, const PaperFormula& method,
                    ExactTime (*adjust_cost)(const ExactTime&, const ExactTime&))
        : name(method.first.name), evaluate_cost(std::get<SapaCost>(method.first.source)),
          score_from_cost(method.score), adjust_cost(adjust_cost), goals(model.goals) {
        if (!model.automatic_starts.empty()) unsupported("automatic processes");
        deadline_end.resize(model.actions.size(), Bits(model.words));
        std::vector<bool> deadline_endpoint(model.actions.size());
        for (const int start_id : model.initial_starts) {
            const auto& start = model.actions[start_id];
            const auto& end = model.actions[start.pair];
            Bits execution(model.words);
            execution[end.execution / 64] = uint64_t{1} << (end.execution % 64);
            const Bits empty(model.words);
            if (start.add != execution || start.del != empty || !start.probabilistic.empty() ||
                end.add != empty || end.del != execution || end.neg != empty ||
                !end.probabilistic.empty() || start.stn_duration != start.stn_duration_upper)
                unsupported("timed effects or non-propositional goal deadlines");
            deadline_end[start.pair] = end.pos;
            deadline_end[start.pair][end.execution / 64] &= ~execution[end.execution / 64];
            deadline_endpoint[start_id] = deadline_endpoint[start.pair] = true;
            latest_deadline = std::max(latest_deadline, start.stn_duration);
        }
        if (model.bounded_horizon) latest_deadline = std::max(latest_deadline, model.stn_deadline);
        if (uses_slack() && !model.bounded_horizon && model.initial_starts.empty())
            unsupported("a finite goal deadline is required for Min-Slack");
        delayed.resize(model.actions.size(), Bits(model.words));
        const Bits empty(model.words);
        for (int id = 0; id < static_cast<int>(model.actions.size()); ++id) {
            if (deadline_endpoint[id]) continue;
            const auto& action = model.actions[id];
            if (action.kind == 3 || action.automatic || action.same_time_as_previous ||
                action.neg != empty || !action.probabilistic.empty())
                unsupported("negative guards, snap ordering, or outcome distributions");
        }
        for (int id = 0; id < static_cast<int>(model.actions.size()); ++id) {
            const auto& action = model.actions[id];
            if (deadline_endpoint[id] || action.kind == 2) continue;
            SapaAction relaxed{action.pos, action.add, empty, 0};
            if (action.kind == 1) {
                const auto& end = model.actions[action.pair];
                Bits execution(model.words);
                execution[action.execution / 64] |= uint64_t{1} << (action.execution % 64);
                if (end.pos != execution || action.stn_duration != action.stn_duration_upper)
                    unsupported("end guards or flexible duration");
                relaxed.delayed = end.add;
                relaxed.delay = action.stn_duration;
                relaxed.immediate[action.execution / 64] &= ~execution[action.execution / 64];
                delayed[action.pair] = end.add;
            }
            actions.push_back(std::move(relaxed));
        }
    }

    double evaluate(const EvaluationContext& context) const override {
        return paper_value(context).score;
    }

    PaperValue paper_value(const EvaluationContext& context) const override {
        const auto& model = context.model;
        const auto& stn = context.stn;
        const ExactTime now = stn.exact_time(1);
        const auto raw_cost = cost(context, now);
        const auto seconds = [&](const ExactTime& value) {
            return ExactTime(value / model.stn_scale).convert_to<double>();
        };
        const double h = raw_cost ? seconds(adjust_cost ? adjust_cost(latest_deadline, *raw_cost) : *raw_cost) : INF;
        const double score = score_from_cost(h);
        if (context.trace) context.trace->emit("sapa_heuristic_end", [&](std::ostream& out) {
            out << ",\"heuristic\":\"" << name << "\",\"raw_cost_seconds\":";
            trace_number(out, h);
            if (uses_slack()) {
                out << ",\"raw_slack_seconds\":";
                trace_number(out, raw_cost ? seconds(*raw_cost) : -INF);
            }
            out << ",\"value\":";
            trace_number(out, score);
        });
        return {raw_cost ? seconds(*raw_cost) : (uses_slack() ? -INF : INF), score};
    }

private:
    bool uses_slack() const {
        return name == "sapa_min_slack" || name == "legacy:sapa_deadline_minus_slack";
    }

    static void unsupported(const char* reason) {
        throw std::invalid_argument(std::string("Sapa RTPG input outside the supported paper model: ") + reason);
    }

    std::optional<ExactTime> cost(const EvaluationContext& context, const ExactTime& now) const {
        const auto& model = context.model;
        const auto& stn = context.stn;
        const auto bit_at = [](int fact) { return uint64_t{1} << (fact % 64); };
        Bits targets = goals;
        std::vector<std::optional<ExactTime>> due(model.facts);
        auto add_deadline = [&](const Bits& facts, const ExactTime& deadline) {
            for (int f = 0; f < model.facts; ++f) {
                if (!(facts[f / 64] & bit_at(f))) continue;
                targets[f / 64] |= bit_at(f);
                if (!due[f] || deadline < *due[f]) due[f] = deadline;
            }
        };
        if (model.bounded_horizon) add_deadline(goals, model.stn_deadline);
        for (const auto& pending : stn.pending)
            add_deadline(deadline_end[pending.action], stn.exact_time(pending.end));
        std::vector<std::pair<ExactTime, Bits>> pending_adds;
        for (const auto& pending : stn.pending)
            pending_adds.emplace_back(stn.exact_time(pending.end), delayed[pending.action]);
        return evaluate_cost({model.facts, context.state, targets, due, actions, pending_adds, now,
                              model.bounded_horizon ? std::optional<ExactTime>{model.stn_deadline}
                                                    : std::nullopt});
    }

    const std::string name;
    SapaCost evaluate_cost;
    double (*score_from_cost)(double);
    ExactTime (*adjust_cost)(const ExactTime&, const ExactTime&);
    const Bits goals;
    std::vector<SapaAction> actions;
    std::vector<Bits> delayed, deadline_end;
    ExactTime latest_deadline = 0;
};
}
std::unique_ptr<LeafEvaluator> native_sapa_input(const Model& model, const PaperFormula& method,
        ExactTime (*adjust_cost)(const ExactTime&, const ExactTime&)) {
    return std::make_unique<NativeSapaInput>(model, method, adjust_cost);
}

// Sapa 평가용 모델에 원본 PDDL fact를 남기고 시작과 종료를 연결하는 실행 표시를 복원한다.
Model project_sapa_facts(const Model& model, const Bits& pddl_facts) {
    Model physical = model;
    for (int w = 0; w < model.words; ++w) physical.goals[w] &= pddl_facts[w];
    for (auto& action : physical.actions) {
        for (int w = 0; w < model.words; ++w) {
            action.pos[w] &= pddl_facts[w];
            action.neg[w] &= pddl_facts[w];
            action.add[w] &= pddl_facts[w];
            action.del[w] &= pddl_facts[w];
        }
        // 시작에서 표시를 추가하고 종료에서 요구한 뒤 제거한다.
        if (action.kind == 2) {
            const auto bit = uint64_t{1} << (action.execution % 64);
            action.pos[action.execution / 64] |= bit;
            action.del[action.execution / 64] |= bit;
        } else if (action.kind == 1) {
            action.add[action.execution / 64] |= uint64_t{1} << (action.execution % 64);
        }
    }
    return physical;
}
} // 네임스페이스 tp::heuristics
