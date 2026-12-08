#include "pomcp/temporal.h"
#include "pomcp/random.h"
#include <iostream>
#include <stdexcept>

static void require(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}
int main() {
    using namespace pomcp;
    try {
        auto definition = std::make_shared<TemporalDefinition>();
        definition->scale = 1000;
        definition->failure_penalty = -100;
        definition->facts = {"(shift-open)", "(finished)"};
        definition->public_initial = {0};
        Expr goal; goal.op = "FACT"; goal.index = 1;
        definition->goals = {goal};
        Effect close; close.op = "CLEAR"; close.index = 0;
        definition->calendar = {{1000, close}};
        TemporalModel model(definition);
        PythonRandom random(0);
        auto initial = model.initial_particle(random);
        auto failed = model.sample(initial, "__advance__", random);
        require(failed.reward == -100, "Simulated deadline violation must receive penalty");
        auto absorbing = model.sample(failed.state, "__terminal__", random);
        require(absorbing.reward == 0, "Do not punish the same failure a second time");
        require(model.sample(absorbing.state, "__terminal__", random).reward == 0,
                "Absorbing rollouts must stay zero reward");
        Environment environment(model, {});
        auto feedback = environment.step("__advance__");
        require(feedback.reward == failed.reward, "Env and simulated particles must use identical penalty");
        require(feedback.status == "constraint_violation", "Penalty must not relax constraints");

        auto dead_definition = std::make_shared<TemporalDefinition>(*definition);
        dead_definition->calendar.clear();
        dead_definition->failure_penalty = -37;
        TemporalModel dead_model(dead_definition);
        auto dead = dead_model.sample(dead_model.initial_particle(random), "__dead_end__", random);
        require(dead.reward == -37, "Dead-end penalty must use configured value");
        require(dead_model.sample(dead.state, "__terminal__", random).reward == 0,
                "Dead end must only be penalized once");

        // A past 'running' observation remains evidence even after another
        // public goal has been undone. Conditional resampling must retain it.
        auto history_definition = std::make_shared<TemporalDefinition>();
        history_definition->scale = 1;
        history_definition->facts = {"(at-depot)", "(resolved)"};
        Expr at; at.op = "FACT"; at.index = 0;
        Expr resolved; resolved.op = "FACT"; resolved.index = 1;
        history_definition->goals = {at, resolved};
        history_definition->groups = {{{1}, {{.5, {}}, {.5, {1}}}}};
        Effect arrive; arrive.op = "SET"; arrive.index = 0;
        Effect leave; leave.op = "CLEAR"; leave.index = 0;
        TemporalAction enter; enter.name = "arrive"; enter.duration = 1; enter.reward = 0; enter.end_effects = {arrive};
        TemporalAction exit = enter; exit.name = "leave"; exit.end_effects = {leave};
        history_definition->actions = {enter, exit};
        TemporalModel history_model(history_definition);
        auto state = history_model.environment_initial({});
        state = history_model.transition(state, "start:arrive").state;
        state = history_model.transition(state, "__advance__").state;
        require(dynamic_cast<const TemporalState&>(*state).nonterminal_goal_constraints.size() == 1,
                "Observed nonterminal goal check must retain its hidden-state evidence");
        state = history_model.transition(state, "start:leave").state;
        state = history_model.transition(state, "__advance__").state;
        for (int i = 0; i < 100; ++i) {
            auto refreshed = history_model.rejuvenate(state, random);
            require(!dynamic_cast<const TemporalState&>(*refreshed).facts[1],
                    "Resampling must respect past goal-status observations");
        }
        // Progress is rewarded once, even if the same physical fact is undone
        // and achieved again. Particle cloning preserves this episode history.
        auto task = std::make_shared<TemporalDefinition>();
        task->scale = 1; task->failure_penalty = -100;
        task->facts = {"(progress)", "(final-goal)"};
        Expr progress; progress.op = "FACT"; progress.index = 0;
        task->goals = {goal};
        task->reward_milestones = {{"progress", progress, 10}};
        Effect done; done.op = "SET"; done.index = 0;
        Effect undone = done; undone.op = "CLEAR";
        TemporalAction finish; finish.name = "finish"; finish.duration = 2; finish.reward = 0;
        finish.end_effects = {done};
        TemporalAction reset = finish; reset.name = "reset"; reset.end_effects = {undone};
        task->actions = {finish, reset};
        TemporalModel task_model(task);
        auto first = task_model.transition(task_model.environment_initial({}), "start:finish");
        require(first.reward == 0, "Progress must not be rewarded before completion");
        first = task_model.transition(first.state, "__advance__");
        require(first.reward == 10, "Completed progress must receive +10");
        auto cloned = first.state->clone();
        auto uncredited = std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*cloned));
        uncredited->rewarded_milestones[0] = 0;
        require(uncredited->key() != cloned->key(), "Reward history belongs to full state identity");
        auto again = task_model.transition(cloned, "start:reset");
        again = task_model.transition(again.state, "__advance__");
        again = task_model.transition(again.state, "start:finish");
        again = task_model.transition(again.state, "__advance__");
        require(again.reward == 0, "Repeating an achievement must not farm rewards");
        auto initially_done = task_model.environment_initial({0});
        require(task_model.transition(initially_done, "start:reset").reward == 0,
                "An initial achievement must not earn a reward");

        // A required goal deadline is an event even without a calendar literal.
        // Completion effects at that instant are evaluated before the monitor.
        task->goal_deadlines = {{"required-progress", 2, progress}};
        TemporalModel deadline_model(task);
        Environment missed(deadline_model, {});
        auto missed_feedback = missed.step("__advance__");
        require(missed_feedback.time == 2 && missed_feedback.status == "constraint_violation" &&
                missed_feedback.reward == -100 && missed_feedback.reason == "goal deadline missed: required-progress",
                "Missing a required deadline must fail immediately at its declared time");
        auto simulated_miss = deadline_model.sample(deadline_model.initial_particle(random), "__advance__", random);
        require(simulated_miss.reward == missed_feedback.reward &&
                dynamic_cast<const TemporalState&>(*simulated_miss.state).reason == missed_feedback.reason,
                "Environment and search simulations must share deadline semantics");
        Environment on_time(deadline_model, {});
        on_time.step("start:finish");
        auto feedback_on_time = on_time.step("__advance__");
        require(feedback_on_time.time == 2 && feedback_on_time.status == "running" && feedback_on_time.reward == 10,
                "A condition achieved at a standalone deadline must satisfy it");
        on_time.step("start:reset");
        require(on_time.step("__advance__").status == "running", "A past deadline is not a permanent invariant");
        std::cout << "Temporal penalty, progress reward and deadline checks passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
