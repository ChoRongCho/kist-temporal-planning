#include "pomcp/ptrpg_stn.h"
#include "heuristic.h"
#include "heuristic.h"
#include "stn.h"
#include <algorithm>
#include <cmath>
#include <functional>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>

namespace pomcp {
namespace {
using Ints=std::set<int>;
using Binding=std::map<int,int>;
const TemporalState& state(const StatePtr& s) {return dynamic_cast<const TemporalState&>(*s);}
double number(const Expr& e,const Binding& b,const TemporalDefinition& d) {
    if(e.op=="CONST")return e.value;
    if(e.op=="NUM") {auto i=b.find(e.index);return i==b.end()?d.numeric_initial.at(e.index):i->second;}
    if(e.op=="ADD") {double n=0;for(const auto& x:e.children)n+=number(x,b,d);return n;}
    if(e.op=="SUB" && e.children.size()==2)return number(e.children[0],b,d)-number(e.children[1],b,d);
    throw std::runtime_error("Unsupported PTRPG numeric expression: "+e.op);
}
bool condition_value(const Expr& e,const std::map<int,bool>& facts,const Binding& b,const TemporalDefinition& d) {
    if(e.op=="TRUE")return true;
    if(e.op=="FACT")return facts.at(e.index);
    if(e.op=="NOT")return !condition_value(e.children.at(0),facts,b,d);
    if(e.op=="AND") {for(const auto& x:e.children)if(!condition_value(x,facts,b,d))return false;return true;}
    double a=number(e.children.at(0),b,d),c=number(e.children.at(1),b,d);
    if(e.op=="EQ")return a==c;if(e.op=="LT")return a<c;if(e.op=="LE")return a<=c;
    if(e.op=="GT")return a>c;if(e.op=="GE")return a>=c;
    throw std::runtime_error("Unsupported PTRPG condition: "+e.op);
}
void references(const Expr& e,const std::string& kind,Ints& ids) {
    if(e.op==kind)ids.insert(e.index);for(const auto& x:e.children)references(x,kind,ids);
}
bool same_effects(const std::vector<Effect>& a,const std::vector<Effect>& b) {
    if(a.size()!=b.size())return false;
    for(std::size_t i=0;i<a.size();++i)
        if(a[i].op!=b[i].op || a[i].index!=b[i].index || !a[i].conditions.empty() || !b[i].conditions.empty())return false;
    return true;
}
struct ImpossibleBinding {};
struct BO {double probability;Ints add,del;};
struct BC {Ints pos,neg;std::vector<BO> outcomes;};
struct BA {int kind=0,pair=-1,execution=-1;Tick duration=0;Ints pos,neg,add,del;std::vector<BC> cases;};
struct Variant {int physical,start,end,start_outcome;Binding numbers;std::map<int,bool> before;};
struct Timer {int start,end,trigger,calendar=-1;Tick delay;std::vector<Effect> effects;};
void put(tp::Bits& b,int f) {b.at(f/64)|=std::uint64_t(1)<<(f%64);}
tp::Bits bits(const Ints& ids,int words) {tp::Bits b(words);for(int f:ids)put(b,f);return b;}
}

struct PtrpgStnModel::Impl {
    const TemporalModel& physical;
    const TemporalDefinition& d;
    tp::Model graph{"TPMCTS1 0 0 0 1 0 0 0"};
    std::unique_ptr<tp::heuristics::LeafEvaluator> evaluator;
    const bool sequential;
    mutable tp::Random random;
    mutable PtrpgStnDiagnostics stats;
    Tick horizon=0;
    int facts,never;
    std::vector<BA> actions;
    std::vector<Variant> variants;
    std::vector<Timer> timers;
    std::map<int,int> bounds,number_base;
    std::map<std::string,int> action_ids;

    Impl(const TemporalModel& m, std::uint64_t seed, const std::string& heuristic, bool serial)
        : physical(m), d(m.definition()), sequential(serial), facts(int(d.facts.size())) {
        const bool sapa_slack = heuristic == "sapa_min_slack";
        if ((heuristic == "sapa_maxspan" || heuristic == "sapa_sumduration" || sapa_slack) &&
            ((!sapa_slack && !d.goal_deadlines.empty()) || !d.numeric_names.empty() ||
             std::any_of(d.actions.begin(), d.actions.end(), [](const TemporalAction& action) {
                 return action.automatic;
             })))
            throw std::invalid_argument("Sapa RTPG input outside the supported paper model: "
                                        "goal-specific deadlines, numeric state or automatic processes");
        random.seed(seed);
        auto shift=std::find(d.facts.begin(),d.facts.end(),"(shift-open)");
        for(const auto& event:d.calendar)
            if(shift!=d.facts.end() && event.effect.op=="CLEAR" && event.effect.index==shift-d.facts.begin())
                horizon=horizon?std::min(horizon,event.time):event.time;
        if (!horizon && sequential)
            for (const auto& deadline : d.goal_deadlines) horizon = std::max(horizon, deadline.time);
        graph.bounded_horizon = horizon > 0;
        if (!horizon) horizon = 3600 * d.scale; // Evaluation horizon on otherwise unbounded tasks.
        Ints changed, read;
        auto collect_reads = [&](const std::vector<Effect>& effects) {
            for (const auto& e : effects) {
                if (e.op == "INC" || e.op == "DEC") changed.insert(e.index);
                references(e.amount, "NUM", read);
                for (const auto& c : e.conditions) references(c, "NUM", read);
            }
        };
        for (const auto& a : d.actions) {
            for (const auto* terms : {&a.start, &a.end, &a.invariant})
                for (const auto& e : *terms) references(e, "NUM", read);
            collect_reads(a.start_effects); collect_reads(a.end_effects);
            for (const auto& o : a.outcomes) {
                collect_reads(o.effects); collect_reads(o.completion_effects);
            }
        }
        for (const auto& g : d.goals) references(g, "NUM", read);
        for (const auto& g : d.goal_deadlines) references(g.condition, "NUM", read);
        for (int id : changed) {
            if (!read.count(id)) continue; // A write-only counter cannot support a relaxed goal or guard.
            std::string capacity=d.numeric_names[id];
            if(capacity.rfind("(basket-count ",0)==0)capacity.replace(1,12,"basket-capacity");
            else if(capacity.rfind("(box-count ",0)==0)capacity.replace(1,9,"box-capacity");
            else if(capacity.rfind("(water-delivered ",0)==0)capacity.replace(1,15,"water-target");
            else if (capacity == "(ingredient-portions)") {
                double cap = d.numeric_initial[id];
                for (std::size_t n = 0; n < d.numeric_names.size(); ++n)
                    if (d.numeric_names[n].rfind("(grocery-portions ", 0) == 0) cap += d.numeric_initial[n];
                bounds[id] = int(cap);
                number_base[id] = facts;
                facts += bounds[id] + 1;
                continue;
            } else throw std::runtime_error("Temporal heuristic needs a finite bound for " + capacity);
            auto found=std::find(d.numeric_names.begin(),d.numeric_names.end(),capacity);
            if(found==d.numeric_names.end())throw std::runtime_error("Missing PTRPG capacity: "+capacity);
            double cap=d.numeric_initial[found-d.numeric_names.begin()];
            if(cap<0 || cap!=std::floor(cap))throw std::runtime_error("PTRPG requires bounded integer quantities");
            bounds[id]=int(cap);number_base[id]=facts;facts+=int(cap)+1;
        }
        never=facts++;
        for(std::size_t id=0;id<d.actions.size();++id) {
            const auto& a=d.actions[id];action_ids.emplace("start:"+a.name,int(id));
            Ints refs;
            for(const auto* list:{&a.start,&a.invariant,&a.end})for(const auto& e:*list)references(e,"NUM",refs);
            for(const auto* list:{&a.start_effects,&a.end_effects})for(const auto& e:*list)collect(e,refs);
            for (const auto& o : a.outcomes)
                for (const auto* list : {&o.effects, &o.completion_effects})
                    for (const auto& e : *list) collect(e, refs);
            std::vector<int> varying;for(int n:refs)if(bounds.count(n))varying.push_back(n);
            Binding binding;
            std::function<void(std::size_t)> enumerate=[&](std::size_t i) {
                if(i<varying.size()) {
                    int n=varying[i];for(int v=0;v<=bounds[n];++v){binding[n]=v;enumerate(i+1);}return;
                }
                BA start;bool legal=true;
                for(const auto& e:a.start)legal=literal(e,binding,start.pos,start.neg)&&legal;
                if(!legal)return;
                Ints written;
                const bool needs_restore = sequential || std::any_of(a.outcomes.begin(), a.outcomes.end(),
                    [](const auto& outcome) { return outcome.probability > 0 && outcome.restore_start; });
                for(const auto& e:a.start_effects) {
                    if(!e.conditions.empty())throw std::runtime_error("First PTRPG adapter requires unconditional start effects");
                    if (needs_restore && (e.op == "SET" || e.op == "CLEAR")) written.insert(e.index);
                }
                std::vector<int> unknown;std::map<int,bool> before;
                for(int f:written) {
                    if(start.pos.count(f))before[f]=true;
                    else if(start.neg.count(f))before[f]=false;
                    else unknown.push_back(f);
                }
                std::function<void(std::size_t)> contexts=[&](std::size_t k) {
                    if(k<unknown.size()){before[unknown[k]]=false;contexts(k+1);before[unknown[k]]=true;contexts(k+1);return;}
                    const auto action_count = actions.size(), timer_count = timers.size();
                    const auto variant_count = variants.size();
                    const int fact_count = facts;
                    try {
                        if (a.transition_at_start) add_initiation(int(id), binding, before, start);
                        else add_variant(int(id), binding, before, start);
                    } catch (const ImpossibleBinding&) {
                        actions.resize(action_count); timers.resize(timer_count);
                        variants.resize(variant_count); facts = fact_count;
                    }
                };contexts(0);
            };enumerate(0);
        }
        for(std::size_t i=0;i<d.calendar.size();++i) {
            if(!d.calendar[i].effect.conditions.empty())throw std::runtime_error("Conditional calendar is unsupported by PTRPG projection");
            add_timer(d.calendar[i].time,{d.calendar[i].effect},int(i));
        }
        if (!sequential) {
            for (const auto& deadline : d.goal_deadlines) {
                const int timer = add_timer(deadline.time, {}, -2);
                auto& end = actions[timers[timer].end];
                if (!literal(deadline.condition, {}, end.pos, end.neg))
                    end.pos.insert(never);
            }
            // A calendar event that invalidates an invariant must wait for
            // active intervals using that literal. Store those locks for the
            // deadline graph's over-all window calculation.
            for (const auto& timer : timers) if (timer.calendar >= 0) {
                for (const auto& v : variants) {
                    Ints required, forbidden;
                    for (const auto& term : d.actions[v.physical].invariant)
                        literal(term, v.numbers, required, forbidden);
                    for (const auto& effect : timer.effects)
                        if ((effect.op == "CLEAR" && required.count(effect.index)) ||
                            (effect.op == "SET" && forbidden.count(effect.index)))
                            actions[timer.end].neg.insert(actions[v.start].execution);
                }
            }
        }
        graph.facts=facts;graph.words=(facts+63)/64;
        graph.deadline=double(horizon)/d.scale;graph.stn_deadline=tp::ExactTime(horizon);graph.stn_scale=tp::ExactTime(d.scale);
        graph.initial_keys=tp::Bits(graph.words,~std::uint64_t(0));graph.initial=tp::Bits(graph.words);graph.goals=tp::Bits(graph.words);
        for (int f : d.public_initial) {
            put(graph.initial, f);
            const auto& name = d.facts[f];
            if (!sequential && name == "(shift-open)") put(graph.goals, f);
        }
        for (const auto& timer : timers)
            if (timer.calendar != -1) graph.initial_starts.push_back(timer.start);
        for(const auto& g:d.goals) {
            if(g.op!="FACT")throw std::runtime_error("First PTRPG adapter requires positive fact goals");put(graph.goals,g.index);
        }
        for(const auto& a:actions) {
            tp::Action target;target.kind=a.kind;target.pair=a.pair;target.execution=a.execution;
            target.duration=double(a.duration)/d.scale;
            target.stn_duration=target.stn_duration_upper=tp::ExactTime(a.duration);
            target.pos=bits(a.pos,graph.words);target.neg=bits(a.neg,graph.words);
            target.add=bits(a.add,graph.words);target.del=bits(a.del,graph.words);target.relevant_add=target.add;
            if(!a.cases.empty()) {
                tp::ProbabilityEffect pe;pe.affected=tp::Bits(graph.words);
                for(const auto& c:a.cases) {
                    tp::ProbabilityCase row;row.pos=bits(c.pos,graph.words);row.neg=bits(c.neg,graph.words);
                    for(const auto& o:c.outcomes) {
                        row.outcomes.push_back({o.probability,bits(o.add,graph.words),bits(o.del,graph.words)});
                        for(int f:o.add)put(pe.affected,f);for(int f:o.del)put(pe.affected,f);
                    }pe.cases.push_back(std::move(row));
                }target.probabilistic.push_back(std::move(pe));
            }graph.actions.push_back(std::move(target));
        }
        evaluator = tp::heuristics::make_evaluator(graph, heuristic);
    }
    void collect(const Effect& e,Ints& refs) {
        if(e.op=="INC" || e.op=="DEC")refs.insert(e.index);
        references(e.amount,"NUM",refs);for(const auto& c:e.conditions)references(c,"NUM",refs);
    }
    bool literal(const Expr& e,const Binding& b,Ints& pos,Ints& neg,bool invert=false) {
        if(e.op=="FACT"){(invert?neg:pos).insert(e.index);return true;}
        if(e.op=="NOT")return literal(e.children.at(0),b,pos,neg,!invert);
        if(e.op=="AND" && !invert){bool ok=true;for(const auto& c:e.children)ok=literal(c,b,pos,neg)&&ok;return ok;}
        return condition_value(e,{},b,d)!=invert;
    }
    void effects(const std::vector<Effect>& list,const std::map<int,bool>& facts_,const Binding& b,Ints& add,Ints& del) {
        for(const auto& e:list) {
            bool enabled=true;for(const auto& c:e.conditions)if(!condition_value(c,facts_,b,d))enabled=false;
            if(!enabled)continue;
            if(e.op=="SET")add.insert(e.index);
            else if(e.op=="CLEAR")del.insert(e.index);
            else {
                if (!bounds.count(e.index)) continue;
                int old=b.at(e.index);
                add.erase(number_base.at(e.index) + old);double value=old+(e.op=="INC"?1:-1)*number(e.amount,b,d);
                if(value!=std::floor(value) || value<0 || value>bounds.at(e.index))throw ImpossibleBinding{};
                del.insert(number_base.at(e.index)+old);add.insert(number_base.at(e.index)+int(value));
            }
        }
        // Physical batches delete before adding, so co-occurring SET wins.
        for (int f : add) del.erase(f);
    }
    int add_timer(Tick delay,std::vector<Effect> eff,int calendar=-1) {
        for(std::size_t i=0;i<timers.size();++i)
            if(calendar==-1 && timers[i].calendar==-1 && timers[i].delay==delay && same_effects(timers[i].effects,eff))return int(i);
        int trigger=facts++,execution=facts++,start=int(actions.size()),end=start+1;
        BA a,b;a.kind=1;b.kind=2;a.pair=end;b.pair=start;a.execution=b.execution=execution;a.duration=b.duration=delay;
        a.pos.insert(calendar==-1?trigger:never);a.add.insert(execution);a.del.insert(trigger);
        b.pos.insert(execution);b.del.insert(execution);
        for(const auto& e:eff) {
            if(!e.conditions.empty() || (e.op!="SET" && e.op!="CLEAR"))throw std::runtime_error("PTRPG timers require literal public effects");
            (e.op=="SET"?b.add:b.del).insert(e.index);
        }
        actions.push_back(std::move(a));actions.push_back(std::move(b));
        timers.push_back({start,end,trigger,calendar,delay,std::move(eff)});return int(timers.size())-1;
    }
    // Keep the start-time outcome distribution on one instantaneous event.
    // Each ongoing outcome triggers its own physical interval and cleanup.
    void add_initiation(int id, const Binding& binding, const std::map<int, bool>& before, BA begin) {
        const auto& action = d.actions[id];
        for (const auto& [number, value] : binding) begin.pos.insert(number_base.at(number) + value);
        for (const auto& [fact, value] : before) (value ? begin.pos : begin.neg).insert(fact);
        effects(action.start_effects, {}, binding, begin.add, begin.del);
        BC row;
        for (std::size_t i = 0; i < action.outcomes.size(); ++i) {
            const auto& outcome = action.outcomes[i];
            if (outcome.probability <= 0) continue;
            BO result{outcome.probability, {}, {}};
            if (outcome.finish_at_start) {
                auto batch = outcome.effects;
                batch.insert(batch.end(), action.end_effects.begin(), action.end_effects.end());
                batch.insert(batch.end(), outcome.completion_effects.begin(), outcome.completion_effects.end());
                effects(batch, {}, binding, result.add, result.del);
            } else {
                effects(outcome.effects, {}, binding, result.add, result.del);
                const int trigger = facts++;
                result.add.insert(trigger);
                BA start;
                start.pos.insert(trigger);
                start.del.insert(trigger);
                add_variant(id, binding, before, std::move(start), int(i));
            }
            row.outcomes.push_back(std::move(result));
        }
        begin.cases.push_back(std::move(row));
        actions.push_back(std::move(begin));
    }
    void add_variant(int id,const Binding& b,const std::map<int,bool>& before,BA start,int start_outcome=-1) {
        const auto& source=d.actions[id];int execution=facts++;
        int si=int(actions.size()),ei=si+1;actions.emplace_back();actions.emplace_back();
        start.kind=1;start.pair=ei;start.execution=execution;start.duration=source.duration;
        const TransitionOutcome* started = start_outcome < 0 ? nullptr : &source.outcomes[start_outcome];
        if (!started) {
            for (const auto& x : b) start.pos.insert(number_base.at(x.first) + x.second);
            for (const auto& f : before) (f.second ? start.pos : start.neg).insert(f.first);
            effects(source.start_effects, {}, b, start.add, start.del);
        }
        start.add.insert(execution);
        Binding at_end = b;
        auto reserve = [&](const std::vector<Effect>& source_effects) {
            for (const auto& e : source_effects)
                if ((e.op == "INC" || e.op == "DEC") && bounds.count(e.index))
                    at_end.at(e.index) += (e.op == "INC" ? 1 : -1) * number(e.amount, b, d);
        };
        reserve(source.start_effects);
        if (started) reserve(started->effects);
        BA end;end.kind=2;end.pair=si;end.execution=execution;end.duration=start.duration;
        end.pos.insert(execution);end.del.insert(execution);
        bool possible=true;
        for(const auto* list:{&source.invariant,&source.end})for(const auto& e:*list)possible=literal(e,at_end,end.pos,end.neg)&&possible;
        if(!possible)end.pos.insert(never);
        Ints conditional;
        auto reads=[&](const std::vector<Effect>& list){for(const auto& e:list)for(const auto& c:e.conditions)references(c,"FACT",conditional);};
        reads(source.end_effects);
        if (started) reads(started->completion_effects);
        else for (const auto& o : source.outcomes) reads(o.effects);
        std::vector<int> condition_ids(conditional.begin(),conditional.end());std::map<int,bool> valuation;
        std::function<void(std::size_t)> cases=[&](std::size_t i){
            if(i<condition_ids.size()){valuation[condition_ids[i]]=false;cases(i+1);valuation[condition_ids[i]]=true;cases(i+1);return;}
            BC row;for(const auto& v:valuation)(v.second?row.pos:row.neg).insert(v.first);
            if (started) {
                BO branch{1, {}, {}};
                effects(source.end_effects, valuation, at_end, branch.add, branch.del);
                effects(started->completion_effects, valuation, at_end, branch.add, branch.del);
                row.outcomes.push_back(std::move(branch));
            } else for(const auto& o:source.outcomes) {
                BO branch{o.probability,{}, {}};
                if (o.restore_start) {
                    for (const auto& v : before) (v.second ? branch.add : branch.del).insert(v.first);
                    for (int f : start.add)
                        if (f != execution && f >= int(d.facts.size())) branch.del.insert(f);
                    for (int f : start.del)
                        if (f >= int(d.facts.size())) branch.add.insert(f);
                }
                else effects(source.end_effects,valuation,at_end,branch.add,branch.del);
                effects(o.effects,valuation,at_end,branch.add,branch.del);
                for(const auto& delayed:o.delayed) {
                    int timer=add_timer(delayed.delay,delayed.effects);branch.add.insert(timers[timer].trigger);
                }
                row.outcomes.push_back(std::move(branch));
            }end.cases.push_back(std::move(row));
        };cases(0);
        // Certain unconditional effects remain deterministic, as in TP-MCTS.
        if(end.cases.size()==1 && end.cases[0].pos.empty() && end.cases[0].neg.empty()) {
            const BO* certain=nullptr;int count=0;
            for(const auto& o:end.cases[0].outcomes)if(o.probability>0){certain=&o;++count;}
            if(count==1 && certain->probability==1) {
                end.add.insert(certain->add.begin(),certain->add.end());end.del.insert(certain->del.begin(),certain->del.end());end.cases.clear();
            }
        }
        actions[si]=std::move(start);actions[ei]=std::move(end);variants.push_back({id,si,ei,start_outcome,b,before});
    }
    const Variant& variant(const TemporalState& s,const Pending& p) const {
        for(const auto& v:variants)if(v.physical==p.action && v.start_outcome==p.start_outcome) {
            bool matches=true;
            for(const auto& n:v.numbers) {
                double value=s.numbers.at(n.first);for(const auto& r:p.restore_numbers)if(r.index==n.first)value+=r.adjustment;
                if(value!=n.second)matches=false;
            }
            for(const auto& f:v.before) {
                bool value=s.facts.at(f.first);for(const auto& r:p.restore_facts)if(r.index==f.first)value=r.truth;
                if(value!=f.second)matches=false;
            }
            if(matches)return v;
        }
        throw std::runtime_error("Pending action has no exact temporal projection: " + d.actions.at(p.action).name);
    }
    void fix(tp::STN& stn,int node,Tick t) const {stn.add(0,node,-tp::ExactTime(t));stn.add(node,0,tp::ExactTime(t));}
    tp::STN project(const TemporalState& s,tp::Bits* values=nullptr) const {
        tp::STN stn(tp::ExactTime(graph.bounded_horizon ? horizon : Tick(1000000000) * d.scale),0,tp::ExactTime(d.scale));
        if(values) {
            values->assign(graph.words,0);for(std::size_t i=0;i<s.facts.size();++i)if(s.facts[i])put(*values,int(i));
            for(const auto& item:bounds) {
                double value=s.numbers.at(item.first);if(value!=std::floor(value) || value<0 || value>item.second)throw std::runtime_error("Particle counter exceeds its declared bound");
                put(*values,number_base.at(item.first)+int(value));
            }
        }
        auto pending=[&](int start,int end,Tick at){
            int node=stn.update(graph,start,-1);fix(stn,node,at);
            if(values)put(*values,graph.actions[end].execution);
        };
        for(const auto& p:s.pending){const auto& v=variant(s,p);pending(v.start,v.end,p.start);}
        for (const auto& timer : timers)
            if ((timer.calendar >= int(s.calendar_cursor) && timer.calendar >= 0) ||
                (timer.calendar == -2 && timer.delay > s.now))
            pending(timer.start,timer.end,0);
        for(const auto& future:s.scheduled) {
            auto found=std::find_if(timers.begin(),timers.end(),[&](const Timer& t){return t.calendar==-1 && same_effects(t.effects,future.effects);});
            if(found==timers.end())throw std::runtime_error("Scheduled effect has no PTRPG timer");
            pending(found->start,found->end,future.time-found->delay);
        }
        stn.add(0,1,-tp::ExactTime(s.now));return stn;
    }
    int known(const Expr& e,const TemporalState& s,const std::map<int,int>& changes={}) const {
        if(e.op=="FACT"){auto f=changes.find(e.index);return f==changes.end()?s.known[e.index]:f->second;}
        if(e.op=="TRUE")return 1;
        if(e.op=="NOT"){int n=known(e.children.at(0),s,changes);return n<0?-1:1-n;}
        if(e.op=="AND"){int result=1;for(const auto& c:e.children){int n=known(c,s,changes);if(n==0)return 0;if(n<0)result=-1;}return result;}
        Binding b;for(std::size_t i=0;i<s.numbers.size();++i)b[int(i)]=int(s.numbers[i]);return condition_value(e,{},b,d);
    }
    bool closes_required_shift(Tick time) const {
        for(const auto& goal:d.goals)if(goal.op=="FACT" && d.facts[goal.index]=="(shift-open)")
            for(const auto& event:d.calendar)
                if(event.time==time && event.effect.index==goal.index && event.effect.op=="CLEAR")return true;
        return false;
    }
};

PtrpgStnModel::PtrpgStnModel(const TemporalModel& model, std::uint64_t seed,
                             const std::string& heuristic, bool sequential)
    : impl_(new Impl(model, seed, heuristic, sequential)) {}
PtrpgStnModel::~PtrpgStnModel()=default;
const PtrpgStnDiagnostics& PtrpgStnModel::diagnostics() const{return impl_->stats;}
void PtrpgStnModel::reset_diagnostics() const{impl_->stats={};}
bool PtrpgStnModel::temporally_consistent(const StatePtr& input,const Action& action) const {
    auto& x=*impl_;const auto& s=state(input);++x.stats.stn_checks;
    if(action=="__advance__") {
        Tick next=x.horizon;
        for(const auto& p:s.pending)next=std::min(next,p.end);
        if(s.calendar_cursor<x.d.calendar.size())next=std::min(next,x.d.calendar[s.calendar_cursor].time);
        for(const auto& timer:s.scheduled)next=std::min(next,timer.time);
        for(const auto& deadline:x.d.goal_deadlines)if(deadline.time>s.now)next=std::min(next,deadline.time);
        std::map<int,int> future;
        for(const auto& p:s.pending)if(p.end<=next) {
            const auto& a=x.d.actions[p.action];
            // An unobserved completion may achieve a deadline. Keep every
            // possible outcome; do not use the particle's actual hidden value.
            for(const auto& e:a.end_effects)if(e.op=="SET" || e.op=="CLEAR")future[e.index]=-1;
            for(const auto& o:a.outcomes)if(o.probability>0)
            {
                for(const auto& e:o.effects)if(e.op=="SET" || e.op=="CLEAR")future[e.index]=-1;
                if(o.restore_start)for(const auto& restore:p.restore_facts)future[restore.index]=-1;
            }
        }
        for(std::size_t i=s.calendar_cursor;i<x.d.calendar.size();++i)if(x.d.calendar[i].time<=next)
            future[x.d.calendar[i].effect.index]=x.d.calendar[i].effect.op=="SET";
        for(const auto& timer:s.scheduled)if(timer.time<=next)
            for(const auto& e:timer.effects)future[e.index]=e.op=="SET";
        auto stn=x.project(s);stn.add(0,1,-tp::ExactTime(next));
        if(x.closes_required_shift(next))stn.add(0,0,-1);
        for(const auto& deadline:x.d.goal_deadlines)if(s.now<deadline.time && deadline.time<=next && x.known(deadline.condition,s,future)==0)
            stn.add(0,0,-1); // 0 <= -1 is an infeasibility witness, not a time gap.
        if(!stn.consistent)++x.stats.stn_rejected;
        return stn.consistent;
    }
    if(action.rfind("start:",0)!=0)return true;
    if(!s.pending.empty()){++x.stats.serial_rejected;return false;}
    int id=x.action_ids.at(action);const auto& source=x.d.actions[id];
    const Variant* chosen=nullptr;
    for(const auto& v:x.variants)if(v.physical==id) {
        bool match=true;for(const auto& n:v.numbers)if(s.numbers[n.first]!=n.second)match=false;
        for(const auto& f:v.before)if(s.known[f.first]>=0 && bool(s.known[f.first])!=f.second)match=false;
        if(match){chosen=&v;break;}
    }
    if(!chosen)throw std::runtime_error("Applicable action has no finite PTRPG variant");
    auto stn=x.project(s);int start=stn.update(x.graph,chosen->start,1);x.fix(stn,start,s.now);
    int end=stn.pending.back().end;stn.add(end,0,tp::ExactTime(x.horizon));
    if(x.closes_required_shift(s.now+source.duration))stn.add(0,0,-1);
    std::map<int,int> start_changes;
    for(const auto& e:source.start_effects)if(e.conditions.empty() && (e.op=="SET" || e.op=="CLEAR"))start_changes[e.index]=e.op=="SET";
    // End conditions are tested before simultaneous calendar effects by Env.
    // A literal invalidated strictly inside the interval bounds its endpoint.
    auto windows=[&](const std::vector<Expr>& terms){
        auto changed=start_changes;
        for(std::size_t i=s.calendar_cursor;i<x.d.calendar.size();++i) {
            const auto& event=x.d.calendar[i];changed[event.effect.index]=event.effect.op=="SET";
            for(const auto& e:terms)if(x.known(e,s,changed)==0)stn.add(end,0,tp::ExactTime(event.time));
        }
    };windows(source.invariant);
    // For the first sequential adapter, unknown end literals are left to the
    // generative model. Never prune a history using one particle's hidden truth.
    for(const auto& e:source.end)if(e.op=="FACT" || e.op=="NOT") {
        auto changed=start_changes;
        for(std::size_t i=s.calendar_cursor;i<x.d.calendar.size();++i) {
            const auto& event=x.d.calendar[i];if(event.time>=s.now+source.duration)break;
            changed[event.effect.index]=event.effect.op=="SET";
        }
        if(x.known(e,s,changed)==0)stn.add(0,0,-1); // A known-false end condition is infeasible.
    }
    for(const auto& deadline:x.d.goal_deadlines)if(deadline.time>s.now && x.known(deadline.condition,s,start_changes)==0) {
        auto future=start_changes;
        for(std::size_t i=s.calendar_cursor;i<x.d.calendar.size();++i)if(x.d.calendar[i].time<=deadline.time)
            future[x.d.calendar[i].effect.index]=x.d.calendar[i].effect.op=="SET";
        for(const auto& timer:s.scheduled)if(timer.time<=deadline.time)
            for(const auto& e:timer.effects)future[e.index]=e.op=="SET";
        if(x.known(deadline.condition,s,future)==0) {
            stn.add(end,0,tp::ExactTime(deadline.time));
            if(s.now+source.duration==deadline.time) {
                for(const auto& e:source.end_effects)if(e.op=="SET" || e.op=="CLEAR")future[e.index]=-1;
                for(const auto& o:source.outcomes)if(o.probability>0)
                {
                    for(const auto& e:o.effects)if(e.op=="SET" || e.op=="CLEAR")future[e.index]=-1;
                    if(o.restore_start)for(const auto& e:source.start_effects)future[e.index]=-1;
                }
                if(x.known(deadline.condition,s,future)==0)stn.add(0,0,-1);
            }
        }
    }
    if(!stn.consistent)++x.stats.stn_rejected;
    return stn.consistent;
}
std::vector<Action> PtrpgStnModel::actions(const StatePtr& s,const History& history) const {
    if (!impl_->sequential) return impl_->physical.actions(s, history);
    std::vector<Action> result;
    for(const auto& a:impl_->physical.actions(s,history))if(temporally_consistent(s,a))result.push_back(a);
    return result;
}
std::string PtrpgStnModel::temporal_dead_end_reason(const Particles& belief,const History& history) const {
    if (!impl_->sequential || belief.empty()) return {};
    std::set<std::string> checked;
    std::ostringstream reason;
    reason << "No STN-consistent next action (including time advance) in the current belief";
    for(const auto& particle:belief) {
        const auto& s=state(particle);
        // Both physical applicability and the STN filter use public knowledge.
        // Check each distinct public state, rather than treating one sampled
        // private assignment as the entire belief.
        if(!checked.insert(s.public_key()).second)continue;
        if(s.status!="running")return {};
        const auto candidates=impl_->physical.actions(particle,history);
        if(candidates.empty())return {}; // No physical action is a separate case.
        for(const auto& action:candidates)if(temporally_consistent(particle,action))return {};
        reason << "; time=" << double(s.now)/impl_->d.scale << "s";
        for(const auto& deadline:impl_->d.goal_deadlines)
            if(deadline.time>=s.now && impl_->known(deadline.condition,s)==0)
                reason << "; unmet deadline " << deadline.name << " at "
                       << double(deadline.time)/impl_->d.scale << "s ("
                       << double(deadline.time-s.now)/impl_->d.scale << "s remaining)";
    }
    return reason.str();
}
Step PtrpgStnModel::sample(const StatePtr& s,const Action& a,Random& random) const{return impl_->physical.sample(s,a,random);}
bool PtrpgStnModel::is_terminal(const StatePtr& s) const{return state(s).status!="running";}
double PtrpgStnModel::evaluate(const StatePtr& input,const History&,Random&) const {
    auto& x=*impl_;const auto& s=state(input);++x.stats.evaluations;
    if(s.status!="running")return x.stats.last_value=s.status=="solved"?1:0;
    tp::Bits positive;auto stn=x.project(s,&positive);
    if(!stn.consistent)return x.stats.last_value=0;
    return x.stats.last_value=tp::heuristic(x.graph,positive,stn,true,x.random,true,nullptr,x.evaluator.get());
}
} // namespace pomcp
