#include "pomcp/temporal.h"
#include "pomcp/envs/domain_env.h"
#include "pomcp/protocol.h"
#include "pomcp/random.h"
#include "pomcp/tomato_rollout.h"
#include "pomcp/ptrpg_stn.h"
#include <chrono>
#include <algorithm>
#include <iomanip>
#include <iostream>
#include <stdexcept>

namespace pomcp {
namespace {
void string(std::ostream& out, const std::string& text) { write_json_string(out, text); }
void trace(std::ostream& out, int decision, const Action& action, const Feedback& f,
           const TemporalDefinition& d, double total, int sims, double wall) {
    out << "{\"event\":\"step\",\"decision\":" << decision << ",\"action\":";
    string(out, action);
    out << ",\"model_time\":" << std::setprecision(17) << double(f.time) / d.scale
        << ",\"observation\":" << f.observation << ",\"reward\":" << f.reward
        << ",\"total_reward\":" << total << ",\"num_sims\":" << sims
        << ",\"planning_seconds\":" << wall << ",\"environment_status\":";
    string(out, f.status); out << '}' << std::endl;
}
}
int run_temporal(std::istream& in, std::ostream& out, Config config, int steps, int particles,
                 std::uint64_t seed, double decision_limit, bool check_only, bool replay, bool trace_search,
                 const std::string& rollout_mode, int guide_prior_visits, const std::string& belief_update,
                 std::uint64_t environment_seed, bool ptrpg_stn, const std::string& heuristic) {
    if (particles <= 0 || steps <= 0) throw std::runtime_error("Particle/step counts must be positive");
    if (belief_update != "tree" && belief_update != "factorized" && belief_update != "reachable") throw std::runtime_error("Unknown belief update mode");
    auto input = read_temporal(in);
    auto model_owner = std::make_shared<TemporalModel>(input.definition);
    const auto& model = *model_owner;
    const auto& d = model.definition();
    const auto& profile = environment_profile(input.domain_name);
    std::unique_ptr<PtrpgStnModel> temporal_search;
    if (ptrpg_stn && (input.domain_name != "tomato-po" || !heuristic.empty()))
        throw std::runtime_error("The original sequential --ptrpg-stn mode supports Tomato PO only and takes no --heuristic option");
    if (ptrpg_stn || !heuristic.empty()) {
        if (rollout_mode != "random" || guide_prior_visits)
            throw std::runtime_error("Temporal leaf evaluation replaces rollout and cannot use an action prior");
        temporal_search = std::make_unique<PtrpgStnModel>(model, seed, ptrpg_stn ? "ptrpg" : heuristic, ptrpg_stn);
    }
    if (check_only) {
        out << "{\"event\":\"result\",\"status\":\"input_valid\",\"ground_actions\":" << d.actions.size()
            << ",\"facts\":" << d.facts.size() << ",\"prior_groups\":" << d.groups.size()
            << ",\"environment\":";
        string(out, profile.type); out << ",\"domain\":"; string(out, input.domain_name);
        out << ",\"instance\":"; string(out, input.instance_name); out << '}' << std::endl;
        return 0;
    }
    if (d.fully_observed && !replay)
        throw std::runtime_error("MDP input currently supports environment replay; a planner is not connected");
    if (belief_update == "factorized" && model.has_stochastic_transitions())
        throw std::runtime_error("factorized belief update supports deterministic transitions only; use tree for stochastic actions");
    if (belief_update == "reachable") model.validate_reachable_filter();
    auto env = make_environment(model_owner, input, environment_seed);
    // Ground truth leaves scope before the planner and its particles are built.
    input.environment_hidden.clear(); input.environment_hidden.shrink_to_fit();
    PythonRandom random(seed);
    Particles initial;
    for (int i = 0; i < particles; ++i) initial.push_back(model.initial_particle(random));
    Agent agent(initial);
    if (rollout_mode != "random" && rollout_mode != "tomato") throw std::runtime_error("Unknown rollout policy");
    TomatoRollout guide(model);
    ActionPrior action_prior;
    if (rollout_mode == "tomato" && guide_prior_visits > 0) {
        action_prior = [&model, &guide, guide_prior_visits](const StatePtr& state, const History& history) {
            const auto preferred = guide.choose(state, model.actions(state, history));
            return std::vector<Preference>{{preferred, guide_prior_visits, guide.optimistic_value(state)}};
        };
    }
    const Model& search_model=temporal_search ? static_cast<const Model&>(*temporal_search) : static_cast<const Model&>(model);
    LeafEvaluator leaf;
    if(temporal_search)leaf=[&](const StatePtr& s,const History& h,Random& r){return temporal_search->evaluate(s,h,r);};
    POMCP planner(search_model, random, config, rollout_mode == "tomato" ? guide.policy() : RolloutPolicy{}, action_prior,leaf);
    out << "{\"event\":\"ready\",\"ground_actions\":" << d.actions.size()
        << ",\"particles\":" << particles << ",\"time_scale\":" << d.scale << ",\"rollout_policy\":";
    string(out, temporal_search ? "disabled" : rollout_mode); out << ",\"belief_update\":"; string(out, belief_update);
    out << ",\"prior_visits\":" << (rollout_mode == "tomato" ? guide_prior_visits : 0)
        << ",\"tree_action_order\":\"model\",\"tree_rejuvenation\":\"none\",\"extra_search_batches\":false,\"environment\":";
    string(out, env->profile().type); out << ",\"domain\":"; string(out, env->domain_name());
    out << ",\"instance\":"; string(out, env->instance_name());
    out << ",\"leaf_heuristic\":"; string(out, ptrpg_stn ? "ptrpg" : heuristic);
    out << ",\"ptrpg_stn\":" << (ptrpg_stn ? "true" : "false") << '}' << std::endl;
    double total_reward = 0;
    int decisions = 0, rejected = 0;
    std::string status = "step_limit", reason;
    using Clock = std::chrono::steady_clock;
    for (int i = 0; i < steps; ++i) {
        Action action;
        double elapsed = 0;
        int simulations = 0, search_batches = 0;
        if (replay) {
            std::string command;
            if (!(in >> command)) { status = env->status() == "running" ? "replay_complete" : env->status(); break; }
            if (command == "ACTIONS") {
                out << "{\"event\":\"available_actions\",\"actions\":[";
                auto actions = env->available_actions();
                for (std::size_t k = 0; k < actions.size(); ++k) {
                    if (k) out << ','; string(out, actions[k]);
                }
                out << "]}" << std::endl;
                continue;
            }
            if (command != "STEP" || !(in >> std::quoted(action))) throw std::runtime_error("Expected STEP command in replay");
        } else {
            out << "{\"event\":\"decision_started\",\"decision\":" << i + 1 << '}' << std::endl;
            const auto start = Clock::now();
            model.configure_public_cache(true);
            guide.clear_cache();
            model.reset_diagnostics(trace_search);
            if(temporal_search)temporal_search->reset_diagnostics();
            if(temporal_search) {
                const auto dead_end=temporal_search->temporal_dead_end_reason(agent.belief,agent.history);
                if(!dead_end.empty()) { status="temporal_dead_end"; reason=dead_end; break; }
            }
            try {
                action = planner.plan(agent);
                simulations = planner.last_num_sims();
                search_batches = 1;
            }
            catch (const std::exception& e) { status = "search_failed"; reason = e.what(); break; }
            elapsed = std::chrono::duration<double>(Clock::now() - start).count();
            if(temporal_search) {
                const auto& stats=temporal_search->diagnostics();
                out<<"{\"event\":\"temporal_search_diagnostics\",\"decision\":"<<i+1
                   <<",\"leaf_evaluations\":"<<stats.evaluations<<",\"last_leaf_value\":"<<stats.last_value
                   <<",\"stn_checks\":"<<stats.stn_checks<<",\"stn_rejected\":"<<stats.stn_rejected
                   <<",\"serial_rejected\":"<<stats.serial_rejected;
                if (ptrpg_stn)
                    out << ",\"ptrpg_evaluations\":" << stats.evaluations
                        << ",\"last_ptrpg_value\":" << stats.last_value;
                out << ",\"tree_value\":";
                string(out, ptrpg_stn ? "ptrpg_only" : "leaf_only");
                out << '}' << std::endl;
            }
            if (decision_limit > 0 && elapsed > decision_limit) { status = "decision_time_limit"; reason = "Planning response deadline exceeded"; break; }
            if (trace_search) {
                const auto& stats = model.diagnostics();
                out << "{\"event\":\"search_diagnostics\",\"decision\":" << i + 1 << ",\"selected\":";
                string(out, action);
                out << ",\"num_sims\":" << simulations << ",\"search_batches\":" << search_batches << ",\"samples\":" << stats.samples
                    << ",\"terminal_samples\":" << stats.terminal_samples
                    << ",\"positive_reward_events\":" << stats.positive_reward_events
                    << ",\"sample_reward_sum\":" << stats.reward_sum << ",\"failures\":{";
                bool first = true;
                for (const auto& item : stats.failures) {
                    if (!first) out << ',';
                    first = false; string(out, item.first); out << ':' << item.second;
                }
                out << "},\"root_actions\":[";
                first = true;
                for (const auto& item : agent.tree->children) {
                    if (!first) out << ',';
                    first = false; out << "{\"action\":"; string(out, item.first);
                    out << ",\"visits\":" << item.second->visits << ",\"q\":" << std::setprecision(17) << item.second->value << '}';
                }
                out << "]}" << std::endl;
            }
        }
        Feedback feedback;
        try { feedback = env->step(action); }
        catch (const std::exception& e) {
            if (!replay) { status = "invalid_action"; reason = e.what(); break; }
            ++rejected;
            out << "{\"event\":\"rejected\",\"status\":\"invalid_action\",\"action\":";
            string(out, action); out << ",\"reason\":"; string(out, e.what());
            out << ",\"model_time\":" << double(env->now()) / d.scale << '}' << std::endl;
            continue;
        }
        ++decisions;
        total_reward += feedback.reward;
        trace(out, decisions, action, feedback, d, total_reward, simulations, elapsed);
        if (feedback.status != "running") { status = feedback.status; reason = feedback.reason; break; }
        if (!replay) {
            agent.update_history(action, feedback.observation);
            if (trace_search) {
                const auto* selected = agent.tree->find(action);
                out << "{\"event\":\"belief_update_diagnostics\",\"decision\":" << decisions
                    << ",\"particles\":" << agent.belief.size() << ",\"observation_branches\":[";
                bool first = true;
                if (selected) for (const auto& branch : selected->children) {
                    if (!first) out << ',';
                    first = false;
                    out << "{\"observation\":" << branch.first << ",\"particles\":" << branch.second->belief.size() << '}';
                }
                out << "]}" << std::endl;
            }
            const auto update_started = Clock::now();
            bool reused_tree = true;
            FilterDiagnostics filter_stats;
            try {
                if (belief_update == "factorized" || belief_update == "reachable") {
                    const double remaining = decision_limit > 0 ? decision_limit - elapsed : 0;
                    if (decision_limit > 0 && remaining <= 0) throw std::runtime_error("Belief update response deadline exceeded");
                    auto posterior = belief_update == "reachable"
                        ? model.reachable_posterior(agent.belief, action, feedback, std::size_t(particles), random, filter_stats, remaining)
                        : model.posterior(agent.belief.front(), action, feedback, std::size_t(particles), random, remaining);
                    std::unique_ptr<VNode> next_root;
                    if (auto* q = agent.tree->find(action))
                        for (auto& branch : q->children) if (branch.first == feedback.observation) {
                            next_root = std::move(branch.second); break;
                        }
                    reused_tree = bool(next_root);
                    agent.belief = std::move(posterior);
                    agent.tree = std::move(next_root);
                    if (agent.tree) {
                        agent.tree->history = agent.history;
                        agent.tree->belief = copy_particles(agent.belief);
                    }
                } else {
                    planner.update(agent, action, feedback.observation);
                }
            }
            catch (const std::exception& e) {
                reason = e.what();
                status = reason == "Belief update response deadline exceeded" ? "decision_time_limit" : "search_failed";
                break;
            }
            out << "{\"event\":\"belief_updated\",\"decision\":" << i + 1 << ",\"mode\":";
            string(out, belief_update);
            out << ",\"particles\":" << agent.belief.size() << ",\"tree_reused\":" << (reused_tree ? "true" : "false")
                << ",\"seconds\":" << std::chrono::duration<double>(Clock::now() - update_started).count();
            if (belief_update == "reachable")
                out << ",\"source_particles\":" << filter_stats.sources << ",\"candidate_particles\":" << filter_stats.candidates
                    << ",\"retained_candidates\":" << filter_stats.retained << ",\"unique_states\":" << filter_stats.unique
                    << ",\"propagated_without_refresh\":" << filter_stats.propagated_without_refresh
                    << ",\"effective_samples\":" << filter_stats.effective_samples << ",\"evidence_probability\":" << filter_stats.evidence_probability;
            out << '}' << std::endl;
            out << "{\"event\":\"decision_finished\",\"decision\":" << i + 1 << '}' << std::endl;
        }
    }
    out << "{\"event\":\"result\",\"status\":"; string(out, status);
    out << ",\"reason\":"; string(out, reason);
    out << ",\"decisions\":" << decisions << ",\"rejected\":" << rejected
        << ",\"total_reward\":" << total_reward << ",\"model_time\":" << double(env->now()) / d.scale << '}' << std::endl;
    return status == "invalid_action" ? 1 : 0;
}
} // namespace pomcp
