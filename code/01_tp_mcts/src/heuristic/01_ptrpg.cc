// PTRPG는 확률 효과를 뽑아 완화 그래프를 만든다. 모든 목표에 도달한 시각과
// 전체 deadline을 비교해 leaf score를 구한다.
namespace tp::heuristics {
namespace {
double goal_time_score(double graph_time, double deadline) {
    if (graph_time > deadline) {
        return 0;
    }
    if (graph_time == 0) {
        return 1;
    }
    // deadline 안에서는 추정 완료 시각이 이를수록 높은 score를 준다.
    // deadline과 같은 시각에서도 로그의 분모가 양수가 되도록 원본의 +1을 사용한다.
    const double log_time_ratio = std::log(graph_time / (deadline + 1 - graph_time));
    return 1 / (1 + std::exp(-(-.5 * log_time_ratio + 1)));
}
} // 익명 네임스페이스

// 원본 TRPG.get_heuristic과 같은 순서로 그래프를 확장하고 확률 효과를 샘플링한다.
double ptrpg(const EvaluationContext& context) {
    const Model& model = context.model;
    if (!std::isfinite(model.deadline)) {
        throw std::invalid_argument("Heuristic requires a finite deadline: ptrpg");
    }
    const Bits& state = context.state;
    const STN& stn = context.stn;
    Trace* trace = context.trace;
    const double initial_time = context.has_parent ? stn.time(1) : 0;
    double graph_time = initial_time;

    // 양의 literal과 음의 literal은 각각 누적한다.
    // 삭제 효과가 나오면 음의 literal을 추가하므로 두 부호가 그래프에 함께 남을 수 있다.
    Bits positive = state, negative(model.words);
    for (int word = 0; word < model.words; ++word) {
        negative[word] = model.initial_keys[word] & ~state[word];
    }
    // 미적용 action과 재샘플링 가능한 action을 구분한다. 종료 시각 하한은 종료 endpoint별로 기록한다.
    std::vector<bool> unused_actions(model.actions.size(), true);
    std::vector<int> resample_actions;
    std::vector<double> earliest_end(model.actions.size(), INF);
    // 실행 중인 action의 종료 시각 하한을 초기화한다. 설정에 따라 현재 시각 또는 STN의 하한을 쓴다.
    for (int action_id = 0; action_id < int(model.actions.size()); ++action_id) {
        const auto& action = model.actions[action_id];
        if (action.kind == 2 &&
            (state[action.execution / 64] & (uint64_t(1) << (action.execution % 64)))) {
            if (!context.has_parent || !context.use_lower_bounds) {
                earliest_end[action_id] = initial_time;
            } else {
                auto pending_end = std::find_if(stn.pending.begin(), stn.pending.end(),
                                                [action_id](const Pending& pending_end) {
                                                    return pending_end.action == action_id;
                                                });
                if (pending_end == stn.pending.end()) {
                    throw std::runtime_error("Active end absent from STN");
                }
                earliest_end[action_id] = stn.time(pending_end->end);
            }
        }
    }
    if (trace) {
        trace->emit("ptrpg_begin", [&](std::ostream& out) {
            out << ",\"time\":";
            trace_number(out, graph_time);
            out << ",\"deadline\":";
            trace_number(out, model.deadline);
            out << ",\"use_lower_bounds\":" << (context.use_lower_bounds ? "true" : "false")
                << ",\"upper_bounds_used\":false,\"pending_stn\":";
            trace_stn(out, stn);
            out << ",\"end_earliest\":[";
            bool first = true;
            for (int action_id = 0; action_id < int(model.actions.size()); ++action_id) {
                if (model.actions[action_id].kind == 2) {
                    if (!first) {
                        out << ',';
                    }
                    first = false;
                    out << '[' << action_id << ',';
                    trace_number(out, earliest_end[action_id]);
                    out << ']';
                }
            }
            out << ']';
        });
    }
    auto preconditions_reached = [&](int action_id) {
        return subset(model.actions[action_id].pos, positive) &&
               subset(model.actions[action_id].neg, negative);
    };
    auto sample_relaxed_effects = [&](int action_id, Bits& positive_facts, Bits& negative_facts) {
        Bits add_effects(model.words), delete_effects(model.words);
        model.sample_effects(positive_facts, action_id, context.random, add_effects, delete_effects,
                             trace, "ptrpg");
        for (int word = 0; word < model.words; ++word) {
            positive_facts[word] |= add_effects[word];
            negative_facts[word] |= delete_effects[word];
        }
    };
    // 전제조건은 현재 계층에서 검사한다. 확률 분포의 조건은 이번 순회에서
    // 효과가 추가된 다음 계층의 양의 literal을 기준으로 검사한다.
    while (graph_time <= model.deadline && !subset(model.goals, positive)) {
        if (trace) {
            trace->emit("ptrpg_layer", [&](std::ostream& out) {
                out << ",\"time\":";
                trace_number(out, graph_time);
                out << ",\"positive\":";
                trace_bits(out, positive, model.facts);
                out << ",\"negative\":";
                trace_bits(out, negative, model.facts);
            });
        }
        Bits next_positive = positive;
        Bits next_negative = negative;

        // 새 action을 적용하기 전에 이미 적용한 확률적 action의 효과를 다시 뽑는다.
        // 종료 endpoint를 다시 적용하려면 직전 적용 이후 duration만큼 기다려야 한다.
        for (int action_id : resample_actions) {
            const auto& action = model.actions[action_id];
            if (action.kind == 2) {
                if (earliest_end[action_id] > graph_time) {
                    continue;
                }
                earliest_end[action_id] = graph_time + action.duration;
            }
            sample_relaxed_effects(action_id, next_positive, next_negative);
            if (trace) {
                trace->emit("ptrpg_apply", [&](std::ostream& out) {
                    out << ",\"action\":" << action_id << ",\"phase\":\"repeat\",\"time\":";
                    trace_number(out, graph_time);
                    out << ",\"positive\":";
                    trace_bits(out, next_positive, model.facts);
                    out << ",\"negative\":";
                    trace_bits(out, next_negative, model.facts);
                });
            }
        }
        for (int action_id = 0; action_id < int(model.actions.size()); ++action_id) {
            if (!unused_actions[action_id]) {
                continue;
            }
            const auto& action = model.actions[action_id];
            if (action.kind == 2 && earliest_end[action_id] > graph_time) {
                continue;
            }
            if (!preconditions_reached(action_id)) {
                continue;
            }
            // 시작 endpoint를 적용하면 짝이 되는 종료를 최소 duration 이후에 허용한다.
            if (action.kind == 1) {
                earliest_end[action.pair] =
                    std::min(earliest_end[action.pair], graph_time + action.duration);
            }
            for (int word = 0; word < model.words; ++word) {
                next_positive[word] |= action.add[word];
                next_negative[word] |= action.del[word];
            }
            sample_relaxed_effects(action_id, next_positive, next_negative);
            if (trace) {
                trace->emit("ptrpg_apply", [&](std::ostream& out) {
                    out << ",\"action\":" << action_id << ",\"phase\":\"first\",\"time\":";
                    trace_number(out, graph_time);
                    out << ",\"positive\":";
                    trace_bits(out, next_positive, model.facts);
                    out << ",\"negative\":";
                    trace_bits(out, next_negative, model.facts);
                });
            }
            unused_actions[action_id] = false;
            if (!action.probabilistic.empty()) {
                resample_actions.push_back(action_id);
                if (action.kind == 2) {
                    earliest_end[action_id] = graph_time + action.duration;
                }
            }
        }
        if (next_positive != positive || next_negative != negative) {
            positive.swap(next_positive);
            negative.swap(next_negative);
        } else {
            // 현재 시각에 literal이 더 늘어나지 않으면 다음 종료 가능 시각으로 이동한다.
            // 진행할 종료 endpoint가 없으면 무한대로 넘어가 평가를 끝낸다.
            double next_end_time = INF;
            for (int action_id = 0; action_id < int(model.actions.size()); ++action_id) {
                if (model.actions[action_id].kind == 2 && unused_actions[action_id] &&
                    preconditions_reached(action_id)) {
                    next_end_time = std::min(next_end_time, earliest_end[action_id]);
                }
            }
            for (int action_id : resample_actions) {
                if (model.actions[action_id].kind == 2) {
                    next_end_time = std::min(next_end_time, earliest_end[action_id]);
                }
            }
            graph_time = next_end_time;
            if (trace) {
                trace->emit("ptrpg_advance", [&](std::ostream& out) {
                    out << ",\"time\":";
                    trace_number(out, graph_time);
                });
            }
        }
    }
    // 최종 그래프 시각을 전체 deadline 기준 score로 바꾼다. 중간 TIL의 시각은 이 식에 직접 들어가지 않는다.
    double value = goal_time_score(graph_time, model.deadline);
    if (trace) {
        trace->emit("ptrpg_end", [&](std::ostream& out) {
            out << ",\"time\":";
            trace_number(out, graph_time);
            out << ",\"value\":";
            trace_number(out, value);
            out << ",\"goals_reached\":" << (subset(model.goals, positive) ? "true" : "false")
                << ",\"missing_goals\":";
            trace_difference(out, model.goals, positive, model.facts);
        });
    }
    return value;
}
} // 네임스페이스 tp::heuristics
