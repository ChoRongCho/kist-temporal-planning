#include "heuristic.h"
#include "stn.h"
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace tp {
// A direct port of upstream TRPG.get_heuristic. The published implementation
// samples outcomes inside its delete-relaxed graph; it is not an optimistic
// union of every probabilistic outcome and not an expected-probability graph.
double heuristic(const Model& model,const Bits& state,const STN& stn,bool has_parent,
                 Random& random,bool use_lower_bounds) {
    double current=has_parent?stn.time(1):0,t=current;
    Bits positive=state,negative(model.words);
    for(int w=0;w<model.words;++w)negative[w]=model.initial_keys[w]&~state[w];
    std::vector<bool> remaining(model.actions.size(),true);
    std::vector<int> repeated;
    std::vector<double> earliest(model.actions.size(),INF);
    for(int i=0;i<int(model.actions.size());++i) {
        const auto& a=model.actions[i];
        if(a.kind==2 && (state[a.execution/64]&(uint64_t(1)<<(a.execution%64)))) {
            if(!has_parent||!use_lower_bounds)earliest[i]=current;
            else {
                auto p=std::find_if(stn.pending.begin(),stn.pending.end(),[i](const Pending& p){return p.action==i;});
                if(p==stn.pending.end())throw std::runtime_error("Active end absent from STN");
                earliest[i]=stn.time(p->end);
            }
        }
    }
    auto legal=[&](int i){return subset(model.actions[i].pos,positive)&&subset(model.actions[i].neg,negative);};
    auto probabilistic=[&](int i,Bits& pos,Bits& neg){
        Bits add(model.words),del(model.words);
        model.sample_effects(pos,i,random,add,del);
        for(int w=0;w<model.words;++w){pos[w]|=add[w];neg[w]|=del[w];}
    };
    while(t<=model.deadline&&!subset(model.goals,positive)) {
        Bits next_pos=positive,next_neg=negative;
        for(int i:repeated) {
            const auto& a=model.actions[i];
            if(a.kind==2) {
                if(earliest[i]>t)continue;
                earliest[i]=t+a.duration;
            }
            probabilistic(i,next_pos,next_neg);
        }
        for(int i=0;i<int(model.actions.size());++i) {
            if(!remaining[i])continue;
            const auto& a=model.actions[i];
            if(a.kind==2&&earliest[i]>t)continue;
            if(!legal(i))continue;
            if(a.kind==1)earliest[a.pair]=std::min(earliest[a.pair],t+a.duration);
            for(int w=0;w<model.words;++w){next_pos[w]|=a.add[w];next_neg[w]|=a.del[w];}
            probabilistic(i,next_pos,next_neg);
            remaining[i]=false;
            if(!a.probabilistic.empty()) {
                repeated.push_back(i);
                if(a.kind==2)earliest[i]=t+a.duration;
            }
        }
        if(next_pos!=positive||next_neg!=negative){positive.swap(next_pos);negative.swap(next_neg);}
        else {
            double next=INF;
            for(int i=0;i<int(model.actions.size());++i)
                if(model.actions[i].kind==2&&remaining[i]&&legal(i))next=std::min(next,earliest[i]);
            for(int i:repeated)if(model.actions[i].kind==2)next=std::min(next,earliest[i]);
            t=next;
        }
    }
    if(t>model.deadline)return 0;
    if(t==0)return 1;
    double z1=std::log(t/(model.deadline+1-t));
    return 1/(1+std::exp(-(-.5*z1+1)));
}
} // namespace tp
