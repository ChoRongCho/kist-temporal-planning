#include "pomcp/ptrpg_stn.h"
#include "pomcp/models.h"
#include "pomcp/random.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>
using namespace pomcp;
static void require(bool v,const char* text){if(!v)throw std::runtime_error(text);}
static Expr fact(int i){Expr e;e.op="FACT";e.index=i;return e;}
static Effect set(int i){Effect e;e.op="SET";e.index=i;return e;}
static double value(double t,double deadline){return 1/(1+std::exp(-(-.5*std::log(t/(deadline+1-t))+1)));}
static std::shared_ptr<TemporalDefinition> definition(){
    auto d=std::make_shared<TemporalDefinition>();d->scale=1;
    d->facts={"(goal)","(shift-open)","(window)","(hidden)"};d->public_initial={1,2};
    d->groups={{{3},{{.5,{}},{.5,{3}}}}};d->goals={fact(0),fact(1)};
    Effect close=set(1);close.op="CLEAR";d->calendar={{5,set(2)},{60,close}};
    TemporalAction work;work.name="work";work.duration=10;work.reward=100;
    work.start={fact(2)};work.invariant={fact(1),fact(2)};work.end_effects={set(0)};
    TransitionOutcome success;success.name="done";success.probability=1;success.reward=100;
    work.outcomes={success};d->actions={work};return d;
}
int main(){try{
    PythonRandom rng(0);auto d=definition();TemporalModel model(d);PtrpgStnModel guided(model,0);
    auto s=model.initial_particle(rng);
    require(std::abs(guided.evaluate(s,{},rng)-value(10,60))<1e-12,"PTRPG logistic completion-time value changed");
    auto started=model.transition(s,"start:work").state;
    auto middle=model.transition(started,"__advance__").state;
    require(dynamic_cast<const TemporalState&>(*middle).now==5,"Fixture clock did not advance to calendar event");
    require(std::abs(guided.evaluate(middle,{},rng)-value(10,60))<1e-12,"Pending end lower bound was lost or duration counted twice");
    auto late=std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*s));late->now=55;late->calendar_cursor=1;
    require(!guided.temporally_consistent(late,"start:work"),"STN accepted an end beyond the shift");
    late->now=50;
    require(!guided.temporally_consistent(late,"start:work"),"STN accepted a final required fact cleared at the exact endpoint");
    auto terminal=std::make_shared<TemporalState>(*late);terminal->status="constraint_violation";
    require(guided.evaluate(terminal,{},rng)==0,"Failure must have zero search value");terminal->status="solved";
    require(guided.evaluate(terminal,{},rng)==1,"Goal termination must have value one");

    auto dd=definition();dd->goal_deadlines={{"required",8,fact(0)}};TemporalModel dm(dd);PtrpgStnModel dg(dm,0);
    auto ds=dm.initial_particle(rng);
    require(!dg.temporally_consistent(ds,"start:work"),"STN accepted blocking a required deadline");
    auto waiting=std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*ds));waiting->now=5;waiting->calendar_cursor=1;
    require(!dg.temporally_consistent(waiting,"__advance__"),"Wait jumped past an unmet required deadline");
    const auto dead_end=dg.temporal_dead_end_reason({waiting},{});
    require(dead_end.find("required at 8s (3s remaining)")!=std::string::npos,"Empty temporal action set lost its deadline reason");
    require(dg.temporal_dead_end_reason({},{}).empty(),"Empty belief was misclassified as a temporal dead end");
    require(dg.temporal_dead_end_reason({waiting,ds},{}).empty(),"A viable public state in the belief was ignored");
    auto private_variant=std::make_shared<TemporalState>(*waiting);private_variant->facts[3]=1-private_variant->facts[3];
    require(dg.temporal_dead_end_reason({waiting,private_variant},{})==dead_end,"Dead-end classification depends on private truth");
    auto past=std::make_shared<TemporalState>(*waiting);past->now=20;
    require(dg.temporally_consistent(past,"start:work"),"Historical deadline was incorrectly treated as an invariant");

    auto sd=definition();auto second=sd->actions[0];second.name="other";sd->actions.push_back(second);
    TemporalModel sm(sd);PtrpgStnModel sg(sm,0);auto ss=sm.initial_particle(rng);
    auto active=sm.transition(ss,"start:work").state;
    auto available=sg.actions(active,{});
    require(std::none_of(available.begin(),available.end(),[](const Action& a){return a.rfind("start:",0)==0;}),"Sequential mode expanded a concurrent start");

    auto hd=definition();hd->actions[0].end={fact(3)};TemporalModel hm(hd);PtrpgStnModel hg(hm,0);
    auto ha=std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*hm.initial_particle(rng)));
    auto hb=std::make_shared<TemporalState>(*ha);ha->facts[3]=0;hb->facts[3]=1;
    require(hg.actions(ha,{})==hg.actions(hb,{}),"STN action filter leaked the private world");

    auto ed=definition();ed->groups.clear();ed->actions[0].start_effects={set(3)};
    ed->actions[0].invariant.push_back(fact(3));ed->actions[0].end={fact(3)};
    TemporalModel em(ed);PtrpgStnModel eg(em,0);
    require(eg.temporally_consistent(em.initial_particle(rng),"start:work"),"STN ignored an invariant/end fact established at start");
    auto rd=definition();rd->public_initial.push_back(0);rd->goal_deadlines={{"required",10,fact(0)}};
    auto clear=set(0);clear.op="CLEAR";rd->actions[0].start_effects={clear};rd->actions[0].end_effects.clear();
    rd->actions[0].outcomes[0].probability=.9;TransitionOutcome restore;
    restore.name="restore";restore.probability=.1;restore.restore_start=true;rd->actions[0].outcomes.push_back(restore);
    TemporalModel rm(rd);PtrpgStnModel rg(rm,0);
    require(rg.temporally_consistent(rm.initial_particle(rng),"start:work"),"STN discarded a possible deadline-satisfying restoration outcome");

    auto nd=definition();nd->numeric_names={"(basket-count basket1)","(basket-capacity basket1)"};nd->numeric_initial={0,2};
    auto& a=nd->actions[0];a.duration=1;a.end_effects.clear();a.invariant={fact(1)};a.start.clear();
    Expr num;num.op="NUM";num.index=0;Expr cap;cap.op="NUM";cap.index=1;Expr less;less.op="LT";less.children={num,cap};a.start={less};
    Effect inc;inc.op="INC";inc.index=0;Expr one;one.op="CONST";one.value=1;inc.amount=one;
    Expr plus;plus.op="ADD";plus.children={num,one};Expr eq;eq.op="EQ";eq.children={plus,cap};
    Effect full=set(0);full.conditions={eq};a.outcomes[0].effects={inc,full};
    TemporalModel nm(nd);PtrpgStnModel ng(nm,0);
    require(std::abs(ng.evaluate(nm.initial_particle(rng),{},rng)-value(2,60))<1e-12,"Bounded numeric state was frozen instead of relaxed with exact variants");

    // In leaf-only mode physical applicability and concurrency stay with POMCP.
    PtrpgStnModel parallel(sm, 0, "legacy:optic", false);
    require(parallel.actions(active,{}) == sm.actions(active,{}), "Leaf mode changed available actions");
    const char* evaluators[] = {
        "ptrpg", "legacy:temporal_landmark", "legacy:optic", "legacy:sapa_min_slack", "legacy:lpg_time_threats",
        "legacy:til_relaxed", "legacy:sapa_maxspan", "legacy:sapa_sumspan", "legacy:window_work", "legacy:duration_work",
        "legacy:work_slack", "legacy:work_threats", "legacy:work_til"
    };
    for (const auto* name : evaluators) {
        PtrpgStnModel leaf(model, 0, name, false);
        const double score = leaf.evaluate(middle, {}, rng);
        require(std::isfinite(score) && score > 0 && score <= 1, "Invalid running-action leaf value");
        terminal->status = "solved";
        require(leaf.evaluate(terminal, {}, rng) == 1, "Solved leaf scored incorrectly");
        terminal->status = "constraint_violation";
        require(leaf.evaluate(terminal, {}, rng) == 0, "Failed leaf scored incorrectly");
    }
    PtrpgStnModel maximum(model, 0, "legacy:sapa_maxspan", false);
    require(std::abs(maximum.evaluate(middle,{},rng) - 1. / 6) < 1e-12,
            "Running duration must contribute only its remaining five seconds");
    PtrpgStnModel threats(dm, 0, "legacy:lpg_time_threats", false);
    require(std::abs(threats.evaluate(ds,{},rng) - .5) < 1e-12,
            "Per-goal deadline did not enter the PO temporal graph");

    // One stochastic initiation: the nominal graph uses only the most
    // probable outcome at a given leaf. A low-probability successful hold
    // must not become a second deterministic way to reach the goal.
    for (double success_probability : {.9, .1}) {
        auto hd = definition();
        hd->groups.clear();
        hd->goals = {fact(3)};
        auto& hold = hd->actions.front();
        hold.transition_at_start = true;
        hold.observe_outcome = true;
        hold.end_effects.clear();
        hold.outcomes.front().probability = success_probability;
        hold.outcomes.front().effects = {set(3)};
        TransitionOutcome failure;
        failure.name = "failed";
        failure.probability = 1 - success_probability;
        failure.finish_at_start = true;
        hold.outcomes.push_back(failure);
        TemporalModel hold_model(hd);
        PtrpgStnModel estimate(hold_model, 0, "legacy:optic", false);
        require(estimate.evaluate(hold_model.initial_particle(rng),{},rng) ==
                    (success_probability > .5 ? .5 : 0.),
                "Start outcomes were not evaluated as a single distribution");
    }

    auto sapa_definition = std::make_shared<TemporalDefinition>();
    sapa_definition->scale = 1;
    sapa_definition->facts = {"(ready)", "(done)"};
    sapa_definition->goals = {fact(1)};
    sapa_definition->public_initial = {0};
    TemporalAction sapa_task;
    sapa_task.name = "work";
    sapa_task.duration = 5;
    sapa_task.start = {fact(0)};
    sapa_task.end_effects = {set(1)};
    TransitionOutcome certain;
    certain.name = "done";
    certain.probability = 1;
    sapa_task.outcomes = {certain};
    sapa_definition->actions = {sapa_task};
    TemporalModel sapa_model(sapa_definition);
    PtrpgStnModel sapa_leaf(sapa_model, 0, "sapa_maxspan", false);
    require(std::abs(sapa_leaf.evaluate(sapa_model.initial_particle(rng), {}, rng) - 1. / 6) < 1e-12,
            "Sapa RTPG did not reach the delayed goal at five seconds");

    PtrpgStnModel sapa_sum(sapa_model, 0, "sapa_sumduration", false);
    require(std::abs(sapa_sum.evaluate(sapa_model.initial_particle(rng), {}, rng) - 1. / 6) < 1e-12,
            "Sapa Sum-Duration did not include the five-second achiever");

    auto sapa_timed = std::make_shared<TemporalDefinition>(*sapa_definition);
    sapa_timed->goal_deadlines = {{"work", 8, fact(1)}};
    TemporalModel sapa_timed_model(sapa_timed);
    PtrpgStnModel sapa_slack(sapa_timed_model, 0, "sapa_min_slack", false);
    auto sapa_state = sapa_timed_model.initial_particle(rng);
    require(std::abs(sapa_slack.evaluate(sapa_state, {}, rng) - 1. / 6) < 1e-12,
            "Sapa Min-Slack did not map a three-second slack at deadline eight");
    auto sapa_late = std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*sapa_state));
    sapa_late->now = 4;
    require(sapa_slack.evaluate(sapa_late, {}, rng) == 0,
            "Sapa Min-Slack failed to reject an unreachable goal deadline");

    auto uncertain = std::make_shared<TemporalDefinition>(*sapa_definition);
    auto failure = certain;
    failure.name = "missed";
    failure.probability = .1;
    failure.restore_start = true;
    uncertain->actions.front().outcomes.front().probability = .9;
    uncertain->actions.front().outcomes.push_back(failure);
    TemporalModel uncertain_model(uncertain);
    bool rejected = false;
    try {
        PtrpgStnModel unsupported(uncertain_model, 0, "sapa_maxspan", false);
    } catch (const std::invalid_argument&) {
        rejected = true;
    }
    require(rejected, "Reference Sapa silently projected stochastic outcomes");

    // Environment reward 100 must not contaminate the new leaf-only backup.
    TableModel table;table.action_order={"a"};table.outcomes={{{{1,0,"o",100,1}}}};
    Agent agent(Particles{std::make_shared<IndexState>(0)});Config config;config.num_sims=8;config.max_depth=2;config.discount_factor=1;
    POMCP planner(table,rng,config,[](const StatePtr&,const History&,Random&)->Action{throw std::runtime_error("Rollout was called");},{},
                  [](const StatePtr&,const History&,Random&){return .75;});
    planner.plan(agent);require(std::abs(agent.tree->find("a")->value-.75)<1e-6,"Intermediate reward entered PTRPG-only backup");
    std::cout<<"PTRPG/STN semantic tests passed\n";return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
