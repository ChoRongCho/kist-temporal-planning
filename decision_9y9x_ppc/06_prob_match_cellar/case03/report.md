# 03. 첫 번째 퓨즈 수리 진행 중

모델 시각 0초 · prefix 이벤트 2개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 4 s | 0.782417 | start_light_match_m1 | 0.603452 |
| temporal_landmark | 5.001 | 0.166639 | start_light_match_m1 | 0.319123 |
| optic | — | 0 | start_light_match_m1 | 0.26793 |
| sapa_min_slack | 8 | 0.111111 | end_mend_fuse_m0_f0 | 0.338608 |
| lpg_time_threats | 0 | 1 | start_light_match_m1 | 0.64934 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 2 | 0.333333 | start_light_match_m1 | 0.410926 |
| sapa_sumduration | 7 | 0.125 | start_light_match_m1 | 0.452534 |
| variant:sapa_goal_time_sum | 4 | 0.2 | end_mend_fuse_m0_f0 | 0.378736 |
| variant:optic_length_control | — | 0 | start_light_match_m1 | 0.26793 |
| variant:optic_length_x_sapa_slack | — | 0 | start_light_match_m1 | 0.26793 |
| variant:optic_length_x_lpg_threats | — | 0 | start_light_match_m1 | 0.26793 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.782417 × γ^1 → 0.743296 | 0.674124 | 0.616179 | 64 | 38.6209 / 64 | 0.603452 |
| end_mend_fuse_m0_f0 | 0.782417 × γ^1 → 0.743296 | 0.603538 | 0.56386 | 64 | 36.0871 / 64 | 0.56386 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.166639 × γ^1 → 0.158307 | 0.119821 | 0.319123 | 64 | 20.4239 / 64 | 0.319123 |
| end_mend_fuse_m0_f0 | 0.249938 × γ^1 → 0.237441 | 0.0570044 | 0.285151 | 64 | 18.2497 / 64 | 0.285151 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.280656 | 64 | 17.1475 / 64 | 0.26793 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.229961 | 64 | 14.7175 / 64 | 0.229961 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_light_match_m1 | 0.111111 × γ^1 → 0.105556 | 0.148006 | 0.345368 | 64 | 21.289 / 64 | 0.332641 |
| **end_mend_fuse_m0_f0** | 0.142857 × γ^1 → 0.135714 | 0.158631 | 0.338608 | 64 | 21.6709 / 64 | 0.338608 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 1 × γ^1 → 0.95 | 0.702703 | 0.662067 | 64 | 41.5578 / 64 | 0.64934 |
| end_mend_fuse_m0_f0 | 1 × γ^1 → 0.95 | 0.727273 | 0.6249 | 64 | 39.9936 / 64 | 0.6249 |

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
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.288889 | 0.423652 | 64 | 26.2992 / 64 | 0.410926 |
| end_mend_fuse_m0_f0 | 0.333333 × γ^1 → 0.316667 | 0.264865 | 0.398075 | 64 | 25.4768 / 64 | 0.398075 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0.333333 × γ^1 → 0.316667 | 0.346341 | 0.452534 | 64 | 28.9622 / 64 | 0.452534 |
| end_mend_fuse_m0_f0 | 0.333333 × γ^1 → 0.316667 | 0.320625 | 0.408509 | 64 | 26.1446 / 64 | 0.408509 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_light_match_m1 | 0.2 × γ^1 → 0.19 | 0.290144 | 0.400696 | 64 | 24.0156 / 64 | 0.375243 |
| **end_mend_fuse_m0_f0** | 0.333333 × γ^1 → 0.316667 | 0.191729 | 0.378736 | 64 | 24.2391 / 64 | 0.378736 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.280656 | 64 | 17.1475 / 64 | 0.26793 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.229961 | 64 | 14.7175 / 64 | 0.229961 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.280656 | 64 | 17.1475 / 64 | 0.26793 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.229961 | 64 | 14.7175 / 64 | 0.229961 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_light_match_m1** | 0 × γ^1 → 0 | 0 | 0.280656 | 64 | 17.1475 / 64 | 0.26793 |
| end_mend_fuse_m0_f0 | 0 × γ^1 → 0 | 0 | 0.229961 | 64 | 14.7175 / 64 | 0.229961 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Reference replay exited with status -6.
Found match for the action in those applicable in the state
No cycles detected so far
Next action takes us to a new state
Error: Initial STN not consistent. Something in the relaxed plan is wrong!
colin-trh: /opt/tp-mcts-reference/build/til-reference/build.FsKZGDer/src/colin/hRelax/HRelax.cpp:54: std::pair<double, std::__cxx11::list<Planner::FFEvent> > hRelax::HRelax::getHeuristic(std::__cxx11::list<Planner::FFEvent>&, int): Assertion `false' failed.
