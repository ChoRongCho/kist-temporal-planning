# 10. 두 부품의 위치 교환 진행 중

모델 시각 21초 · prefix 이벤트 24개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 24 s | 0.526007 | end_move_x1_m1_m0 | 0.92776 |
| temporal_landmark | — | 0 | end_move_x0_m0_m1 | 0.904727 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 3 | 0.25 | end_move_x0_m0_m1 | 0.915674 |
| lpg_time_threats | 0 | 1 | end_move_x0_m0_m1 | 0.948516 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 3 | 0.25 | end_move_x0_m0_m1 | 0.948516 |
| sapa_sumduration | 0 | 1 | end_move_x0_m0_m1 | 0.948516 |
| variant:sapa_goal_time_sum | 6 | 0.142857 | end_move_x0_m0_m1 | 0.948516 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_move_x0_m0_m1 | 0.526007 × γ^1 → 0.499706 | 0.526007 | 0.927018 | 64 | 59.3291 / 64 | 0.927018 |
| **end_move_x1_m1_m0** | 0.526007 × γ^1 → 0.499706 | 0.526007 | 0.92776 | 64 | 59.3766 / 64 | 0.92776 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_move_x0_m0_m1** | 0 × γ^1 → 0 | 0 | 0.904727 | 64 | 57.9025 / 64 | 0.904727 |
| end_move_x1_m1_m0 | 0 × γ^1 → 0 | 0 | 0.904727 | 64 | 57.9025 / 64 | 0.904727 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`root_evaluation` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_move_x0_m0_m1** | 0.25 × γ^1 → 0.2375 | 0.25 | 0.915674 | 64 | 58.6031 / 64 | 0.915674 |
| end_move_x1_m1_m0 | 0.25 × γ^1 → 0.2375 | 0.25 | 0.915674 | 64 | 58.6031 / 64 | 0.915674 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_move_x0_m0_m1** | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |
| end_move_x1_m1_m0 | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_move_x0_m0_m1** | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |
| end_move_x1_m1_m0 | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_move_x0_m0_m1** | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |
| end_move_x1_m1_m0 | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_move_x0_m0_m1** | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |
| end_move_x1_m1_m0 | 1 × γ^1 → 0.95 | 1 | 0.948516 | 64 | 60.705 / 64 | 0.948516 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`root_evaluation` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`root_evaluation` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`root_evaluation` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · Pending action 52 has conditional end effects with several possible guards in reference replay
