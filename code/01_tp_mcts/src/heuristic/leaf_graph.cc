#include "leaf_graph.h"
#include "sapa_rtpg.h"
#include <algorithm>
#include <cmath>
#include <deque>
#include <iomanip>
#include <istream>
#include <limits>
#include <map>
#include <ostream>
#include <set>
#include <stdexcept>
#include <vector>

namespace tp::heuristics {
namespace {
using Ids = std::vector<int>;
constexpr double inf = std::numeric_limits<double>::infinity();
template<class T> T read(std::istream& in) {
    T value;
    if (!(in >> value)) throw std::invalid_argument("Incomplete grounded leaf");
    return value;
}
Ids ids(std::istream& in) {
    int n = read<int>(in);
    if (n < 0) throw std::invalid_argument("Negative literal count");
    Ids result(n);
    for (auto& i : result) i=read<int>(in);
    std::sort(result.begin(), result.end());
    return result;
}
bool has(const Ids& xs, int f) { return std::binary_search(xs.begin(), xs.end(), f); }
struct Event {
    int mate, stage;
    double lo, hi, fixed, earliest;
    Ids pre, effects, invariant;
};
struct Task {
    int n;
    double gap, now;
    double final_deadline, mandatory_remaining;
    Ids initial, goals, final_goals;
    std::vector<std::pair<int,double>> checkpoints;
    std::vector<Event> events;
    std::map<int,std::vector<std::pair<double,double>>> windows;
    explicit Task(std::istream& in) {
        n=read<int>(in); gap=read<double>(in); now=read<double>(in);
        initial=ids(in); goals=ids(in); final_goals=ids(in);
        final_deadline=read<double>(in); mandatory_remaining=read<double>(in);
        int count=read<int>(in);
        for (int i=0;i<count;++i) { int f=read<int>(in); checkpoints.emplace_back(f,read<double>(in)); }
        count=read<int>(in);
        for (int i=0;i<count;++i) {
            Event e;
            e.mate=read<int>(in); e.stage=read<int>(in); e.lo=read<double>(in);
            e.hi=read<double>(in); e.fixed=read<double>(in); e.earliest=read<double>(in);
            e.pre=ids(in); e.effects=ids(in); e.invariant=ids(in);
            events.push_back(std::move(e));
        }
        count=read<int>(in);
        for (int i=0;i<count;++i) {
            const int f=read<int>(in), m=read<int>(in);
            auto& windows_f=windows[f];
            for(int k=0;k<m;++k) {
                double a=read<double>(in), b=read<double>(in);
                windows_f.emplace_back(a,b<0?inf:b);
            }
        }
    }
};

struct Reach {
    std::vector<double> fact, event;
    Ids supporter;
};
Reach propagate(const Task& task, int suppressed=-1) {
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

std::set<int> support_plan(const Task& t, const Reach& r) {
    std::set<int> chosen;
    Ids pending;
    for(int f:t.goals) pending.push_back(r.supporter[f]);
    while(!pending.empty()) {
        int i=pending.back(); pending.pop_back();
        if(i<0 || !chosen.insert(i).second) continue;
        const auto& e=t.events[i];
        if(e.stage==2 && e.mate>=0) pending.push_back(e.mate);
        for(int f:e.pre) pending.push_back(r.supporter[f]);
        for(int f:e.invariant)
            if(e.stage!=1 || !has(e.effects,f)) pending.push_back(r.supporter[f]);
    }
    return chosen;
}

// Simple temporal problem. Edge (i,j,w) means t_j - t_i <= w.
// New constraints are checked while backchaining, before using a bound.
class Network {
    std::vector<std::vector<std::pair<int,double>>> edges;
public:
    int vertex() { edges.emplace_back();return int(edges.size())-1; }
    void bound(int x,int y,double w) { edges.at(x).emplace_back(y,w); }
    void interval(int x,int y,double lower,double upper) {
        if(std::isfinite(lower)) bound(y,x,-lower);
        if(std::isfinite(upper)) bound(x,y,upper);
    }
    double upper(int x,int y) const {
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
};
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

// Each sampled goal-support plan supplies a partial schedule. For an insertion
// at a, omit its incoming support links, schedule this partial plan, then restore
// the links to determine the delay of a. The threatened objects are distinct
// already scheduled downstream occurrences (Gerevini et al., JAIR, Def. 6).
double lpg_threats(const Task& t,const Reach& r) {
    auto chosen=support_plan(t,r);
    for(int i:std::set<int>(chosen)) if(t.events[i].mate>=0) chosen.insert(t.events[i].mate);
    if(t.windows.empty() || chosen.empty()) return 0;
    std::map<int,int> local;
    int count=0;
    for(int i:chosen) local[i]=++count;
    struct Link {int from,to;double distance;bool support;};
    std::vector<Link> links;
    auto add_support=[&](int i,int f) {
        int j=r.supporter[f];
        if(j>=0 && j!=i && local.count(j)) links.push_back({j,i,t.gap,true});
    };
    for(int i:chosen) {
        const auto& e=t.events[i];
        if(e.stage==2 && e.mate>=0) links.push_back({e.mate,i,e.lo,false});
        for(int f:e.pre) add_support(i,f);
        for(int f:e.invariant) if(e.stage!=1 || !has(e.effects,f)) add_support(i,f);
    }
    auto structure=[&](int insertion) {
        Network g;for(int i=0;i<=count;++i) g.vertex();
        for(int i:chosen) {
            const auto& e=t.events[i];
            const auto a=local.at(i);
            g.interval(0,a,e.fixed>=0?e.fixed:0,e.fixed>=0?e.fixed:inf);
            if(e.stage==2 && e.mate>=0) g.interval(local.at(e.mate),a,e.lo,e.hi);
        }
        for(const auto& edge:links) if(!edge.support || edge.to!=insertion)
            g.interval(local.at(edge.from),local.at(edge.to),edge.distance,inf);
        return g;
    };
    const auto full=structure(-1);
    std::set<int> threatened;
    for(int a:chosen) {
        const auto& ins=t.events[a];
        if(ins.stage!=1 || ins.mate<0) continue;
        auto partial=structure(a);
        const int ai=local.at(a);
        const double scheduled=-partial.upper(ai,0);
        const double delay=-full.upper(ai,0)-scheduled;
        if(!(delay>0) || !std::isfinite(delay)) continue;
        // A causal link imposes logical order also on MDP inputs whose
        // minimum separation between two successive endpoints is zero.
        // A successor can depend on a start effect as well as an end effect.
        std::set<int> after{a};
        Ids todo{a};
        while(!todo.empty()) {
            int u=todo.back();todo.pop_back();
            for(const auto& link:links) if(link.from==u && after.insert(link.to).second) todo.push_back(link.to);
        }
        for(int b:chosen) {
            const auto& target=t.events[b];
            if(b==a || target.stage!=1 || target.mate<0 || !after.count(b)) continue;
            const int bi=local.at(b), be=local.at(target.mate);
            const double earliest=-partial.upper(bi,0);
            // Intersect the selected windows on start, invariant and end.
            // Keep the first feasible window assignment in chronological order.
            std::vector<std::pair<int,std::pair<int,int>>> guards;
            for(int f:target.pre) guards.push_back({f,{bi,bi}});
            for(int f:target.invariant) guards.push_back({f,{bi,be}});
            for(int f:t.events[target.mate].pre) guards.push_back({f,{be,be}});
            std::vector<Network> possible{partial};
            bool has_window=false;
            for(const auto& [f,extent]:guards) {
                auto w=t.windows.find(f);
                if(w==t.windows.end()) continue;
                has_window=true;
                std::vector<Network> next;
                for(const auto& g:possible) for(const auto& [open,close]:w->second) {
                    if(close<earliest) continue;
                    auto trial=g;
                    trial.interval(0,extent.first,open,inf);
                    trial.interval(0,extent.second,0,close);
                    if(trial.upper(ai,0)!=-inf) next.push_back(std::move(trial));
                }
                possible=std::move(next);
            }
            if(!has_window || possible.empty()) continue;
            auto selected=std::min_element(possible.begin(),possible.end(),[&](const Network& x,const Network& y) {
                return x.upper(bi,0)>y.upper(bi,0);
            });
            const double slack=selected->upper(0,ai)-scheduled;
            if(delay>slack) threatened.insert(b);
        }
    }
    return double(threatened.size());
}

double cost(const Task& t,const std::string_view metric) {
    auto r=propagate(t);
    for(int f:t.goals) if(!std::isfinite(r.fact[f])) return inf;
    if(metric=="temporal_landmark") return Landmarks(t,r).cost();
    if(metric=="lpg_time_threats") return lpg_threats(t,r);
    throw std::invalid_argument("Unknown grounded leaf metric");
}
} // namespace

void evaluate_leaf_graph(std::string_view metric,std::istream& input,std::ostream& output) {
    if (metric == "sapa_min_slack" || metric == "sapa_sumduration" || metric == "sapa_maxspan" ||
        metric == "variant:sapa_goal_time_sum") {
        evaluate_sampled_sapa(metric, input, output);
        return;
    }
    const double h=cost(Task(input),metric);
    if(std::isfinite(h)) output<<std::setprecision(17)<<std::max(0.,h);
    else output<<"dead_end";
}
} // namespace tp::heuristics
