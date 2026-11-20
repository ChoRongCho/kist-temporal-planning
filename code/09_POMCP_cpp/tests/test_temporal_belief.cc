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
        // A single observation has 2^40 possible Boolean packets. Filtering
        // initial factors must work without an existing search-tree branch.
        auto d = std::make_shared<TemporalDefinition>();
        d->scale = 1;
        for (int i = 0; i < 40; ++i) {
            d->facts.push_back("(location-bit-" + std::to_string(i) + ")");
            d->groups.push_back({{i}, {{.5, {}}, {.5, {i}}}});
        }
        d->facts.push_back("(unobserved-quality)");
        d->groups.push_back({{40}, {{.75, {}}, {.25, {40}}}});
        d->facts.push_back("(finished)");
        Expr goal; goal.op = "FACT"; goal.index = 41;
        d->goals = {goal};
        TemporalAction look; look.name = "look"; look.duration = 1; look.reward = 0;
        Expr always; always.op = "TRUE";
        for (int i = 0; i < 40; ++i) look.observations.push_back({always, i});
        d->actions = {look};
        TemporalModel model(d);
        std::vector<int> actual;
        for (int i = 0; i < 40; i += 2) actual.push_back(i);
        Environment env(model, actual);
        PythonRandom prior_rng(0), filter_rng(42);
        auto source = model.transition(model.initial_particle(prior_rng), "start:look").state;
        env.step("start:look");
        const auto feedback = env.step("__advance__");
        require(feedback.observed_facts.size() == 40, "Env must retain all observed Boolean values");
        auto posterior = model.posterior(source, "__advance__", feedback, 1024, filter_rng, 2);
        require(posterior.size() == 1024, "Posterior particle count changed");
        int quality_true = 0;
        for (const auto& p : posterior) {
            const auto& s = dynamic_cast<const TemporalState&>(*p);
            require(s.now == 1 && s.pending.empty(), "Filtering changed deterministic time/pending state");
            for (int i = 0; i < 40; ++i) {
                require(bool(s.facts[i]) == (i % 2 == 0), "Particle contradicts the actual observation");
                require(s.known[i] == int(i % 2 == 0), "Observed evidence missing from public knowledge");
            }
            require(s.known[40] == -1, "Filtering revealed unobserved quality");
            quality_true += s.facts[40];
        }
        require(quality_true > 190 && quality_true < 320, "Unobserved nonuniform prior was not preserved");

        auto other = std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*source));
        for (int i = 0; i < 41; ++i) other->facts[i] = !other->facts[i];
        PythonRandom a_rng(7), b_rng(7);
        auto a = model.posterior(source, "__advance__", feedback, 32, a_rng, 2);
        auto b = model.posterior(other, "__advance__", feedback, 32, b_rng, 2);
        for (std::size_t i = 0; i < a.size(); ++i)
            require(a[i]->key() == b[i]->key(), "Posterior leaked the source's unobserved assignment");

        env.step("start:look");
        auto second = env.step("__advance__");
        auto before_second = model.transition(posterior.front(), "start:look").state;
        second.observed_facts[0] = !second.observed_facts[0];
        bool rejected = false;
        try { model.posterior(before_second, "__advance__", second, 8, filter_rng, 2); }
        catch (const std::runtime_error&) { rejected = true; }
        require(rejected, "Inconsistent evidence must be rejected, not patched into particles");

        auto cd = std::make_shared<TemporalDefinition>();
        cd->scale = 1; cd->facts = {"(ripe)", "(fresh)", "(finished)"};
        cd->groups = {{{0, 1}, {{.5, {}}, {.125, {0}}, {.375, {0, 1}}}}};
        Expr cg; cg.op = "FACT"; cg.index = 2; cd->goals = {cg};
        auto inspect = look; inspect.observations = {{always, 0}};
        cd->actions = {inspect}; TemporalModel cm(cd); Environment ce(cm, {0, 1});
        auto cs = cm.transition(cm.initial_particle(prior_rng), "start:look").state;
        ce.step("start:look"); auto cf = ce.step("__advance__");
        auto cp = cm.posterior(cs, "__advance__", cf, 1024, filter_rng, 2);
        int fresh = 0;
        for (const auto& p : cp) {
            const auto& s = dynamic_cast<const TemporalState&>(*p);
            require(s.known[0] == 1 && s.known[1] == -1,
                    "A partial observation must not reveal every factor fluent");
            fresh += s.facts[1];
        }
        require(fresh > 700 && fresh < 835,
                "Conditional weights must normalize .125/.375 to .25/.75");

        // Public 'running' status also conveys evidence when all other goals
        // hold. It must survive a later action undoing a public goal.
        auto gd = std::make_shared<TemporalDefinition>();
        gd->scale = 1; gd->facts = {"(at-depot)", "(resolved)"};
        Expr at; at.op = "FACT"; at.index = 0;
        Expr resolved; resolved.op = "FACT"; resolved.index = 1;
        gd->goals = {at, resolved}; gd->groups = {{{1}, {{.5, {}}, {.5, {1}}}}};
        Effect arrive; arrive.op = "SET"; arrive.index = 0;
        Effect leave; leave.op = "CLEAR"; leave.index = 0;
        TemporalAction enter; enter.name = "arrive"; enter.duration = 1; enter.reward = 0; enter.end_effects = {arrive};
        auto exit = enter; exit.name = "leave"; exit.end_effects = {leave};
        gd->actions = {enter, exit}; TemporalModel gm(gd); Environment ge(gm, {});
        auto gs = gm.initial_particle(prior_rng);
        for (const Action command : {"start:arrive", "__advance__", "start:leave", "__advance__"}) {
            auto public_feedback = ge.step(command);
            auto particles = gm.posterior(gs, command, public_feedback, 32, filter_rng, 2);
            gs = particles.front();
        }
        for (int i = 0; i < 100; ++i)
            require(!dynamic_cast<const TemporalState&>(*gm.rejuvenate(gs, filter_rng)).facts[1],
                    "Filtering forgot prior nonterminal goal feedback");
        std::cout << "Conditional posterior checks passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
