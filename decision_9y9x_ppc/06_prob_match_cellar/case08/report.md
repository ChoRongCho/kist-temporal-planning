# 08. 두 번째 퓨즈 수리 중

모델 시각 4초 · prefix 이벤트 7개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 8 s | 0.624709 | end_light_match_m0 | 0.770055 |
| temporal_landmark | — | 0 | end_light_match_m0 | 0.754322 |
| optic | — | 0 | end_light_match_m0 | 0.754322 |
| sapa_min_slack | 4 | 0.2 | end_light_match_m0 | 0.766753 |
| lpg_time_threats | 0 | 1 | end_light_match_m0 | 0.781856 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | end_light_match_m0 | 0.764737 |
| sapa_sumduration | 0 | 1 | end_light_match_m0 | 0.772914 |
| variant:sapa_goal_time_sum | 2 | 0.333333 | end_light_match_m0 | 0.764737 |
| variant:optic_length_control | — | 0 | end_light_match_m0 | 0.754322 |
| variant:optic_length_x_sapa_slack | — | 0 | end_light_match_m0 | 0.754322 |
| variant:optic_length_x_lpg_threats | — | 0 | end_light_match_m0 | 0.754322 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.712763 × γ^1 → 0.677124 | 0.323139 | 0.770055 | 128 | 98.567 / 128 | 0.770055 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.754322 | 128 | 96.5533 / 128 | 0.754322 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.754322 | 128 | 96.5533 / 128 | 0.754322 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.2 × γ^1 → 0.19 | 0.266667 | 0.766753 | 128 | 98.1444 / 128 | 0.766753 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 1 × γ^1 → 0.95 | 0.571429 | 0.781856 | 128 | 100.078 / 128 | 0.781856 |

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
| **end_light_match_m0** | 0.5 × γ^1 → 0.475 | 0.214286 | 0.764737 | 128 | 97.8864 / 128 | 0.764737 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 1 × γ^1 → 0.95 | 0.380952 | 0.772914 | 128 | 98.933 / 128 | 0.772914 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.5 × γ^1 → 0.475 | 0.214286 | 0.764737 | 128 | 97.8864 / 128 | 0.764737 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.754322 | 128 | 96.5533 / 128 | 0.754322 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.754322 | 128 | 96.5533 / 128 | 0.754322 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.754322 | 128 | 96.5533 / 128 | 0.754322 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
