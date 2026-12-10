# 06. 장바구니를 든 뒤

모델 시각 8805초 · prefix 이벤트 63개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | end:__calendar_14400 | 0.459702 |
| temporal_landmark | — | 0 | start:navigate kitchen bedroom | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:navigate kitchen entrance | 0.00029945 |
| lpg_time_threats | 0 | 1 | start:navigate kitchen entrance | 0.581232 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 21655 | 4.61766e-05 | end:__calendar_14400 | 3.82509e-05 |
| sapa_sumduration | 4390 | 0.000227739 | start:navigate kitchen bedroom | 0.000130514 |
| variant:sapa_goal_time_sum | 45910 | 2.17813e-05 | start:navigate kitchen bedroom | 1.63621e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.439855 | 25 | 9.26899 / 25 | 0.37076 |
| start:navigate kitchen laundry_room | 0.536903 × γ^1 → 0.510058 | 0.536504 | 0.443042 | 25 | 9.76432 / 25 | 0.390573 |
| start:navigate kitchen entrance | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.443123 | 26 | 10.2093 / 26 | 0.392664 |
| start:put_down shopping_bag1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536769 | 0.449919 | 26 | 9.94864 / 26 | 0.38264 |
| **end:__calendar_14400** | 0.536903 × γ^1 → 0.510058 | 0.536769 | 0.459702 | 26 | 11.9523 / 26 | 0.459702 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:navigate kitchen laundry_room | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:navigate kitchen entrance | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:put_down shopping_bag1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000515198 × γ^1 → 0.000489438 | 0.00033686 | 0.000278294 | 26 | 0.00641736 / 26 | 0.000246821 |
| start:navigate kitchen laundry_room | 0.000515198 × γ^1 → 0.000489438 | 0.000329727 | 0.000269857 | 25 | 0.00590717 / 25 | 0.000236287 |
| **start:navigate kitchen entrance** | 0.000515198 × γ^1 → 0.000489438 | 0.000396306 | 0.000331729 | 26 | 0.00778569 / 26 | 0.00029945 |
| start:put_down shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000288511 | 0.000241225 | 25 | 0.00477172 / 25 | 0.000190869 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.00029723 | 0.000254972 | 26 | 0.00662926 / 26 | 0.000254972 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1 × γ^1 → 0.95 | 0.653846 | 0.540168 | 26 | 12.4561 / 26 | 0.47908 |
| start:navigate kitchen laundry_room | 1 × γ^1 → 0.95 | 0.64 | 0.523793 | 25 | 11.4658 / 25 | 0.458633 |
| **start:navigate kitchen entrance** | 1 × γ^1 → 0.95 | 0.769231 | 0.643886 | 26 | 15.112 / 26 | 0.581232 |
| start:put_down shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.56 | 0.468217 | 25 | 9.26191 / 25 | 0.370476 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.576923 | 0.4949 | 26 | 12.8674 / 26 | 0.4949 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 4.61766e-05 × γ^1 → 4.38678e-05 | 4.05457e-05 | 3.28808e-05 | 26 | 0.000817158 / 26 | 3.14292e-05 |
| start:navigate kitchen laundry_room | 4.61766e-05 × γ^1 → 4.38678e-05 | 3.83207e-05 | 3.11095e-05 | 25 | 0.000777737 / 25 | 3.11095e-05 |
| start:navigate kitchen entrance | 4.61766e-05 × γ^1 → 4.38678e-05 | 4.38056e-05 | 3.65514e-05 | 26 | 0.00087493 / 26 | 3.36512e-05 |
| start:put_down shopping_bag1 kitchen | 0 × γ^1 → 0 | 3.43092e-05 | 2.86198e-05 | 25 | 0.000640064 / 25 | 2.56026e-05 |
| **end:__calendar_14400** | 0 × γ^1 → 0 | 4.49046e-05 | 3.82509e-05 | 26 | 0.000994523 / 26 | 3.82509e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 0.000223914 × γ^1 → 0.000212718 | 0.000182741 | 0.000151327 | 26 | 0.00339336 / 26 | 0.000130514 |
| start:navigate kitchen laundry_room | 0.000224921 × γ^1 → 0.000213675 | 0.000144513 | 0.000117494 | 25 | 0.00275416 / 25 | 0.000110166 |
| start:navigate kitchen entrance | 0.000226963 × γ^1 → 0.000215615 | 0.000166216 | 0.000135945 | 26 | 0.00316422 / 26 | 0.000121701 |
| start:put_down shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000149739 | 0.000124405 | 26 | 0.00286522 / 26 | 0.000110201 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.000117136 | 0.00010008 | 25 | 0.002502 / 25 | 0.00010008 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 2.15072e-05 × γ^1 → 2.04319e-05 | 2.1568e-05 | 1.77294e-05 | 26 | 0.000425414 / 26 | 1.63621e-05 |
| start:navigate kitchen laundry_room | 2.16001e-05 × γ^1 → 2.05201e-05 | 1.52188e-05 | 1.23642e-05 | 25 | 0.000291357 / 25 | 1.16543e-05 |
| start:navigate kitchen entrance | 2.1675e-05 × γ^1 → 2.05913e-05 | 1.81902e-05 | 1.4885e-05 | 25 | 0.000336592 / 25 | 1.34637e-05 |
| start:put_down shopping_bag1 kitchen | 0 × γ^1 → 0 | 1.6976e-05 | 1.40811e-05 | 26 | 0.000348344 / 26 | 1.33979e-05 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 1.81531e-05 | 1.5451e-05 | 26 | 0.000401727 / 26 | 1.5451e-05 |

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
