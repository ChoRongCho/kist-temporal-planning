// 컴파일된 MDP를 읽고 action의 적용 가능 여부와 확률적 전이를 계산한다.
#include "model.h"
#include "trace.h"
#include <cstddef>
#include <sstream>
#include <stdexcept>
#include <string>
#include <cmath>

namespace tp {

bool subset(const Bits& a, const Bits& b) {
    for (size_t i = 0; i < a.size(); ++i) if (a[i] & ~b[i]) return false;
    return true;
}

bool disjoint(const Bits& a, const Bits& b) {
    for (size_t i = 0; i < a.size(); ++i) if (a[i] & b[i]) return false;
    return true;
}

Bits Model::read_bits(std::istream& input) const {
    int count;
    if (!(input >> count) || count < 0 || count > facts) throw std::runtime_error("Invalid fact count");
    Bits result(words, 0);
    for (int i = 0, id; i < count; ++i) {
        if (!(input >> id) || id < 0 || id >= facts) throw std::runtime_error("Invalid fact id");
        result[id / 64] |= uint64_t(1) << (id % 64);
    }
    return result;
}

Model::Model(const char* data) {
    std::istringstream input(data);
    std::string version, deadline_token;
    int count;
    if (!(input >> version >> facts >> count >> deadline_token >> discount) || (version != "TPMCTS1" && version != "TPMCTS2" && version != "TPMCTS3" && version != "TPMCTS4" && version != "TPMCTS5")
        || facts < 0 || count < 0)
        throw std::runtime_error("Invalid native model header");
    deadline=std::stod(deadline_token);
    if (version != "TPMCTS5") stn_deadline=fraction_token(deadline_token);
    if (version != "TPMCTS1") {
        int starts;
        if (!(input >> epsilon >> starts) || epsilon < 0 || starts < 0 || starts > count)
            throw std::runtime_error("Invalid input-adapter header");
        for (int i=0, id; i<starts; ++i) {
            if (!(input >> id) || id < 0 || id >= count) throw std::runtime_error("Invalid calendar start");
            initial_starts.push_back(id);
        }
        stn_gap=ExactTime(epsilon);
    }
    // STN에 넣을 deadline과 단위 변환 계수, 시각 간격을 유리수로 읽는다.
    if(version=="TPMCTS4" || version=="TPMCTS5") {
        std::string exact_deadline,scale,gap;
        if(!(input>>exact_deadline>>scale>>gap))throw std::runtime_error("Invalid exact time transfer");
        stn_deadline=fraction_token(exact_deadline);
        stn_scale=fraction_token(scale);
        stn_gap=fraction_token(gap);
    }
    if(version=="TPMCTS5") {
        int bounded;
        if(!(input>>bounded) || bounded<0 || bounded>1)throw std::runtime_error("Invalid horizon policy");
        bounded_horizon=bounded;
        if (bounded_horizon && !std::isfinite(deadline))
            throw std::runtime_error("A bounded model requires a finite deadline");
    }
    words = (facts + 63) / 64;
    initial_keys = read_bits(input); initial = read_bits(input); goals = read_bits(input);
    actions.resize(count);
    for (auto& a : actions) {
        std::string duration_token;
        if (!(input >> a.kind >> a.pair >> duration_token >> a.execution)
            || a.kind < 0 || a.kind > 3
            || ((a.kind==1||a.kind==2) && (a.pair < 0 || a.pair >= count
                || a.execution < 0 || a.execution >= facts)))
            throw std::runtime_error("Invalid action header");
        a.duration=std::stod(duration_token);
        a.stn_duration=a.stn_duration_upper=fraction_token(duration_token);
        if(version=="TPMCTS4" || version=="TPMCTS5") {
            std::string exact_duration,exact_upper;
            if(!(input>>exact_duration>>exact_upper))throw std::runtime_error("Invalid exact duration transfer");
            a.stn_duration=fraction_token(exact_duration);
            a.stn_duration_upper=fraction_token(exact_upper);
        }
        if(version=="TPMCTS5") {
            int automatic, same_time;
            if(!(input>>automatic>>same_time) || automatic<0 || automatic>1 || same_time<0 || same_time>1)
                throw std::runtime_error("Invalid automatic endpoint metadata");
            a.automatic=automatic; a.same_time_as_previous=same_time;
        }
        a.pos = read_bits(input); a.neg = read_bits(input);
        a.add = read_bits(input); a.del = read_bits(input); a.relevant_add = read_bits(input);
        if(version=="TPMCTS3" || version=="TPMCTS4" || version=="TPMCTS5") {
            int groups;
            if(!(input>>groups)||groups<0)throw std::runtime_error("Invalid probability group count");
            for(int g=0;g<groups;++g) {
                ProbabilityEffect pe;pe.affected=read_bits(input);
                int cases;if(!(input>>cases)||cases<=0)throw std::runtime_error("Invalid probability cases");
                for(int c=0;c<cases;++c) {
                    ProbabilityCase row;row.pos=read_bits(input);row.neg=read_bits(input);
                    int outcomes;if(!(input>>outcomes)||outcomes<0)throw std::runtime_error("Invalid outcome count");
                    double sum=0;
                    for(int j=0;j<outcomes;++j) {
                        Outcome outcome;
                        if(!(input>>outcome.probability)||!std::isfinite(outcome.probability)||outcome.probability<0)
                            throw std::runtime_error("Invalid probability");
                        sum+=outcome.probability;outcome.add=read_bits(input);outcome.del=read_bits(input);
                        row.outcomes.push_back(std::move(outcome));
                    }
                    if(outcomes && std::abs(sum-1)>1.4901161193847656e-8)throw std::runtime_error("Probabilities do not sum to one");
                    pe.cases.push_back(std::move(row));
                }
                a.probabilistic.push_back(std::move(pe));
            }
        }
    }
    for(int i=0;i<int(actions.size());++i)if(actions[i].automatic)automatic_starts.push_back(i);
    std::string extra;
    if (input >> extra) throw std::runtime_error("Trailing native model data");
}

bool Model::terminal(const Bits& state) const { return subset(goals, state); }

bool Model::legal(const Bits& state, int id) const {
    const auto& a = actions[id];
    if(a.kind==3)return false; // 원본 MDP에서는 NoOpAction을 후보에서 제외한다.
    if (!subset(a.pos, state) || !disjoint(a.neg, state)) return false;
    if(a.automatic)return true;
    // 전제조건을 만족하는 자동 시작이 있으면 수동 action보다 먼저 처리한다.
    for(int candidate_id:automatic_starts) {
        const auto& candidate=actions[candidate_id];
        if(candidate.automatic && subset(candidate.pos,state) && disjoint(candidate.neg,state))return false;
    }
    if (a.kind != 1) return true;
    // 시작 action의 relevance는 현재 fact와 짝이 되는 종료의 효과를 함께 검사한다.
    const auto& end = actions[a.pair];
    bool irrelevant=subset(a.relevant_add,state)&&subset(end.add,state)&&disjoint(end.del,state);
    for(const auto& pe:end.probabilistic)irrelevant=irrelevant&&subset(pe.affected,state);
    return !irrelevant;
}

void Model::sample_effects(const Bits& state,int id,Random& random,Bits& add,Bits& del,Trace* trace,const char* context,OutcomeChoices* realized) const {
    int group=0;
    for(const auto& pe:actions[id].probabilistic) {
        // 효과 그룹마다 전이 전 상태를 기준으로 처음 일치하는 확률 표를 고른다.
        const ProbabilityCase* selected=nullptr;
        for(const auto& row:pe.cases)if(subset(row.pos,state)&&disjoint(row.neg,state)){selected=&row;break;}
        if(!selected)throw std::runtime_error("Incomplete probability function partition");
        if(selected->outcomes.empty()){
            if(realized) realized->emplace_back(selected-pe.cases.data(), -1);
            ++group;continue;
        }
        // 원본 np.random.choice(p=...)는 outcome이 하나로 확정돼도 난수를 뽑는다. 같은 난수 소비 순서를 유지한다.
        double draw=random.numpy.uniform(),total=0;
        for(const auto& outcome:selected->outcomes)total+=outcome.probability;
        double cumulative=0;const Outcome* chosen=&selected->outcomes.back();
        for(const auto& outcome:selected->outcomes){cumulative+=outcome.probability;if(draw<cumulative/total){chosen=&outcome;break;}}
        if(realized) realized->emplace_back(selected-pe.cases.data(), chosen-selected->outcomes.data());
        if(trace)trace->emit("probability_draw",[&](std::ostream& out){
            out<<",\"context\":\""<<context<<"\",\"action\":"<<id<<",\"group\":"<<group
               <<",\"case\":"<<(selected-pe.cases.data())<<",\"draw\":"<<draw
               <<",\"outcome\":"<<(chosen-selected->outcomes.data())<<",\"probability\":"<<chosen->probability;});
        for(int i=0;i<words;++i){add[i]|=chosen->add[i];del[i]|=chosen->del[i];}
        ++group;
    }
}

Bits Model::step(const Bits& state, int id, Random& random,Trace* trace,const char* context,OutcomeChoices* realized) const {
    if (realized) realized->clear();
    Bits result(words);
    const auto& a = actions[id];
    for (int i = 0; i < words; ++i) result[i] = (state[i] | a.add[i]) & ~a.del[i];
    if (!a.probabilistic.empty()) {
        Bits add(words), del(words);
        // 확률 표의 조건은 원래 상태에서 확인하고, 뽑은 효과는 결과 상태에 적용한다.
        sample_effects(state, id, random, add, del, trace, context, realized);
        for (int i = 0; i < words; ++i) result[i] = (result[i] | add[i]) & ~del[i];
    }
    if(trace)trace->emit("transition",[&](std::ostream& out){
        out<<",\"context\":\""<<context<<"\",\"action\":"<<id<<",\"before\":";trace_bits(out,state,facts);
        out<<",\"after\":";trace_bits(out,result,facts);
        out<<",\"added\":";trace_difference(out,result,state,facts);
        out<<",\"removed\":";trace_difference(out,state,result,facts);});
    return result;
}

} // 네임스페이스 tp
