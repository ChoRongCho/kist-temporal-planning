#include "pomcp/models.h"
#include "pomcp/protocol.h"
#include "pomcp/random.h"
#include "pomcp/search.h"
#include "pomcp/temporal.h"
#include "temporal_components/paper_metrics.h"
#include <iostream>
#include <stdexcept>

int main(int argc, char** argv) {
    try {
        if (argc == 3 && std::string(argv[1]) == "--paper-metric")
            return tp::heuristics::run_paper_metric(argv[2], std::cin, std::cout);
        pomcp::Config config;
        config.num_sims = 1000;
        int steps = 10, particles = 100;
        std::uint64_t seed = 0;
        std::uint64_t environment_seed = 0;
        double noise = 0.15;
        double decision_limit = 5;
        std::string rollout_mode = "random";
        std::string belief_update = "tree", heuristic;
        int guide_prior_visits = 0;
        bool temporal = false, check_only = false, replay = false, trace_search = false, ptrpg_stn = false;
        bool belief_update_given = false;
        for (int i = 1; i < argc; ++i) {
            const std::string arg = argv[i];
            if (arg == "--server") return pomcp::serve(std::cin, std::cout);
            if (arg == "--temporal") { temporal = true; continue; }
            if (arg == "--check-input") { check_only = true; continue; }
            if (arg == "--temporal-replay") { temporal = true; replay = true; continue; }
            if (arg == "--trace-search") { trace_search = true; continue; }
            if (arg == "--ptrpg-stn") { ptrpg_stn = true; continue; }
            if (arg == "--help") {
                std::cout << "POMCP C++ (pomdp-py port)\n"
                    "  --tiger --sims N --depth N --steps N --particles N --seed N --noise P\n"
                    "  --planning-time SECONDS (used only if --sims <= 0)\n"
                    "  --discount G --exploration C\n  --server (POMCP1 fixture protocol)\n"
                    "  --temporal / --temporal-replay (TOMATO_PO5 or TEMPORAL_MDP/PO v1-v4 stdin)\n"
                    "  --belief-update tree|factorized|reachable (Tomato posterior update)\n"
                    "  --env-seed N (environment RNG; YAML runner derives it from --seed if omitted)\n"
                    "  --paper-metric NAME (explicit STP input on stdin)\n"
                    "  Tomato YAML: python3 main.py --domain DOMAIN --problem PROBLEM\n";
                return 0;
            }
            if (arg == "--tiger") continue;
            if (i + 1 >= argc) throw std::runtime_error("Missing option value: " + arg);
            const std::string value = argv[++i];
            if (arg == "--sims") config.num_sims = std::stoi(value);
            else if (arg == "--depth") config.max_depth = std::stoi(value);
            else if (arg == "--steps") steps = std::stoi(value);
            else if (arg == "--particles") particles = std::stoi(value);
            else if (arg == "--seed") seed = std::stoull(value);
            else if (arg == "--env-seed") environment_seed = std::stoull(value);
            else if (arg == "--noise") noise = std::stod(value);
            else if (arg == "--planning-time") config.planning_time = std::stof(value);
            else if (arg == "--discount") config.discount_factor = std::stof(value);
            else if (arg == "--exploration") config.exploration_const = std::stof(value);
            else if (arg == "--decision-limit") decision_limit = std::stod(value);
            else if (arg == "--heuristic") heuristic = value;
            else if (arg == "--rollout") rollout_mode = value;
            else if (arg == "--guide-prior-visits") guide_prior_visits = std::stoi(value);
            else if (arg == "--belief-update") { belief_update = value; belief_update_given = true; }
            else throw std::runtime_error("Unknown option: " + arg);
        }
        if (particles <= 0) throw std::runtime_error("--particles must be positive");
        if (ptrpg_stn && !belief_update_given) belief_update = "reachable";
        if (temporal) return pomcp::run_temporal(std::cin, std::cout, config, steps, particles,
                                               seed, decision_limit, check_only, replay, trace_search, rollout_mode, guide_prior_visits, belief_update, environment_seed, ptrpg_stn, heuristic);
        pomcp::TigerModel model(noise);
        pomcp::PythonRandom random(seed);
        pomcp::Particles initial;
        for (int i = 0; i < particles; ++i) initial.push_back(std::make_shared<pomcp::IndexState>(i < particles/2 ? 0 : 1));
        pomcp::Agent agent(initial);
        pomcp::POMCP planner(model, random, config);
        pomcp::StatePtr state = std::make_shared<pomcp::IndexState>(0);
        double reward = 0;
        for (int i = 0; i < steps; ++i) {
            const auto action = planner.plan(agent);
            const auto step = model.sample(state, action, random);
            state = step.state;
            reward += step.reward;
            agent.update_history(action, step.observation);
            planner.update(agent, action, step.observation);
            std::cout << "{\"step\":" << i + 1 << ",\"action\":";
            pomcp::write_json_string(std::cout, action);
            std::cout << ",\"observation\":"; pomcp::write_json_string(std::cout, step.observation);
            std::cout << ",\"reward\":" << step.reward << ",\"total_reward\":" << reward
                      << ",\"num_sims\":" << planner.last_num_sims()
                      << ",\"planning_seconds\":" << planner.last_planning_time()
                      << ",\"particles\":" << agent.belief.size() << "}\n";
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "POMCP error: " << error.what() << '\n';
        return 1;
    }
}
