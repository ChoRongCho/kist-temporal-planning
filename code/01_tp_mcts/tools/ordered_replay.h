#pragma once

#include <cstdlib>
#include <fstream>
#include <list>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

// A temporal plan row supplies a start and a duration. Rows cannot encode the
// order in which the MDP committed coincident ends. Supply that order separately
// for replay, without changing a timestamp, a causal constraint or a heuristic.
template<class Event, class TimeSpec>
void orderReplayPrefix(std::list<Event>& plan, TimeSpec start, TimeSpec end)
{
    const char* path = std::getenv("TP_MCTS_REPLAY_ORDER");
    if (!path) return;
    std::ifstream input(path);
    if (!input) throw std::runtime_error("Missing TP-MCTS replay order file");
    std::vector<Event*> original;
    for (Event& event : plan) original.push_back(&event);

    auto first = plan.begin();
    std::string expected;
    while (std::getline(input, expected) && first != plan.end()) {
        auto candidate = first;
        for (; candidate != plan.end() && candidate->lpTimestamp == first->lpTimestamp; ++candidate) {
            std::ostringstream label;
            if (candidate->time_spec == start || candidate->time_spec == end) {
                label << *candidate->action << (candidate->time_spec == start ? " start" : " end");
            } else {
                label << "TIL " << candidate->divisionID;
            }
            if (label.str() == expected) break;
        }
        // A missing endpoint is diagnosed by the caller's timestamp/label check.
        if (candidate == plan.end() || candidate->lpTimestamp != first->lpTimestamp) break;
        if (candidate == first) ++first;
        else plan.splice(first, plan, candidate);
    }
    std::map<Event*, int> index;
    int i = 0;
    for (Event& event : plan) index[&event] = i++;
    for (Event& event : plan) {
        if (event.pairWithStep >= 0) event.pairWithStep = index.at(original.at(event.pairWithStep));
    }
}
