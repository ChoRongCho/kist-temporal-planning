// 원본 TP-MCTS 탐색 경로다. STN을 만족하는 후보를 만들고,
// 결과 상태별로 트리를 확장한 뒤 leaf score와 실행 가능 시각을 역전파한다.
#include "search.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <stdexcept>
#include <utility>

namespace tp {

using Clock = std::chrono::steady_clock;

static void trace_stats(std::ostream& out,const Values& stats,bool interval,bool conditional=false) {
    out<<"{\"visits\":"<<stats.count<<",\"value\":";
    if(stats.count)trace_number(out,stats.value(interval,conditional));else out<<"null";
    const auto [lower, upper] = stats.bounds(conditional);
    out<<",\"best_lower\":";trace_bound(out,lower);
    out<<",\"best_upper\":";trace_bound(out,upper);out<<'}';
}

ActionNode::ActionNode(int a, int e, STN s) : action(a), event(e), stn(std::move(s)) {}

ActionNode::~ActionNode() = default;

StateNode::StateNode(Bits s, int d, const STN* stn, bool parent)
    : state(std::move(s)), depth(d), incoming(stn), has_parent(parent) {}

Session::Session(const char* data) : model(data), state(model.initial), stn(model.stn_deadline, model.stn_gap, model.stn_scale,model.bounded_horizon) {
    trace.open_from_environment();
    trace.emit("session_begin",[&](std::ostream& out){out<<",\"schema\":1,\"deadline\":";trace_number(out,model.deadline);
        out<<",\"time_scale\":\""<<model.stn_scale<<"\",\"stn_gap\":\""<<model.stn_gap<<"\",\"goals\":";trace_bits(out,model.goals,model.facts);});
    // 컴파일된 TIL의 시작 endpoint를 시각 0에 적용한다. 각 종료 endpoint가 STN에
    // 고정되어 있으므로 해당 시각에 TIL 효과를 처리할 수 있다.
    for (int id : model.initial_starts) {
        if (model.actions[id].kind != 1 || !model.legal(state, id))
            throw std::runtime_error("Illegal initial calendar action");
        int event = stn.update(model, id, -1);
        stn.fix(event, 0);
        state = model.step(state, id, random,trace.enabled()?&trace:nullptr,"calendar_initialization");
    }
    if (!model.initial_starts.empty()) previous = 0; // 초기 event의 기준은 전체 시간 원점이다.
    trace.emit("session_ready",[&](std::ostream& out){out<<",\"state\":";trace_bits(out,state,model.facts);out<<",\"stn\":";trace_stn(out,stn,true);});
}

std::unique_ptr<StateNode> Session::node(Bits s, int depth, const STN* incoming, int prev, bool parent, bool initialize_max) {
    auto result = std::make_unique<StateNode>(std::move(s), depth, incoming, parent); result->id=++nodes;
    trace.emit("node_begin",[&](std::ostream& out){out<<",\"node\":"<<result->id<<",\"depth\":"<<depth<<",\"previous_event\":"<<prev<<",\"state\":";
        trace_bits(out,result->state,model.facts);out<<",\"stn\":";trace_stn(out,*incoming);});
    // 현재 상태의 전제조건을 만족한 action도 후보 STN이 일관적이어야 트리에 들어간다.
    std::vector<int> rejected;
    for (int i = 0; i < int(model.actions.size()); ++i) {
        if(!model.legal(result->state,i)){if(trace.enabled())rejected.push_back(i);continue;}
        STN next = *incoming;
        int event = next.update(model, i, prev);
        trace.emit(next.consistent?"candidate_accepted":"candidate_stn_rejected",[&](std::ostream& out){
            out<<",\"node\":"<<result->id<<",\"action\":"<<i<<",\"stn_event\":"<<event<<",\"stn\":";trace_stn(out,next,!next.consistent);});
        if (next.consistent) result->actions.push_back(std::make_unique<ActionNode>(i, event, std::move(next)));
    }
    trace.emit("precondition_rejections",[&](std::ostream& out){out<<",\"node\":"<<result->id<<",\"actions\":[";bool first=true;
        for(int id:rejected){if(!first)out<<',';first=false;const auto& a=model.actions[id];
            out<<"{\"action\":"<<id<<",\"kind\":"<<a.kind<<",\"missing\":";trace_difference(out,a.pos,result->state,model.facts);
            out<<",\"blocked\":[";bool sep=false;
            for(int f=0;f<model.facts;++f)if((a.neg[f/64]&result->state[f/64])&(uint64_t(1)<<(f%64))){if(sep)out<<',';sep=true;out<<f;}
            out<<"],\"otherwise\":\""<<(a.kind==3?"no_op_excluded":"start_relevance")<<"\"}";}
        out<<"]";});
    if (initialize_max && (parent || !result->actions.empty())) {
        std::vector<int> indices;
        int size=int(result->actions.size());
        if(k<size)indices=random.python.sample(size,k);
        else for(int i=0;i<size;++i)indices.push_back(i);
        double best=-INF;
        for(int i:indices) {
            auto& a=*result->actions[i];
            Bits next=model.step(result->state,a.action,random,trace.enabled()?&trace:nullptr,"max_initialization",a.stn.outcome_log());
            ++evaluations;
            trace.evaluation=evaluations;
            trace.emit("heuristic_request",[&](std::ostream& out){out<<",\"node\":"<<result->id<<",\"action\":"<<a.action<<",\"context\":\"max_initialization\"";});
            double reward=(model.terminal(next)?1:0)+model.discount*heuristic(model,next,a.stn,true,random,false,trace.enabled()?&trace:nullptr,evaluator.get());
            trace.evaluation=-1;
            a.stats.update(reward,false);best=std::max(best,reward);
            trace.emit("max_initialization_backup",[&](std::ostream& out){out<<",\"node\":"<<result->id<<",\"action\":"<<a.action<<",\"reward\":";trace_number(out,reward);out<<",\"stats\":";trace_stats(out,a.stats,false);});
        }
        if(best==-INF)best=estimate(*result);
        result->initial_reward=best;
        result->stats.update(best,false);
    }
    return result;
}

double Session::estimate(const StateNode& n) {
    ++evaluations;
    trace.evaluation=evaluations;
    trace.emit("heuristic_request",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"context\":\"leaf\"";});
    double value=heuristic(model, n.state, *n.incoming, n.has_parent, random,true,trace.enabled()?&trace:nullptr,evaluator.get());
    if (trace.compact_decision()) trace.emit("leaf_score", [&](std::ostream& out) {
        out << ",\"node\":" << n.id << ",\"depth\":" << n.depth << ",\"score\":";
        trace_number(out, value);
        out << ",\"state\":";
        trace_bits(out, n.state, model.facts);
    });
    trace.evaluation=-1;
    return value;
}

ActionNode& Session::uct(StateNode& n) {
    ActionNode* best = nullptr;
    double best_value = -INF;
    const bool trace_uct = !trace.compact_decision() || n.depth == 0;
    for (auto& action : n.actions) {
        auto& stats = action->stats;
        if (!stats.count) {
            if (trace_uct) trace.emit("uct_choose_unvisited",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<action->action;});
            return *action;
        }
        // 집계 함수가 이미 평균을 반환한다. UCT에서도 방문 수로 한 번 더 나누는 원본 계산을 유지한다.
        double exploitation = stats.value(interval_mode, conditional_interval_mode) / stats.count;
        double value = exploitation
            + exploration * std::sqrt(std::log(double(n.stats.count)) / stats.count);
        if (trace_uct) trace.emit("uct_score",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<action->action<<",\"score\":";trace_number(out,value);
            out<<",\"parent_visits\":"<<n.stats.count<<",\"exploitation\":";trace_number(out,exploitation);out<<",\"stats\":";trace_stats(out,stats,interval_mode,conditional_interval_mode);});
        if (value > best_value) { best_value = value; best = action.get(); }
    }
    if (!best) throw std::runtime_error("UCT could not choose an action");
    if (trace_uct) trace.emit("uct_choose",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<best->action<<",\"score\":";trace_number(out,best_value);});
    return *best;
}

Return Session::selection(StateNode& n, int root_event) {
    trace.emit("selection_enter",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"depth\":"<<n.depth;});
    if (n.actions.empty()) {
        trace.emit("leaf_dead_end",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"reward\":"<<(interval_mode?0:-100);});
        if (!interval_mode) return {-100, 0, 0};
        if (root_event < 0) return {0, 0, 0};
        auto bounds = n.incoming->interval(root_event);
        return {0, bounds.first, bounds.second};
    }
    if (n.depth > depth_limit) {
        trace.emit("leaf_depth_limit",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"depth\":"<<n.depth;});
        auto bounds = interval_mode ? n.incoming->interval(root_event) : std::make_pair(TimeBound(0), TimeBound(0));
        return {estimate(n), bounds.first, bounds.second};
    }
    ActionNode& a = uct(n);
    trace.emit("branch_begin",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<a.action;});
    Bits next_state = model.step(n.state, a.action, random,trace.enabled()?&trace:nullptr,"search",a.stn.outcome_log());
    bool terminal = model.terminal(next_state);
    double reward = terminal ? 1 : 0;
    TimeBound lower = 0, upper = 0;
    // 경로를 더 내려가더라도 이 iteration에서 처음 고른 action의 시각 범위를 추적한다.
    if (root_event < 0) root_event = a.event;
    if (!terminal) {
        StateNode* child=nullptr;
        for(auto& candidate:a.children)if(candidate->state==next_state){child=candidate.get();break;}
        // 선택한 action 아래에서 동일한 결과 상태를 만났으면 기존 노드를 이어서 방문한다.
        if (child) {
            trace.emit("outcome_branch",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<a.action<<",\"child\":"<<child->id<<",\"reused\":true";});
            Return next = selection(*child, root_event);
            reward += next.reward * model.discount;
            lower = next.lower; upper = next.upper;
        } else {
            auto next_child = node(std::move(next_state), n.depth + 1, &a.stn, a.event, true, max_mode);
            trace.emit("outcome_branch",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<a.action<<",\"child\":"<<next_child->id<<",\"reused\":false";});
            if (interval_mode) {
                auto bounds = a.stn.interval(root_event); lower = bounds.first; upper = bounds.second;
            }
            if(max_mode)reward+=next_child->initial_reward;
            else {
                reward += estimate(*next_child) * model.discount;
                next_child->stats.update(reward,interval_mode,lower,upper);
            }
            a.children.push_back(std::move(next_child));
        }
    } else if (interval_mode) {
        auto bounds = a.stn.interval(root_event); lower = bounds.first; upper = bounds.second;
    }
    if(terminal)trace.emit("terminal_branch",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<a.action<<",\"reward\":1";});
    double backed_reward=reward;
    // 반환값과 그 반환값을 얻은 경로가 허용하는 첫 action의 시각 범위를 함께 기록한다.
    a.stats.update(reward, interval_mode, lower, upper);
    if(max_mode) {
        ++n.stats.count;n.stats.mean=-INF;
        for(const auto& candidate:n.actions)if(candidate->stats.count)
            n.stats.mean=std::max(n.stats.mean,candidate->stats.value(false));
        reward=n.stats.mean;
    } else n.stats.update(reward, interval_mode, lower, upper);
    trace.emit("backup",[&](std::ostream& out){out<<",\"node\":"<<n.id<<",\"action\":"<<a.action<<",\"backed_reward\":";trace_number(out,backed_reward);
        out<<",\"returned_reward\":";trace_number(out,reward);out<<",\"lower\":";trace_bound(out,lower);out<<",\"upper\":";trace_bound(out,upper);
        out<<",\"action_stats\":";trace_stats(out,a.stats,interval_mode,conditional_interval_mode);out<<",\"node_stats\":";trace_stats(out,n.stats,interval_mode,conditional_interval_mode);});
    return {reward, lower, upper};
}

int Session::best() const {
    int result = -1; double value = -INF;
    for (const auto& a : root->actions) {
        if (!a->stats.count) continue;
        const double candidate = a->stats.value(interval_mode, conditional_interval_mode);
        if (candidate > value) {
            value = candidate;
            result = a->action;
        }
    }
    return result;
}

Decision Session::decide(int depth, double constant, int mode, int iterations, double seconds) {
    depth_limit = depth;
    exploration = constant;
    conditional_interval_mode = mode == 3;
    interval_mode = mode == 1 || conditional_interval_mode;
    max_mode = mode == 2;
    nodes = 0; evaluations = 0;
    ++trace.decision;trace.iteration=-1;
    trace.emit("decision_begin",[&](std::ostream& out){out<<",\"depth_limit\":"<<depth<<",\"constant\":"<<constant<<",\"mode\":"<<mode<<",\"fixed_iterations\":"<<iterations<<",\"seconds\":"<<seconds<<",\"state\":";
        trace_bits(out,state,model.facts);out<<",\"stn\":";trace_stn(out,stn,true);
        if (trace.compact_decision()) out << ",\"previous_event\":" << previous;});
    auto began = Clock::now();
    root = node(state, 0, &stn, previous, false, max_mode);
    int count = 0;
    // root에 후보가 있을 때만 MCTS iteration을 시작한다. 후보가 없으면 반복 수는 0이다.
    if (!root->actions.empty()) {
        const auto search_start = Clock::now();
        auto simulate = [&] {
            trace.iteration = count;
            const Return r = selection(*root);
            trace.emit("iteration_end", [&](std::ostream& out) {
                out << ",\"reward\":"; trace_number(out, r.reward);
                out << ",\"lower\":"; trace_bound(out, r.lower);
                out << ",\"upper\":"; trace_bound(out, r.upper);
            });
            ++count;
        };
        // 반복 횟수가 지정된 경우 횟수로 종료한다. 음수인 경우 경과 시간으로 종료한다.
        if (iterations >= 0) {
            while (count < iterations) simulate();
        } else {
            while (std::chrono::duration<double>(Clock::now() - search_start).count() < seconds)
                simulate();
        }
    }
    double elapsed = std::chrono::duration<double>(Clock::now() - began).count();
    int chosen = best();
    trace.emit("decision_end",[&](std::ostream& out){out<<",\"chosen\":"<<chosen<<",\"iterations\":"<<count<<",\"elapsed_seconds\":"<<elapsed<<",\"candidates\":[";bool first=true;
        for(const auto& a:root->actions){if(!first)out<<',';first=false;out<<"{\"action\":"<<a->action<<",\"stats\":";trace_stats(out,a->stats,interval_mode,conditional_interval_mode);
            if (trace.compact_decision() && interval_mode) {
                const auto* best_interval = conditional_interval_mode ? a->stats.best_conditional_interval() : nullptr;
                out << ",\"numerator\":";
                trace_number(out, best_interval ? best_interval->value : a->stats.maximum);
                out << ",\"denominator\":" << (conditional_interval_mode ?
                    (best_interval ? best_interval->compatible_visits : 0) : a->stats.count);
            }
            out<<",\"intervals\":[";
            bool sep=false;
            for(const auto& i:a->stats.intervals) {
                if(sep)out<<',';
                sep=true;
                out<<"{\"lower\":";trace_bound(out,i.lower);
                out<<",\"upper\":";trace_bound(out,i.upper);
                out<<",\"sum\":";trace_number(out,i.value);
                if(conditional_interval_mode)out<<",\"compatible_visits\":"<<i.compatible_visits;
                out<<'}';
            }
            out<<"]}";}
        out<<']';});
    return {chosen, count, elapsed};
}

void Session::apply(int action, bool use_override, double override_time) {
    trace.iteration=-1;
    trace.emit("execute_begin",[&](std::ostream& out){out<<",\"step\":"<<execution_step<<",\"action\":"<<action<<",\"override\":"<<(use_override?"true":"false")<<",\"state\":";trace_bits(out,state,model.facts);});
    if (action < 0 || action >= int(model.actions.size()) || !model.legal(state, action))
        throw std::runtime_error("Applying an illegal native action");
    STN next = stn;
    int event = next.update(model, action, previous);
    TimeBound chosen_time = next.current_bound(event);
    if (use_override) chosen_time = override_time;
    else if (interval_mode && root) {
        auto found = std::find_if(root->actions.begin(), root->actions.end(), [action](const auto& a) { return a->action == action; });
        if (found == root->actions.end() || !(*found)->stats.count) throw std::runtime_error("Action was not searched");
        const auto& stats = (*found)->stats;
        if (conditional_interval_mode && !stats.best_conditional_interval())
            throw std::runtime_error("Action has no supported execution interval");
        chosen_time = stats.bounds(conditional_interval_mode).first;
    }
    // 후보에서 구한 시각을 확정하고 STN 일관성을 검사한 뒤에만 상태 전이를 적용한다.
    next.fix(event, chosen_time);
    trace.emit(next.consistent?"dispatch_fixed":"dispatch_stn_rejected",[&](std::ostream& out){out<<",\"action\":"<<action<<",\"time\":";trace_bound(out,chosen_time);out<<",\"stn\":";trace_stn(out,next,!next.consistent);});
    if (!next.consistent) throw std::runtime_error("Selected action makes the STN inconsistent");
    root.reset(); state = model.step(state, action, random,trace.enabled()?&trace:nullptr,"execute",next.outcome_log()); stn = std::move(next); previous = event;
    trace.emit("execute_end",[&](std::ostream& out){out<<",\"step\":"<<execution_step<<",\"action\":"<<action<<",\"time\":";trace_bound(out,chosen_time);
        out<<",\"terminal\":"<<(model.terminal(state)?"true":"false")<<",\"state\":";trace_bits(out,state,model.facts);});
    ++execution_step;
}

} // 네임스페이스 tp
