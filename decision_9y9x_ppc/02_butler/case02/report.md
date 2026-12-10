# 02. 아침 조리 진행 중

모델 시각 630초 · prefix 이벤트 5개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | end:cooking_cycle breakfast kitchen | 0.475534 |
| temporal_landmark | — | 0 | start:navigate kitchen bedroom | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:navigate kitchen entrance | 0.000278126 |
| lpg_time_threats | 0 | 1 | end:cooking_cycle breakfast kitchen | 0.445758 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 29830 | 3.35222e-05 | end:cooking_cycle breakfast kitchen | 1.53185e-05 |
| sapa_sumduration | 9350 | 0.00010694 | start:pick_up shopping_bag1 kitchen | 5.09963e-05 |
| variant:sapa_goal_time_sum | 86930 | 1.15034e-05 | end:cooking_cycle breakfast kitchen | 5.62978e-06 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.455175 | 16 | 6.40818 / 16 | 0.400511 |
| start:navigate kitchen laundry_room | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.444088 | 16 | 6.25264 / 16 | 0.39079 |
| start:navigate kitchen entrance | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.452222 | 16 | 6.36094 / 16 | 0.397559 |
| start:pick_up shopping_bag1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536886 | 0.455014 | 16 | 6.40582 / 16 | 0.400364 |
| start:pick_up vacuum1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.455027 | 16 | 6.40582 / 16 | 0.400364 |
| start:pick_up mop1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.455027 | 16 | 6.40582 / 16 | 0.400364 |
| **end:cooking_cycle breakfast kitchen** | 0.536903 × γ^1 → 0.510058 | 0.536886 | 0.475534 | 16 | 7.60855 / 16 | 0.475534 |
| start:tidy_room kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.459271 | 16 | 7.34834 / 16 | 0.459271 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:navigate kitchen laundry_room | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:navigate kitchen entrance | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:cooking_cycle breakfast kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000515198 × γ^1 → 0.000489438 | 0.000229775 | 0.000194392 | 16 | 0.00269064 / 16 | 0.000168165 |
| start:navigate kitchen laundry_room | 0.000515198 × γ^1 → 0.000489438 | 0.000196676 | 0.000168908 | 16 | 0.00270252 / 16 | 0.000168908 |
| **start:navigate kitchen entrance** | 0.000515198 × γ^1 → 0.000489438 | 0.000377351 | 0.000304353 | 16 | 0.00445002 / 16 | 0.000278126 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000163662 | 0.000137528 | 16 | 0.00178081 / 16 | 0.000111301 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000131674 | 0.000110031 | 16 | 0.0017605 / 16 | 0.000110031 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0.000130685 | 0.000110607 | 16 | 0.00176971 / 16 | 0.000110607 |
| end:cooking_cycle breakfast kitchen | 0.000515198 × γ^1 → 0.000489438 | 0.000231681 | 0.000207574 | 16 | 0.00332118 / 16 | 0.000207574 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0.000162889 | 0.000136815 | 16 | 0.00218905 / 16 | 0.000136815 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1 × γ^1 → 0.95 | 0.25 | 0.220133 | 16 | 3.52212 / 16 | 0.220133 |
| start:navigate kitchen laundry_room | 1 × γ^1 → 0.95 | 0.375 | 0.322623 | 16 | 5.16197 / 16 | 0.322623 |
| start:navigate kitchen entrance | 1 × γ^1 → 0.95 | 0.5 | 0.419071 | 16 | 5.89063 / 16 | 0.368164 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.3125 | 0.262712 | 16 | 4.20339 / 16 | 0.262712 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.4375 | 0.359294 | 16 | 5.7487 / 16 | 0.359294 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0.5 | 0.41797 | 16 | 5.87302 / 16 | 0.367064 |
| **end:cooking_cycle breakfast kitchen** | 1 × γ^1 → 0.95 | 0.5 | 0.445758 | 16 | 7.13213 / 16 | 0.445758 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0.375 | 0.318836 | 16 | 5.10138 / 16 | 0.318836 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 3.35222e-05 × γ^1 → 3.18461e-05 | 1.49362e-05 | 1.29162e-05 | 16 | 0.000206659 / 16 | 1.29162e-05 |
| start:navigate kitchen laundry_room | 3.35222e-05 × γ^1 → 3.18461e-05 | 1.06205e-05 | 8.77532e-06 | 16 | 0.000113028 / 16 | 7.06423e-06 |
| start:navigate kitchen entrance | 3.35222e-05 × γ^1 → 3.18461e-05 | 1.28359e-05 | 1.08442e-05 | 16 | 0.000173507 / 16 | 1.08442e-05 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 1.06733e-05 | 9.06041e-06 | 16 | 0.000144966 / 16 | 9.06041e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 8.64125e-06 | 7.22357e-06 | 16 | 0.000115577 / 16 | 7.22357e-06 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 1.07386e-05 | 8.93368e-06 | 16 | 0.000142939 / 16 | 8.93368e-06 |
| **end:cooking_cycle breakfast kitchen** | 3.4565e-05 × γ^1 → 3.28367e-05 | 1.72922e-05 | 1.53185e-05 | 16 | 0.000245096 / 16 | 1.53185e-05 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 1.49466e-05 | 1.2537e-05 | 16 | 0.000200592 / 16 | 1.2537e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.00010694 × γ^1 → 0.000101593 | 3.32927e-05 | 2.86047e-05 | 16 | 0.000457674 / 16 | 2.86047e-05 |
| start:navigate kitchen laundry_room | 0.00010694 × γ^1 → 0.000101593 | 4.05365e-05 | 3.4893e-05 | 16 | 0.000558289 / 16 | 3.4893e-05 |
| start:navigate kitchen entrance | 0.00010694 × γ^1 → 0.000101593 | 4.66602e-05 | 3.98048e-05 | 16 | 0.000636876 / 16 | 3.98048e-05 |
| **start:pick_up shopping_bag1 kitchen** | 0 × γ^1 → 0 | 6.01112e-05 | 5.09963e-05 | 16 | 0.000815941 / 16 | 5.09963e-05 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 3.34082e-05 | 2.80707e-05 | 16 | 0.000449132 / 16 | 2.80707e-05 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 4.00813e-05 | 3.35194e-05 | 16 | 0.000536311 / 16 | 3.35194e-05 |
| end:cooking_cycle breakfast kitchen | 0.00010694 × γ^1 → 0.000101593 | 4.68008e-05 | 4.19516e-05 | 16 | 0.000671226 / 16 | 4.19516e-05 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 4.14319e-05 | 3.52266e-05 | 16 | 0.000563626 / 16 | 3.52266e-05 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1.14638e-05 × γ^1 → 1.08906e-05 | 6.01949e-06 | 5.13049e-06 | 16 | 6.31327e-05 / 16 | 3.94579e-06 |
| start:navigate kitchen laundry_room | 1.1435e-05 × γ^1 → 1.08632e-05 | 4.55145e-06 | 3.93574e-06 | 16 | 5.35153e-05 / 16 | 3.3447e-06 |
| start:navigate kitchen entrance | 1.1452e-05 × γ^1 → 1.08794e-05 | 5.03808e-06 | 4.23649e-06 | 16 | 6.77839e-05 / 16 | 4.23649e-06 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 4.47753e-06 | 3.80254e-06 | 16 | 6.08406e-05 / 16 | 3.80254e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 3.8381e-06 | 3.18932e-06 | 16 | 5.10292e-05 / 16 | 3.18932e-06 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 3.09867e-06 | 2.5889e-06 | 16 | 4.14224e-05 / 16 | 2.5889e-06 |
| **end:cooking_cycle breakfast kitchen** | 1.28319e-05 × γ^1 → 1.21903e-05 | 6.39583e-06 | 5.62978e-06 | 16 | 9.00765e-05 / 16 | 5.62978e-06 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 4.57191e-06 | 3.8516e-06 | 16 | 6.16255e-05 / 16 | 3.8516e-06 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.
