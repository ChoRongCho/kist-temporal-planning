# 06. 첫 연삭 종료 후

모델 시각 7초 · prefix 이벤트 9개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 18 s | 0.66954 | start_lathe_x0_m0 | 0.55236 |
| temporal_landmark | — | 0 | end_polish_x1_m1 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | 9 | 0.1 | end_polish_x1_m1 | 0.115045 |
| lpg_time_threats | 0 | 1 | start_buyimmersion_m1 | 0.803663 |
| til_relaxed | — | 0 | unsupported_input | — |
| sapa_maxspan | 11 | 0.0833333 | start_buyimmersion_m0 | 0.0940015 |
| sapa_sumduration | 17 | 0.0555556 | end_polish_x1_m1 | 0.0621684 |
| variant:sapa_goal_time_sum | 33 | 0.0294118 | end_polish_x1_m1 | 0.0385265 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | 0 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | 0 | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.632244 × γ^1 → 0.600632 | 0.482746 | 0.424626 | 25 | 10.6157 / 25 | 0.424626 |
| **start_lathe_x0_m0** | 0.66954 × γ^1 → 0.636063 | 0.638351 | 0.55236 | 26 | 14.3614 / 26 | 0.55236 |
| start_buyimmersion_m0 | 0.66954 × γ^1 → 0.636063 | 0.601592 | 0.523505 | 26 | 13.6111 / 26 | 0.523505 |
| start_buyimmersion_m1 | 0.66954 × γ^1 → 0.636063 | 0.618731 | 0.539593 | 26 | 14.0294 / 26 | 0.539593 |
| start_move_x0_m0_m1 | 0.66954 × γ^1 → 0.636063 | 0.601127 | 0.520384 | 25 | 13.0096 / 25 | 0.520384 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0.125 × γ^1 → 0.11875 | 0.130449 | 0.115045 | 26 | 2.99117 / 26 | 0.115045 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.113462 | 0.0968127 | 26 | 2.51713 / 26 | 0.0968127 |
| start_buyimmersion_m0 | 0.1 × γ^1 → 0.095 | 0.0987143 | 0.0858179 | 25 | 2.14545 / 25 | 0.0858179 |
| start_buyimmersion_m1 | 0.1 × γ^1 → 0.095 | 0.0944444 | 0.0822473 | 25 | 2.05618 / 25 | 0.0822473 |
| start_move_x0_m0_m1 | 0.1 × γ^1 → 0.095 | 0.113675 | 0.0978202 | 26 | 2.54333 / 26 | 0.0978202 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 1 × γ^1 → 0.95 | 0.846154 | 0.741183 | 26 | 19.2707 / 26 | 0.741183 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.84 | 0.72218 | 25 | 18.0545 / 25 | 0.72218 |
| start_buyimmersion_m0 | 1 × γ^1 → 0.95 | 0.8 | 0.696825 | 25 | 17.4206 / 25 | 0.696825 |
| **start_buyimmersion_m1** | 1 × γ^1 → 0.95 | 0.923077 | 0.803663 | 26 | 20.8953 / 26 | 0.803663 |
| start_move_x0_m0_m1 | 1 × γ^1 → 0.95 | 0.884615 | 0.760708 | 26 | 19.7784 / 26 | 0.760708 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.142857 × γ^1 → 0.135714 | 0.0986042 | 0.0865321 | 26 | 2.24983 / 26 | 0.0865321 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.090987 | 0.078296 | 25 | 1.9574 / 25 | 0.078296 |
| **start_buyimmersion_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.108272 | 0.0940015 | 26 | 2.44404 / 26 | 0.0940015 |
| start_buyimmersion_m1 | 0.0833333 × γ^1 → 0.0791667 | 0.0974054 | 0.0846941 | 26 | 2.20205 / 26 | 0.0846941 |
| start_move_x0_m0_m1 | 0.0833333 × γ^1 → 0.0791667 | 0.0901328 | 0.0777532 | 25 | 1.94383 / 25 | 0.0777532 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0.0666667 × γ^1 → 0.0633333 | 0.0713229 | 0.0621684 | 26 | 1.61638 / 26 | 0.0621684 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.0567596 | 0.0486928 | 25 | 1.21732 / 25 | 0.0486928 |
| start_buyimmersion_m0 | 0.0555556 × γ^1 → 0.0527778 | 0.05811 | 0.0505898 | 26 | 1.31533 / 26 | 0.0505898 |
| start_buyimmersion_m1 | 0.0769231 × γ^1 → 0.0730769 | 0.0608595 | 0.0530118 | 26 | 1.37831 / 26 | 0.0530118 |
| start_move_x0_m0_m1 | 0.0555556 × γ^1 → 0.0527778 | 0.0581016 | 0.0502565 | 25 | 1.25641 / 25 | 0.0502565 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0.0666667 × γ^1 → 0.0633333 | 0.0438253 | 0.0385265 | 26 | 1.00169 / 26 | 0.0385265 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.0387025 | 0.0332041 | 25 | 0.830103 / 25 | 0.0332041 |
| start_buyimmersion_m0 | 0.0294118 × γ^1 → 0.0279412 | 0.0390363 | 0.0339145 | 26 | 0.881778 / 26 | 0.0339145 |
| start_buyimmersion_m1 | 0.0294118 × γ^1 → 0.0279412 | 0.0395492 | 0.0344129 | 26 | 0.894735 / 26 | 0.0344129 |
| start_move_x0_m0_m1 | 0.025 × γ^1 → 0.02375 | 0.0371689 | 0.0319687 | 25 | 0.799218 / 25 | 0.0319687 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.
