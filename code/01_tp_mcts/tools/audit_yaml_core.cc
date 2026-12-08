// Diagnostics for a recorded YAML/native run. No search or model code is changed.
// Compile/link only against this implementation's core sources.
#include "search.h"
#include "heuristic.h"
#include "trace.h"
#include <fstream>
#include <iostream>
#include <iterator>
#include <set>
#include <cstdlib>
int main(int argc,char**argv){
 if(argc!=4){std::cerr<<"Usage: audit_yaml_core INPUT_NATIVE RECORDED_ROWS EVENT_COUNT\n";return 1;}
 std::ifstream in(argv[1]);std::string data((std::istreambuf_iterator<char>(in)),{});tp::Session s(data.c_str());
 std::ifstream rows(argv[2]);int total=std::stoi(argv[3]);int id,n,f;double now;std::set<int> stops{0,2,3,4,5,total-1,total};std::cout.precision(17);
 for(int prefix=0;prefix<=total;++prefix){
  if(prefix){rows>>id>>now>>n;int e=s.stn.update(s.model,id,s.previous);s.stn.fix(e,now);s.previous=e;s.state.assign(s.model.words,0);for(int j=0;j<n;++j){rows>>f;s.state[f/64]|=uint64_t(1)<<(f%64);}if(!s.stn.consistent)return 2;}
  if(!stops.count(prefix))continue;
  if(const char* x=std::getenv("AUDIT_ONLY_PREFIX"))if(prefix!=std::atoi(x))continue;
  if(const char* x=std::getenv("AUDIT_DECIDE_ITERS")){
   s.random.seed(0);int k=std::atoi(x);auto choice=s.decide(40,10,1,k,0);
   std::cout<<"{\"prefix\":"<<prefix<<",\"action\":"<<choice.action<<",\"iterations\":"<<k<<",\"root_visits\":"<<s.root->stats.count<<",\"actions\":[";bool sep=false;
   for(auto& a:s.root->actions){if(sep)std::cout<<',';sep=true;std::cout<<"{\"id\":"<<a->action<<",\"visits\":"<<a->stats.count<<",\"value\":";if(a->stats.count)std::cout<<a->stats.value(true);else std::cout<<"null";std::cout<<'}';}
   std::cout<<"]}"<<std::endl;continue;
  }
  auto root=s.node(s.state,0,&s.stn,s.previous,false);std::cout<<"{\"prefix\":"<<prefix<<",\"mdp_legal\":[";bool first=true;
  for(int i=0;i<(int)s.model.actions.size();++i)if(s.model.legal(s.state,i)){if(!first)std::cout<<',';first=false;std::cout<<i;}
  std::cout<<"],\"candidates\":[";first=true;
  for(auto& a:root->actions){
   if(const char* x=std::getenv("AUDIT_ONLY_ACTION"))if(a->action!=std::atoi(x))continue;
   s.random.seed(0);auto next=s.model.step(s.state,a->action,s.random);auto child=s.node(next,1,&a->stn,a->event,true);double value=s.estimate(*child);auto bounds=a->stn.interval(a->event);
   if(!first)std::cout<<',';first=false;std::cout<<"{\"id\":"<<a->action<<",\"value\":"<<value<<",\"lower\":"<<bounds.first.as_double()<<",\"upper\":"<<bounds.second.as_double()<<'}';
  }
  std::cout<<"]}"<<std::endl;
 }
}
