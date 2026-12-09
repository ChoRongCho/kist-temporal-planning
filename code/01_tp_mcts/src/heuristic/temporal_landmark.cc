namespace tp::heuristics::temporal_landmark {
namespace {
using Ids = std::vector<int>;
using Event = TemporalEvent;
using Task = TemporalInput;
constexpr double inf = std::numeric_limits<double>::infinity();

bool has(const Ids& xs, int f) { return std::binary_search(xs.begin(), xs.end(), f); }

struct Reach {
    std::vector<double> fact, event;
    Ids supporter;
};

Reach propagate(const Task& task, int suppressed = -1) {
    Reach r{std::vector<double>(task.n,inf), std::vector<double>(task.events.size(),inf),
            Ids(task.n,-1)};
    for (int f:task.initial) r.fact.at(f)=0;
    bool changed;
    do {
        changed=false;
        for (size_t i=0;i<task.events.size();++i) {
            const auto& e=task.events[i];
            double at=e.earliest;
            for(int f:e.pre) at=std::max(at,r.fact.at(f));
            for(int f:e.invariant)
                if(e.stage!=1 || !has(e.effects,f)) at=std::max(at,r.fact.at(f));
            if(e.stage==2 && e.mate>=0) {
                if(suppressed>=0 && has(task.events[e.mate].effects,suppressed)) continue;
                at=std::max(at,r.event[e.mate]+e.lo);
            }
            if(e.fixed>=0) { if(at>e.fixed) continue; at=e.fixed; }
            if(at>=r.event[i]) continue;
            r.event[i]=at; changed=true;
            if(suppressed>=0 && has(e.effects,suppressed)) continue;
            for(int f:e.effects) if(at<r.fact.at(f)) { r.fact[f]=at; r.supporter[f]=int(i); }
        }
    } while(changed);
    return r;
}

// Simple temporal problem. Edge (i,j,w) means t_j - t_i <= w.
// New constraints are checked while backchaining, before using a bound.
class Network {
    std::vector<std::vector<std::pair<int,double>>> edges;
public:
    int vertex();
    void interval(int x, int y, double lower, double upper);
    double upper(int x, int y) const;
private:
    void bound(int x, int y, double w);
};

int Network::vertex() { edges.emplace_back();return int(edges.size())-1; }
void Network::bound(int x,int y,double w) { edges.at(x).emplace_back(y,w); }
void Network::interval(int x,int y,double lower,double upper) {
    if(std::isfinite(lower)) bound(y,x,-lower);
    if(std::isfinite(upper)) bound(x,y,upper);
}
double Network::upper(int x,int y) const {
    std::vector<double>d(edges.size(),inf);
    std::vector<bool> queued(edges.size());
    std::vector<size_t> path(edges.size());
    d[x]=0;std::deque<int> q{x};queued[x]=true;
    while(!q.empty()) {
        const int u=q.front();q.pop_front();queued[u]=false;
        for(const auto& [v,w]:edges[u]) if(d[u]+w < d[v]-1e-10) {
            d[v]=d[u]+w;path[v]=path[u]+1;
            if(path[v]>=edges.size()) return -inf;
            if(!queued[v]) {queued[v]=true;q.push_back(v);}
        }
    }
    return d[y];
}

Ids common(const Task& t,const Ids& events, Ids Event::*field) {
    Ids result=t.events.at(events.front()).*field;
    for(int e:events) {
        Ids overlap;
        const auto& next=t.events[e].*field;
        std::set_intersection(result.begin(),result.end(),next.begin(),next.end(),std::back_inserter(overlap));
        result.swap(overlap);
    }
    return result;
}

// Karpas et al., ICAPS 2015: fact and disjunctive action landmarks, rules I–V.
// The paper permits stopping on an already discovered landmark. Distinct
// occurrences retain their own timepoints even when backchaining stops.
class Landmarks {
    const Task& t;
    const Reach& r;
    Network net;
    int zero,end;
    std::map<int, double> longest_requirement;
    std::set<int> ancestors;
    std::set<Ids> seen_actions;
    std::map<int,Reach> first;
    bool dead=false;
    int point() {
        int p=net.vertex(); net.interval(zero,p,0,inf);net.interval(p,end,0,inf);return p;
    }
    void fact(int f,int s,int e) {
        net.interval(zero,s,r.fact[f],inf);
        net.interval(s,e,0,inf);
        if(!std::isfinite(r.fact[f])) {dead=true;return;}
        if(has(t.initial,f) || ancestors.count(f) || dead) return;
        double duration=-net.upper(e,s), latest=net.upper(zero,s);
        if(duration==inf || latest==-inf) {dead=true;return;}
        const auto old=longest_requirement.find(f);
        if(old!=longest_requirement.end() && old->second>=duration) return;
        longest_requirement[f]=duration;
        ancestors.insert(f);
        auto fgraph=first.find(f);
        if(fgraph==first.end()) fgraph=first.emplace(f,propagate(t,f)).first;
        Ids possible, first_achievers;
        double confined=0;
        for(int i=0;i<int(t.events.size());++i) {
            const auto& op=t.events[i];
            if(!has(op.effects,f) || !std::isfinite(r.event[i]) || r.event[i]>latest) continue;
            if(std::isfinite(fgraph->second.event[i]) && fgraph->second.event[i]<=latest) first_achievers.push_back(i);
            bool transient=op.stage==1 && has(t.events[op.mate].effects,f^1);
            if(transient && op.hi<duration) continue;
            possible.push_back(i);confined=transient?std::max(confined,op.hi):inf;
        }
        if(possible.empty() || first_achievers.empty()) {dead=true;return;}
        net.interval(s,e,0,confined);
        action(possible,s);
        if(first_achievers!=possible) {
            int a=point();net.interval(a,s,0,inf);action(first_achievers,a);
        }
        ancestors.erase(f);
    }
    void action(const Ids& events,int a) {
        double earliest=inf, last=-inf;
        for(int i:events) {
            earliest=std::min(earliest,r.event[i]);
            last=std::max(last,t.events[i].fixed<0?inf:t.events[i].fixed);
        }
        net.interval(zero,a,earliest,last);
        if(!seen_actions.insert(events).second || dead) return;
        const auto pre=common(t,events,&Event::pre);
        const auto effects=common(t,events,&Event::effects);
        for(int f:pre) {
            int s=point();
            // Initial literals hold before the first event, even at time zero.
            net.interval(s,a,has(t.initial,f) ? 0 : t.gap,inf);
            fact(f,s,a);
        }
        // Complementary literals give an explicit mutex under signed STRIPS.
        for(int f:effects) if(!longest_requirement.count(f)) {
            int s=point(),e=point();
            if(has(pre,f^1)) net.interval(a,s,0,0);
            net.interval(s,e,t.gap,inf);fact(f,s,e);
        }
        Ids mates;
        bool starts=true, ends=true;
        double dmin=inf,lower=inf,upper=-inf;
        for(int i:events) {
            const auto& op=t.events[i];
            if(op.mate<0) return;
            mates.push_back(op.mate);
            starts &= op.stage==1;ends &= op.stage==2;
            dmin=std::min(dmin,op.lo);
            lower=std::min(lower,op.stage==1?op.lo:-op.hi);
            upper=std::max(upper,op.stage==1?op.hi:-op.lo);
        }
        std::sort(mates.begin(),mates.end());
        int other=point();net.interval(a,other,lower,upper);
        for(int f:common(t,events,&Event::invariant)) {
            int s=point(),e=point();
            if(starts || ends) {
                int begin=starts?a:other, finish=starts?other:a;
                net.interval(s,begin,0,inf);net.interval(e,finish,t.gap,t.gap);
            } else {
                net.interval(s,a,0,inf);net.interval(s,other,0,inf);net.interval(s,e,dmin,inf);
            }
            fact(f,s,e);
        }
        action(mates,other);
    }
public:
    Landmarks(const Task& task,const Reach& reach):t(task),r(reach) {}
    double cost() {
        zero=net.vertex();end=net.vertex();net.interval(zero,end,t.mandatory_remaining,inf);
        if(t.final_deadline>=0) net.interval(zero,end,0,t.final_deadline);
        for(int f:t.final_goals) fact(f,point(),end);
        for(const auto& [f,at]:t.checkpoints) {
            int checkpoint=net.vertex();
            net.interval(zero,checkpoint,at,at);
            // A fact can hold at a future checkpoint even if the task can
            // already finish earlier. The checkpoint does not bound makespan.
            int start=point();
            net.interval(zero,start,0,at);
            fact(f,start,checkpoint);
        }
        return dead ? inf : std::max(0.0, -net.upper(end,zero) - t.now);
    }
};

double temporal_landmark(const Task& task, const Reach& reach) {
    return Landmarks(task, reach).cost();
}

double cost(const TemporalInput& task) {
    const Reach reach = propagate(task);
    for (int goal : task.goals)
        if (!std::isfinite(reach.fact[goal])) return inf;
    return temporal_landmark(task, reach);
}
} // namespace

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"temporal_landmark", &cost}, score};
}
} // namespace tp::heuristics::temporal_landmark
