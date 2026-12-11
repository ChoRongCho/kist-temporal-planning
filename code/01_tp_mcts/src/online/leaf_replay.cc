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
// The original deterministic planner evaluates the PDDL state reached by this branch.
class PddlReplay final : public LeafEvaluator {
public:
    PddlReplay(const std::string& name, PaperFormula formula, std::istream& in, std::ostream& out,
               bool scenario, bool uncertain)
        : sampled(scenario), uncertain(uncertain), trace_event(name + "_replay_end"),
          formula(formula), input(in), output(out) {}

    double evaluate(const EvaluationContext& context) const override {
        return paper_value(context).score;
    }

    PaperValue paper_value(const EvaluationContext& context) const override {
        const auto& stn = context.stn;
        std::vector<const PrefixEndpoint*> events;
        for (auto p = stn.prefix.get(); p; p = p->previous.get()) events.push_back(p);
        std::reverse(events.begin(), events.end());
        output << "{\"pddl_prefix\":[";
        // Past outcomes are conditioned on the visited branch. A separate
        // seeded stream selects the future model for this particular leaf.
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
            // Direct deterministic replay and clients using the original scalar protocol.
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
        const double score = formula.score(h);
        if (context.trace) context.trace->emit(trace_event.c_str(), [&](std::ostream& out) {
            out << ",\"raw_h\":"; trace_number(out, h);
            out << ",\"prefix_events\":" << events.size() << ",\"value\":"; trace_number(out, score);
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
    bool sampled, uncertain;
    std::string trace_event;
    PaperFormula formula;
    std::istream& input;
    std::ostream& output;
};
}

// Transfer the compiled input once. Future leaves refer to these action and fact IDs.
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
                     std::istream& input, std::ostream& output, bool sampled) {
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
    }());
    session.stn.record_outcomes = sampled;
    session.stn.record_prefix = true;
    const auto component_json = [&](const PaperComponent& part) {
        output << "{\"name\":\"" << part.name << '"';
        if (const auto* planner = std::get_if<ReferencePlanner>(&part.source)) {
            output << ",\"binary\":\"" << planner->executable << '"';
            if (!planner->subplanner.empty()) output << ",\"subplanner\":\"" << planner->subplanner << '"';
        }
        output << '}';
    };
    output << "{\"heuristic\":\"" << name << "\",\"components\":[";
    component_json(formula.first);
    if (formula.second) {
        output << ',';
        component_json(*formula.second);
    }
    output << "]}" << std::endl;
}
}
