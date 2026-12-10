// Optional, lossless JSONL diagnostics. Never consumes RNG or queries STN bounds.
#pragma once
#include "stn.h"
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <stdexcept>
#include <string_view>

namespace tp {
inline void trace_number(std::ostream& out, double value) {
    if (std::isfinite(value)) out << value; else out << "null";
}
inline void trace_bits(std::ostream& out, const Bits& bits, int facts) {
    out << '['; bool first=true;
    for (int i=0;i<facts;++i) if (bits[i/64] & (uint64_t(1)<<(i%64))) {
        if(!first)out<<',';first=false;out<<i;
    }
    out<<']';
}
inline void trace_difference(std::ostream& out,const Bits& a,const Bits& b,int facts) {
    out<<'[';bool first=true;
    for(int i=0;i<facts;++i)if((a[i/64]&~b[i/64])&(uint64_t(1)<<(i%64))) {
        if(!first)out<<',';first=false;out<<i;
    }
    out<<']';
}
inline void trace_bound(std::ostream& out,const TimeBound& value) {
    out<<"{\"value\":";trace_number(out,value.as_double());
    out<<",\"kind\":\""<<(value.is_float()?"float":"fraction")<<"\",\"exact\":";
    if(!value.is_float()||std::isfinite(value.as_double()))out<<'"'<<value.as_fraction()<<'"';else out<<"null";
    out<<'}';
}
inline void trace_stn(std::ostream& out,const STN& stn,bool graph=false) {
    out<<"{\"consistent\":"<<(stn.consistent?"true":"false")<<",\"lower_ticks\":[";
    for(size_t i=0;i<stn.distances.size();++i){if(i)out<<',';out<<'"'<<-stn.distances[i]<<'"';}
    out<<"],\"pending\":[";bool first=true;
    for(const auto& p:stn.pending){if(!first)out<<',';first=false;
        out<<"{\"action\":"<<p.action<<",\"start_event\":"<<p.start<<",\"end_event\":"<<p.end<<'}';}
    out<<']';
    if(graph){out<<",\"edges\":[";first=true;
        for(size_t i=0;i<stn.adjacency.size();++i)for(const auto& e:stn.adjacency[i]){
            if(!first)out<<',';first=false;out<<'['<<i<<','<<e.dst<<",\""<<e.bound<<"\"]";}
        out<<']';}
    out<<'}';
}
class Trace {
    std::ofstream sink;
    uint64_t sequence=0;
    bool decision_only=false;

    static bool decision_event(std::string_view event) {
        constexpr std::string_view replay_end = "_replay_end";
        return event == "decision_begin" || event == "decision_end" ||
               event == "backup" || event == "leaf_score" ||
               event == "uct_score" || event == "uct_choose" || event == "uct_choose_unvisited" ||
               event == "leaf_dead_end" || event == "terminal_branch" ||
               event == "ptrpg_end" || event == "optic_relaxed_plan_end" ||
               event == "sapa_heuristic_end" || event == "temporal_landmark_end" ||
               event == "deadline_heuristic_end" ||
               (event.size() >= replay_end.size() &&
                event.substr(event.size() - replay_end.size()) == replay_end);
    }
public:
    int64_t decision=-1,iteration=-1,evaluation=-1;
    void open_from_environment() {
        const char* path=std::getenv("TP_MCTS_NATIVE_TRACE");
        if(!path||!*path)return;
        sink.open(path,std::ios::out|std::ios::trunc);
        if(!sink)throw std::runtime_error("Cannot open TP_MCTS_NATIVE_TRACE");
        sink<<std::setprecision(17);
        const char* mode=std::getenv("TP_MCTS_NATIVE_TRACE_MODE");
        decision_only=mode && std::string_view(mode)=="decision";
    }
    bool enabled() const {return sink.is_open();}
    bool compact_decision() const {return decision_only;}
    template<class F> void emit(const char* event,F fields) {
        if(!enabled() || (decision_only && !decision_event(event)))return;
        sink<<"{\"seq\":"<<sequence++<<",\"event\":\""<<event<<"\",\"decision\":"<<decision
            <<",\"iteration\":"<<iteration<<",\"evaluation\":"<<evaluation;
        fields(sink);sink<<"}\n";sink.flush();
        if(!sink)throw std::runtime_error("Native trace write failed; diagnostic log is incomplete");
    }
};
} // namespace tp
