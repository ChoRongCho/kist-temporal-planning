# 09. 13:00 오후 개점

모델 시각 18000초 · prefix 이벤트 85개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | end:__calendar_28800 | 0.473672 |
| temporal_landmark | — | 0 | start:navigate kitchen bedroom | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | end:__calendar_28800 | 0.000417961 |
| lpg_time_threats | 0 | 1 | start:tidy_room kitchen | 0.756415 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12460 | 8.02504e-05 | end:__calendar_28800 | 0.000321105 |
| sapa_sumduration | 2890 | 0.000345901 | start:tidy_room kitchen | 0.000266586 |
| variant:sapa_goal_time_sum | 25990 | 3.84749e-05 | end:__calendar_28800 | 0.000136069 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.536903 × γ^1 → 0.510058 | 0.535734 | 0.450136 | 16 | 6.32755 / 16 | 0.395472 |
| start:navigate kitchen laundry_room | 0.536903 × γ^1 → 0.510058 | 0.535393 | 0.438806 | 16 | 6.16815 / 16 | 0.385509 |
| start:navigate kitchen entrance | 0.536903 × γ^1 → 0.510058 | 0.53022 | 0.442779 | 16 | 6.21246 / 16 | 0.388279 |
| start:pick_up shopping_bag1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.535322 | 0.456496 | 16 | 6.42932 / 16 | 0.401832 |
| start:pick_up vacuum1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.535297 | 0.453672 | 16 | 6.38413 / 16 | 0.399008 |
| start:pick_up mop1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.53611 | 0.460125 | 16 | 6.9247 / 16 | 0.432794 |
| start:tidy_room kitchen | 0.536903 × γ^1 → 0.510058 | 0.536369 | 0.460351 | 16 | 7.36561 / 16 | 0.460351 |
| **end:__calendar_28800** | 0.536903 × γ^1 → 0.510058 | 0.534782 | 0.473672 | 16 | 7.57875 / 16 | 0.473672 |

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
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:__calendar_28800 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000515198 × γ^1 → 0.000489438 | 0.00035984 | 0.000304494 | 16 | 0.00445226 / 16 | 0.000278266 |
| start:navigate kitchen laundry_room | 0.000515198 × γ^1 → 0.000489438 | 0.000429777 | 0.000359055 | 16 | 0.00574488 / 16 | 0.000359055 |
| start:navigate kitchen entrance | 0.000515198 × γ^1 → 0.000489438 | 0.000557725 | 0.000452319 | 16 | 0.00639785 / 16 | 0.000399865 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000358747 | 0.000302055 | 16 | 0.00441324 / 16 | 0.000275828 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000423778 | 0.000360643 | 16 | 0.00577028 / 16 | 0.000360643 |
| start:pick_up mop1 kitchen | 0.000515198 × γ^1 → 0.000489438 | 0.000457179 | 0.000387942 | 16 | 0.0053678 / 16 | 0.000335488 |
| start:tidy_room kitchen | 0.000515198 × γ^1 → 0.000489438 | 0.000454221 | 0.000389658 | 16 | 0.00623453 / 16 | 0.000389658 |
| **end:__calendar_28800** | 0.000515198 × γ^1 → 0.000489438 | 0.000473287 | 0.000417961 | 16 | 0.00668738 / 16 | 0.000417961 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1 × γ^1 → 0.95 | 0.875 | 0.727324 | 16 | 10.0082 / 16 | 0.625511 |
| start:navigate kitchen laundry_room | 1 × γ^1 → 0.95 | 0.875 | 0.711911 | 16 | 9.8023 / 16 | 0.612643 |
| start:navigate kitchen entrance | 1 × γ^1 → 0.95 | 0.8125 | 0.671595 | 16 | 9.11651 / 16 | 0.569782 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.6875 | 0.581823 | 16 | 8.49467 / 16 | 0.530917 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.8125 | 0.683637 | 16 | 9.30917 / 16 | 0.581823 |
| start:pick_up mop1 kitchen | 1 × γ^1 → 0.95 | 0.8125 | 0.686605 | 16 | 10.1712 / 16 | 0.635699 |
| **start:tidy_room kitchen** | 1 × γ^1 → 0.95 | 0.875 | 0.756415 | 16 | 12.1026 / 16 | 0.756415 |
| end:__calendar_28800 | 1 × γ^1 → 0.95 | 0.8125 | 0.722148 | 16 | 11.5544 / 16 | 0.722148 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 8.02504e-05 × γ^1 → 7.62379e-05 | 0.000275063 | 0.000222407 | 16 | 0.00342675 / 16 | 0.000214172 |
| start:navigate kitchen laundry_room | 8.02504e-05 × γ^1 → 7.62379e-05 | 0.000387291 | 0.000308514 | 16 | 0.00487044 / 16 | 0.000304403 |
| start:navigate kitchen entrance | 8.02504e-05 × γ^1 → 7.62379e-05 | 0.000259763 | 0.000215638 | 16 | 0.00331569 / 16 | 0.00020723 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000356273 | 0.00029493 | 16 | 0.00471888 / 16 | 0.00029493 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000318878 | 0.0002631 | 16 | 0.0042096 / 16 | 0.0002631 |
| start:pick_up mop1 kitchen | 8.02504e-05 × γ^1 → 7.62379e-05 | 0.000328915 | 0.000270488 | 16 | 0.0043278 / 16 | 0.000270488 |
| start:tidy_room kitchen | 8.02504e-05 × γ^1 → 7.62379e-05 | 0.000299205 | 0.000252695 | 16 | 0.00404312 / 16 | 0.000252695 |
| **end:__calendar_28800** | 0.000602047 × γ^1 → 0.000571945 | 0.000363062 | 0.000321105 | 16 | 0.00513768 / 16 | 0.000321105 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000338868 × γ^1 → 0.000321925 | 0.00027294 | 0.000231706 | 16 | 0.00319936 / 16 | 0.00019996 |
| start:navigate kitchen laundry_room | 0.00034118 × γ^1 → 0.000324121 | 0.000279018 | 0.000228901 | 16 | 0.00338067 / 16 | 0.000211292 |
| start:navigate kitchen entrance | 0.000342349 × γ^1 → 0.000325231 | 0.00027985 | 0.000234301 | 16 | 0.00323576 / 16 | 0.000202235 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000278044 | 0.000235764 | 16 | 0.00349049 / 16 | 0.000218155 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000300647 | 0.000255211 | 16 | 0.00380164 / 16 | 0.000237602 |
| start:pick_up mop1 kitchen | 0.000345901 × γ^1 → 0.000328606 | 0.000275501 | 0.000234995 | 16 | 0.00347818 / 16 | 0.000217386 |
| **start:tidy_room kitchen** | 0.000385951 × γ^1 → 0.000366654 | 0.000311843 | 0.000266586 | 16 | 0.00426538 / 16 | 0.000266586 |
| end:__calendar_28800 | 0.000345901 × γ^1 → 0.000328606 | 0.000271855 | 0.000241281 | 16 | 0.0038605 / 16 | 0.000241281 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 3.80358e-05 × γ^1 → 3.6134e-05 | 9.70305e-05 | 7.85359e-05 | 16 | 0.00122494 / 16 | 7.6559e-05 |
| start:navigate kitchen laundry_room | 3.81811e-05 × γ^1 → 3.6272e-05 | 0.000132251 | 0.00010534 | 16 | 0.00165391 / 16 | 0.000103369 |
| start:navigate kitchen entrance | 3.82541e-05 × γ^1 → 3.63414e-05 | 0.000108882 | 8.94839e-05 | 16 | 0.00136892 / 16 | 8.55575e-05 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.00013315 | 0.000110366 | 16 | 0.00176585 / 16 | 0.000110366 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000131913 | 0.000108759 | 16 | 0.00174014 / 16 | 0.000108759 |
| start:pick_up mop1 kitchen | 3.832e-05 × γ^1 → 3.6404e-05 | 0.000119541 | 9.82732e-05 | 16 | 0.00157237 / 16 | 9.82732e-05 |
| start:tidy_room kitchen | 3.80141e-05 × γ^1 → 3.61134e-05 | 0.000121497 | 0.00010274 | 16 | 0.00164383 / 16 | 0.00010274 |
| **end:__calendar_28800** | 0.000227739 × γ^1 → 0.000216352 | 0.000154515 | 0.000136069 | 16 | 0.00217711 / 16 | 0.000136069 |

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
