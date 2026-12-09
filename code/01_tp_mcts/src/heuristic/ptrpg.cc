namespace tp::heuristics {
namespace {
double time_score(double t, double deadline) {
    if (t > deadline) return 0;
    if (t == 0) return 1;
    const double z = std::log(t / (deadline + 1 - t));
    return 1 / (1 + std::exp(-(-.5 * z + 1)));
}
} // namespace

// A direct port of upstream TRPG.get_heuristic. The published implementation
// samples outcomes inside its delete-relaxed graph; it is not an optimistic
// union of every probabilistic outcome and not an expected-probability graph.
double ptrpg(const EvaluationContext& context) {
    const Model& model = context.model;
    if (!std::isfinite(model.deadline))
        throw std::invalid_argument("Heuristic requires a finite deadline: ptrpg");
    const Bits& state = context.state;
    const STN& stn = context.stn;
    Trace* trace = context.trace;
    double current=context.has_parent?stn.time(1):0,t=current;
    Bits positive=state,negative(model.words);
    for(int w=0;w<model.words;++w)negative[w]=model.initial_keys[w]&~state[w];
    std::vector<bool> remaining(model.actions.size(),true);
    std::vector<int> repeated;
    std::vector<double> earliest(model.actions.size(),INF);
    for(int i=0;i<int(model.actions.size());++i) {
        const auto& a=model.actions[i];
        if(a.kind==2 && (state[a.execution/64]&(uint64_t(1)<<(a.execution%64)))) {
            if(!context.has_parent||!context.use_lower_bounds)earliest[i]=current;
            else {
                auto p=std::find_if(stn.pending.begin(),stn.pending.end(),[i](const Pending& p){return p.action==i;});
                if(p==stn.pending.end())throw std::runtime_error("Active end absent from STN");
                earliest[i]=stn.time(p->end);
            }
        }
    }
    if(trace)trace->emit("ptrpg_begin",[&](std::ostream& out){out<<",\"time\":";trace_number(out,t);
        out<<",\"deadline\":";trace_number(out,model.deadline);out<<",\"use_lower_bounds\":"<<(context.use_lower_bounds?"true":"false")<<",\"upper_bounds_used\":false,\"pending_stn\":";trace_stn(out,stn);
        out<<",\"end_earliest\":[";bool first=true;for(int i=0;i<int(model.actions.size());++i)if(model.actions[i].kind==2){if(!first)out<<',';first=false;out<<'['<<i<<',';trace_number(out,earliest[i]);out<<']';}out<<']';});
    auto legal=[&](int i){return subset(model.actions[i].pos,positive)&&subset(model.actions[i].neg,negative);};
    auto probabilistic=[&](int i,Bits& pos,Bits& neg){
        Bits add(model.words),del(model.words);
        model.sample_effects(pos,i,context.random,add,del,trace,"ptrpg");
        for(int w=0;w<model.words;++w){pos[w]|=add[w];neg[w]|=del[w];}
    };
    while(t<=model.deadline&&!subset(model.goals,positive)) {
        if(trace)trace->emit("ptrpg_layer",[&](std::ostream& out){out<<",\"time\":";trace_number(out,t);
            out<<",\"positive\":";trace_bits(out,positive,model.facts);out<<",\"negative\":";trace_bits(out,negative,model.facts);});
        Bits next_pos=positive,next_neg=negative;
        for(int i:repeated) {
            const auto& a=model.actions[i];
            if(a.kind==2) {
                if(earliest[i]>t)continue;
                earliest[i]=t+a.duration;
            }
            probabilistic(i,next_pos,next_neg);
            if(trace)trace->emit("ptrpg_apply",[&](std::ostream& out){out<<",\"action\":"<<i<<",\"phase\":\"repeat\",\"time\":";trace_number(out,t);
                out<<",\"positive\":";trace_bits(out,next_pos,model.facts);out<<",\"negative\":";trace_bits(out,next_neg,model.facts);});
        }
        for(int i=0;i<int(model.actions.size());++i) {
            if(!remaining[i])continue;
            const auto& a=model.actions[i];
            if(a.kind==2&&earliest[i]>t)continue;
            if(!legal(i))continue;
            if(a.kind==1)earliest[a.pair]=std::min(earliest[a.pair],t+a.duration);
            for(int w=0;w<model.words;++w){next_pos[w]|=a.add[w];next_neg[w]|=a.del[w];}
            probabilistic(i,next_pos,next_neg);
            if(trace)trace->emit("ptrpg_apply",[&](std::ostream& out){out<<",\"action\":"<<i<<",\"phase\":\"first\",\"time\":";trace_number(out,t);
                out<<",\"positive\":";trace_bits(out,next_pos,model.facts);out<<",\"negative\":";trace_bits(out,next_neg,model.facts);});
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
            if(trace)trace->emit("ptrpg_advance",[&](std::ostream& out){out<<",\"time\":";trace_number(out,t);});
        }
    }
    double value = time_score(t, model.deadline);
    if(trace)trace->emit("ptrpg_end",[&](std::ostream& out){out<<",\"time\":";trace_number(out,t);out<<",\"value\":";trace_number(out,value);
        out<<",\"goals_reached\":"<<(subset(model.goals,positive)?"true":"false")<<",\"missing_goals\":";trace_difference(out,model.goals,positive,model.facts);});
    return value;
}
} // namespace tp::heuristics
