#include "pomcp/temporal.h"
#include "pomcp/random.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>

using namespace pomcp;
static void require(bool value, const char* text) { if (!value) throw std::runtime_error(text); }
struct Draw final : Random {
    double value; int calls = 0;
    explicit Draw(double v) : value(v) {}
    double uniform() override { ++calls; return value; }
    std::size_t below(std::size_t) override { return 0; }
};
static const TemporalState& state(const StatePtr& p) { return dynamic_cast<const TemporalState&>(*p); }
static int fact(const TemporalDefinition& d, const std::string& name) {
    auto it = std::find(d.facts.begin(), d.facts.end(), name);
    if (it == d.facts.end()) throw std::runtime_error("Missing test proposition: " + name);
    return int(it - d.facts.begin());
}
int main() {
    try {
        auto input = read_temporal(std::cin);
        TemporalModel model(input.definition);
        const auto& d = model.definition();
        auto initial = model.environment_initial(input.environment_hidden);
        Draw success(.1), wrong(.95), failure(.95);
        auto travelling = model.sample(initial, "start:navigate depot row1", success);
        require(success.calls == 0 && state(travelling.state).now == 0, "Outcome must be drawn at completion");
        auto arrived = model.sample(travelling.state, "__advance__", success);
        require(success.calls == 1, "Nondegenerate transition must sample one outcome");
        require(state(arrived.state).now == 25*d.scale, "Stochastic outcome changed duration");
        require(arrived.observation.find("[\"(at row1)\",true]") != std::string::npos,
                "Actual pose must be observed in the completion response");
        auto off_target = model.sample(travelling.state, "__advance__", wrong);
        require(state(off_target.state).facts[fact(d,"(at row2)")], "Wrong-destination outcome missing");
        require(state(off_target.state).known[fact(d,"(at row2)")] == 1, "Actual pose observation missing");
        require(off_target.observation.find("[\"(tomato-at t04 row2)\",true]") != std::string::npos,
                "Arrival sensing must concern the actual location");
        require(off_target.observation.find("(tomato-at t01 row1)") == std::string::npos,
                "Wrong arrival must not sense the intended location");
        auto inspected = model.sample(arrived.state, "start:inspect_ripeness t01 row1", success).state;
        inspected = model.sample(inspected, "__advance__", success).state;
        auto picking = model.sample(inspected, "start:pick_tomato t01 row1", success).state;
        auto picked = model.sample(picking, "__advance__", success);
        auto missed = model.sample(picking, "__advance__", failure);
        require(picked.reward == 10 && missed.reward == 0, "Only successful harvest earns reward");
        require(state(missed.state).status == "running", "Ordinary failure must not terminate the episode");
        require(state(missed.state).facts[fact(d,"(on-vine t01)")], "Failed pick must leave fruit on vine");
        require(state(missed.state).known[fact(d,"(hand-empty)")] == 1, "Failed pick must release the hand");
        require(missed.observation.find("[\"(holding-tomato t01)\",false]") != std::string::npos,
                "Pick failure must be observed at completion");
        auto legal = model.actions(missed.state, {});
        require(std::find(legal.begin(),legal.end(),"start:pick_tomato t01 row1") != legal.end(),
                "Observed failed pick must permit another attempt");
        auto retry = model.sample(missed.state,"start:pick_tomato t01 row1",success).state;
        require(model.sample(retry,"__advance__",success).reward == 10,"Retry must use the same transition model");

        // No observation means no automatic disclosure of the sampled effect.
        auto hidden_definition = std::make_shared<TemporalDefinition>(d);
        for (auto& a : hidden_definition->actions) if (a.name == "pick_tomato t01 row1") {
            a.observations.clear(); a.observe_outcome = false;
        }
        TemporalModel hidden_model(hidden_definition);
        auto hidden_pick = hidden_model.sample(picking,"__advance__",success);
        require(state(hidden_pick.state).facts[fact(d,"(holding-tomato t01)")],"Physical outcome missing");
        require(state(hidden_pick.state).known[fact(d,"(holding-tomato t01)")] == -1,
                "Sampled outcome leaked into agent knowledge without observation");

        // Probe each physical failure at a reachable state, then take its
        // successful branch to prepare the next test. This is Env verification,
        // never a planner policy or a supplied plan for POMCP.
        int physical_failures = 0;
        auto finished = [&](StatePtr s, const std::string& name, Random& draw) {
            s = model.sample(s, "start:" + name, draw).state;
            for (int i=0;i<30;++i) {
                auto result = model.sample(s, "__advance__", draw);
                if (result.observation.find("\"" + name + "\"") != std::string::npos) return result;
                require(state(result.state).status == "running", "Preparation crossed a deadline");
                s = result.state;
            }
            throw std::runtime_error("Action never completed: " + name);
        };
        auto failure_probe = [&](const StatePtr& before, const std::string& name) {
            auto attempted = model.sample(before, "start:" + name, failure);
            require(attempted.reward == 0, "Work reward must not be paid at start");
            require(state(attempted.state).now == state(before).now, "Starting must not advance time");
            const auto failed = finished(before, name, failure);
            require(state(failed.state).status == "running" && failed.reward == 0,
                    "Ordinary physical failure must neither terminate nor receive constraint punishment");
            require(state(failed.state).facts == state(before).facts && state(failed.state).numbers == state(before).numbers,
                    "Failure must restore reservations without producing work effects");
            require(state(failed.state).now > state(before).now && state(failed.state).pending.empty(),
                    "Failed action must consume its full duration and release its pending action");
            require(state(failed.state).scheduled.size() == state(before).scheduled.size(),
                    "Failure must not create delayed success effects");
            require(failed.observation.find("[\"" + name + "\",\"failed\"]") != std::string::npos,
                    "Failure outcome must be observed in the completion packet");
            const auto available = model.actions(failed.state, {});
            if (std::find(available.begin(), available.end(), "start:" + name) == available.end())
                throw std::runtime_error("Failed action did not permit retry: " + name);
            ++physical_failures;
        };
        auto cursor = initial;
        auto perform = [&](const std::string& name, bool probe=true) {
            if (probe) failure_probe(cursor, name);
            auto result = finished(cursor, name, success);
            require(state(result.state).status != "constraint_violation", "Successful preparation violated constraints");
            cursor = result.state;
        };
        perform("open_hive hive1 depot");
        perform("load_basket basket1 depot");
        cursor = finished(cursor, "navigate depot row1", success).state;
        perform("press_water_switch stem1 row1");
        perform("inspect_ripeness t01 row1", false);
        perform("pick_tomato t01 row1");
        perform("scan_quality t01 row1", false);
        // A rotten fruit is a separate valid test world; do not change p1's truth.
        auto rotten = std::make_shared<TemporalState>(state(cursor));
        rotten->facts[fact(d,"(fresh t01)")]=0; rotten->known[fact(d,"(fresh t01)")]=0;
        rotten->facts[fact(d,"(rotten t01)")]=1; rotten->known[fact(d,"(rotten t01)")]=1;
        rotten->modified[fact(d,"(fresh t01)")]=1; rotten->modified[fact(d,"(rotten t01)")]=1;
        failure_probe(rotten, "discard_tomato t01");
        perform("place_in_basket t01 basket1");
        for (const auto& t : {"t02", "t03"}) {
            perform(std::string("inspect_ripeness ")+t+" row1", false);
            perform(std::string("pick_tomato ")+t+" row1", false);
            perform(std::string("scan_quality ")+t+" row1", false);
            perform(std::string("place_in_basket ")+t+" basket1", false);
        }
        cursor = finished(cursor, "navigate row1 row2", success).state;
        perform("press_water_switch stem2 row2", false);
        for (const auto& t : {"t04", "t05"}) {
            perform(std::string("inspect_ripeness ")+t+" row2", false);
            perform(std::string("pick_tomato ")+t+" row2", false);
            perform(std::string("scan_quality ")+t+" row2", false);
            perform(std::string("place_in_basket ")+t+" basket1", false);
        }
        cursor = finished(cursor, "navigate row2 packing", success).state;
        perform("unload_basket basket1");
        perform("place_basket basket1 packing");
        perform("pack_tomato t01 basket1 box1 packing");
        for (const auto& t : {"t02", "t03", "t04", "t05"})
            perform(std::string("pack_tomato ")+t+" basket1 box1 packing", false);
        perform("send_box_to_conveyor box1 packing");
        cursor = finished(cursor, "navigate packing depot", success).state;
        while (state(cursor).now < 12600*d.scale) cursor = model.sample(cursor,"__advance__",success).state;
        perform("close_hive hive1 depot");
        require(state(cursor).status == "solved", "Nominal success branches must still satisfy the original goals");

        // Fallen fruit is a fixture only (this no-event benchmark never creates it).
        auto fallen = std::make_shared<TemporalState>(state(arrived.state));
        fallen->facts[fact(d,"(fallen t01)")]=1; fallen->known[fact(d,"(fallen t01)")]=1;
        failure_probe(fallen, "pick_fallen_tomato t01 row1");
        auto trash = finished(fallen,"pick_fallen_tomato t01 row1",success);
        failure_probe(trash.state, "discard_fallen_tomato t01");
        require(physical_failures == 13, "Every non-navigation physical action must have a failure test");

        // Failed watering consumes ten seconds, leaves the dose unchanged, and
        // permits immediate retry. Only success starts the 1800-second timer.
        auto repeated = std::make_shared<TemporalState>(state(arrived.state));
        auto number_id = [&](const std::string& n) {
            auto it=std::find(d.numeric_names.begin(),d.numeric_names.end(),n);
            require(it!=d.numeric_names.end(),"Missing numeric fluent");return int(it-d.numeric_names.begin());
        };
        const int target=number_id("(water-target stem1)"), delivered=number_id("(water-delivered stem1)");
        repeated->numbers[target]=2;
        auto dry=finished(repeated,"press_water_switch stem1 row1",failure);
        require(state(dry.state).now==35*d.scale && state(dry.state).numbers[delivered]==0 && state(dry.state).scheduled.empty(),
                "Failed watering created a dose or cooldown");
        auto wet=finished(dry.state,"press_water_switch stem1 row1",success);
        require(state(wet.state).now==45*d.scale && state(wet.state).numbers[delivered]==1,
                "Successful retry must credit exactly one dose at its end");
        require(!state(wet.state).facts[fact(d,"(water-ready stem1)")] &&
                !state(wet.state).facts[fact(d,"(water-complete stem1)")], "Early completion or missing cooldown");
        require(state(wet.state).scheduled.size()==1 && state(wet.state).scheduled[0].time==1845*d.scale,
                "Cooldown must start at successful button completion");
        auto cooling=finished(wet.state,"inspect_ripeness t01 row1",success).state;
        // The actual task now fails if the mandatory opening is omitted. Keep
        // that obligation while independently testing the later cooldown tick.
        cooling=finished(cooling,"navigate row1 depot",success).state;
        cooling=finished(cooling,"open_hive hive1 depot",success).state;
        cooling=finished(cooling,"navigate depot row1",success).state;
        while(state(cooling).now<1845*d.scale) cooling=model.sample(cooling,"__advance__",success).state;
        require(state(cooling).facts[fact(d,"(water-ready stem1)")],"Cooldown did not release at the exact boundary");
        auto last=finished(cooling,"press_water_switch stem1 row1",success);
        require(state(last.state).numbers[delivered]==2 && state(last.state).facts[fact(d,"(water-complete stem1)")],
                "Final successful dose must establish the fact goal");

        // A timer is part of the symbolic temporal state, including its amount
        // and guard. Cache keys must distinguish different scheduled effects.
        auto timer_a=std::make_shared<TemporalState>(state(wet.state));
        auto timer_b=std::make_shared<TemporalState>(*timer_a);
        timer_b->scheduled[0].effects[0].amount.value=2;
        require(timer_a->key()!=timer_b->key() && timer_a->public_key()!=timer_b->public_key(),
                "Scheduled effect data omitted from state/cache identity");
        auto hidden_a=std::make_shared<TemporalState>(state(picking));
        auto hidden_b=std::make_shared<TemporalState>(*hidden_a);
        hidden_b->pending[0].restore_facts[0].truth=!hidden_b->pending[0].restore_facts[0].truth;
        require(hidden_a->public_key()==hidden_b->public_key() && hidden_a->key()!=hidden_b->key(),
                "Public key leaked saved hidden truth or full key omitted it");

        // Rollback compensates only its own numeric reservation and leaves
        // concurrent unrelated completions in place.
        auto concurrent=std::make_shared<TemporalDefinition>();
        concurrent->scale=1; concurrent->facts={"(reserved)","(other-done)","(goal)"};
        concurrent->public_initial={0}; concurrent->numeric_names={"(counter)"}; concurrent->numeric_initial={0};
        Expr unfinished; unfinished.op="FACT"; unfinished.index=2; concurrent->goals={unfinished};
        Effect clear; clear.op="CLEAR"; clear.index=0;
        Effect inc; inc.op="INC"; inc.index=0; inc.amount.op="CONST"; inc.amount.value=1;
        TransitionOutcome good; good.name="succeeded"; good.probability=.9;
        TransitionOutcome bad; bad.name="failed"; bad.probability=.1; bad.restore_start=true;
        TemporalAction reserve; reserve.name="reserve"; reserve.duration=2; reserve.reward=0;
        reserve.start_effects={clear,inc}; reserve.outcomes={good,bad}; reserve.observe_outcome=true;
        TemporalAction other; other.name="other"; other.duration=1; other.reward=0;
        inc.amount.value=3; other.start_effects={inc};
        Effect done; done.op="SET"; done.index=1; other.end_effects={done};
        concurrent->actions={reserve,other}; TemporalModel cm(concurrent);
        auto cs=cm.environment_initial({});
        cs=cm.sample(cs,"start:reserve",success).state;
        cs=cm.sample(cs,"start:other",success).state;
        cs=cm.sample(cs,"__advance__",success).state;
        cs=cm.sample(cs,"__advance__",failure).state;
        require(state(cs).numbers[0]==3 && state(cs).facts[0] && state(cs).facts[1],
                "Rollback undid a concurrent action's result");
        auto unknown=std::make_shared<TemporalState>(state(cm.environment_initial({})));
        unknown->known[0]=-1;
        auto us=cm.sample(unknown,"start:reserve",success).state;
        us=cm.sample(us,"__advance__",failure).state;
        require(state(us).facts[0] && state(us).known[0]==-1 && state(us).modified[0]==0,
                "Rollback leaked a previously unknown fact or erased its knowledge history");

        PythonRandom rng(123);
        std::map<std::string,int> counts;
        for (int i=0;i<5000;++i) {
            const auto step=model.sample(travelling.state,"__advance__",rng);
            int occupied=0;
            for (const auto& l : {"depot","row1","row2","packing"}) if (state(step.state).facts[fact(d,std::string("(at ")+l+")")]) {
                ++counts[l]; ++occupied;
            }
            require(occupied==1,"Navigation must end at exactly one location");
        }
        require(counts["row1"]>4380 && counts["row1"]<4620,"Success frequency does not match 0.9");
        for (const auto& l : {"depot","row2","packing"})
            require(counts[l]>100 && counts[l]<240,"Failure destination mass is not uniformly split");

        auto deterministic = std::make_shared<TemporalDefinition>(d);
        for (auto& a : deterministic->actions) for (std::size_t i=0;i<a.outcomes.size();++i) a.outcomes[i].probability=i==0?1:0;
        TemporalModel deterministic_model(deterministic);
        Draw unused(.99);
        auto det=deterministic_model.sample(travelling.state,"__advance__",unused);
        require(unused.calls==0 && state(det.state).facts[fact(d,"(at row1)")],
                "Probability-one transition must be deterministic without consuming RNG");

        Environment a(model,input.environment_hidden,2),b(model,input.environment_hidden,2);
        a.step("start:navigate depot row1"); b.step("start:navigate depot row1");
        for(int i=0;i<100;++i) model.sample(travelling.state,"__advance__",rng);
        auto ea=a.step("__advance__"),eb=b.step("__advance__");
        require(ea.observation==eb.observation && ea.reward==eb.reward,
                "Search RNG usage must not change actual environment outcomes");
        PythonRandom same_rng(2);
        auto sa=model.sample(initial,"start:navigate depot row1",same_rng);
        auto sb=model.sample(sa.state,"__advance__",same_rng);
        require(sb.observation==ea.observation && sb.reward==ea.reward,
                "Env and simulator must use the same transition/observation semantics");
        // Conditional outcome guards use pre-end public knowledge, not the
        // post-end common effects, and are never treated as unconditional.
        {
        auto cd=std::make_shared<TemporalDefinition>();cd->scale=1;
        cd->facts={"(mode)","(x)","(goal)"};
        Expr mode;mode.op="FACT";mode.index=0;Expr goal;goal.op="FACT";goal.index=2;cd->goals={goal};
        Expr not_mode;not_mode.op="NOT";not_mode.children={mode};Expr yes;yes.op="TRUE";
        Effect set_mode;set_mode.op="SET";set_mode.index=0;
        Effect add;add.op="SET";add.index=1;add.conditions={mode};
        Effect del;del.op="CLEAR";del.index=1;del.conditions={not_mode};
        TemporalAction conditional;conditional.name="conditional";conditional.duration=1;
        conditional.end_effects={set_mode};conditional.observations={{yes,1}};
        TransitionOutcome one;one.name="one";one.probability=.5;one.effects={add,del};
        auto two=one;two.name="two";conditional.outcomes={one,two};cd->actions={conditional};
        TemporalModel cm(cd);auto cs=cm.initial_particle(rng);
        auto cr=cm.sample(cm.sample(cs,"start:conditional",rng).state,"__advance__",rng);
        require(!state(cr.state).facts[1] && state(cr.state).known[1]==0,
                "Conditional outcome inference ignored its guard or used post-end values");
        cd=std::make_shared<TemporalDefinition>(*cd);cd->groups={{{0},{{.5,{}},{.5,{0}}}}};
        cd->actions[0].end_effects.clear();cd->actions[0].observations.clear();
        TemporalModel unknown(cd);cs=unknown.initial_particle(rng);
        cr=unknown.sample(unknown.sample(cs,"start:conditional",rng).state,"__advance__",rng);
        require(state(cr.state).known[1]==-1,"Conditional inference disclosed an unknown guard's private value");
        }
        std::cout << "{\"status\":\"passed\",\"samples\":5000,\"destinations\":{";
        bool first=true; for(const auto& x:counts){if(!first)std::cout<<',';first=false;std::cout<<'\"'<<x.first<<"\":"<<x.second;}
        std::cout<<"}}\n";
        return 0;
    } catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
}
