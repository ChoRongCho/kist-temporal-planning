#include "pomcp/temporal.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <map>
#include <set>
#include <stdexcept>

namespace pomcp {
namespace {
const TemporalState& state(const StatePtr& p) { return dynamic_cast<const TemporalState&>(*p); }
bool reads_latent(const Expr& e, const std::set<int>& latent) {
    if (e.op == "FACT" && latent.count(e.index)) return true;
    for (const auto& c : e.children) if (reads_latent(c, latent)) return true;
    return false;
}
// Absolute prior mass of the supported initial alternatives and the retained
// past nonterminal-goal clauses. DP sums correlated clauses; no MAP or uniform
// substitute is used when a normalizer is zero.
double prior_mass(const TemporalDefinition& d, const TemporalState& s,
                  const std::function<void()>& budget) {
    const auto& clauses=s.nonterminal_goal_constraints;
    std::vector<double> suffix(d.groups.size()+1,1);
    for (std::size_t i=d.groups.size(); i>0; --i) {
        double mass=0;
        for (std::size_t j=0;j<d.groups[i-1].alternatives.size();++j)
            if (s.support[i-1][j]) mass+=d.groups[i-1].alternatives[j].probability;
        suffix[i-1]=suffix[i]*mass;
    }
    if (clauses.empty()) return suffix[0];
    std::map<std::pair<std::size_t,std::string>,double> cache;
    std::function<double(std::size_t,std::string)> sum=[&](std::size_t i,std::string satisfied) -> double {
        budget();
        if (std::all_of(satisfied.begin(),satisfied.end(),[](char x){return x!=0;})) return suffix[i];
        if (i==d.groups.size()) return 0;
        auto key=std::make_pair(i,satisfied); auto found=cache.find(key);
        if (found!=cache.end()) return found->second;
        const auto& group=d.groups[i]; double mass=0;
        for(std::size_t j=0;j<group.alternatives.size();++j) if(s.support[i][j]) {
            const auto& a=group.alternatives[j]; auto next=satisfied;
            for(std::size_t c=0;c<clauses.size();++c) if(!next[c])
                for(int id:clauses[c])
                    if(std::find(group.fluents.begin(),group.fluents.end(),id)!=group.fluents.end() &&
                       std::find(a.truth.begin(),a.truth.end(),id)==a.truth.end()) {next[c]=1;break;}
            mass+=a.probability*sum(i+1,next);
        }
        cache.emplace(std::move(key),mass); return mass;
    };
    return sum(0,std::string(clauses.size(),0));
}
}
void TemporalModel::validate_reachable_filter() const {
    if (reachable_validated_) return;
    const auto& d=*definition_; std::set<int> latent;
    for(const auto& g:d.groups) latent.insert(g.fluents.begin(),g.fluents.end());
    for(const auto& g:d.goals) if(g.op!="FACT")
        throw std::runtime_error("reachable filter currently requires fact goals");
    for(const auto& a:d.actions) {
        if(a.transition_at_start)
            throw std::runtime_error("reachable PO filter does not handle start-time transitions");
        if(!a.observe_outcome && std::count_if(a.outcomes.begin(),a.outcomes.end(),[](const auto& o){return o.probability>0;})>1)
            throw std::runtime_error("reachable filter requires observed stochastic completion outcomes");
        for(const auto& o:a.observations) if(reads_latent(o.first,latent))
            throw std::runtime_error("reachable filter requires public observation filters");
        for(const auto& e:a.end) if(reads_latent(e,latent))
            throw std::runtime_error("reachable filter does not support latent end conditions");
        auto effects=[&](const std::vector<Effect>& list,bool start) {
            for(const auto& e:list) {
                if(start && (e.op=="SET" || e.op=="CLEAR") && latent.count(e.index))
                    throw std::runtime_error("reachable filter does not support initial latent start reservations");
                for(const auto& c:e.conditions) if(reads_latent(c,latent))
                    throw std::runtime_error("reachable filter does not support latent conditional effects");
            }
        };
        effects(a.start_effects,true);effects(a.end_effects,false);
        for(const auto& o:a.outcomes) {
            effects(o.effects,false);
            for(const auto& f:o.delayed) effects(f.effects,false);
        }
    }
    reachable_validated_ = true;
}
Particles TemporalModel::reachable_posterior(const Particles& sources,const Action& action,
    const Feedback& feedback,std::size_t count,Random& random,FilterDiagnostics& stats,double time_budget_seconds) const {
    validate_reachable_filter();
    if(sources.empty() || count==0) throw std::runtime_error("reachable filter requires nonempty prior particles");
    using Clock=std::chrono::steady_clock; const auto started=Clock::now();
    auto budget=[&] {
        if(time_budget_seconds>0 && std::chrono::duration<double>(Clock::now()-started).count()>=time_budget_seconds)
            throw std::runtime_error("Belief update response deadline exceeded");
    };
    const auto& d=*definition_;stats={};stats.sources=sources.size();
    std::map<int,std::string> forced;
    for(const auto& o:feedback.outcomes)
        if(!forced.emplace(o.first,o.second).second) throw std::runtime_error("Duplicate observed completion outcome");
    // Each empirical source has mass 1/N. Repeated states encode their prior
    // weights; every source is considered, independently of tree visit counts.
    std::vector<std::pair<StatePtr,double>> candidates;
    std::map<std::string,double> normalizers;
    auto mass=[&](const TemporalState& s) {
        auto key=s.public_key();auto f=normalizers.find(key);
        if(f!=normalizers.end())return f->second;
        // Both masses use the same population normalizer, which cancels in
        // numerator/denominator. Do not factor correlated class counts.
        auto value=d.populations.empty() ? prior_mass(d,s,budget) : counted_prior_mass(s,budget);
        normalizers.emplace(std::move(key),value);return value;
    };
    for(const auto& source:sources) {
        budget();++stats.candidates;
        const auto& before=state(source);std::map<int,bool> predicted;
        double trans_prob=1;
        auto trial=transition(source,action,&predicted,nullptr,&forced,&trans_prob);
        const auto& after=state(trial.state);
        if(after.now!=feedback.time || trial.reward!=feedback.reward || predicted.size()!=feedback.observed_facts.size()) continue;
        auto conditioned=std::make_shared<TemporalState>(before);
        bool compatible=true;
        auto restrict_fact=[&](int id,bool observed) {
            bool initial=false;
            for(std::size_t i=0;i<d.groups.size();++i) {
                const auto& g=d.groups[i];
                if(std::find(g.fluents.begin(),g.fluents.end(),id)==g.fluents.end())continue;
                initial=true;
                for(std::size_t j=0;j<g.alternatives.size();++j) {
                    const auto& truth=g.alternatives[j].truth;
                    if((std::find(truth.begin(),truth.end(),id)!=truth.end())!=observed) conditioned->support[i][j]=0;
                }
            }
            return initial;
        };
        for(const auto& e:feedback.observed_facts) {
            if(!predicted.count(e.first)) {compatible=false;break;}
            if(!after.modified.at(e.first) && restrict_fact(e.first,e.second)) continue;
            if(bool(after.facts.at(e.first))!=e.second) {compatible=false;break;}
        }
        if(!compatible)continue;
        // No new initial-state restriction, no informative terminal status:
        // propagate the actual empirical source instead of drawing it again.
        // This keeps an uninformative start response from changing the latent
        // mixture and is independent of visits/particles in the search tree.
        bool public_goal_false=!after.pending.empty();
        for(const auto& goal:d.goals)if(after.known.at(goal.index)==0)public_goal_false=true;
        if(conditioned->support==before.support && trial.observation==feedback.observation &&
           feedback.status=="running" && public_goal_false) {
            const double weight=trans_prob/sources.size();
            if(weight>0){candidates.push_back({trial.state,weight});++stats.propagated_without_refresh;}
            continue;
        }
        const double denominator=mass(before);
        if(!(denominator>0))throw std::runtime_error("Prior/history support has zero probability");
        if(!(mass(*conditioned)>0))continue;
        // Refresh before replay so inferred knowledge uses the ACTUAL fluent
        // observation, not the unrelated prediction of one prior particle.
        auto refreshed=rejuvenate(conditioned,random,budget);
        auto next=transition(refreshed,action,nullptr,nullptr,&forced);
        const auto& posterior_state=state(next.state);
        // Goal status is also observed evidence. Preserve its correlations
        // instead of independently normalizing factors that share a clause.
        if(feedback.status=="solved" || feedback.status=="running") {
            bool public_false=!posterior_state.pending.empty();std::vector<int> unknown;
            for(const auto& g:d.goals) {
                const int known=posterior_state.known.at(g.index);
                if(known==0)public_false=true;
                if(known<0) {
                    if(posterior_state.modified.at(g.index))throw std::runtime_error("reachable filter cannot condition an unknown modified goal");
                    unknown.push_back(g.index);
                }
            }
            if(feedback.status=="solved") {
                if(public_false)continue;
                for(int id:unknown) if(!restrict_fact(id,true))compatible=false;
            } else if(!public_false) {
                if(unknown.empty())continue;
                if(std::find(conditioned->nonterminal_goal_constraints.begin(),conditioned->nonterminal_goal_constraints.end(),unknown)==conditioned->nonterminal_goal_constraints.end())
                    conditioned->nonterminal_goal_constraints.push_back(unknown);
            }
        }
        if(!compatible)continue;
        const double numerator=mass(*conditioned);
        if(!(numerator>0))continue;
        // Conditional refresh draws only still-unmodified initial factors from
        // declared prior support restricted by actual observation/history. It
        // preserves modified facts, numbers, clock and pending actions. This is
        // an observation-conditioned proposal, never environment truth injection.
        refreshed=rejuvenate(conditioned,random,budget);
        next=transition(refreshed,action,nullptr,nullptr,&forced);
        if(next.observation!=feedback.observation || next.reward!=feedback.reward)
            throw std::runtime_error("Observed packet is inconsistent with reachable filter assumptions/model");
        const double weight=trans_prob*(numerator/denominator)/sources.size();
        if(weight>0)candidates.push_back({std::move(next.state),weight});
    }
    stats.retained=candidates.size();
    if(candidates.empty())throw std::runtime_error("Observation has zero probability under prior/history/transition support");
    double total=0,squares=0;for(const auto& p:candidates)total+=p.second;
    if(!(total>0) || !std::isfinite(total))throw std::runtime_error("Invalid reachable posterior probability mass");
    for(auto& p:candidates){p.second/=total;squares+=p.second*p.second;}
    stats.evidence_probability=total;stats.effective_samples=1/squares;
    // Systematic weighted resampling preserves equal-mass candidates one for
    // one, rather than repeatedly sampling a few states with replacement.
    Particles result;result.reserve(count);std::size_t index=0;double cumulative=candidates[0].second;
    const double offset=random.uniform()/count;
    for(std::size_t i=0;i<count;++i) {
        budget();const double point=offset+double(i)/count;
        while(point>=cumulative && index+1<candidates.size())cumulative+=candidates[++index].second;
        result.push_back(candidates[index].first->clone());
    }
    std::set<std::string> unique;for(const auto& p:result)unique.insert(p->key());stats.unique=unique.size();
    return result;
}
} // namespace pomcp
