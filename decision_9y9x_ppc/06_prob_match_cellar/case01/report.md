# 01. 초기 상태

모델 시각 0초 · prefix 이벤트 0개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 2 s | 0.85221 | start_light_match_m0 | 0.460695 |
| temporal_landmark | 5 | 0.166667 | start_light_match_m1 | 0.0991053 |
| optic | 12 | 0.0769231 | start_light_match_m0 | 0.0152828 |
| sapa_min_slack | 8 | 0.111111 | start_light_match_m0 | 0.122318 |
| lpg_time_threats | 0 | 1 | start_light_match_m0 | 0.603722 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | start_light_match_m1 | 0.229401 |
| sapa_sumduration | 14 | 0.0666667 | start_light_match_m0 | 0.224327 |
| variant:sapa_goal_time_sum | 4 | 0.2 | start_light_match_m1 | 0.191526 |
| variant:optic_length_control | 12 | 0.0769231 | start_light_match_m0 | 0.0152828 |
| variant:optic_length_x_sapa_slack | 116 | 0.00854701 | start_light_match_m0 | 0.0056715 |
| variant:optic_length_x_lpg_threats | 12 | 0.0769231 | start_light_match_m0 | 0.0152828 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.85221 × γ^1 → 0.809599 | 0.585959 | 0.460695 | 64 | 29.4845 / 64 | 0.460695 |
| start_light_match_m1 | 0.85221 × γ^1 → 0.809599 | 0.580718 | 0.456043 | 64 | 29.1867 / 64 | 0.456043 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_light_match_m0 | 0.166667 × γ^1 → 0.158333 | 0.0958159 | 0.0739879 | 64 | 4.73523 / 64 | 0.0739879 |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.114387 | 0.0991053 | 64 | 6.34274 / 64 | 0.0991053 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.0192375 | 0.0152828 | 64 | 0.978099 / 64 | 0.0152828 |
| start_light_match_m1 | 0.0833333 × γ^1 → 0.0791667 | 0.0174747 | 0.013692 | 64 | 0.876286 / 64 | 0.013692 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.111111 × γ^1 → 0.105556 | 0.158431 | 0.122318 | 64 | 7.82835 / 64 | 0.122318 |
| start_light_match_m1 | 0.111111 × γ^1 → 0.105556 | 0.137523 | 0.107035 | 64 | 6.85026 / 64 | 0.107035 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 1 × γ^1 → 0.95 | 0.766667 | 0.603722 | 64 | 38.6382 / 64 | 0.603722 |
| start_light_match_m1 | 1 × γ^1 → 0.95 | 0.672131 | 0.529075 | 64 | 33.8608 / 64 | 0.529075 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_light_match_m0 | 0.333333 × γ^1 → 0.316667 | 0.252222 | 0.20354 | 64 | 13.0265 / 64 | 0.20354 |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.273446 | 0.229401 | 64 | 14.6817 / 64 | 0.229401 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.1 × γ^1 → 0.095 | 0.2825 | 0.224327 | 64 | 14.3569 / 64 | 0.224327 |
| start_light_match_m1 | 0.1 × γ^1 → 0.095 | 0.246528 | 0.196359 | 64 | 12.567 / 64 | 0.196359 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_light_match_m0 | 0.2 × γ^1 → 0.19 | 0.204286 | 0.166076 | 64 | 10.6288 / 64 | 0.166076 |
| **start_light_match_m1** | 0.2 × γ^1 → 0.19 | 0.224966 | 0.191526 | 64 | 12.2577 / 64 | 0.191526 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.0192375 | 0.0152828 | 64 | 0.978099 / 64 | 0.0152828 |
| start_light_match_m1 | 0.0833333 × γ^1 → 0.0791667 | 0.0174747 | 0.013692 | 64 | 0.876286 / 64 | 0.013692 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.00925926 × γ^1 → 0.0087963 | 0.00731564 | 0.0056715 | 64 | 0.362976 / 64 | 0.0056715 |
| start_light_match_m1 | 0.00925926 × γ^1 → 0.0087963 | 0.00292368 | 0.00227772 | 64 | 0.145774 / 64 | 0.00227772 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.0192375 | 0.0152828 | 64 | 0.978099 / 64 | 0.0152828 |
| start_light_match_m1 | 0.0833333 × γ^1 → 0.0791667 | 0.0174747 | 0.013692 | 64 | 0.876286 / 64 | 0.013692 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
