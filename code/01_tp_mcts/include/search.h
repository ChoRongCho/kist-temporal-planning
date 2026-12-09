// MCTS tree ownership, UCT selection, backup and online planning session.
#pragma once

#include "model.h"
#include "leaf_evaluator.h"
#include "stn.h"
#include "values.h"
#include "trace.h"
#include <memory>
#include <string_view>
#include <vector>

namespace tp {
namespace heuristics {
std::unique_ptr<LeafEvaluator> make_evaluator(const Model& model, std::string_view name);
double ptrpg(const EvaluationContext& context);
}
double heuristic(const Model& model, const Bits& state, const STN& stn, bool has_parent,
                 Random& random, bool use_lower_bounds = true, Trace* trace = nullptr,
                 const heuristics::LeafEvaluator* evaluator = nullptr);

struct StateNode;
struct ActionNode {
    int action, event;
    STN stn;
    Values stats;
    std::vector<std::unique_ptr<StateNode>> children;

    ActionNode(int action, int event, STN stn);
    ~ActionNode();
};

struct StateNode {
    uint64_t id = 0;
    Bits state;
    int depth;
    const STN* incoming;
    bool has_parent;
    Values stats;
    double initial_reward=0;
    std::vector<std::unique_ptr<ActionNode>> actions;

    StateNode(Bits state, int depth, const STN* stn, bool has_parent);
};

struct Return { double reward; TimeBound lower, upper; };
struct Decision { int action, iterations; double seconds; };

struct Session {
    Model model;
    std::unique_ptr<heuristics::LeafEvaluator> evaluator;
    Bits state;
    STN stn;
    int previous = -1, depth_limit = 40;
    double exploration = 10;
    bool interval_mode = true;
    bool conditional_interval_mode = false;
    bool max_mode = false;
    int k=10;
    Random random;
    std::unique_ptr<StateNode> root;
    uint64_t nodes = 0, evaluations = 0;
    Trace trace;
    uint64_t execution_step = 0;

    explicit Session(const char* data);
    Decision decide(int depth, double constant, int mode, int iterations, double seconds);
    void apply(int action, bool use_override, double override_time);
    std::unique_ptr<StateNode> node(Bits state, int depth, const STN* incoming, int previous, bool has_parent, bool initialize_max=false);
    double estimate(const StateNode& node);

private:
    ActionNode& uct(StateNode& node);
    Return selection(StateNode& node, int root_event = -1);
    int best() const;
};
} // namespace tp
