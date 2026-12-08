#include "pomcp/temporal.h"
#include "pomcp/random.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <set>
using namespace pomcp;
static void check(bool x,const char* message){if(!x)throw std::runtime_error(message);}
static Expr fact(int id){Expr e;e.op="FACT";e.index=id;return e;}
static Expr always(){Expr e;e.op="TRUE";return e;}
static Effect set(int id){Effect e;e.op="SET";e.index=id;return e;}
static TemporalAction look(std::string name,std::vector<int> ids){
 TemporalAction a;a.name=std::move(name);a.duration=1;a.reward=0;
 for(int id:ids)a.observations.push_back({always(),id});return a;
}
static Feedback complete(Environment& env,const Action& name){env.step("start:"+name);return env.step("__advance__");}
static Particles update(const TemporalModel& m,Particles prior,const Action& a,const Feedback& f,Random& rng,FilterDiagnostics& stats){
 return m.reachable_posterior(prior,a,f,1024,rng,stats,3);
}
static void ratio(double x,double expected,const char* msg){check(std::abs(x-expected)<1e-10,msg);}
static int count(const Particles& ps,int id){int result=0;for(const auto& p:ps)result+=dynamic_cast<const TemporalState&>(*p).facts.at(id);return result;}
int main(){try{
 PythonRandom rng(42);FilterDiagnostics stats;
 // Forty simultaneous exact observations are rare (2^-40) under the prior.
 // Even an empirical particle pool missing that packet must be conditionable
 // from the declared independent prior, retaining other unknown variables.
 auto d=std::make_shared<TemporalDefinition>();d->scale=1;
 for(int i=0;i<53;++i){d->facts.push_back("(bit"+std::to_string(i)+")");d->groups.push_back({{i},{{.5,{}},{.5,{i}}}});}
 d->groups[40].alternatives={ {.75,{}},{.25,{40}} };
 d->facts.push_back("(goal)");d->goals={fact(53)};
 std::vector<int> observed;std::vector<int> truth;
 for(int i=0;i<40;++i){observed.push_back(i);if(i%2==0)truth.push_back(i);}
 d->actions={look("look",observed),look("idle",{})};TemporalModel model(d);model.validate_reachable_filter();Environment env(model,truth);
 // An uninformative start must preserve every propagated empirical source,
 // including its multiplicity, even if the search tree has no samples at all.
 Particles diverse;std::multiset<std::string> expected,actual;
 for(int i=0;i<1024;++i) {
  auto p=model.initial_particle(rng);diverse.push_back(p);
  expected.insert(model.transition(p,"start:look").state->key());
 }
 Environment empty_response_env(model,truth);
 auto uninformative=empty_response_env.step("start:look");
 auto unchanged=update(model,diverse,"start:look",uninformative,rng,stats);
 for(const auto& p:unchanged)actual.insert(p->key());
 check(actual==expected,"Uninformative propagation changed the empirical prior mixture");
 check(stats.sources==1024 && stats.retained==1024 && stats.propagated_without_refresh==1024,"Propagation did not consider every prior source");
 Particles prior(1024,model.environment_initial({}));
 auto start=env.step("start:look");prior=update(model,prior,"start:look",start,rng,stats);
 auto feedback=env.step("__advance__");auto post=update(model,prior,"__advance__",feedback,rng,stats);
 ratio(stats.evidence_probability,std::pow(.5,40),"Exact rare observation likelihood lost");
 check(stats.unique>850,"Unobserved initial-factor diversity collapsed");
 check(count(post,40)>190 && count(post,40)<320,"Unobserved nonuniform prior was not retained");
 for(const auto& p:post){const auto& s=dynamic_cast<const TemporalState&>(*p);
  for(int i=0;i<40;++i)check(s.facts[i]==(i%2==0) && s.known[i]==int(i%2==0),"Posterior contradicts exact observation");
  for(int i=40;i<53;++i)check(s.known[i]==-1,"Refresh revealed an unobserved fact");
 }
 for(int i=0;i<3;++i){auto f=env.step("start:idle");post=update(model,post,"start:idle",f,rng,stats);f=env.step("__advance__");post=update(model,post,"__advance__",f,rng,stats);}
 check(stats.unique>850,"Uninformative updates destroyed latent diversity");
 auto f=env.step("start:look");post=update(model,post,"start:look",f,rng,stats);f=env.step("__advance__");f.observed_facts[0]=false;
 bool rejected=false;try{update(model,post,"__advance__",f,rng,stats);}catch(const std::runtime_error&){rejected=true;}
 check(rejected,"Contradictory observation was silently made uniform/repaired");

 // Correlated attributes: P(fresh | ripe)=.375/(.125+.375)=.75.
 auto cd=std::make_shared<TemporalDefinition>();cd->scale=1;cd->facts={"(ripe)","(fresh)","(goal)"};cd->goals={fact(2)};
 cd->groups={{{0,1},{{.5,{}},{.125,{0}},{.375,{0,1}}}}};cd->actions={look("inspect",{0})};TemporalModel cm(cd);cm.validate_reachable_filter();Environment ce(cm,{0,1});
 prior=Particles(1024,cm.environment_initial({}));f=ce.step("start:inspect");prior=update(cm,prior,"start:inspect",f,rng,stats);f=ce.step("__advance__");post=update(cm,prior,"__advance__",f,rng,stats);
 ratio(stats.evidence_probability,.5,"Correlated attribute evidence probability wrong");
 check(count(post,0)==1024 && count(post,1)>700 && count(post,1)<835,"Conditional correlated prior weights wrong");

 // Tomato class totals are unknown. An unripe observation for one fruit
 // must not identify the qualities of the other fruit in the posterior.
 auto qd=std::make_shared<TemporalDefinition>();qd->scale=1;
 qd->facts={"(ripe t01)","(fresh t01)","(resolved t01)","(ripe t02)","(fresh t02)","(resolved t02)","(goal)"};
 qd->goals={fact(6)};
 qd->groups={{{0,1,2},{{1./3,{0,1}},{1./3,{1,2}},{1./3,{0}}}},
             {{3,4,5},{{1./3,{3,4}},{1./3,{4,5}},{1./3,{3}}}}};
 qd->actions={look("inspect",{0})};TemporalModel qm(qd);qm.validate_reachable_filter();Environment qe(qm,{1,2,3,4});
 prior.clear();for(int i=0;i<1024;++i)prior.push_back(qm.initial_particle(rng));
 f=qe.step("start:inspect");prior=update(qm,prior,"start:inspect",f,rng,stats);
 f=qe.step("__advance__");post=update(qm,prior,"__advance__",f,rng,stats);
 check(count(post,0)==0,"Unripe observation was not applied");
 check(count(post,3)>580 && count(post,3)<780,"One fruit observation collapsed another fruit's ripeness");
 check(count(post,5)>230 && count(post,5)<450,"Unobserved fruit lost its unripe alternative");
 for(const auto& p:post) {
  const auto& s=dynamic_cast<const TemporalState&>(*p);
  check(s.known[3]==-1 && s.known[4]==-1,"Another fruit's quality was revealed without observation");
 }

 // The entire prior is propagated, not its first or MAP state. Duplicates
 // carry prior weights; the 3:1 mixture must remain 3:1 after an empty action.
 auto md=std::make_shared<TemporalDefinition>();md->scale=1;md->facts={"(uncertain)","(goal)"};md->goals={fact(1)};md->actions={look("idle",{})};
 TemporalModel mm(md);mm.validate_reachable_filter();Environment me(mm,{});
 auto no=std::make_shared<TemporalState>(dynamic_cast<const TemporalState&>(*mm.environment_initial({})));
 auto yes=std::make_shared<TemporalState>(*no);yes->facts[0]=1;
 prior={no,no,no,yes};f=me.step("start:idle");post=update(mm,prior,"start:idle",f,rng,stats);
 check(count(post,0)==256,"Prior mixture weights were replaced by one representative state");

 // Two observed concurrent outcomes: likelihood is the product .9 * .8.
 auto td=std::make_shared<TemporalDefinition>(*md);td->facts={"(a)","(b)","(goal)"};td->goals={fact(2)};td->actions.clear();
 for(int i=0;i<2;++i){auto a=look(i==0?"a":"b",{});a.observe_outcome=true;
  TransitionOutcome success;success.name="success";success.probability=i==0?.9:.8;success.effects={set(i)};
  TransitionOutcome failure;failure.name="failure";failure.probability=1-success.probability;
  a.outcomes={success,failure};td->actions.push_back(a);
 }
 TemporalModel tm(td);tm.validate_reachable_filter();Environment te(tm,{},4);prior=Particles(1024,tm.environment_initial({}));
 for(const auto& cmd:{"start:a","start:b"}){f=te.step(cmd);prior=update(tm,prior,cmd,f,rng,stats);}
 f=te.step("__advance__");post=update(tm,prior,"__advance__",f,rng,stats);
 ratio(stats.evidence_probability,.72,"Concurrent transition probabilities were not multiplied");check(count(post,0)==1024 && count(post,1)==1024,"Observed stochastic effects missing");
 f.outcomes[0].second="impossible";rejected=false;try{update(tm,prior,"__advance__",f,rng,stats);}catch(const std::runtime_error&){rejected=true;}check(rejected,"Impossible completion result was accepted");

 // Public running status induces a correlation: not(A and B). Then observing
 // A=true has probability 1/3 and requires B=false, rather than independent
 // renormalization of the two initial factors.
 auto gd=std::make_shared<TemporalDefinition>();gd->scale=1;gd->facts={"(at-goal)","(A)","(B)"};gd->groups={{{1},{{.5,{}},{.5,{1}}}},{{2},{{.5,{}},{.5,{2}}}}};gd->goals={fact(0),fact(1),fact(2)};
 auto enter=look("enter",{});enter.end_effects={set(0)};gd->actions={enter,look("inspect-A",{1})};TemporalModel gm(gd);gm.validate_reachable_filter();Environment ge(gm,{1});
 prior=Particles(1024,gm.environment_initial({}));f=ge.step("start:enter");prior=update(gm,prior,"start:enter",f,rng,stats);f=ge.step("__advance__");post=update(gm,prior,"__advance__",f,rng,stats);
 ratio(stats.evidence_probability,.75,"Nonterminal status probability is wrong");
 for(const auto& p:post){const auto& s=dynamic_cast<const TemporalState&>(*p);check(!(s.facts[1] && s.facts[2]),"Past nonterminal goal evidence discarded");}
 f=ge.step("start:inspect-A");prior=update(gm,post,"start:inspect-A",f,rng,stats);f=ge.step("__advance__");post=update(gm,prior,"__advance__",f,rng,stats);
 ratio(stats.evidence_probability,1.0/3,"Correlated posterior evidence weight wrong");check(count(post,1)==1024 && count(post,2)==0,"Correlated goal-status posterior is wrong");
 Environment solved_env(gm,{1,2});prior=Particles(1024,gm.environment_initial({}));f=solved_env.step("start:enter");prior=update(gm,prior,"start:enter",f,rng,stats);f=solved_env.step("__advance__");post=update(gm,prior,"__advance__",f,rng,stats);ratio(stats.evidence_probability,.25,"Terminal status probability wrong");check(count(post,1)==1024 && count(post,2)==1024,"Terminal feedback not conditioned");

 auto bad=std::make_shared<TemporalDefinition>(*td);bad->actions[0].observe_outcome=false;rejected=false;try{TemporalModel(bad).validate_reachable_filter();}catch(const std::runtime_error&){rejected=true;}check(rejected,"Unsupported unobserved stochastic transition silently accepted");
 std::cout<<"Reachable posterior: rare observations, diversity, all-prior weights, T/O probabilities, correlations and contradictions passed\n";
 return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
