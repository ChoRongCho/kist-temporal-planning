#include "pomcp/counted_prior.h"
#include "pomcp/random.h"
#include <algorithm>
#include <numeric>
#include <stdexcept>

namespace pomcp {
CountedPrior::CountedPrior(const TemporalDefinition& d, const TemporalState& s)
    : definition_(d), support_(s.support), clauses_(s.nonterminal_goal_constraints),
      offsets_(d.groups.size(), -1), suffix_(d.groups.size()+1, 1) {
    for (const auto& population : d.populations) {
        for (int g : population.groups) offsets_.at(g) = int(counts_.size());
        counts_.insert(counts_.end(), population.counts.begin(), population.counts.end());
    }
    for (std::size_t i=d.groups.size(); i>0; --i) {
        double mass=0;
        for (std::size_t j=0; j<d.groups[i-1].alternatives.size(); ++j)
            if (support_.at(i-1).at(j)) mass+=d.groups[i-1].alternatives[j].probability;
        suffix_[i-1]=mass*suffix_[i];
    }
}
std::vector<int> CountedPrior::satisfied_after(std::size_t i, std::size_t j, std::vector<int> satisfied) const {
    const auto& group=definition_.groups[i];
    const auto& truth=group.alternatives[j].truth;
    for (std::size_t c=0; c<clauses_.size(); ++c) if (!satisfied[c])
        for (int id : clauses_[c])
            if (std::find(group.fluents.begin(),group.fluents.end(),id)!=group.fluents.end() &&
                std::find(truth.begin(),truth.end(),id)==truth.end()) {satisfied[c]=1;break;}
    return satisfied;
}
double CountedPrior::sum(std::size_t i, const std::vector<int>& remaining,
                        const std::vector<int>& satisfied, const std::function<void()>& budget) const {
    if (budget) budget();
    const bool counts_done=std::all_of(remaining.begin(),remaining.end(),[](int n){return n==0;});
    const bool clauses_done=std::all_of(satisfied.begin(),satisfied.end(),[](int n){return n!=0;});
    if (i==definition_.groups.size()) return counts_done && clauses_done ? 1 : 0;
    // After all counted groups, the remaining independent factors factorize.
    if (counts_done && clauses_done &&
        std::all_of(offsets_.begin()+i,offsets_.end(),[](int n){return n<0;})) return suffix_[i];
    std::vector<int> key{int(i)};
    key.insert(key.end(),remaining.begin(),remaining.end());
    key.insert(key.end(),satisfied.begin(),satisfied.end());
    if (auto found=memo_.find(key); found!=memo_.end()) return found->second;
    double mass=0;
    const auto& group=definition_.groups[i];
    for (std::size_t j=0; j<group.alternatives.size(); ++j) if (support_[i][j]) {
        auto next=remaining;
        if (offsets_[i]>=0) {
            if (next.at(offsets_[i]+j)==0) continue;
            --next[offsets_[i]+j];
        }
        mass+=group.alternatives[j].probability*sum(i+1,next,satisfied_after(i,j,satisfied),budget);
    }
    memo_.emplace(std::move(key),mass);
    return mass;
}
double CountedPrior::mass(const std::function<void()>& budget) const {
    return sum(0,counts_,std::vector<int>(clauses_.size(),0),budget);
}
std::vector<int> CountedPrior::sample(Random& random, const std::function<void()>& budget) const {
    if (!(mass(budget)>0)) throw std::runtime_error("Declared population counts contradict observed prior support");
    auto remaining=counts_;
    std::vector<int> satisfied(clauses_.size(),0), selected;
    for (std::size_t i=0; i<definition_.groups.size(); ++i) {
        if (budget) budget();
        const auto& group=definition_.groups[i];
        std::vector<double> weights(group.alternatives.size(),0);
        for (std::size_t j=0; j<group.alternatives.size(); ++j) if (support_[i][j]) {
            auto next=remaining;
            if (offsets_[i]>=0) {
                if (next.at(offsets_[i]+j)==0) continue;
                --next[offsets_[i]+j];
            }
            weights[j]=group.alternatives[j].probability*sum(i+1,next,satisfied_after(i,j,satisfied),budget);
        }
        double draw=random.uniform()*std::accumulate(weights.begin(),weights.end(),0.0);
        int chosen=-1;
        for (std::size_t j=0; j<weights.size(); ++j) if (weights[j]>0) {
            chosen=int(j);
            if (draw<weights[j]) break;
            draw-=weights[j];
        }
        if (chosen<0) throw std::runtime_error("Empty counted prior conditional distribution");
        if (offsets_[i]>=0) --remaining[offsets_[i]+chosen];
        satisfied=satisfied_after(i,chosen,std::move(satisfied));
        selected.push_back(chosen);
    }
    return selected;
}
} // namespace pomcp
