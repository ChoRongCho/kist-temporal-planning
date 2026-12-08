#include "pomcp/temporal.h"
#include "pomcp/random.h"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <set>
using namespace pomcp;
static void require(bool ok, const char* message) { if (!ok) throw std::runtime_error(message); }
static const TemporalState& state(const StatePtr& p) { return dynamic_cast<const TemporalState&>(*p); }
static int class_of(const TemporalDefinition& d, const TemporalState& s, int g) {
    for (std::size_t a=0; a<d.groups[g].alternatives.size(); ++a) {
        const auto& truth=d.groups[g].alternatives[a].truth;
        bool matches=true;
        for (int id : d.groups[g].fluents)
            if (bool(s.facts[id])!=(std::find(truth.begin(),truth.end(),id)!=truth.end())) matches=false;
        if (matches) return int(a);
    }
    throw std::runtime_error("Sample violates a categorical class definition");
}
static void check_counts(const TemporalDefinition& d, const TemporalState& s) {
    for (const auto& population : d.populations) {
        std::vector<int> actual(population.counts.size(),0);
        for (int g : population.groups) ++actual[class_of(d,s,g)];
        require(actual==population.counts,"Sample violates the declared population counts");
    }
}
int main(int argc, char**) { try {
    PythonRandom random(42);
    if (argc>1) {
        auto input=read_temporal(std::cin); TemporalModel model(input.definition);
        require(!input.definition->populations.empty(),"Expected a counted population");
        std::set<std::string> sampled;
        for (int i=0;i<256;++i) {
            auto p=model.initial_particle(random);check_counts(*input.definition,state(p));sampled.insert(p->key());
        }
        require(sampled.size()>1,"Population sampler collapsed to one private world");
        std::cout<<"{\"samples\":256,\"unique\":"<<sampled.size()<<",\"status\":\"passed\"}\n";
        return 0;
    }
    auto d=std::make_shared<TemporalDefinition>(); d->scale=1;
    for (int i=0;i<3;++i) {
        d->facts.push_back("(good "+std::to_string(i)+")");
        d->facts.push_back("(bad "+std::to_string(i)+")");
        d->groups.push_back({{2*i,2*i+1},{{.5,{2*i}},{.5,{2*i+1}}}});
    }
    d->facts.push_back("(unfinished)");Expr goal;goal.op="FACT";goal.index=6;d->goals={goal};
    d->populations={{{0,1,2},{2,1}}};
    TemporalModel model(d);
    int bad_counts[3]={0,0,0};StatePtr source;
    for (int i=0;i<6000;++i) {
        source=model.initial_particle(random);const auto& s=state(source);check_counts(*d,s);
        for (int j=0;j<3;++j) bad_counts[j]+=s.facts[2*j+1];
    }
    for (int n:bad_counts) require(n>1800 && n<2200,"Assignments are not exchangeable across identities");
    auto observed=std::make_shared<TemporalState>(state(source));observed->support[0]={1,0};
    const auto unconditioned=model.counted_prior_mass(state(source));
    require(std::abs(model.counted_prior_mass(*observed)/unconditioned-2.0/3)<1e-12,"Wrong correlated evidence probability");
    int second_bad=0;
    for (int i=0;i<2000;++i) {
        auto p=model.rejuvenate(observed,random);check_counts(*d,state(p));
        require(state(p).facts[0],"Conditional sampler contradicts the observation");second_bad+=state(p).facts[3];
    }
    require(second_bad>850 && second_bad<1150,"Conditional probability should be one half");
    auto impossible=std::make_shared<TemporalState>(*observed);
    impossible->support[0]={0,1};impossible->support[1]={0,1};
    require(model.counted_prior_mass(*impossible)==0,"Infeasible observed counts retain probability mass");
    bool rejected=false;try {model.rejuvenate(impossible,random);}catch(const std::runtime_error&){rejected=true;}
    require(rejected,"Inconsistent evidence was silently replaced");
    auto clause=std::make_shared<TemporalState>(state(source));clause->nonterminal_goal_constraints={{0,2}};
    for(int i=0;i<100;++i) {
        auto p=model.rejuvenate(clause,random);check_counts(*d,state(p));
        require(!state(p).facts[0] || !state(p).facts[2],"Sampler ignored past nonterminal evidence");
    }
    // A changed physical fact must not be restored by resampling its initial class.
    observed->facts[0]=0;observed->modified[0]=1;
    require(!state(model.rejuvenate(observed,random)).facts[0],"Sampler undid an action effect");
    std::cout<<"counted prior tests passed\n";return 0;
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;} }
