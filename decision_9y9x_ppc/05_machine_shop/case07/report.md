# 07. 두 기계의 침지 도장 재료 구매 중

모델 시각 9초 · prefix 이벤트 11개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 18 s | 0.66954 | start_lathe_x0_m0 | 0.554129 |
| temporal_landmark | — | 0 | end_polish_x1_m1 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | 9 | 0.1 | end_polish_x1_m1 | 0.139983 |
| lpg_time_threats | 0 | 1 | end_buyimmersion_m0 | 0.792122 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 9 | 0.1 | start_lathe_x0_m0 | 0.112115 |
| sapa_sumduration | 12 | 0.0769231 | end_polish_x1_m1 | 0.0714716 |
| variant:sapa_goal_time_sum | 27 | 0.0357143 | start_lathe_x0_m0 | 0.0492904 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | 0 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.66954 × γ^1 → 0.636063 | 0.57406 | 0.503224 | 25 | 12.5806 / 25 | 0.503224 |
| **start_lathe_x0_m0** | 0.66954 × γ^1 → 0.636063 | 0.640336 | 0.554129 | 26 | 14.4073 / 26 | 0.554129 |
| end_buyimmersion_m0 | 0.66954 × γ^1 → 0.636063 | 0.605805 | 0.519402 | 26 | 13.5044 / 26 | 0.519402 |
| end_buyimmersion_m1 | 0.586705 × γ^1 → 0.557369 | 0.596127 | 0.508582 | 25 | 12.7145 / 25 | 0.508582 |
| start_move_x0_m0_m1 | 0.66954 × γ^1 → 0.636063 | 0.590336 | 0.510912 | 26 | 13.2837 / 26 | 0.510912 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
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
| **end_polish_x1_m1** | 0.1 × γ^1 → 0.095 | 0.159768 | 0.139983 | 26 | 3.63955 / 26 | 0.139983 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.095 | 0.0814777 | 25 | 2.03694 / 25 | 0.0814777 |
| end_buyimmersion_m0 | 0.1 × γ^1 → 0.095 | 0.11859 | 0.100742 | 26 | 2.6193 / 26 | 0.100742 |
| end_buyimmersion_m1 | 0.1 × γ^1 → 0.095 | 0.124023 | 0.105353 | 26 | 2.73918 / 26 | 0.105353 |
| start_move_x0_m0_m1 | 0.1 × γ^1 → 0.095 | 0.100651 | 0.0871292 | 25 | 2.17823 / 25 | 0.0871292 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 1 × γ^1 → 0.95 | 0.8 | 0.702335 | 25 | 17.5584 / 25 | 0.702335 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.846154 | 0.725731 | 26 | 18.869 / 26 | 0.725731 |
| **end_buyimmersion_m0** | 1 × γ^1 → 0.95 | 0.923077 | 0.792122 | 26 | 20.5952 / 26 | 0.792122 |
| end_buyimmersion_m1 | 1 × γ^1 → 0.95 | 0.884615 | 0.75741 | 26 | 19.6927 / 26 | 0.75741 |
| start_move_x0_m0_m1 | 1 × γ^1 → 0.95 | 0.8 | 0.693486 | 25 | 17.3371 / 25 | 0.693486 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.2 × γ^1 → 0.19 | 0.111939 | 0.0984557 | 25 | 2.46139 / 25 | 0.0984557 |
| **start_lathe_x0_m0** | 0 × γ^1 → 0 | 0.131031 | 0.112115 | 26 | 2.91499 / 26 | 0.112115 |
| end_buyimmersion_m0 | 0.2 × γ^1 → 0.19 | 0.116977 | 0.100555 | 26 | 2.61443 / 26 | 0.100555 |
| end_buyimmersion_m1 | 0.2 × γ^1 → 0.19 | 0.120853 | 0.104507 | 26 | 2.71718 / 26 | 0.104507 |
| start_move_x0_m0_m1 | 0.1 × γ^1 → 0.095 | 0.110926 | 0.0962594 | 25 | 2.40649 / 25 | 0.0962594 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_polish_x1_m1** | 0.0769231 × γ^1 → 0.0730769 | 0.0821653 | 0.0714716 | 26 | 1.85826 / 26 | 0.0714716 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0.0716575 | 0.0614129 | 26 | 1.59674 / 26 | 0.0614129 |
| end_buyimmersion_m0 | 0.0769231 × γ^1 → 0.0730769 | 0.063415 | 0.0543566 | 25 | 1.35891 / 25 | 0.0543566 |
| end_buyimmersion_m1 | 0.0769231 × γ^1 → 0.0730769 | 0.0705307 | 0.0604341 | 26 | 1.57129 / 26 | 0.0604341 |
| start_move_x0_m0_m1 | 0.0769231 × γ^1 → 0.0730769 | 0.0647011 | 0.0557093 | 25 | 1.39273 / 25 | 0.0557093 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_polish_x1_m1 | 0.0769231 × γ^1 → 0.0730769 | 0.0526448 | 0.0460585 | 26 | 1.19752 / 26 | 0.0460585 |
| **start_lathe_x0_m0** | 0 × γ^1 → 0 | 0.0573073 | 0.0492904 | 26 | 1.28155 / 26 | 0.0492904 |
| end_buyimmersion_m0 | 0.0769231 × γ^1 → 0.0730769 | 0.0470933 | 0.0405717 | 25 | 1.01429 / 25 | 0.0405717 |
| end_buyimmersion_m1 | 0.0769231 × γ^1 → 0.0730769 | 0.0465083 | 0.040083 | 25 | 1.00208 / 25 | 0.040083 |
| start_move_x0_m0_m1 | 0.0294118 × γ^1 → 0.0279412 | 0.0505489 | 0.043942 | 26 | 1.14249 / 26 | 0.043942 |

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
