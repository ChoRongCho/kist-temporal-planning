// MCTS tree ownership, UCT selection, backup and online planning session.
#pragma once

#include "model.h"
#include "stn.h"
#include "values.h"
#include <memory>
#include <vector>

namespace tp {
struct StateNode;
struct ActionNode {
    int action, event;
    STN stn;
    Values stats;
    std::unique_ptr<StateNode> child;

    ActionNode(int action, int event, STN stn);
    ~ActionNode();
};

struct StateNode {
    Bits state;
    int depth;
    const STN* incoming;
    bool has_parent;
    Values stats;
    std::vector<std::unique_ptr<ActionNode>> actions;

    StateNode(Bits state, int depth, const STN* stn, bool has_parent);
};

struct Return { double reward, lower, upper; };
struct Decision { int action, iterations; double seconds; };

struct Session {
    Model model;
    Bits state;
    STN stn;
    int previous = -1, depth_limit = 40;
    double exploration = 10;
    bool interval_mode = true;
    std::unique_ptr<StateNode> root;
    uint64_t nodes = 0, evaluations = 0;

    explicit Session(const char* data);
    Decision decide(int depth, double constant, bool interval, int iterations, double seconds);
    void apply(int action, bool use_override, double override_time);
    std::unique_ptr<StateNode> node(Bits state, int depth, const STN* incoming, int previous, bool has_parent);
    double estimate(const StateNode& node);

private:
    ActionNode& uct(StateNode& node);
    Return selection(StateNode& node, int root_event = -1);
    int best() const;
};
} // namespace tp
