# 04. 첫 번째 퓨즈 수리 실패 직후

모델 시각 2초 · prefix 이벤트 3개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 4 s | 0.782417 | start_mend_fuse_m0_f0 | 0.55174 |
| temporal_landmark | 5 | 0.166667 | end_light_match_m0 | 0.0533092 |
| optic | — | 0 | start_mend_fuse_m0_f0 | 0.07636 |
| sapa_min_slack | 6 | 0.142857 | start_mend_fuse_m0_f1 | 0.196643 |
| lpg_time_threats | 0 | 1 | start_light_match_m1 | 0.64092 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | start_mend_fuse_m0_f1 | 0.322491 |
| sapa_sumduration | 9 | 0.1 | start_mend_fuse_m0_f1 | 0.402643 |
| variant:sapa_goal_time_sum | 4 | 0.2 | start_mend_fuse_m0_f0 | 0.269287 |
| variant:optic_length_control | — | 0 | start_mend_fuse_m0_f0 | 0.07636 |
| variant:optic_length_x_sapa_slack | — | 0 | start_mend_fuse_m0_f0 | 0.07636 |
| variant:optic_length_x_lpg_threats | — | 0 | start_mend_fuse_m0_f0 | 0.07636 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.561675 × γ^1 → 0.533591 | 0.266056 | 0.181028 | 32 | 5.79288 / 32 | 0.181028 |
| start_light_match_m1 | 0.782417 × γ^1 → 0.743296 | 0.615315 | 0.524371 | 32 | 16.7799 / 32 | 0.524371 |
| **start_mend_fuse_m0_f0** | 0.782417 × γ^1 → 0.743296 | 0.643433 | 0.55174 | 32 | 17.6557 / 32 | 0.55174 |
| start_mend_fuse_m0_f1 | 0.782417 × γ^1 → 0.743296 | 0.650596 | 0.546368 | 32 | 17.4838 / 32 | 0.546368 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_light_match_m0** | 0.166667 × γ^1 → 0.158333 | 0.00980392 | 0.0533092 | 32 | 1.7059 / 32 | 0.0533092 |
| start_light_match_m1 | 0.249938 × γ^1 → 0.237441 | 0.0510612 | 0.0429225 | 32 | 1.37352 / 32 | 0.0429225 |
| start_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.0509066 | 32 | 1.62901 / 32 | 0.0509066 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| **start_mend_fuse_m0_f0** | 0 × γ^1 → 0 | 0 | 0.07636 | 32 | 2.44352 / 32 | 0.07636 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.25 × γ^1 → 0.2375 | 0.0972222 | 0.0926905 | 32 | 2.9661 / 32 | 0.0926905 |
| start_light_match_m1 | 0.142857 × γ^1 → 0.135714 | 0.148387 | 0.121619 | 32 | 3.89182 / 32 | 0.121619 |
| start_mend_fuse_m0_f0 | 0.142857 × γ^1 → 0.135714 | 0.168342 | 0.196019 | 32 | 6.27261 / 32 | 0.196019 |
| **start_mend_fuse_m0_f1** | 0.2 × γ^1 → 0.19 | 0.170547 | 0.196643 | 32 | 6.29259 / 32 | 0.196643 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 1 × γ^1 → 0.95 | 0.210526 | 0.127683 | 32 | 4.08585 / 32 | 0.127683 |
| **start_light_match_m1** | 1 × γ^1 → 0.95 | 0.774194 | 0.64092 | 32 | 20.5094 / 32 | 0.64092 |
| start_mend_fuse_m0_f0 | 1 × γ^1 → 0.95 | 0.769231 | 0.601925 | 32 | 19.2616 / 32 | 0.601925 |
| start_mend_fuse_m0_f1 | 1 × γ^1 → 0.95 | 0.777778 | 0.630262 | 32 | 20.1684 / 32 | 0.630262 |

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
| end_light_match_m0 | 0.333333 × γ^1 → 0.316667 | 0.0740741 | 0.082862 | 32 | 2.65158 / 32 | 0.082862 |
| start_light_match_m1 | 0.333333 × γ^1 → 0.316667 | 0.283871 | 0.232912 | 32 | 7.45319 / 32 | 0.232912 |
| start_mend_fuse_m0_f0 | 0.333333 × γ^1 → 0.316667 | 0.330952 | 0.290256 | 32 | 9.28819 / 32 | 0.290256 |
| **start_mend_fuse_m0_f1** | 0.2 × γ^1 → 0.19 | 0.325641 | 0.322491 | 32 | 10.3197 / 32 | 0.322491 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.1 × γ^1 → 0.095 | 0.138889 | 0.110423 | 32 | 3.53352 / 32 | 0.110423 |
| start_light_match_m1 | 0.2 × γ^1 → 0.19 | 0.309677 | 0.253871 | 32 | 8.12388 / 32 | 0.253871 |
| start_mend_fuse_m0_f0 | 0.125 × γ^1 → 0.11875 | 0.417901 | 0.370047 | 32 | 11.8415 / 32 | 0.370047 |
| **start_mend_fuse_m0_f1** | 0.333333 × γ^1 → 0.316667 | 0.484615 | 0.402643 | 32 | 12.8846 / 32 | 0.402643 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0.2 × γ^1 → 0.19 | 0.0627451 | 0.0996906 | 32 | 3.1901 / 32 | 0.0996906 |
| start_light_match_m1 | 0.2 × γ^1 → 0.19 | 0.233794 | 0.191021 | 32 | 6.11266 / 32 | 0.191021 |
| **start_mend_fuse_m0_f0** | 0.2 × γ^1 → 0.19 | 0.29064 | 0.269287 | 32 | 8.61717 / 32 | 0.269287 |
| start_mend_fuse_m0_f1 | 0.142857 × γ^1 → 0.135714 | 0.204433 | 0.154372 | 32 | 4.93992 / 32 | 0.154372 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| **start_mend_fuse_m0_f0** | 0 × γ^1 → 0 | 0 | 0.07636 | 32 | 2.44352 / 32 | 0.07636 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| **start_mend_fuse_m0_f0** | 0 × γ^1 → 0 | 0 | 0.07636 | 32 | 2.44352 / 32 | 0.07636 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_light_match_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_light_match_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| **start_mend_fuse_m0_f0** | 0 × γ^1 → 0 | 0 | 0.07636 | 32 | 2.44352 / 32 | 0.07636 |
| start_mend_fuse_m0_f1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
