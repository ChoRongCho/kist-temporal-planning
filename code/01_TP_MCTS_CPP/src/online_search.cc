#include "online.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <limits>
#include <memory>
#include <utility>

namespace tp::online {
namespace {
using Clock = std::chrono::steady_clock;
struct Node;
struct Branch {
    int action, visits = 0;
    double total = 0;
    std::unique_ptr<Node> child;
    Branch(int id, std::unique_ptr<Node> next) : action(id), child(std::move(next)) {}
};
struct Node {
    State state;
    int visits = 0;
    bool expanded = false;
    double estimate = 0;
    std::vector<std::string> ancestors;
    std::vector<Branch> branches;
    explicit Node(State value) : state(std::move(value)) {}
};
class Search {
    const Model& model;
    int depth_limit;
    double exploration;
    std::mt19937& random;
    const std::unordered_set<std::string>& history;
    Clock::time_point stop;
public:
    uint64_t nodes = 1;
    Search(const Model& m, int depth, double c, std::mt19937& r, Clock::time_point end,
           const std::unordered_set<std::string>& visited)
        : model(m), depth_limit(depth), exploration(c), random(r), history(visited), stop(end) {}
    bool expired() const { return Clock::now() >= stop; }
    void expand(Node& node) {
        if (node.expanded) return;
        node.expanded = true;
        for (int id = -1; id < int(model.actions.size()); ++id) {
            if (id >= 0 && !model.actions[id].robot) continue;
            try {
                State next = model.step(node.state, id);
                auto key = model.key(next);
                if (key == model.key(node.state)
                    || std::find(node.ancestors.begin(), node.ancestors.end(), key) != node.ancestors.end()) continue;
                auto child = std::make_unique<Node>(std::move(next));
                child->ancestors = node.ancestors;
                child->ancestors.push_back(model.key(node.state));
                child->estimate = (model.terminal(child->state) ? 100. : -model.heuristic(child->state))
                    - .0001 * double(child->state.now) / SECOND;
                node.branches.emplace_back(id, std::move(child));
                ++nodes;
            } catch (const std::exception&) { /* Inapplicable or future-invariant violation. */ }
        }
        // Order unvisited branches by a relaxed-distance prior. A small online
        // budget must not systematically examine only low-index navigation.
        std::stable_sort(node.branches.begin(), node.branches.end(), [](const auto& a, const auto& b) {
            return a.child->estimate > b.child->estimate;
        });
    }
    double value(const State& s, int depth) const {
        return (model.terminal(s) ? 100. : -model.heuristic(s)) - .02 * depth
            - .0001 * double(s.now) / SECOND;
    }
    double gain(double before, double after) const {
        return std::clamp(after - before, -100., 100.) - .02;
    }
    double rollout(State state, int depth, std::vector<std::string> ancestors) {
        double reward = 0, discount = 1;
        double before = value(state, 0);
        while (depth < depth_limit && !expired() && !model.terminal(state)) {
            Node node(std::move(state)); node.ancestors = std::move(ancestors); expand(node);
            if (node.branches.empty()) return reward - 100 * discount;
            size_t chosen = 0;
            {
                double best = -std::numeric_limits<double>::infinity();
                for (size_t i = 0; i < node.branches.size(); ++i) {
                    if (expired() && i > 0) break;
                    double score = node.branches[i].child->estimate - .02 * (depth + 1);
                    if (score > best) { best = score; chosen = i; }
                }
            }
            reward += discount * gain(before, node.branches[chosen].child->estimate);
            before = node.branches[chosen].child->estimate;
            ancestors = std::move(node.branches[chosen].child->ancestors);
            discount *= .95;
            state = std::move(node.branches[chosen].child->state);
            ++depth;
        }
        return reward + (model.terminal(state) ? 100 * discount : 0);
    }
    double visit(Node& node, int depth) {
        ++node.visits;
        if (model.terminal(node.state)) return 100;
        if (depth >= depth_limit || expired()) return 0;
        expand(node);
        if (node.branches.empty()) return -100;
        Branch* chosen = nullptr;
        double best = -std::numeric_limits<double>::infinity();
        for (auto& branch : node.branches) {
            if (!branch.visits) { chosen = &branch; break; }
            double uct = branch.total / branch.visits
                + exploration * std::sqrt(std::log(double(node.visits)) / branch.visits);
            if (uct > best) { best = uct; chosen = &branch; }
        }
        double future = chosen->visits ? visit(*chosen->child, depth + 1)
                                       : rollout(chosen->child->state, depth + 1, chosen->child->ancestors);
        double score = gain(node.estimate, chosen->child->estimate) + .95 * future;
        ++chosen->visits; chosen->total += score;
        return score;
    }
};
} // namespace

Decision search(const Model& model, const State& state, int depth, int iterations,
                double seconds, double exploration, std::mt19937& random,
                const std::unordered_set<std::string>& history) {
    auto begin = Clock::now();
    auto end = begin + std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(seconds));
    Search engine(model, depth, exploration, random, end, history);
    Node root(state);
    root.estimate = (model.terminal(state) ? 100. : -model.heuristic(state))
        - .0001 * double(state.now) / SECOND;
    engine.expand(root);
    Decision result;
    if (!root.branches.empty()) {
        while (!engine.expired() && (iterations < 0 || result.iterations < iterations)) {
            engine.visit(root, 0); ++result.iterations;
        }
        double best = -std::numeric_limits<double>::infinity();
        for (const auto& branch : root.branches) {
            double score = branch.visits ? branch.total / branch.visits : -1000001;
            // Actual execution cannot rewind to an earlier root. Revisited
            // real states must remain available for recovery; only simulated
            // ancestor cycles are pruned. History supplies a soft bias.
            if (history.count(model.key(branch.child->state))) score -= 2;
            result.candidates.push_back({branch.action, branch.visits, score, branch.child->estimate});
            if (score > best) { best = score; result.action = branch.action; }
        }
    }
    result.seconds = std::chrono::duration<double>(Clock::now() - begin).count();
    result.nodes = engine.nodes;
    return result;
}
} // namespace tp::online
