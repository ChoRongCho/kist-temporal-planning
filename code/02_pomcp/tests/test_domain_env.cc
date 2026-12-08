#include "pomcp/envs/tomato_env.h"
#include "pomcp/envs/butler_env.h"
#include "pomcp/envs/barman_env.h"
#include "pomcp/envs/cafe_env.h"
#include "pomcp/random.h"
#include <iostream>
#include <stdexcept>
using namespace pomcp;
static void require(bool value, const char* message) { if (!value) throw std::runtime_error(message); }
static Expr fact(int id) { Expr e; e.op = "FACT"; e.index = id; return e; }
static Effect write(int id, bool value) { Effect e; e.index = id; e.op = value ? "SET" : "CLEAR"; return e; }
static std::shared_ptr<TemporalDefinition> definition() {
    auto d = std::make_shared<TemporalDefinition>();
    d->scale = 1; d->facts = {"(hidden)", "(result)", "(unreached-goal)"};
    d->groups = {{{0}, {{.5, {}}, {.5, {0}}}}}; d->goals = {fact(2)};
    Expr always; always.op = "TRUE";
    TemporalAction look; look.name = "look"; look.duration = 1; look.reward = 0;
    look.observations = {{always, 0}};
    TemporalAction flip; flip.name = "flip"; flip.duration = 1; flip.reward = 0; flip.observe_outcome = true;
    TransitionOutcome yes; yes.name = "yes"; yes.probability = .5; yes.effects = {write(1, true)};
    TransitionOutcome no = yes; no.name = "no"; no.effects = {write(1, false)};
    flip.outcomes = {yes, no}; d->actions = {look, flip};
    return d;
}
int main() {
    try {
        TemporalInput input; input.definition = definition(); input.domain_name = "tomato-po";
        input.instance_name = "tomato-po-fixture"; input.environment_hidden = {0};
        auto model = std::make_shared<TemporalModel>(input.definition);
        auto tomato = make_environment(model, input, 7);
        require(dynamic_cast<TomatoEnv*>(tomato.get()), "Tomato factory selected another domain");
        for (const auto& domain : {"butler-po", "barman-po", "cafe-po", "barman-mdp", "cafe-mdp"}) {
            auto other = input; other.domain_name = domain;
            auto env = make_environment(model, other, 7);
            require(env->profile().type == environment_profile(domain).type, "Domain routing mismatch");
            if (other.domain_name == "butler-po") require(dynamic_cast<ButlerEnv*>(env.get()), "Butler type mismatch");
            if (other.domain_name.find("barman") == 0) require(dynamic_cast<BarmanEnv*>(env.get()), "Barman type mismatch");
            if (other.domain_name.find("cafe") == 0) require(dynamic_cast<CafeEnv*>(env.get()), "Cafe type mismatch");
        }
        auto private_other = input; private_other.environment_hidden.clear();
        auto other = make_environment(model, private_other, 7);
        tomato->step("start:look"); auto observed = tomato->step("__advance__");
        require(observed.observed_facts.at(0) && other->now() == 0, "One environment changed another world's state/time");
        other->step("start:look");
        require(!other->step("__advance__").observed_facts.at(0), "Private worlds shared hidden truth");

        auto first = make_environment(model, input, 123), second = make_environment(model, input, 123);
        PythonRandom planner_random(99);
        for (int i = 0; i < 20; ++i) {
            first->step("start:flip"); auto a = first->step("__advance__");
            auto particle = model->initial_particle(planner_random);
            for (int j = 0; j < 5; ++j) {
                particle = model->sample(particle, "start:flip", planner_random).state;
                particle = model->sample(particle, "__advance__", planner_random).state;
            }
            second->step("start:flip"); auto b = second->step("__advance__");
            require(a.observation == b.observation && a.reward == b.reward, "Planner simulation altered actual environment RNG");
        }
        auto retained = make_environment(std::make_shared<TemporalModel>(input.definition), input, 1);
        retained->step("start:look");
        require(retained->step("__advance__").time == 1, "Environment did not retain its model lifetime");
        bool rejected = false;
        try { ButlerEnv wrong(model, input, 0); } catch (const std::invalid_argument&) { rejected = true; }
        require(rejected, "A typed environment accepted another domain's identity");
        rejected = false;
        try { auto unknown = input; unknown.domain_name = "unknown-po"; make_environment(model, unknown); }
        catch (const std::invalid_argument&) { rejected = true; }
        require(rejected, "Unknown domain silently fell back to a generic environment");
        auto legacy = input; legacy.domain_name.clear(); legacy.instance_name.clear();
        require(make_environment(model, legacy)->profile().type == "Environment", "Legacy untagged inputs lost compatibility");
        std::cout << "Domain environment isolation and lifetime checks passed\n";
        return 0;
    } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
