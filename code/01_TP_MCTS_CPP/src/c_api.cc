// Native session API, JSON responses and thread-local error handling.
#include "c_api.h"
#include "search.h"
#include "temporal_landmark.h"
#include "deadline_heuristics.h"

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
thread_local std::string output;
thread_local std::string error;
template<typename F> const char* respond(F operation) {
    try { std::ostringstream out; operation(out); output = out.str(); error.clear(); return output.c_str(); }
    catch (const std::exception& e) { error = e.what(); return nullptr; }
}
} // namespace tp

extern "C" {
const char* tp_error() { return tp::error.c_str(); }
int tp_abi_version() { return 1; }
void* tp_create(const char* data) {
    try { auto* result = new tp::Session(data); tp::error.clear(); return result; }
    catch (const std::exception& e) { tp::error = e.what(); return nullptr; }
}
void tp_destroy(void* handle) { delete static_cast<tp::Session*>(handle); }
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
                if (a->stats.count) tp::number(out, a->stats.value(s.interval_mode)); else out << "null";
                out << ",\"lower\":"; if (a->stats.count && s.interval_mode) tp::number(out, a->stats.best_lower); else out << "null";
                out << ",\"upper\":"; if (a->stats.count && s.interval_mode) tp::number(out, a->stats.best_upper); else out << "null";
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
        if (choice == "ptrpg") session.evaluator.reset();
        else if (choice == "temporal_landmark")
            session.evaluator = std::make_unique<tp::heuristics::TemporalLandmarks>(session.model);
        else if (choice == "optic")
            session.evaluator = std::make_unique<tp::heuristics::OpticRelaxedPlan>(session.model);
        else if (choice == "sapa_min_slack" || choice == "lpg_time_threats" || choice == "til_relaxed") {
            using tp::heuristics::DeadlineMetric;
            DeadlineMetric metric = DeadlineMetric::TilRelaxed;
            if (choice == "sapa_min_slack") metric = DeadlineMetric::MinSlack;
            if (choice == "lpg_time_threats") metric = DeadlineMetric::TimeThreats;
            session.evaluator = std::make_unique<tp::heuristics::DeadlineHeuristic>(session.model, metric);
        } else throw std::runtime_error("Unknown heuristic: " + choice);
        out << "{\"heuristic\":\"" << choice << "\"}";
    });
}
const char* tp_configure(void* handle,unsigned long long seed,int k) {
    return tp::respond([&](std::ostream& out){
        auto& s=*static_cast<tp::Session*>(handle);
        s.random.seed(seed);s.k=k;out<<"{\"configured\":true}";
    });
}
} // extern C
