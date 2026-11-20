#include "pomcp/protocol.h"
#include "pomcp/models.h"
#include "pomcp/random.h"
#include "pomcp/search.h"
#include <iomanip>
#include <iostream>
#include <stdexcept>

namespace pomcp {
void write_json_string(std::ostream& out, const std::string& text) {
    out << '"';
    for (unsigned char c : text) {
        if (c == '"' || c == '\\') out << '\\' << char(c);
        else if (c < 32) out << "\\u" << std::hex << std::setw(4) << std::setfill('0') << int(c) << std::dec << std::setfill(' ');
        else out << char(c);
    }
    out << '"';
}
static void particles_json(std::ostream& out, const Particles& particles) {
    out << '[';
    for (std::size_t i = 0; i < particles.size(); ++i) {
        if (i) out << ',';
        write_json_string(out, particles[i]->key());
    }
    out << ']';
}
static void tree_json(std::ostream& out, const VNode* node) {
    if (!node) { out << "null"; return; }
    out << "{\"visits\":" << node->visits << ",\"particles\":";
    particles_json(out, node->belief);
    out << ",\"children\":[";
    for (std::size_t i = 0; i < node->children.size(); ++i) {
        if (i) out << ',';
        const auto& item = node->children[i];
        out << "{\"action\":"; write_json_string(out, item.first);
        const auto& q = *item.second;
        out << ",\"visits\":" << q.visits << ",\"value\":" << std::setprecision(17) << q.value << ",\"children\":[";
        for (std::size_t j = 0; j < q.children.size(); ++j) {
            if (j) out << ',';
            out << "{\"observation\":"; write_json_string(out, q.children[j].first);
            out << ",\"node\":"; tree_json(out, q.children[j].second.get());
            out << '}';
        }
        out << "]}";
    }
    out << "]}";
}
void write_snapshot(std::ostream& out, const Agent& agent) {
    out << "{\"belief\":"; particles_json(out, agent.belief);
    out << ",\"history\":[";
    for (std::size_t i = 0; i < agent.history.size(); ++i) {
        if (i) out << ',';
        out << '['; write_json_string(out, agent.history[i].first); out << ',';
        write_json_string(out, agent.history[i].second); out << ']';
    }
    out << "],\"tree\":"; tree_json(out, agent.tree.get()); out << '}';
}
int serve(std::istream& in, std::ostream& out) {
    std::string magic;
    in >> magic;
    if (magic != "POMCP1") throw std::runtime_error("Expected POMCP1 protocol");
    Config config;
    std::uint64_t seed;
    in >> config.max_depth >> config.planning_time >> config.num_sims
       >> config.discount_factor >> config.exploration_const
       >> config.num_visits_init >> config.value_init >> seed;
    std::string kind;
    in >> kind;
    std::unique_ptr<Model> model;
    if (kind == "TIGER") {
        double noise; in >> noise;
        model = std::make_unique<TigerModel>(noise);
    } else if (kind == "TABLE") {
        auto table = std::make_unique<TableModel>();
        std::size_t states, actions; in >> states >> actions;
        table->action_order.resize(actions);
        for (auto& action : table->action_order) in >> std::quoted(action);
        table->outcomes.resize(states, std::vector<std::vector<Outcome>>(actions));
        for (auto& row : table->outcomes) for (auto& choices : row) {
            std::size_t n; in >> n; choices.resize(n);
            for (auto& choice : choices)
                in >> choice.probability >> choice.next_state >> std::quoted(choice.observation) >> choice.reward >> choice.nsteps;
        }
        model = std::move(table);
    } else throw std::runtime_error("Unknown model kind");
    std::size_t count; in >> count;
    Particles initial;
    for (std::size_t i = 0; i < count; ++i) {
        int id; in >> id; initial.push_back(std::make_shared<IndexState>(id));
    }
    std::size_t prior_count; in >> prior_count;
    std::vector<Preference> preferences(prior_count);
    for (auto& preference : preferences)
        in >> std::quoted(preference.action) >> preference.visits >> preference.value;
    std::string rollout_action; in >> std::quoted(rollout_action);
    if (!in) throw std::runtime_error("Truncated setup");
    PythonRandom random(seed);
    Agent agent(initial);
    RolloutPolicy policy;
    if (!rollout_action.empty()) policy = [rollout_action](const StatePtr&, const History&, Random&) { return rollout_action; };
    ActionPrior prior;
    if (!preferences.empty()) prior = [preferences](const StatePtr&, const History&) { return preferences; };
    POMCP planner(*model, random, config, policy, prior);
    out << "{\"protocol\":\"POMCP1\"}" << std::endl;
    std::string command;
    while (in >> command) {
        try {
            if (command == "CLOSE") break;
            if (command == "PLAN") {
                const auto action = planner.plan(agent);
                out << "{\"action\":"; write_json_string(out, action);
                out << ",\"num_sims\":" << planner.last_num_sims() << ",\"snapshot\":";
                write_snapshot(out, agent); out << '}' << std::endl;
            } else if (command == "UPDATE") {
                Action action; Observation observation;
                in >> std::quoted(action) >> std::quoted(observation);
                agent.update_history(action, observation);
                planner.update(agent, action, observation);
                out << "{\"updated\":true,\"snapshot\":"; write_snapshot(out, agent); out << '}' << std::endl;
            } else if (command == "SNAPSHOT") {
                out << "{\"snapshot\":"; write_snapshot(out, agent); out << '}' << std::endl;
            } else throw std::runtime_error("Unknown command");
        } catch (const std::exception& error) {
            out << "{\"error\":"; write_json_string(out, error.what());
            out << ",\"snapshot\":"; write_snapshot(out, agent); out << '}' << std::endl;
        }
    }
    return 0;
}
} // namespace pomcp
