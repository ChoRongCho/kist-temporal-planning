#include "pddl_replay.h"
#include "evaluators.h"
#include "search.h"

#include <algorithm>
#include <sstream>
#include <stdexcept>

namespace tp::heuristics {
namespace {
// The original deterministic planner evaluates the PDDL state reached by this branch.
class PddlReplay final : public LeafEvaluator {
public:
    PddlReplay(const std::string& name, std::istream& in, std::ostream& out)
        : trace_event(name + "_replay_end"), input(in), output(out) {}

    double evaluate(const EvaluationContext& context) const override {
        return paper_value(context).score;
    }

    PaperValue paper_value(const EvaluationContext& context) const override {
        const auto& stn = context.stn;
        std::vector<const PrefixEndpoint*> events;
        for (auto p = stn.prefix.get(); p; p = p->previous.get()) events.push_back(p);
        std::reverse(events.begin(), events.end());
        output << "{\"pddl_prefix\":[";
        for (std::size_t i = 0; i < events.size(); ++i) {
            if (i) output << ',';
            const ExactTime seconds = stn.exact_time(events[i]->vertex) / context.model.stn_scale;
            output << '[' << events[i]->action << ",\"" << seconds << "\"]";
        }
        output << "]}" << std::endl;
        std::string line;
        if (!std::getline(input, line))
            throw std::runtime_error("PDDL reference replay disconnected before returning h");
        double h = INF;
        if (line != "PDDL_H dead_end") {
            std::istringstream response(line);
            std::string command, extra;
            if (!(response >> command >> h) || command != "PDDL_H" || !std::isfinite(h) ||
                    h < 0 || (response >> extra))
                throw std::runtime_error("Expected PDDL_H followed by a nonnegative cost or dead_end");
        }
        const double score = 1.0 / (1.0 + h);
        if (context.trace) context.trace->emit(trace_event.c_str(), [&](std::ostream& out) {
            out << ",\"raw_h\":"; trace_number(out, h);
            out << ",\"prefix_events\":" << events.size() << ",\"value\":"; trace_number(out, score);
        });
        return {h, score};
    }

private:
    std::string trace_event;
    std::istream& input;
    std::ostream& output;
};
}

void use_pddl_replay(Session& session, const std::string& name, std::istream& input, std::ostream& output) {
    if (name != "optic" && name != "til_relaxed")
        throw std::invalid_argument("Unknown PDDL reference heuristic: " + name);
    if (session.execution_step != 0)
        throw std::invalid_argument("Select the PDDL reference heuristic when the session starts so the full prefix is available");
    for (const auto& action : session.model.actions)
        if (!action.probabilistic.empty())
            throw std::invalid_argument("Reference PDDL replay requires deterministic input");
    session.evaluator = std::make_unique<PddlReplay>(name, input, output);
    session.stn.record_prefix = true;
}
}
