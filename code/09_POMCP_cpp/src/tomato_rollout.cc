#include "pomcp/tomato_rollout.h"
#include <algorithm>
#include <sstream>
#include <stdexcept>

namespace pomcp {
namespace {
std::string fact(const std::string& head, const std::string& a = {}, const std::string& b = {}) {
    return "(" + head + (a.empty() ? "" : " " + a) + (b.empty() ? "" : " " + b) + ")";
}
std::string head(const std::string& name) { return name.substr(0, name.find(' ')); }

}
TomatoRollout::TomatoRollout(const TemporalModel& model) : model_(model) {
    const auto& d = model.definition();
    for (std::size_t i = 0; i < d.facts.size(); ++i) facts_[d.facts[i]] = int(i);
    for (std::size_t i = 0; i < d.numeric_names.size(); ++i) numbers_[d.numeric_names[i]] = int(i);
    for (std::size_t i = 0; i < d.actions.size(); ++i) action_ids_[d.actions[i].name] = int(i);
    for (int id : d.public_initial) {
        auto text = d.facts[id];
        std::istringstream in(text.substr(1, text.size()-2));
        std::string kind, object, extra;
        in >> kind >> object;
        if (!object.empty() && !(in >> extra)) objects_[kind].push_back(object);
    }
}
bool TomatoRollout::yes(const TemporalState& state, const std::string& name) const {
    auto it = facts_.find(name);
    return it != facts_.end() && state.known.at(it->second) == 1;
}
bool TomatoRollout::unknown(const TemporalState& state, const std::string& name) const {
    auto it = facts_.find(name);
    return it != facts_.end() && state.known.at(it->second) < 0;
}
double TomatoRollout::value(const TemporalState& state, const std::string& name) const {
    return state.numbers.at(numbers_.at(name));
}
Action TomatoRollout::choose_uncached(const StatePtr& ptr, const std::vector<Action>& available) const {
    if (available.empty()) throw std::runtime_error("No legal rollout action");
    const auto& s = dynamic_cast<const TemporalState&>(*ptr);
    if (s.status != "running") return available.front();
    const auto& d = model_.definition();
    auto contains = [&](const Action& a) { return std::find(available.begin(), available.end(), a) != available.end(); };
    auto start = [&](const std::string& name) -> Action {
        auto it = action_ids_.find(name);
        if (it == action_ids_.end()) return {};
        const auto command = "start:" + name;
        if (contains(command)) return command;
        return {};
    };
    auto objects = [&](const std::string& category) -> const std::vector<std::string>& {
        static const std::vector<std::string> empty;
        auto it = objects_.find(category);
        return it == objects_.end() ? empty : it->second;
    };
    const auto& locations = objects("location");
    const auto& tomatoes = objects("tomato");
    const auto& baskets = objects("basket");
    const auto& boxes = objects("box");
    const auto& stems = objects("stem");
    const auto& hives = objects("hive");
    // If the known opening window was missed, this goal can no longer be
    // achieved. Roll forward to the real terminal penalty instead of using
    // the rollout horizon to hide that failure. This does not remove actions
    // or alter the environment's failure time/reward.
    for (const auto& h : hives) if (!yes(s, fact("hive-serviced", h)) &&
            yes(s, fact("hive-closed", h)) && !yes(s, fact("hive-open-window", h))) {
        if (contains("__advance__")) return "__advance__";
    }
    std::string here, packing;
    for (const auto& l : locations) {
        if (yes(s, fact("at", l))) here = l;
        if (yes(s, fact("packing-station", l))) packing = l;
    }
    auto move = [&](const std::string& destination) -> Action {
        if (here.empty() || here == destination) return {};
        return start("navigate " + here + " " + destination);
    };
    if (!yes(s, fact("robot-idle"))) return "__advance__";

    // Empty the hand before travel; never use unobserved quality to decide.
    for (const auto& t : tomatoes) {
        if (yes(s, fact("holding-trash", t))) {
            auto a = start("discard_fallen_tomato " + t); if (!a.empty()) return a;
        }
        if (!yes(s, fact("holding-tomato", t))) continue;
        if (unknown(s, fact("fresh", t))) {
            auto a = start("scan_quality " + t + " " + here); if (!a.empty()) return a;
        }
        if (yes(s, fact("rotten", t))) {
            auto a = start("discard_tomato " + t); if (!a.empty()) return a;
        }
        for (const auto& b : baskets) {
            auto a = start("place_in_basket " + t + " " + b); if (!a.empty()) return a;
        }
        return "__advance__"; // A resource dead end is evaluated normally.
    }
    for (const auto& b : baskets) if (yes(s, fact("holding-basket", b))) {
        auto a = start("place_basket " + b + " " + here); if (!a.empty()) return a;
    }

    // Service known calendar windows while a hand is available.
    for (const auto& h : hives) {
        if (yes(s, fact("hive-serviced", h))) continue;
        for (const auto& l : locations) if (yes(s, fact("hive-at", h, l))) {
            if (yes(s, fact("hive-open", h)) && yes(s, fact("hive-close-window", h))) {
                auto a = move(l); if (!a.empty()) return a;
                a = start("close_hive " + h + " " + l); if (!a.empty()) return a;
            }
            if (yes(s, fact("hive-closed", h)) && yes(s, fact("hive-open-window", h))) {
                auto a = move(l); if (!a.empty()) return a;
                a = start("open_hive " + h + " " + l); if (!a.empty()) return a;
            }
        }
    }
    bool remaining_vine = false;
    for (const auto& t : tomatoes)
        if (yes(s, fact("on-vine", t)) && !yes(s, fact("resolved", t))) remaining_vine = true;

    // At the packing station, finish packing and ship full boxes.
    for (const auto& x : boxes) if (!yes(s, fact("box-on-conveyor", x)) &&
            value(s, fact("box-count", x)) == value(s, fact("box-capacity", x))) {
        auto a = move(packing); if (!a.empty()) return a;
        a = start("send_box_to_conveyor " + x + " " + packing); if (!a.empty()) return a;
    }
    for (const auto& b : baskets) {
        const double count = value(s, fact("basket-count", b));
        const double capacity = value(s, fact("basket-capacity", b));
        const bool loaded = yes(s, fact("basket-loaded", b));
        if (count > 0 && (count >= capacity || !remaining_vine || yes(s, fact("basket-at", b, packing)))) {
            auto a = move(packing); if (!a.empty()) return a;
            if (loaded) { a = start("unload_basket " + b); if (!a.empty()) return a; }
            for (const auto& t : tomatoes) if (yes(s, fact("in-basket", t, b)))
                for (const auto& x : boxes) {
                    a = start("pack_tomato " + t + " " + b + " " + x + " " + packing);
                    if (!a.empty()) return a;
                }
        }
        if (remaining_vine && !loaded) {
            for (const auto& l : locations) if (yes(s, fact("basket-at", b, l))) {
                auto a = move(l); if (!a.empty()) return a;
                a = start("load_basket " + b + " " + l); if (!a.empty()) return a;
            }
        }
    }
    // Press only at this stem's row, when the successful-dose cooldown permits it.
    for (const auto& stem : stems) if (!yes(s, fact("water-complete", stem)) &&
            yes(s, fact("water-ready", stem))) {
        if (yes(s, fact("stem-at", stem, here))) {
            auto a = start("press_water_switch " + stem + " " + here);
            if (!a.empty()) return a;
        }
    }
    // Inspect first; picking is only considered with a loaded, non-full basket.
    for (const auto& t : tomatoes) if (yes(s, fact("on-vine", t)) && !yes(s, fact("resolved", t)) &&
                                      yes(s, fact("tomato-at", t, here))) {
        if (!yes(s, fact("ripeness-detected", t))) {
            auto a = start("inspect_ripeness " + t + " " + here); if (!a.empty()) return a;
        } else if (yes(s, fact("ripe", t))) {
            for (const auto& b : baskets) if (yes(s, fact("basket-loaded", b)) &&
                    value(s, fact("basket-count", b)) < value(s, fact("basket-capacity", b))) {
                auto a = start("pick_tomato " + t + " " + here); if (!a.empty()) return a;
            }
        }
    }
    for (const auto& l : locations) {
        bool work = false;
        for (const auto& stem : stems) if (yes(s, fact("stem-at", stem, l)) &&
                !yes(s, fact("water-complete", stem)) && yes(s, fact("water-ready", stem))) work = true;
        for (const auto& t : tomatoes) if (yes(s, fact("on-vine", t)) && !yes(s, fact("resolved", t)) &&
                (yes(s, fact("tomato-at", t, l)) || unknown(s, fact("tomato-at", t, l)))) work = true;
        if (work) { auto a = move(l); if (!a.empty()) return a; }
    }
    // Keep the final basket at packing, then return to the goal location.
    for (const auto& b : baskets) if (yes(s, fact("basket-loaded", b)) && !remaining_vine) {
        auto a = move(packing); if (!a.empty()) return a;
        a = start("unload_basket " + b); if (!a.empty()) return a;
    }
    for (const auto& goal : d.goals) if (goal.op == "FACT") {
        const auto& name = d.facts.at(goal.index);
        if (name.rfind("(at ", 0) == 0 && !yes(s, name)) {
            auto a = move(name.substr(4, name.size()-5)); if (!a.empty()) return a;
        }
    }
    if (contains("__advance__")) return "__advance__";
    return available.front();
}
RolloutPolicy TomatoRollout::policy() const {
    return [this](const StatePtr& state, const History& history, Random&) {
        return choose(state, model_.actions(state, history));
    };
}
float TomatoRollout::optimistic_value(const StatePtr& ptr) const {
    const auto& state = dynamic_cast<const TemporalState&>(*ptr);
    std::map<std::string, double> rewards;
    for (const auto& action : model_.definition().actions) {
        const auto name = head(action.name);
        if (name == "pick_tomato" || name == "discard_tomato")
            rewards[name] = std::max(rewards[name], action.reward);
    }
    double per_fruit = rewards["pick_tomato"] + rewards["discard_tomato"];
    double upper = 0;
    auto it = objects_.find("tomato");
    if (it != objects_.end()) for (const auto& t : it->second)
        if (!yes(state, fact("resolved", t))) upper += per_fruit;
    // Keep a strictly optimistic prior for zero-reward mandatory work too.
    // This initializes tree statistics only; it is never paid as environment reward.
    return static_cast<float>(std::max(upper, std::max(rewards["pick_tomato"], rewards["discard_tomato"])));
}
Action TomatoRollout::choose(const StatePtr& ptr, const std::vector<Action>& available) const {
    auto key = dynamic_cast<const TemporalState&>(*ptr).public_key();
    for (const auto& a : available) { key += a; key.push_back('\0'); }
    auto found = cache_.find(key);
    if (found != cache_.end()) return found->second;
    auto result = choose_uncached(ptr, available);
    cache_.emplace(std::move(key), result);
    return result;
}
std::vector<Action> OrderedTemporalModel::actions(const StatePtr& state, const History& history) const {
    auto actions = model_.actions(state, history);
    auto preferred = rollout_.choose(state, actions);
    auto it = std::find(actions.begin(), actions.end(), preferred);
    if (it == actions.end()) throw std::runtime_error("Rollout recommended an illegal action");
    std::rotate(actions.begin(), it, it+1);
    return actions;
}
Step OrderedTemporalModel::sample(const StatePtr& state, const Action& action, Random& random) const {
    return model_.sample(state, action, random);
}
} // namespace pomcp
