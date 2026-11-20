#include "pomcp/models.h"
#include "pomcp/random.h"
#include "pomcp/search.h"
#include <iostream>
#include <stdexcept>

static void require(bool test, const char* message) {
    if (!test) throw std::runtime_error(message);
}
int main() {
    using namespace pomcp;
    try {
        PythonRandom rng(0);
        require(rng.uniform() == 0.8444218515250481, "CPython random first draw");
        require(rng.uniform() == 0.7579544029403025, "CPython random second draw");
        Particles initial{std::make_shared<IndexState>(0), std::make_shared<IndexState>(1)};
        auto copied = reinvigorate(initial, 1, rng);
        require(copied.size() == 2, "Do not truncate excess particles");
        require(copied[0].get() != initial[0].get(), "Reinvigoration deep-copy");
        auto transformed = reinvigorate(Particles{initial[0]}, 4, rng,
            [](const StatePtr&) { return std::make_shared<IndexState>(9); });
        require(state_id(transformed[0]) == 0, "Do not transform original particles");
        for (std::size_t i = 1; i < transformed.size(); ++i)
            require(state_id(transformed[i]) == 9, "Transform only new particles");
        bool deprivation = false;
        try { reinvigorate({}, 3, rng); } catch (const std::runtime_error&) { deprivation = true; }
        require(deprivation, "Empty particles must fail");

        TableModel model;
        model.action_order = {"a"};
        model.outcomes = {{{{1, 0, "o", 1, 1}}}, {{{1, 1, "o", 1, 1}}}};
        Config config;
        config.max_depth = 2;
        config.num_sims = 3;
        config.planning_time = 0; // positive num_sims takes precedence
        Agent agent(initial);
        POMCP planner(model, rng, config);
        require(planner.plan(agent) == "a", "Single action selection");
        require(planner.last_num_sims() == 3, "Fixed iteration precedence");
        require(agent.tree->visits == 2, "First expansion does not back up root");
        auto* child = agent.tree->find("a")->find("o");
        require(child && child->belief.size() == 1, "First child expansion omits particle");
        auto* retained_q = child->find("a");
        agent.update_history("a", "o");
        planner.update(agent, "a", "o");
        require(agent.tree->find("a") == retained_q, "Reuse existing subtree");
        require(agent.belief.size() == 2, "Restore initial particle minimum");
        require(agent.tree->history == agent.history, "Root history after update");

        // This reference implementation only records depth==1 particles. It does
        // not silently repair empty beliefs when nsteps skips over that depth.
        model.outcomes = {{{{1, 0, "o", 1, 2}}}, {{{1, 1, "o", 1, 2}}}};
        Agent long_step(initial);
        POMCP long_planner(model, rng, config);
        long_planner.plan(long_step);
        long_step.update_history("a", "o");
        deprivation = false;
        try { long_planner.update(long_step, "a", "o"); }
        catch (const std::runtime_error& e) { deprivation = std::string(e.what()) == "Particle deprivation."; }
        require(deprivation, "Preserve nsteps>1 particle limitation");
        std::cout << "POMCP core checks passed\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
