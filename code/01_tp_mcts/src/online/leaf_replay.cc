// 탐색 경로를 leaf 평가 어댑터에 보내고, 반환된 raw cost를 휴리스틱 score로 바꾼다.
#include "leaf_replay.h"
#include "../core/leaf_input.h"
#include "search.h"

#include <algorithm>
#include <iomanip>
#include <optional>
#include <sstream>
#include <stdexcept>

namespace tp::heuristics {
namespace {
// leaf 입력을 C++ 휴리스틱에 맞춰 변환하거나 저자 PDDL 계획기와 대조할 때 사용하는 연결부다.
class PddlReplay final : public LeafEvaluator {
public:
    PddlReplay(const std::string& name, PaperFormula formula, std::istream& in, std::ostream& out,
               bool scenario, bool uncertain, const STN* root)
        : sampled(scenario), uncertain(uncertain), root_stn(root), trace_event(name + "_replay_end"),
          formula(formula), input(in), output(out) {}

    double evaluate(const EvaluationContext& context) const override {
        return paper_value(context).score;
    }

    PaperValue paper_value(const EvaluationContext& context) const override {
        const auto& stn = context.stn;
        std::vector<const PrefixEndpoint*> events;
        for (auto p = stn.prefix.get(); p; p = p->previous.get()) events.push_back(p);
        // 실행 경로는 최신 endpoint부터 연결되어 있어 실제 발생 순서로 바꾼다.
        std::reverse(events.begin(), events.end());
        output << "{\"pddl_prefix\":[";
        // 지나온 경로의 outcome은 해당 가지에서 실제로 뽑은 값이다.
        // leaf 이후의 모델을 뽑을 때는 별도의 난수 스트림을 쓴다.
        for (std::size_t i = 0; i < events.size(); ++i) {
            if (i) output << ',';
            const ExactTime seconds = stn.exact_time(events[i]->vertex) / context.model.stn_scale;
            output << '[' << events[i]->action << ",\"" << seconds << '"';
            if (sampled) {
                output << ",[";
                for (size_t g = 0; g < events[i]->realized.size(); ++g) {
                    if (g) output << ',';
                    const auto [row, outcome] = events[i]->realized[g];
                    output << '[' << row << ',' << outcome << ']';
                }
                output << ']';
            }
            output << ']';
        }
        output << ']';
        std::optional<uint64_t> scenario_seed;
        if (sampled) {
            output << ",\"state\":"; trace_bits(output, context.state, context.model.facts);
            output << ",\"now\":\"" << stn.exact_time(events.empty()?0:events.back()->vertex)/context.model.stn_scale
                   << "\",\"pending\":[";
            for (size_t i=0; i<stn.pending.size(); ++i) {
                if (i) output << ',';
                const auto& p = stn.pending[i];
                output << '[' << p.action << ",\"" << stn.exact_time(p.end)/context.model.stn_scale << "\"]";
            }
            output << "],\"scenario_seed\":";
            if (uncertain) {
                const uint64_t high = context.random.leaf.next();
                scenario_seed = (high << 32) | context.random.leaf.next();
                output << *scenario_seed;
            } else output << "null";
        }
        output << '}' << std::endl;
        std::string line;
        if (!std::getline(input, line))
            throw std::runtime_error("PDDL reference replay disconnected before returning h");
        // 어댑터는 최종 응답 전에 등록된 구성 요소의 raw cost를 요청할 수 있다.
        while (line.compare(0, 10, "LEAF_COST ") == 0) {
            std::istringstream task(line.substr(10));
            std::string name; task >> name;
            std::ostringstream raw;
            const PaperComponent* component = nullptr;
            if (name == formula.first.name) component = &formula.first;
            else if (formula.second && name == formula.second->name) component = &*formula.second;
            if (!component) throw std::runtime_error("Leaf cost requested for an unselected component: " + name);
            read_leaf_cost(*component, task, raw);
            output << "{\"leaf_cost\":\"" << raw.str() << "\"}" << std::endl;
            if (!std::getline(input, line)) throw std::runtime_error("Incomplete leaf evaluation");
        }
        const auto raw_cost = [](const std::string& value) {
            if (value == "dead_end") return INF;
            std::size_t used = 0;
            const double cost = std::stod(value, &used);
            if (used != value.size() || !std::isfinite(cost) || cost < 0)
                throw std::runtime_error("Expected a nonnegative paper cost or dead_end");
            return cost;
        };
        std::istringstream response(line);
        std::string command, value;
        response >> command;
        std::optional<double> scalar;
        if (command == "PDDL_H" && response >> value) {
            // 결정론적 재생이나 기존 클라이언트는 PDDL_H로 비용 하나를 반환한다.
            scalar = raw_cost(value);
        } else if (command != "PDDL_COMPONENTS" || !sampled) {
            throw std::runtime_error("Incomplete PDDL leaf response");
        }
        std::vector<std::pair<std::string, double>> components;
        std::string name;
        while (response >> name) {
            if (!sampled || name.find_first_not_of("abcdefghijklmnopqrstuvwxyz_:") != std::string::npos ||
                !(response >> value)) throw std::runtime_error("Invalid paper component");
            components.emplace_back(name, raw_cost(value));
        }
        double h;
        if (scalar) {
            h = *scalar;
        } else {
            const bool paired = formula.second.has_value();
            if (components.size() != (paired ? 2u : 1u) ||
                components[0].first != formula.first.name ||
                (paired && components[1].first != formula.second->name))
                throw std::runtime_error("Unexpected components for the selected paper heuristic");
            h = paired ? formula.combine(components[0].second, components[1].second) : components[0].second;
        }
        // 남은 시간 h에 root부터 leaf까지 흐른 model time을 더해, 기다린 시간도 비용으로 센다.
        double elapsed = 0;
        if (root_stn) {
            elapsed = ExactTime((prefix_time(stn) - prefix_time(*root_stn)) / context.model.stn_scale)
                          .convert_to<double>();
            h += elapsed;
        }
        // 단일 비용 또는 결합한 비용을 트리에 반환할 score로 변환한다.
        const double score = formula.score(h);
        if (context.trace) context.trace->emit(trace_event.c_str(), [&](std::ostream& out) {
            out << ",\"raw_h\":"; trace_number(out, h);
            if (root_stn) { out << ",\"elapsed\":"; trace_number(out, elapsed); }
            out << ",\"prefix_events\":" << events.size() << ",\"value\":"; trace_number(out, score);
            out << ",\"heuristic_backend\":\"" << (sampled ? "cpp_leaf" : "author_pddl_replay") << '"';
            if (sampled) {
                out << ",\"scenario_seed\":";
                if (scenario_seed) out << *scenario_seed; else out << "null";
                out << ",\"components\":{";
                for (std::size_t i=0; i<components.size(); ++i) {
                    if (i) out << ',';
                    out << '"' << components[i].first << "\":";
                    trace_number(out, components[i].second);
                }
                out << '}';
            }
        });
        return {h, score};
    }

private:
    // 경로의 마지막 endpoint가 실행되는 가장 이른 시각이다. leaf의 now와 같은 기준을 쓴다.
    static ExactTime prefix_time(const STN& stn) {
        return stn.prefix ? stn.exact_time(stn.prefix->vertex) : ExactTime(0);
    }

    bool sampled, uncertain;
    // 설정된 경우 세션의 STN을 가리킨다. 탐색 중에는 이 STN이 root다.
    const STN* root_stn;
    std::string trace_event;
    PaperFormula formula;
    std::istream& input;
    std::ostream& output;
};
}

// 컴파일한 입력 모델을 한 번 보낸다. 이후 leaf 요청은 여기서 전달한 action과 fact ID를 참조한다.
void write_leaf_model(const Session& session, std::ostream& out) {
    const auto& m = session.model;
    const auto bits = [&](const Bits& values) {trace_bits(out, values, m.facts);};
    out << std::setprecision(17) << "{\"n\":" << m.facts << ",\"initial\":"; bits(m.initial);
    out << ",\"goals\":"; bits(m.goals);
    out << ",\"deadline\":";
    if (m.bounded_horizon) out << '"' << m.stn_deadline/m.stn_scale << '"';
    else out << "null";
    out << ",\"gap\":\"" << m.stn_gap/m.stn_scale << "\",\"timed\":[";
    for (size_t i=0; i<m.initial_starts.size(); ++i) {
        if (i) out << ',';
        out << m.initial_starts[i];
    }
    out << "],\"actions\":[";
    for (size_t i=0; i<m.actions.size(); ++i) {
        if (i) out << ',';
        const auto& a = m.actions[i];
        out << '[' << a.kind << ',' << a.pair << ',' << a.execution << ",\""
            << a.stn_duration/m.stn_scale << "\",\"" << a.stn_duration_upper/m.stn_scale
            << "\"," << int(a.automatic) << ',';
        bits(a.pos); out << ','; bits(a.neg); out << ','; bits(a.add); out << ','; bits(a.del);
        out << ",[";
        for (size_t g=0; g<a.probabilistic.size(); ++g) {
            if (g) out << ',';
            out << '[';
            const auto& cases = a.probabilistic[g].cases;
            for (size_t c=0; c<cases.size(); ++c) {
                if (c) out << ',';
                const auto& row = cases[c];
                out << '['; bits(row.pos); out << ','; bits(row.neg); out << ",[";
                for (size_t j=0; j<row.outcomes.size(); ++j) {
                    if (j) out << ',';
                    const auto& o = row.outcomes[j];
                    out << '[' << o.probability << ','; bits(o.add); out << ','; bits(o.del); out << ']';
                }
                out << "]]";
            }
            out << ']';
        }
        out << "]]";
    }
    out << "]}" << std::endl;
}

void use_pddl_replay(Session& session, const std::string& name, const PaperFormula& formula,
                     std::istream& input, std::ostream& output, bool sampled, bool include_elapsed) {
    if (!sampled && name != "optic" && name != "til_relaxed" && name != "til_relaxed_mod")
        throw std::invalid_argument("Unknown PDDL reference heuristic: " + name);
    if (session.execution_step != 0)
        throw std::invalid_argument("Select the PDDL reference heuristic when the session starts so the full prefix is available");
    for (const auto& action : session.model.actions)
        if (!sampled && !action.probabilistic.empty())
            throw std::invalid_argument("Reference PDDL replay requires deterministic input");
    session.evaluator = std::make_unique<PddlReplay>(name, formula, input, output, sampled, [&] {
        for (const auto& a : session.model.actions)
            for (const auto& group : a.probabilistic)
                for (const auto& row : group.cases)
                    if (std::count_if(row.outcomes.begin(), row.outcomes.end(),
                        [](const auto& outcome) {return outcome.probability > 0;}) > 1) return true;
        return false;
    }(), include_elapsed ? &session.stn : nullptr);
    session.stn.record_outcomes = sampled;
    session.stn.record_prefix = true;
    const auto component_json = [&](const PaperComponent& part) {
        output << "{\"name\":\"" << part.name << "\"}";
    };
    output << "{\"heuristic\":\"" << name << "\",\"components\":[";
    component_json(formula.first);
    if (formula.second) {
        output << ',';
        component_json(*formula.second);
    }
    output << ']';
    if (include_elapsed) output << ",\"include_elapsed\":true";
    output << '}' << std::endl;
}
}
