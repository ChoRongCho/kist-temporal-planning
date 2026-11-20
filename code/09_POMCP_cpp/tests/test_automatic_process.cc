#include "pomcp/temporal.h"
#include <algorithm>
#include <iostream>
#include <stdexcept>
using namespace pomcp;

static void require(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}
static Expr fact(int index) { Expr e; e.op = "FACT"; e.index = index; return e; }
static Effect write(int index, bool value) {
    Effect e; e.op = value ? "SET" : "CLEAR"; e.index = index; return e;
}
static bool has(const std::vector<Action>& actions, const Action& a) {
    return std::find(actions.begin(), actions.end(), a) != actions.end();
}
int main() {
    try {
        auto d = std::make_shared<TemporalDefinition>();
        d->scale = 1; d->failure_penalty = -100;
        d->facts = {"(trigger)", "(done)", "(other-work)", "(final-goal)", "(power)"};
        d->public_initial = {4}; d->goals = {fact(3)};
        d->reward_milestones = {{"cycle-done", fact(1), 10}};
        TemporalAction setup; setup.name = "button"; setup.duration = 1; setup.reward = 0;
        setup.end_effects = {write(0, true)};
        TemporalAction cycle; cycle.name = "cycle"; cycle.duration = 3; cycle.reward = 0;
        cycle.automatic = true; cycle.start = {fact(0)}; cycle.invariant = {fact(4)};
        cycle.start_effects = {write(0, false)}; cycle.end_effects = {write(1, true)};
        TransitionOutcome outcome; outcome.name = "completed";
        cycle.outcomes = {outcome};
        TemporalAction work; work.name = "work"; work.duration = 1; work.reward = 0;
        work.end_effects = {write(2, true)};
        d->actions = {setup, cycle, work};
        TemporalModel model(d);
        Environment env(model, {});
        env.step("start:button");
        auto feedback = env.step("__advance__");
        require(feedback.time == 1 && feedback.reward == 0, "Button completion timing changed");
        require(!has(env.available_actions(), "start:cycle"), "Automatic cycle became a planner decision");
        env.step("start:work");
        require(env.step("__advance__").time == 2, "Robot cannot work while equipment runs");
        feedback = env.step("__advance__");
        require(feedback.time == 4 && feedback.reward == 10 && feedback.status == "running",
                "Cycle must complete exactly three seconds after setup, with no epsilon or dispatch action");
        auto simulated = model.transition(model.environment_initial({}), "start:button");
        simulated = model.transition(simulated.state, "__advance__");
        simulated = model.transition(simulated.state, "__advance__");
        require(simulated.reward == 10 && dynamic_cast<const TemporalState&>(*simulated.state).now == 4,
                "Generative simulations and the real environment must share automatic process semantics");

        auto interrupted = std::make_shared<TemporalDefinition>(*d);
        interrupted->calendar = {{2, write(4, false)}};
        TemporalModel interrupted_model(interrupted);
        Environment interrupted_env(interrupted_model, {});
        interrupted_env.step("start:button"); interrupted_env.step("__advance__");
        feedback = interrupted_env.step("__advance__");
        require(feedback.time == 2 && feedback.status == "constraint_violation" && feedback.reward == -100,
                "Automatic processing must retain durative invariant checks");
        auto initial = std::make_shared<TemporalDefinition>(*d);
        initial->public_initial.push_back(0);
        TemporalModel initial_model(initial);
        Environment initial_env(initial_model, {});
        require(initial_env.step("__advance__").time == 3, "Initially enabled equipment process did not start");
        std::cout << "Automatic process checks passed\n";
        return 0;
    } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
