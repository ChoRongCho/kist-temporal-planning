# 10. 16:00 폐점 및 저녁 준비 시작 가능

모델 시각 28800초 · prefix 이벤트 86개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | start:prepare_ingredients dinner kitchen | 0.454938 |
| temporal_landmark | — | 0 | start:navigate kitchen bedroom | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:navigate kitchen entrance | 0.000486183 |
| lpg_time_threats | 0 | 1 | start:tidy_room kitchen | 0.742737 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 1660 | 0.000602047 | start:prepare_ingredients dinner kitchen | 0.000461928 |
| sapa_sumduration | 2890 | 0.000345901 | start:tidy_room kitchen | 0.000290673 |
| variant:sapa_goal_time_sum | 4390 | 0.000227739 | start:tidy_room kitchen | 0.000173547 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.533691 × γ^1 → 0.507006 | 0.532408 | 0.433491 | 16 | 6.93585 / 16 | 0.433491 |
| start:navigate kitchen laundry_room | 0.534768 × γ^1 → 0.50803 | 0.533104 | 0.421684 | 16 | 6.74695 / 16 | 0.421684 |
| start:navigate kitchen entrance | 0.534499 × γ^1 → 0.507774 | 0.518445 | 0.417992 | 16 | 6.68788 / 16 | 0.417992 |
| start:pick_up shopping_bag1 kitchen | 0.536105 × γ^1 → 0.5093 | 0.534613 | 0.446182 | 16 | 7.13891 / 16 | 0.446182 |
| start:pick_up vacuum1 kitchen | 0.536105 × γ^1 → 0.5093 | 0.534154 | 0.445804 | 16 | 7.13287 / 16 | 0.445804 |
| start:pick_up mop1 kitchen | 0.536105 × γ^1 → 0.5093 | 0.531116 | 0.439113 | 16 | 7.02581 / 16 | 0.439113 |
| **start:prepare_ingredients dinner kitchen** | 0.533149 × γ^1 → 0.506492 | 0.530208 | 0.454938 | 16 | 7.279 / 16 | 0.454938 |
| start:tidy_room kitchen | 0.528755 × γ^1 → 0.502318 | 0.527618 | 0.45275 | 16 | 7.24399 / 16 | 0.45275 |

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
| start:prepare_ingredients dinner kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000549149 × γ^1 → 0.000521691 | 0.000491186 | 0.000393786 | 16 | 0.00630057 / 16 | 0.000393786 |
| start:navigate kitchen laundry_room | 0.000537346 × γ^1 → 0.000510478 | 0.000491287 | 0.000393051 | 16 | 0.00628882 / 16 | 0.000393051 |
| **start:navigate kitchen entrance** | 0.000531632 × γ^1 → 0.000505051 | 0.000602677 | 0.000486183 | 16 | 0.00777894 / 16 | 0.000486183 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000464121 | 0.000378643 | 16 | 0.00605829 / 16 | 0.000378643 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000464826 | 0.000377859 | 16 | 0.00604574 / 16 | 0.000377859 |
| start:pick_up mop1 kitchen | 0.000523286 × γ^1 → 0.000497122 | 0.000437573 | 0.000368126 | 16 | 0.00589002 / 16 | 0.000368126 |
| start:prepare_ingredients dinner kitchen | 0.000515198 × γ^1 → 0.000489438 | 0.000449866 | 0.000384979 | 16 | 0.00615967 / 16 | 0.000384979 |
| start:tidy_room kitchen | 0.000609385 × γ^1 → 0.000578915 | 0.000548117 | 0.000465088 | 16 | 0.00744141 / 16 | 0.000465088 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 1 × γ^1 → 0.95 | 0.875 | 0.696881 | 16 | 11.1501 / 16 | 0.696881 |
| start:navigate kitchen laundry_room | 1 × γ^1 → 0.95 | 0.625 | 0.500381 | 16 | 8.00609 / 16 | 0.500381 |
| start:navigate kitchen entrance | 1 × γ^1 → 0.95 | 0.770833 | 0.607682 | 16 | 9.72291 / 16 | 0.607682 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.6875 | 0.56615 | 16 | 9.05839 / 16 | 0.56615 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.8125 | 0.678546 | 16 | 10.8567 / 16 | 0.678546 |
| start:pick_up mop1 kitchen | 1 × γ^1 → 0.95 | 0.75 | 0.620025 | 16 | 9.9204 / 16 | 0.620025 |
| start:prepare_ingredients dinner kitchen | 1 × γ^1 → 0.95 | 0.8125 | 0.69183 | 16 | 11.0693 / 16 | 0.69183 |
| **start:tidy_room kitchen** | 1 × γ^1 → 0.95 | 0.875 | 0.742737 | 16 | 11.8838 / 16 | 0.742737 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000561482 × γ^1 → 0.000533408 | 0.000509153 | 0.000414319 | 16 | 0.00662911 / 16 | 0.000414319 |
| start:navigate kitchen laundry_room | 0.000574383 × γ^1 → 0.000545663 | 0.000470242 | 0.000376639 | 16 | 0.00602622 / 16 | 0.000376639 |
| start:navigate kitchen entrance | 0.000581058 × γ^1 → 0.000552005 | 0.000442901 | 0.000358941 | 16 | 0.00574306 / 16 | 0.000358941 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000422988 | 0.000345601 | 16 | 0.00552962 / 16 | 0.000345601 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.00047354 | 0.000387729 | 16 | 0.00620367 / 16 | 0.000387729 |
| start:pick_up mop1 kitchen | 0.000591366 × γ^1 → 0.000561798 | 0.000471878 | 0.000395978 | 16 | 0.00633566 / 16 | 0.000395978 |
| **start:prepare_ingredients dinner kitchen** | 0.000555247 × γ^1 → 0.000527485 | 0.000542793 | 0.000461928 | 16 | 0.00739085 / 16 | 0.000461928 |
| start:tidy_room kitchen | 0.000509944 × γ^1 → 0.000484447 | 0.000476218 | 0.000403435 | 16 | 0.00645496 / 16 | 0.000403435 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000338868 × γ^1 → 0.000321925 | 0.00029769 | 0.000239658 | 16 | 0.00383453 / 16 | 0.000239658 |
| start:navigate kitchen laundry_room | 0.00034118 × γ^1 → 0.000324121 | 0.000292255 | 0.000231819 | 16 | 0.00370911 / 16 | 0.000231819 |
| start:navigate kitchen entrance | 0.000342349 × γ^1 → 0.000325231 | 0.000253491 | 0.000205255 | 16 | 0.00328408 / 16 | 0.000205255 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000269758 | 0.000221277 | 16 | 0.00354042 / 16 | 0.000221277 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000277638 | 0.000226398 | 16 | 0.00362237 / 16 | 0.000226398 |
| start:pick_up mop1 kitchen | 0.000345901 × γ^1 → 0.000328606 | 0.00023237 | 0.000195265 | 16 | 0.00312424 / 16 | 0.000195265 |
| start:prepare_ingredients dinner kitchen | 0.000436491 × γ^1 → 0.000414666 | 0.000322905 | 0.000278113 | 16 | 0.00444981 / 16 | 0.000278113 |
| **start:tidy_room kitchen** | 0.000385951 × γ^1 → 0.000366654 | 0.000342321 | 0.000290673 | 16 | 0.00465077 / 16 | 0.000290673 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.000202799 × γ^1 → 0.000192659 | 0.000175591 | 0.000143525 | 16 | 0.0022964 / 16 | 0.000143525 |
| start:navigate kitchen laundry_room | 0.000210482 × γ^1 → 0.000199958 | 0.000148333 | 0.000119498 | 16 | 0.00191197 / 16 | 0.000119498 |
| start:navigate kitchen entrance | 0.000214546 × γ^1 → 0.000203819 | 0.000150024 | 0.000120878 | 16 | 0.00193406 / 16 | 0.000120878 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000153544 | 0.000127944 | 16 | 0.00204711 / 16 | 0.000127944 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000186279 | 0.000155354 | 16 | 0.00248566 / 16 | 0.000155354 |
| start:pick_up mop1 kitchen | 0.000219491 × γ^1 → 0.000208516 | 0.000177143 | 0.000146139 | 16 | 0.00233823 / 16 | 0.000146139 |
| start:prepare_ingredients dinner kitchen | 0.000178859 × γ^1 → 0.000169916 | 0.000196144 | 0.000166776 | 16 | 0.00266842 / 16 | 0.000166776 |
| **start:tidy_room kitchen** | 0.000188466 × γ^1 → 0.000179043 | 0.00020511 | 0.000173547 | 16 | 0.00277676 / 16 | 0.000173547 |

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
