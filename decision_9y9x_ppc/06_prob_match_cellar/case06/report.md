# 06. 첫 번째 퓨즈 수리 성공 직후

모델 시각 4초 · prefix 이벤트 5개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 6 s | 0.712763 | start_light_match_m1 | 0.417071 |
| temporal_landmark | — | 0 | end_light_match_m0 | 0.317079 |
| optic | — | 0 | end_light_match_m0 | 0.317079 |
| sapa_min_slack | 4 | 0.2 | start_light_match_m1 | 0.361125 |
| lpg_time_threats | 0 | 1 | start_light_match_m1 | 0.462901 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | start_light_match_m1 | 0.364709 |
| sapa_sumduration | 7 | 0.125 | start_light_match_m1 | 0.40756 |
| variant:sapa_goal_time_sum | 2 | 0.333333 | start_light_match_m1 | 0.364709 |
| variant:optic_length_control | — | 0 | end_light_match_m0 | 0.317079 |
| variant:optic_length_x_sapa_slack | — | 0 | end_light_match_m0 | 0.317079 |
| variant:optic_length_x_lpg_threats | — | 0 | end_light_match_m0 | 0.317079 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.561675 × γ^1 → 0.533591 | 0.33681 | 0.34247 | 43 | 14.7262 / 43 | 0.34247 |
| **start_light_match_m1** | 0.712763 × γ^1 → 0.677124 | 0.528669 | 0.417071 | 43 | 17.934 / 43 | 0.417071 |
| start_mend_fuse_m0_f1 | 0.712763 × γ^1 → 0.677124 | 0.712763 | 0.0314379 | 42 | 1.32039 / 42 | 0.0314379 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.317079 | 43 | 13.6344 / 43 | 0.317079 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0.279145 | 43 | 12.0032 / 43 | 0.279145 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.317079 | 43 | 13.6344 / 43 | 0.317079 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0.279145 | 43 | 12.0032 / 43 | 0.279145 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.25 × γ^1 → 0.2375 | 0.15625 | 0.300483 | 43 | 12.9208 / 43 | 0.300483 |
| **start_light_match_m1** | 0.2 × γ^1 → 0.19 | 0.22963 | 0.361125 | 43 | 15.5284 / 43 | 0.361125 |
| start_mend_fuse_m0_f1 | 0.333333 × γ^1 → 0.316667 | 0.266667 | 0.0118373 | 42 | 0.497167 / 42 | 0.0118373 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 1 × γ^1 → 0.95 | 0.625 | 0.374315 | 43 | 16.0955 / 43 | 0.374315 |
| **start_light_match_m1** | 1 × γ^1 → 0.95 | 0.777778 | 0.462901 | 43 | 19.9048 / 43 | 0.462901 |
| start_mend_fuse_m0_f1 | 1 × γ^1 → 0.95 | 1 | 0.0441071 | 42 | 1.8525 / 42 | 0.0441071 |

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
| end_light_match_m0 | 0.333333 × γ^1 → 0.316667 | 0.166667 | 0.302578 | 43 | 13.0109 / 43 | 0.302578 |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.248148 | 0.364709 | 43 | 15.6825 / 43 | 0.364709 |
| start_mend_fuse_m0_f1 | 0.2 × γ^1 → 0.19 | 0.266667 | 0.0116865 | 42 | 0.490833 / 42 | 0.0116865 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.125 × γ^1 → 0.11875 | 0.223958 | 0.311268 | 43 | 13.3845 / 43 | 0.311268 |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.481481 | 0.40756 | 43 | 17.5251 / 43 | 0.40756 |
| start_mend_fuse_m0_f1 | 0.125 × γ^1 → 0.11875 | 0.5625 | 0.0243155 | 42 | 1.02125 / 42 | 0.0243155 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.333333 × γ^1 → 0.316667 | 0.166667 | 0.302578 | 43 | 13.0109 / 43 | 0.302578 |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.248148 | 0.364709 | 43 | 15.6825 / 43 | 0.364709 |
| start_mend_fuse_m0_f1 | 0.2 × γ^1 → 0.19 | 0.266667 | 0.0116865 | 42 | 0.490833 / 42 | 0.0116865 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.317079 | 43 | 13.6344 / 43 | 0.317079 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0.279145 | 43 | 12.0032 / 43 | 0.279145 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.317079 | 43 | 13.6344 / 43 | 0.317079 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0.279145 | 43 | 12.0032 / 43 | 0.279145 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0 × γ^1 → 0 | 0 | 0.317079 | 43 | 13.6344 / 43 | 0.317079 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0.279145 | 43 | 12.0032 / 43 | 0.279145 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
