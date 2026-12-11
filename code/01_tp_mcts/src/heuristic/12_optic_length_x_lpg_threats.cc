namespace tp::heuristics::optic_length_x_lpg_threats {
namespace {
// Build the relaxed temporal reachability graph, then regress from its goals.
struct Layer {
    double time = INF;
    int order = 0;

    bool operator<(const Layer& rhs) const {
        return std::tie(time, order) < std::tie(rhs.time, rhs.order);
    }
};
bool contains_literal(const std::vector<int>& values, int fact) {
    return std::binary_search(values.begin(), values.end(), fact);
}

double optic_length(const TemporalInput& task) {
    std::vector<Layer> reachable(task.n), applied(task.events.size());
    std::vector<int> support(task.n, -1);
    for (int fact : task.initial) reachable.at(fact) = {task.now, 0};

    bool changed;
    do {
        changed = false;
        for (std::size_t i = 0; i < task.events.size(); ++i) {
            const auto& event = task.events[i];
            Layer at{event.earliest, 0};
            auto require = [&](int fact) {
                const Layer layer = reachable.at(fact);
                if (at < layer) at = layer;
            };
            for (int fact : event.pre) require(fact);
            for (int fact : event.invariant)
                if (event.stage != 1 || !contains_literal(event.effects, fact)) require(fact);
            if (event.stage == 2 && event.mate >= 0) {
                const auto start = applied.at(event.mate);
                const Layer end{start.time + event.lo, event.lo > 0 ? 0 : start.order + 1};
                if (at < end) at = end;
            }
            if (event.fixed >= 0) {
                if (at.time > event.fixed) continue;
                at = {event.fixed, at.time == event.fixed ? at.order : 0};
            }
            if (!std::isfinite(at.time) || !(at < applied[i])) continue;
            applied[i] = at;
            changed = true;
            const Layer effect{at.time, at.order + 1};
            for (int fact : event.effects) {
                if (!(effect < reachable.at(fact))) continue;
                reachable[fact] = effect;
                support[fact] = int(i);
            }
        }
    } while (changed);

    std::vector<int> todo;
    for (int fact : task.goals) {
        if (!std::isfinite(reachable.at(fact).time)) return INF;
        todo.push_back(support[fact]);
    }
    for (std::size_t i = 0; i < task.events.size(); ++i) {
        const auto& event = task.events[i];
        if (event.stage == 2 && event.mate < 0 && event.fixed >= 0) {
            if (!std::isfinite(applied[i].time)) return INF;
            todo.push_back(int(i));
        }
    }

    std::vector<bool> selected(task.events.size());
    int length = 0;
    while (!todo.empty()) {
        const int i = todo.back();
        todo.pop_back();
        if (i < 0 || selected[i]) continue;
        selected[i] = true;
        if (!std::isfinite(applied[i].time)) return INF;
        const auto& event = task.events[i];
        // TILs are imposed by the model. A durative action contributes an
        // endpoint at each end, even if its start already achieved the goal.
        if (event.stage != 0 || event.fixed < 0) ++length;
        if (event.mate >= 0) todo.push_back(event.mate);
        for (int fact : event.pre) todo.push_back(support.at(fact));
        for (int fact : event.invariant)
            if (event.stage != 1 || !contains_literal(event.effects, fact)) todo.push_back(support.at(fact));
    }
    return length;
}
} // namespace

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

Reach propagate(const Task& task) {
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
                at=std::max(at,r.event[e.mate]+e.lo);
            }
            if(e.fixed>=0) { if(at>e.fixed) continue; at=e.fixed; }
            if(at>=r.event[i]) continue;
            r.event[i]=at; changed=true;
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

// Each sampled goal-support plan supplies a partial schedule. For an insertion
// at a, omit its incoming support links, schedule this partial plan, then restore
// the links to determine the delay of a. The threatened objects are distinct
// already scheduled downstream occurrences (Gerevini et al., JAIR, Def. 6).
double lpg_time_threats(const Task& t,const Reach& r) {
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

double cost(const TemporalInput& task) {
    const Reach reach = propagate(task);
    for (int goal : task.goals)
        if (!std::isfinite(reach.fact[goal])) return inf;
    return lpg_time_threats(task, reach);
}
} // namespace

double combine(double plan_length, double time_threats) {
    if (std::isinf(plan_length) || std::isinf(time_threats)) return INF;
    // 1 / (1 + h) is the product of the two component scores.
    const double h = plan_length + time_threats + plan_length * time_threats;
    if (!std::isfinite(h)) throw std::runtime_error("Non-finite product of finite paper costs");
    return h;
}

double score(double raw_cost) {
    return 1.0 / (1.0 + raw_cost);
}

PaperFormula method() {
    return {{"optic", &optic_length}, score,
            PaperComponent{"lpg_time_threats", &cost}, combine};
}
} // namespace tp::heuristics::optic_length_x_lpg_threats
