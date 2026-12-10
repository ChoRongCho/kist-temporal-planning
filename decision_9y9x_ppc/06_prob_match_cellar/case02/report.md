# 02. 첫 번째 성냥을 켠 뒤

모델 시각 0초 · prefix 이벤트 1개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 2 s | 0.85221 | start_mend_fuse_m0_f0 | 0.605767 |
| temporal_landmark | 5 | 0.166667 | start_mend_fuse_m0_f1 | 0.193333 |
| optic | 11 | 0.0833333 | end_light_match_m0 | 0.0870744 |
| sapa_min_slack | 8 | 0.111111 | start_mend_fuse_m0_f0 | 0.176222 |
| lpg_time_threats | 0 | 1 | start_mend_fuse_m0_f0 | 0.739913 |
| til_relaxed | 0.001 | 0.999001 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | start_mend_fuse_m0_f0 | 0.299856 |
| sapa_sumduration | 9 | 0.1 | start_mend_fuse_m0_f1 | 0.383765 |
| variant:sapa_goal_time_sum | 4 | 0.2 | start_mend_fuse_m0_f0 | 0.27082 |
| variant:optic_length_control | 11 | 0.0833333 | end_light_match_m0 | 0.0870744 |
| variant:optic_length_x_sapa_slack | 107 | 0.00925926 | start_mend_fuse_m0_f0 | 0.0773675 |
| variant:optic_length_x_lpg_threats | 11 | 0.0833333 | end_light_match_m0 | 0.0870744 |
| variant:optic_length_x_til_relaxed | 11.012 | 0.0832501 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.561675 × γ^1 → 0.533591 | 0.280837 | 0.181028 | 32 | 5.79288 / 32 | 0.181028 |
| start_light_match_m1 | 0.85221 × γ^1 → 0.809599 | 0.61646 | 0.516093 | 32 | 16.515 / 32 | 0.516093 |
| **start_mend_fuse_m0_f0** | 0.85221 × γ^1 → 0.809599 | 0.732746 | 0.622032 | 32 | 19.3845 / 32 | 0.605767 |
| start_mend_fuse_m0_f1 | 0.85221 × γ^1 → 0.809599 | 0.678189 | 0.586995 | 32 | 18.2634 / 32 | 0.57073 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.166667 × γ^1 → 0.158333 | 0.0104167 | 0.101671 | 32 | 3.25346 / 32 | 0.101671 |
| start_light_match_m1 | 0.333333 × γ^1 → 0.316667 | 0.105536 | 0.0863984 | 32 | 2.76475 / 32 | 0.0863984 |
| start_mend_fuse_m0_f0 | 0.166639 × γ^1 → 0.158307 | 0.150502 | 0.147349 | 32 | 4.44366 / 32 | 0.138864 |
| **start_mend_fuse_m0_f1** | 0.166639 × γ^1 → 0.158307 | 0.133899 | 0.201818 | 32 | 6.18667 / 32 | 0.193333 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.0909091 × γ^1 → 0.0863636 | 0.0343277 | 0.0870744 | 32 | 2.78638 / 32 | 0.0870744 |
| start_light_match_m1 | 0.0909091 × γ^1 → 0.0863636 | 0.00969697 | 0.00833949 | 32 | 0.266864 / 32 | 0.00833949 |
| start_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0.00862069 | 0.0824051 | 32 | 2.63696 / 32 | 0.0824051 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0.00555556 | 0.0549367 | 32 | 1.75798 / 32 | 0.0549367 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.25 × γ^1 → 0.2375 | 0.140625 | 0.129598 | 32 | 4.14713 / 32 | 0.129598 |
| start_light_match_m1 | 0.111111 × γ^1 → 0.105556 | 0.140344 | 0.112098 | 32 | 3.17989 / 32 | 0.0993717 |
| **start_mend_fuse_m0_f0** | 0.111111 × γ^1 → 0.105556 | 0.102891 | 0.180252 | 32 | 5.63909 / 32 | 0.176222 |
| start_mend_fuse_m0_f1 | 0.142857 × γ^1 → 0.135714 | 0.13537 | 0.157401 | 32 | 5.03683 / 32 | 0.157401 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 1 × γ^1 → 0.95 | 0.4375 | 0.246168 | 32 | 7.87738 / 32 | 0.246168 |
| start_light_match_m1 | 1 × γ^1 → 0.95 | 0.709677 | 0.594032 | 32 | 18.1945 / 32 | 0.568579 |
| **start_mend_fuse_m0_f0** | 1 × γ^1 → 0.95 | 0.862069 | 0.739913 | 32 | 23.6772 / 32 | 0.739913 |
| start_mend_fuse_m0_f1 | 1 × γ^1 → 0.95 | 0.724138 | 0.63542 | 32 | 20.3334 / 32 | 0.63542 |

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
| end_light_match_m0 | 0.333333 × γ^1 → 0.316667 | 0.0980392 | 0.0913465 | 32 | 2.92309 / 32 | 0.0913465 |
| start_light_match_m1 | 0.333333 × γ^1 → 0.316667 | 0.219355 | 0.183087 | 32 | 5.58727 / 32 | 0.174602 |
| **start_mend_fuse_m0_f0** | 0.333333 × γ^1 → 0.316667 | 0.308046 | 0.30834 | 32 | 9.59538 / 32 | 0.299856 |
| start_mend_fuse_m0_f1 | 0.2 × γ^1 → 0.19 | 0.322222 | 0.303043 | 32 | 9.42588 / 32 | 0.294559 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.1 × γ^1 → 0.095 | 0.16875 | 0.139694 | 32 | 4.47021 / 32 | 0.139694 |
| start_light_match_m1 | 0.2 × γ^1 → 0.19 | 0.309677 | 0.256828 | 32 | 7.94699 / 32 | 0.248343 |
| start_mend_fuse_m0_f0 | 0.125 × γ^1 → 0.11875 | 0.298889 | 0.286096 | 32 | 9.15507 / 32 | 0.286096 |
| **start_mend_fuse_m0_f1** | 0.333333 × γ^1 → 0.316667 | 0.418103 | 0.388856 | 32 | 12.2805 / 32 | 0.383765 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.2 × γ^1 → 0.19 | 0.0844444 | 0.128962 | 32 | 4.12678 / 32 | 0.128962 |
| start_light_match_m1 | 0.2 × γ^1 → 0.19 | 0.167435 | 0.14 | 32 | 4.20849 / 32 | 0.131515 |
| **start_mend_fuse_m0_f0** | 0.2 × γ^1 → 0.19 | 0.269294 | 0.279304 | 32 | 8.66623 / 32 | 0.27082 |
| start_mend_fuse_m0_f1 | 0.142857 × γ^1 → 0.135714 | 0.267619 | 0.259805 | 32 | 8.31376 / 32 | 0.259805 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.0909091 × γ^1 → 0.0863636 | 0.0343277 | 0.0870744 | 32 | 2.78638 / 32 | 0.0870744 |
| start_light_match_m1 | 0.0909091 × γ^1 → 0.0863636 | 0.00969697 | 0.00833949 | 32 | 0.266864 / 32 | 0.00833949 |
| start_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0.00862069 | 0.0824051 | 32 | 2.63696 / 32 | 0.0824051 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0.00555556 | 0.0549367 | 32 | 1.75798 / 32 | 0.0549367 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.0227273 × γ^1 → 0.0215909 | 0.010535 | 0.0770123 | 32 | 2.4644 / 32 | 0.0770123 |
| start_light_match_m1 | 0.010101 × γ^1 → 0.00959596 | 0.00200337 | 0.00171003 | 32 | 0.054721 / 32 | 0.00171003 |
| **start_mend_fuse_m0_f0** | 0 × γ^1 → 0 | 0.00143678 | 0.0773675 | 32 | 2.47576 / 32 | 0.0773675 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0.00138889 | 0.0519142 | 32 | 1.66125 / 32 | 0.0519142 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.0909091 × γ^1 → 0.0863636 | 0.0343277 | 0.0870744 | 32 | 2.78638 / 32 | 0.0870744 |
| start_light_match_m1 | 0.0909091 × γ^1 → 0.0863636 | 0.00969697 | 0.00833949 | 32 | 0.266864 / 32 | 0.00833949 |
| start_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0.00862069 | 0.0824051 | 32 | 2.63696 / 32 | 0.0824051 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0.00555556 | 0.0549367 | 32 | 1.75798 / 32 | 0.0549367 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
