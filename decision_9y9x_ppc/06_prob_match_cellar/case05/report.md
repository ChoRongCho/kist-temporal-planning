# 05. 첫 번째 퓨즈 재시도 진행 중

모델 시각 2초 · prefix 이벤트 4개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 6 s | 0.712763 | start_light_match_m1 | 0.539414 |
| temporal_landmark | — | 0 | start_light_match_m1 | 0.210325 |
| optic | — | 0 | start_light_match_m1 | 0.210325 |
| sapa_min_slack | 6 | 0.142857 | start_light_match_m1 | 0.300173 |
| lpg_time_threats | 0 | 1 | start_light_match_m1 | 0.651483 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | start_light_match_m1 | 0.348364 |
| sapa_sumduration | 7 | 0.125 | start_light_match_m1 | 0.464557 |
| variant:sapa_goal_time_sum | 4 | 0.2 | start_light_match_m1 | 0.35801 |
| variant:optic_length_control | — | 0 | start_light_match_m1 | 0.210325 |
| variant:optic_length_x_sapa_slack | — | 0 | start_light_match_m1 | 0.210325 |
| variant:optic_length_x_lpg_threats | — | 0 | start_light_match_m1 | 0.210325 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.712763 × γ^1 → 0.677124 | 0.613253 | 0.539414 | 64 | 34.5225 / 64 | 0.539414 |
| end_mend_fuse_m0_f0 | 0.712763 × γ^1 → 0.677124 | 0.539147 | 0.329592 | 64 | 21.0939 / 64 | 0.329592 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.210325 | 64 | 13.4608 / 64 | 0.210325 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.0890866 | 64 | 5.70154 / 64 | 0.0890866 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.210325 | 64 | 13.4608 / 64 | 0.210325 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.0890866 | 64 | 5.70154 / 64 | 0.0890866 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.142857 × γ^1 → 0.135714 | 0.174702 | 0.300173 | 64 | 19.2111 / 64 | 0.300173 |
| end_mend_fuse_m0_f0 | 0.2 × γ^1 → 0.19 | 0.189583 | 0.170122 | 64 | 10.8878 / 64 | 0.170122 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 1 × γ^1 → 0.95 | 0.825 | 0.651483 | 64 | 41.6949 / 64 | 0.651483 |
| end_mend_fuse_m0_f0 | 1 × γ^1 → 0.95 | 0.741935 | 0.396217 | 64 | 25.3579 / 64 | 0.396217 |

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
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.25119 | 0.348364 | 64 | 22.2953 / 64 | 0.348364 |
| end_mend_fuse_m0_f0 | 0.333333 × γ^1 → 0.316667 | 0.217708 | 0.183341 | 64 | 11.7338 / 64 | 0.183341 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.480342 | 0.464557 | 64 | 29.7317 / 64 | 0.464557 |
| end_mend_fuse_m0_f0 | 0.333333 × γ^1 → 0.316667 | 0.370312 | 0.244527 | 64 | 15.6497 / 64 | 0.244527 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.2 × γ^1 → 0.19 | 0.272894 | 0.361648 | 64 | 22.9127 / 64 | 0.35801 |
| end_mend_fuse_m0_f0 | 0.333333 × γ^1 → 0.316667 | 0.193395 | 0.169435 | 64 | 10.8438 / 64 | 0.169435 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.210325 | 64 | 13.4608 / 64 | 0.210325 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.0890866 | 64 | 5.70154 / 64 | 0.0890866 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.210325 | 64 | 13.4608 / 64 | 0.210325 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.0890866 | 64 | 5.70154 / 64 | 0.0890866 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.210325 | 64 | 13.4608 / 64 | 0.210325 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.0890866 | 64 | 5.70154 / 64 | 0.0890866 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
