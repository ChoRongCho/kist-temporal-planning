# 01. 08:00 업무 시작

모델 시각 0초 · prefix 이벤트 0개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 4760 s | 0.874434 | start:prepare_ingredients breakfast kitchen | 0.459271 |
| temporal_landmark | 30460 | 3.28289e-05 | start:prepare_ingredients breakfast kitchen | 3.83817e-06 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:navigate kitchen entrance | 0.00122118 |
| lpg_time_threats | 0 | 1 | start:navigate kitchen laundry_room | 0.451892 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 30460 | 3.28289e-05 | start:prepare_ingredients breakfast kitchen | 1.42546e-05 |
| sapa_sumduration | 10760 | 9.29282e-05 | start:prepare_ingredients breakfast kitchen | 4.1527e-05 |
| variant:sapa_goal_time_sum | 85050 | 1.17577e-05 | start:prepare_ingredients breakfast kitchen | 5.19683e-06 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.436895 | 16 | 6.99032 / 16 | 0.436895 |
| start:navigate kitchen laundry_room | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.427321 | 16 | 6.83714 / 16 | 0.427321 |
| start:navigate kitchen entrance | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.431979 | 16 | 6.91167 / 16 | 0.431979 |
| start:pick_up shopping_bag1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.442365 | 16 | 7.07783 / 16 | 0.442365 |
| start:pick_up vacuum1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.443731 | 16 | 7.0997 / 16 | 0.443731 |
| start:pick_up mop1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536886 | 0.446671 | 16 | 7.14674 / 16 | 0.446671 |
| **start:prepare_ingredients breakfast kitchen** | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.459271 | 16 | 7.34834 / 16 | 0.459271 |
| start:tidy_room kitchen | 0.536903 × γ^1 → 0.510058 | 0.536702 | 0.45766 | 16 | 7.32257 / 16 | 0.45766 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 3.28289e-05 × γ^1 → 3.11874e-05 | 4.10766e-06 | 3.80462e-06 | 16 | 6.08739e-05 / 16 | 3.80462e-06 |
| start:navigate kitchen laundry_room | 3.28289e-05 × γ^1 → 3.11874e-05 | 4.10631e-06 | 3.8034e-06 | 16 | 6.08544e-05 / 16 | 3.8034e-06 |
| start:navigate kitchen entrance | 3.28289e-05 × γ^1 → 3.11874e-05 | 4.10563e-06 | 3.80279e-06 | 16 | 6.08447e-05 / 16 | 3.80279e-06 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 2.05281e-06 | 1.85267e-06 | 16 | 2.96426e-05 / 16 | 1.85267e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 2.05281e-06 | 1.85267e-06 | 16 | 2.96426e-05 / 16 | 1.85267e-06 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| **start:prepare_ingredients breakfast kitchen** | 3.28289e-05 × γ^1 → 3.11874e-05 | 4.14483e-06 | 3.83817e-06 | 16 | 6.14108e-05 / 16 | 3.83817e-06 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 2.07221e-06 | 1.87017e-06 | 16 | 2.99227e-05 / 16 | 1.87017e-06 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000549149 × γ^1 → 0.000521691 | 0.000291481 | 0.000239141 | 16 | 0.00382625 / 16 | 0.000239141 |
| start:navigate kitchen laundry_room | 0.000537346 × γ^1 → 0.000510478 | 0.000275911 | 0.000221027 | 16 | 0.00353643 / 16 | 0.000221027 |
| **start:navigate kitchen entrance** | 0.000531632 × γ^1 → 0.000505051 | 0.00167892 | 0.00122118 | 16 | 0.0195389 / 16 | 0.00122118 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000263404 | 0.000213615 | 16 | 0.00341784 / 16 | 0.000213615 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000134317 | 0.000110883 | 16 | 0.00177412 / 16 | 0.000110883 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0.000228823 | 0.000182602 | 16 | 0.00292163 / 16 | 0.000182602 |
| start:prepare_ingredients breakfast kitchen | 0.000515198 × γ^1 → 0.000489438 | 0.000227959 | 0.000197077 | 16 | 0.00315323 / 16 | 0.000197077 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0.000197544 | 0.000165947 | 16 | 0.00265515 / 16 | 0.000165947 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1 × γ^1 → 0.95 | 0.5 | 0.413571 | 16 | 6.61714 / 16 | 0.413571 |
| **start:navigate kitchen laundry_room** | 1 × γ^1 → 0.95 | 0.5625 | 0.451892 | 16 | 7.23028 / 16 | 0.451892 |
| start:navigate kitchen entrance | 1 × γ^1 → 0.95 | 0.4375 | 0.360133 | 16 | 5.76213 / 16 | 0.360133 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.3125 | 0.254942 | 16 | 4.07907 / 16 | 0.254942 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.375 | 0.303437 | 16 | 4.855 / 16 | 0.303437 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0.25 | 0.20926 | 16 | 3.34816 / 16 | 0.20926 |
| start:prepare_ingredients breakfast kitchen | 1 × γ^1 → 0.95 | 0.4375 | 0.372994 | 16 | 5.9679 / 16 | 0.372994 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0.3125 | 0.262571 | 16 | 4.20114 / 16 | 0.262571 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 3.28289e-05 × γ^1 → 3.11874e-05 | 1.44053e-05 | 1.20198e-05 | 16 | 0.000192317 / 16 | 1.20198e-05 |
| start:navigate kitchen laundry_room | 3.28289e-05 × γ^1 → 3.11874e-05 | 1.43984e-05 | 1.16078e-05 | 16 | 0.000185725 / 16 | 1.16078e-05 |
| start:navigate kitchen entrance | 3.28289e-05 × γ^1 → 3.11874e-05 | 1.24936e-05 | 1.01278e-05 | 16 | 0.000162045 / 16 | 1.01278e-05 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 8.22004e-06 | 6.87591e-06 | 16 | 0.000110015 / 16 | 6.87591e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 1.23247e-05 | 9.97242e-06 | 16 | 0.000159559 / 16 | 9.97242e-06 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 1.02749e-05 | 8.20579e-06 | 16 | 0.000131293 / 16 | 8.20579e-06 |
| **start:prepare_ingredients breakfast kitchen** | 3.28289e-05 × γ^1 → 3.11874e-05 | 1.67132e-05 | 1.42546e-05 | 16 | 0.000228074 / 16 | 1.42546e-05 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 1.03652e-05 | 8.62018e-06 | 16 | 0.000137923 / 16 | 8.62018e-06 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 9.29282e-05 × γ^1 → 8.82818e-05 | 4.06457e-05 | 3.39248e-05 | 16 | 0.000542797 / 16 | 3.39248e-05 |
| start:navigate kitchen laundry_room | 9.29282e-05 × γ^1 → 8.82818e-05 | 4.08226e-05 | 3.31342e-05 | 16 | 0.000530146 / 16 | 3.31342e-05 |
| start:navigate kitchen entrance | 9.29282e-05 × γ^1 → 8.82818e-05 | 2.86475e-05 | 2.32751e-05 | 16 | 0.000372402 / 16 | 2.32751e-05 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 3.48238e-05 | 2.84022e-05 | 16 | 0.000454435 / 16 | 2.84022e-05 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 2.3224e-05 | 1.96882e-05 | 16 | 0.000315011 / 16 | 1.96882e-05 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 3.48238e-05 | 2.7667e-05 | 16 | 0.000442673 / 16 | 2.7667e-05 |
| **start:prepare_ingredients breakfast kitchen** | 9.84155e-05 × γ^1 → 9.34947e-05 | 4.89927e-05 | 4.1527e-05 | 16 | 0.000664432 / 16 | 4.1527e-05 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 3.55233e-05 | 2.94323e-05 | 16 | 0.000470917 / 16 | 2.94323e-05 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1.16835e-05 × γ^1 → 1.10993e-05 | 4.41452e-06 | 3.76026e-06 | 16 | 6.01642e-05 / 16 | 3.76026e-06 |
| start:navigate kitchen laundry_room | 1.16644e-05 × γ^1 → 1.10812e-05 | 5.12019e-06 | 4.31202e-06 | 16 | 6.89923e-05 / 16 | 4.31202e-06 |
| start:navigate kitchen entrance | 1.16876e-05 × γ^1 → 1.11032e-05 | 5.10692e-06 | 4.10711e-06 | 16 | 6.57137e-05 / 16 | 4.10711e-06 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 4.39567e-06 | 3.61665e-06 | 16 | 5.78665e-05 / 16 | 3.61665e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 3.66597e-06 | 2.9911e-06 | 16 | 4.78576e-05 / 16 | 2.9911e-06 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 5.03495e-06 | 4.01669e-06 | 16 | 6.42671e-05 / 16 | 4.01669e-06 |
| **start:prepare_ingredients breakfast kitchen** | 1.12802e-05 × γ^1 → 1.07162e-05 | 6.02189e-06 | 5.19683e-06 | 16 | 8.31493e-05 / 16 | 5.19683e-06 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 4.4794e-06 | 3.71212e-06 | 16 | 5.93939e-05 / 16 | 3.71212e-06 |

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
