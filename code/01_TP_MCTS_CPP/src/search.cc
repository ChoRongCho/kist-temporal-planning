#include "search.h"
#include "heuristic.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <stdexcept>
#include <utility>

namespace tp {

using Clock = std::chrono::steady_clock;

ActionNode::ActionNode(int a, int e, STN s) : action(a), event(e), stn(std::move(s)) {}

ActionNode::~ActionNode() = default;

StateNode::StateNode(Bits s, int d, const STN* stn, bool parent)
    : state(std::move(s)), depth(d), incoming(stn), has_parent(parent) {}

Session::Session(const char* data) : model(data), state(model.initial), stn(model.stn_deadline, model.stn_gap, model.stn_scale) {
    // TIL compilation: fixed-time dummy durative actions start at time zero.
    // This is input initialization, not a replacement search/backup policy.
    for (int id : model.initial_starts) {
        if (model.actions[id].kind != 1 || !model.legal(state, id))
            throw std::runtime_error("Illegal initial calendar action");
        int event = stn.update(model, id, -1);
        stn.fix(event, 0);
        state = model.step(state, id, random);
    }
    if (!model.initial_starts.empty()) previous = 0; // initial event is the global time origin
}

std::unique_ptr<StateNode> Session::node(Bits s, int depth, const STN* incoming, int prev, bool parent, bool initialize_max) {
    auto result = std::make_unique<StateNode>(std::move(s), depth, incoming, parent); ++nodes;
    for (int i = 0; i < int(model.actions.size()); ++i) if (model.legal(result->state, i)) {
        STN next = *incoming;
        int event = next.update(model, i, prev);
        if (next.consistent) result->actions.push_back(std::make_unique<ActionNode>(i, event, std::move(next)));
    }
    if(initialize_max) {
        std::vector<int> indices;
        int size=int(result->actions.size());
        if(k<size)indices=random.python.sample(size,k);
        else for(int i=0;i<size;++i)indices.push_back(i);
        double best=-INF;
        for(int i:indices) {
            auto& a=*result->actions[i];
            Bits next=model.step(result->state,a.action,random);
            ++evaluations;
            double reward=(model.terminal(next)?1:0)+model.discount*heuristic(model,next,a.stn,true,random,false);
            a.stats.update(reward,false);best=std::max(best,reward);
        }
        if(best==-INF)best=estimate(*result);
        result->initial_reward=best;
        result->stats.update(best,false);
    }
    return result;
}

double Session::estimate(const StateNode& n) {
    ++evaluations;
    return heuristic(model, n.state, *n.incoming, n.has_parent, random);
}

ActionNode& Session::uct(StateNode& n) {
    ActionNode* best = nullptr;
    double best_value = -INF;
    for (auto& action : n.actions) {
        auto& stats = action->stats;
        if (!stats.count) return *action;
        // Node.value is already averaged; keep the reference's second divide.
        double value = stats.value(interval_mode) / stats.count
            + exploration * std::sqrt(std::log(double(n.stats.count)) / stats.count);
        if (value > best_value) { best_value = value; best = action.get(); }
    }
    if (!best) throw std::runtime_error("UCT could not choose an action");
    return *best;
}

Return Session::selection(StateNode& n, int root_event) {
    if (n.actions.empty()) {
        if (!interval_mode) return {-100, 0, 0};
        if (root_event < 0) return {0, 0, 0};
        auto bounds = n.incoming->interval(root_event);
        return {0, bounds.first, bounds.second};
    }
    if (n.depth > depth_limit) {
        auto bounds = interval_mode ? n.incoming->interval(root_event) : std::make_pair(TimeBound(0), TimeBound(0));
        return {estimate(n), bounds.first, bounds.second};
    }
    ActionNode& a = uct(n);
    Bits next_state = model.step(n.state, a.action, random);
    bool terminal = model.terminal(next_state);
    double reward = terminal ? 1 : 0;
    TimeBound lower = 0, upper = 0;
    if (root_event < 0) root_event = a.event;
    if (!terminal) {
        StateNode* child=nullptr;
        for(auto& candidate:a.children)if(candidate->state==next_state){child=candidate.get();break;}
        if (child) {
            Return next = selection(*child, root_event);
            reward += next.reward * model.discount;
            lower = next.lower; upper = next.upper;
        } else {
            auto next_child = node(std::move(next_state), n.depth + 1, &a.stn, a.event, true, max_mode);
            if (interval_mode) {
                auto bounds = a.stn.interval(root_event); lower = bounds.first; upper = bounds.second;
            }
            if(max_mode)reward+=next_child->initial_reward;
            else {
                reward += estimate(*next_child) * model.discount;
                next_child->stats.update(reward,interval_mode,lower,upper);
            }
            a.children.push_back(std::move(next_child));
        }
    } else if (interval_mode) {
        auto bounds = a.stn.interval(root_event); lower = bounds.first; upper = bounds.second;
    }
    a.stats.update(reward, interval_mode, lower, upper);
    if(max_mode) {
        ++n.stats.count;n.stats.mean=-INF;
        for(const auto& candidate:n.actions)if(candidate->stats.count)
            n.stats.mean=std::max(n.stats.mean,candidate->stats.value(false));
        reward=n.stats.mean;
    } else n.stats.update(reward, interval_mode, lower, upper);
    return {reward, lower, upper};
}

int Session::best() const {
    int result = -1; double value = -INF;
    for (const auto& a : root->actions) if (a->stats.count && a->stats.value(interval_mode) > value) {
        value = a->stats.value(interval_mode); result = a->action;
    }
    return result;
}

Decision Session::decide(int depth, double constant, int mode, int iterations, double seconds) {
    depth_limit = depth; exploration = constant; interval_mode = mode==1; max_mode=mode==2;
    nodes = 0; evaluations = 0;
    auto began = Clock::now();
    root = node(state, 0, &stn, previous, false, max_mode);
    auto search_start = Clock::now();
    int count = 0;
    if (iterations >= 0) {
        for (; count < iterations; ++count) selection(*root);
    } else {
        while (std::chrono::duration<double>(Clock::now() - search_start).count() < seconds) {
            selection(*root); ++count;
        }
    }
    double elapsed = std::chrono::duration<double>(Clock::now() - began).count();
    int chosen = best();
    return {chosen, count, elapsed};
}

void Session::apply(int action, bool use_override, double override_time) {
    if (action < 0 || action >= int(model.actions.size()) || !model.legal(state, action))
        throw std::runtime_error("Applying an illegal native action");
    STN next = stn;
    int event = next.update(model, action, previous);
    TimeBound chosen_time = next.current_bound(event);
    if (use_override) chosen_time = override_time;
    else if (interval_mode && root) {
        auto found = std::find_if(root->actions.begin(), root->actions.end(), [action](const auto& a) { return a->action == action; });
        if (found == root->actions.end() || !(*found)->stats.count) throw std::runtime_error("Action was not searched");
        chosen_time = (*found)->stats.best_lower;
    }
    next.fix(event, chosen_time);
    if (!next.consistent) throw std::runtime_error("Selected action makes the STN inconsistent");
    root.reset(); state = model.step(state, action, random); stn = std::move(next); previous = event;
}

} // namespace tp
