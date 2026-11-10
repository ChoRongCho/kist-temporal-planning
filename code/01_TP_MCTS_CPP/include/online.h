// Event-clock extension. Legacy TP-MCTS/STN sessions are unchanged.
#pragma once
#include <cstdint>
#include <istream>
#include <memory>
#include <random>
#include <string>
#include <unordered_set>
#include <vector>

namespace tp::online {
using Tick = int64_t;
constexpr Tick SECOND = 1000000, EPS = 1000;
struct Expr {
    char op = 'C'; double value = 0; int id = -1;
    std::shared_ptr<Expr> left, right;
    double eval(const std::vector<double>& values) const;
};
struct Condition {
    char type = 'B'; int id = -1, value = 0;
    std::string comparison;
    Expr left, right;
};
struct Effect { char type = 'B'; int id = -1, value = 0; Expr amount; };
struct Action {
    bool robot = false;
    int envelope = -1, repeat = -1, cooldown = -1;
    Expr duration;
    std::vector<Condition> start, invariant, end;
    std::vector<Effect> begin_effects, end_effects;
};
struct Calendar { Tick time; std::vector<Effect> effects; };
struct Active { int id; Tick start, end; };
struct ScheduledStart { int id; Tick time; };
struct State {
    Tick now = 0;
    std::vector<uint8_t> facts;
    std::vector<double> numbers;
    std::vector<Active> active;
    std::vector<ScheduledStart> scheduled;
    size_t calendar = 0;
};
struct Started { int id; Tick start, end; };
struct TomatoFeatures {
    int packing = -1, depot = -1;
    std::vector<int> at, basket_at, basket, box, hive;
    std::vector<double> distance;
    std::vector<std::vector<int>> good, bad, stems, boxes;
};
struct AgendaTask {
    std::vector<int> goals, bypass;
    int window = -1;
};
struct Model {
    State initial;
    Tick horizon = 0;
    std::vector<Condition> goals;
    std::vector<Action> actions;
    std::vector<Calendar> calendar;
    TomatoFeatures tomato;
    std::vector<AgendaTask> agenda;
    explicit Model(std::istream& input);
    bool holds(const std::vector<Condition>& conditions, const State& s) const;
    bool terminal(const State& s) const;
    void advance(State& s, Tick target, std::vector<Started>* trace = nullptr) const;
    State step(const State& s, int action, std::vector<Started>* trace = nullptr) const;
    Tick next_event(const State& s) const;
    double heuristic(const State& s) const;
    std::string key(const State& s) const;
    double tomato_cost(const State& s) const;
private:
    void happening(State& s, const std::vector<int>& starts,
                   const std::vector<int>& ends, size_t calendar_end,
                   std::vector<Started>* trace) const;
};
struct Candidate { int action, visits; double value, prior; };
struct Decision { int action = -2, iterations = 0; double seconds = 0; uint64_t nodes = 0; std::vector<Candidate> candidates; };
Decision search(const Model& model, const State& root, int depth, int iterations,
                double seconds, double exploration, std::mt19937& random,
                const std::unordered_set<std::string>& history);
int serve();
} // namespace tp::online
