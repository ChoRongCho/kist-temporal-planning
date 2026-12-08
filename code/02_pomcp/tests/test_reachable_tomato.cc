#include "pomcp/temporal.h"
#include "pomcp/tomato_rollout.h"
#include "pomcp/random.h"
#include <iostream>
#include <stdexcept>
using namespace pomcp;
int main(){try{
 auto input=read_temporal(std::cin);TemporalModel model(input.definition);model.validate_reachable_filter();
 Environment env(model,input.environment_hidden,8);PythonRandom random(42);TomatoRollout guide(model);
 Particles belief;for(int i=0;i<128;++i)belief.push_back(model.initial_particle(random));
 double reward=0;
 for(int i=0;i<500;++i){
  model.configure_public_cache(true);guide.clear_cache();
  auto actions=model.actions(belief.front(),{});auto chosen=guide.choose(belief.front(),actions);
  auto f=env.step(chosen);reward+=f.reward;
  if(f.status!="running"){
   if(f.status!="solved")throw std::runtime_error("Policy-only integration stopped: "+f.status+" "+f.reason);
   std::cout<<"{\"test\":\"reachable_filter_policy_only\",\"status\":\"solved\",\"steps\":"<<i+1<<",\"reward\":"<<reward<<",\"time\":"<<double(f.time)/model.definition().scale<<"}\n";return 0;
  }
  FilterDiagnostics stats;
  belief=model.reachable_posterior(belief,chosen,f,128,random,stats,2);
  if(belief.size()!=128 || stats.sources!=128)throw std::runtime_error("Filter did not propagate the complete prior");
  const auto pub=dynamic_cast<const TemporalState&>(*belief.front()).public_key();
  for(const auto& p:belief){const auto& s=dynamic_cast<const TemporalState&>(*p);
   if(s.now!=f.time || s.status!=f.status || s.public_key()!=pub)throw std::runtime_error("Public history differs among posterior particles");
   for(const auto& obs:f.observed_facts)
    if(bool(s.facts[obs.first])!=obs.second || s.known[obs.first]!=int(obs.second))throw std::runtime_error("Posterior contradicts actual observation");
  }
 }
 throw std::runtime_error("Policy-only integration step limit");
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
