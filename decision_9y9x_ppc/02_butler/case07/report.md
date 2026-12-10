# 07. 마트에 장바구니를 내려놓은 뒤

모델 시각 9450초 · prefix 이벤트 69개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | start:collect_groceries groceries1 shopping_bag1 shop | 0.434578 |
| temporal_landmark | — | 0 | start:navigate shop entrance | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:collect_groceries groceries1 shopping_bag1 shop | 0.000308655 |
| lpg_time_threats | 0 | 1 | start:collect_groceries groceries1 shopping_bag1 shop | 0.599099 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 21010 | 4.75941e-05 | start:collect_groceries groceries1 shopping_bag1 shop | 3.48272e-05 |
| sapa_sumduration | 4390 | 0.000227739 | start:collect_groceries groceries1 shopping_bag1 shop | 0.000137502 |
| variant:sapa_goal_time_sum | 45835 | 2.18169e-05 | start:pick_up shopping_bag1 shop | 1.38679e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 0.536903 × γ^1 → 0.510058 | 0.519623 | 0.422564 | 32 | 11.7973 / 32 | 0.368666 |
| start:pick_up shopping_bag1 shop | 0.536903 × γ^1 → 0.510058 | 0.519723 | 0.422071 | 32 | 12.2213 / 32 | 0.381916 |
| **start:collect_groceries groceries1 shopping_bag1 shop** | 0.536903 × γ^1 → 0.510058 | 0.536802 | 0.434578 | 32 | 13.9065 / 32 | 0.434578 |
| end:__calendar_14400 | 0.536903 × γ^1 → 0.510058 | 0.469589 | 0.39151 | 32 | 12.5283 / 32 | 0.39151 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate shop entrance** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:pick_up shopping_bag1 shop | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:collect_groceries groceries1 shopping_bag1 shop | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 0.000515198 × γ^1 → 0.000489438 | 0.000305899 | 0.000247678 | 32 | 0.00670878 / 32 | 0.000209649 |
| start:pick_up shopping_bag1 shop | 0.000515198 × γ^1 → 0.000489438 | 0.000321999 | 0.000263382 | 32 | 0.00719031 / 32 | 0.000224697 |
| **start:collect_groceries groceries1 shopping_bag1 shop** | 0.000515198 × γ^1 → 0.000489438 | 0.000386399 | 0.000308655 | 32 | 0.00987695 / 32 | 0.000308655 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.000305899 | 0.000252855 | 32 | 0.00809135 / 32 | 0.000252855 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 1 × γ^1 → 0.95 | 0.59375 | 0.480744 | 32 | 13.0217 / 32 | 0.406929 |
| start:pick_up shopping_bag1 shop | 1 × γ^1 → 0.95 | 0.625 | 0.511224 | 32 | 13.9564 / 32 | 0.436137 |
| **start:collect_groceries groceries1 shopping_bag1 shop** | 1 × γ^1 → 0.95 | 0.75 | 0.599099 | 32 | 19.1712 / 32 | 0.599099 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.59375 | 0.490791 | 32 | 15.7053 / 32 | 0.490791 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 4.75941e-05 × γ^1 → 4.52144e-05 | 3.69729e-05 | 2.98699e-05 | 32 | 0.000836793 / 32 | 2.61498e-05 |
| start:pick_up shopping_bag1 shop | 4.75941e-05 × γ^1 → 4.52144e-05 | 3.65387e-05 | 2.97643e-05 | 32 | 0.000913637 / 32 | 2.85511e-05 |
| **start:collect_groceries groceries1 shopping_bag1 shop** | 4.75941e-05 × γ^1 → 4.52144e-05 | 4.35669e-05 | 3.48272e-05 | 32 | 0.00111447 / 32 | 3.48272e-05 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 3.75236e-05 | 3.09142e-05 | 32 | 0.000989253 / 32 | 3.09142e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 0.000227739 × γ^1 → 0.000216352 | 0.000142337 | 0.00011586 | 32 | 0.00352204 / 32 | 0.000110064 |
| start:pick_up shopping_bag1 shop | 0.000227739 × γ^1 → 0.000216352 | 0.000142167 | 0.000115192 | 32 | 0.00333371 / 32 | 0.000104178 |
| **start:collect_groceries groceries1 shopping_bag1 shop** | 0.000263783 × γ^1 → 0.000250594 | 0.000173903 | 0.000137502 | 32 | 0.00440006 / 32 | 0.000137502 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.000157648 | 0.000130056 | 32 | 0.0041618 / 32 | 0.000130056 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 2.07379e-05 × γ^1 → 1.9701e-05 | 1.7655e-05 | 1.42569e-05 | 32 | 0.000418941 / 32 | 1.30919e-05 |
| **start:pick_up shopping_bag1 shop** | 2.17599e-05 × γ^1 → 2.06719e-05 | 1.78638e-05 | 1.44239e-05 | 32 | 0.000443772 / 32 | 1.38679e-05 |
| start:collect_groceries groceries1 shopping_bag1 shop | 1.99021e-05 × γ^1 → 1.8907e-05 | 1.38059e-05 | 1.11319e-05 | 32 | 0.00035622 / 32 | 1.11319e-05 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 1.3707e-05 | 1.13968e-05 | 32 | 0.000364696 / 32 | 1.13968e-05 |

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
