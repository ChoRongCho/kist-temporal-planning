# 08. 선반 작업 종료 후

모델 시각 14초 · prefix 이벤트 13개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 18 s | 0.66954 | end_buyimmersion_m1 | 0.516237 |
| temporal_landmark | — | 0 | end_polish_x1_m1 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | 9 | 0.1 | start_grind_x0_m0 | 0.130107 |
| lpg_time_threats | 0 | 1 | end_buyimmersion_m0 | 0.75246 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 4 | 0.2 | end_polish_x1_m1 | 0.0953406 |
| sapa_sumduration | 13 | 0.0714286 | start_grind_x0_m0 | 0.0754208 |
| variant:sapa_goal_time_sum | 13 | 0.0714286 | end_buyimmersion_m0 | 0.0387179 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | 0 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.66954 × γ^1 → 0.636063 | 0.53093 | 0.466161 | 25 | 11.654 / 25 | 0.466161 |
| start_grind_x0_m0 | 0.632244 × γ^1 → 0.600632 | 0.589168 | 0.495847 | 26 | 12.892 / 26 | 0.495847 |
| end_buyimmersion_m0 | 0.66954 × γ^1 → 0.636063 | 0.58567 | 0.50237 | 26 | 13.0616 / 26 | 0.50237 |
| **end_buyimmersion_m1** | 0.66954 × γ^1 → 0.636063 | 0.603355 | 0.516237 | 26 | 13.4222 / 26 | 0.516237 |
| start_move_x0_m0_m1 | 0.558967 × γ^1 → 0.531019 | 0.532413 | 0.449715 | 25 | 11.2429 / 25 | 0.449715 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start_grind_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| end_buyimmersion_m0 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| end_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.1 × γ^1 → 0.095 | 0.138187 | 0.121243 | 26 | 3.15233 / 26 | 0.121243 |
| **start_grind_x0_m0** | 0 × γ^1 → 0 | 0.15554 | 0.130107 | 26 | 3.38278 / 26 | 0.130107 |
| end_buyimmersion_m0 | 0.1 × γ^1 → 0.095 | 0.126 | 0.106921 | 25 | 2.67303 / 25 | 0.106921 |
| end_buyimmersion_m1 | 0.1 × γ^1 → 0.095 | 0.128429 | 0.10896 | 25 | 2.724 / 25 | 0.10896 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.153571 | 0.12884 | 26 | 3.34984 / 26 | 0.12884 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 1 × γ^1 → 0.95 | 0.807692 | 0.710034 | 26 | 18.4609 / 26 | 0.710034 |
| start_grind_x0_m0 | 0 × γ^1 → 0 | 0.884615 | 0.742302 | 26 | 19.2998 / 26 | 0.742302 |
| **end_buyimmersion_m0** | 1 × γ^1 → 0.95 | 0.884615 | 0.75246 | 26 | 19.5639 / 26 | 0.75246 |
| end_buyimmersion_m1 | 1 × γ^1 → 0.95 | 0.8 | 0.683017 | 25 | 17.0754 / 25 | 0.683017 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.8 | 0.665761 | 25 | 16.644 / 25 | 0.665761 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0.2 × γ^1 → 0.19 | 0.109115 | 0.0953406 | 26 | 2.47886 / 26 | 0.0953406 |
| start_grind_x0_m0 | 0 × γ^1 → 0 | 0.0971528 | 0.08246 | 26 | 2.14396 / 26 | 0.08246 |
| end_buyimmersion_m0 | 0.2 × γ^1 → 0.19 | 0.106643 | 0.0915164 | 26 | 2.37943 / 26 | 0.0915164 |
| end_buyimmersion_m1 | 0.2 × γ^1 → 0.19 | 0.0947662 | 0.0815565 | 25 | 2.03891 / 25 | 0.0815565 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0787013 | 0.0654281 | 25 | 1.6357 / 25 | 0.0654281 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.0667355 | 0.0583842 | 26 | 1.51799 / 26 | 0.0583842 |
| **start_grind_x0_m0** | 0 × γ^1 → 0 | 0.0909091 | 0.0754208 | 26 | 1.96094 / 26 | 0.0754208 |
| end_buyimmersion_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0626688 | 0.0535859 | 25 | 1.33965 / 25 | 0.0535859 |
| end_buyimmersion_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.07997 | 0.0675254 | 26 | 1.75566 / 26 | 0.0675254 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0664139 | 0.0551635 | 25 | 1.37909 / 25 | 0.0551635 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.0400437 | 0.035241 | 25 | 0.881024 / 25 | 0.035241 |
| start_grind_x0_m0 | 0 × γ^1 → 0 | 0.0433123 | 0.0365917 | 26 | 0.951383 / 26 | 0.0365917 |
| **end_buyimmersion_m0** | 0.0714286 × γ^1 → 0.0678571 | 0.0450614 | 0.0387179 | 26 | 1.00667 / 26 | 0.0387179 |
| end_buyimmersion_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.044841 | 0.0382851 | 26 | 0.995413 / 26 | 0.0382851 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0335926 | 0.028009 | 25 | 0.700226 / 25 | 0.028009 |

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

`root_evaluation` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.
