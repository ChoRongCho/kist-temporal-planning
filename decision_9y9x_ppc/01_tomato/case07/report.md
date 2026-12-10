# 07. 두 번째 토마토 재배 줄에 도착

모델 시각 221초 · prefix 이벤트 29개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.449884 |
| temporal_landmark | — | 0 | start:navigate row2 depot | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 379 | 0.00263158 | start:navigate row2 packing | 0.00113975 |
| lpg_time_threats | 0 | 1 | end:__calendar_600 | 0.535483 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12399 | 8.06452e-05 | start:navigate row2 depot | 4.27286e-05 |
| sapa_sumduration | 509 | 0.00196078 | end:__calendar_600 | 0.0010355 |
| variant:sapa_goal_time_sum | 25598 | 3.9064e-05 | start:navigate row2 depot | 2.04904e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row2 depot | 0.505236 × γ^1 → 0.479975 | 0.505022 | 0.434902 | 15 | 6.52352 / 15 | 0.434902 |
| start:navigate row2 row1 | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.432041 | 14 | 5.63706 / 14 | 0.402647 |
| start:navigate row2 packing | 0.505236 × γ^1 → 0.479975 | 0.504891 | 0.434926 | 14 | 6.08896 / 14 | 0.434926 |
| start:unload_basket basket1 | 0.505236 × γ^1 → 0.479975 | 0.505121 | 0.427538 | 14 | 5.57401 / 14 | 0.398144 |
| start:press_water_switch stem2 row2 | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.427636 | 14 | 5.98691 / 14 | 0.427636 |
| start:inspect_ripeness t04 row2 | 0.505236 × γ^1 → 0.479975 | 0.505121 | 0.43349 | 14 | 6.06886 / 14 | 0.43349 |
| start:inspect_ripeness t05 row2 | 0.505236 × γ^1 → 0.479975 | 0.505006 | 0.433386 | 14 | 6.06741 / 14 | 0.433386 |
| start:inspect_ripeness t06 row2 | 0.505236 × γ^1 → 0.479975 | 0.505006 | 0.433401 | 14 | 6.06762 / 14 | 0.433401 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.505129 | 0.449884 | 15 | 6.74826 / 15 | 0.449884 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row2 depot** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:navigate row2 row1 | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:navigate row2 packing | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:press_water_switch stem2 row2 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:inspect_ripeness t04 row2 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:inspect_ripeness t05 row2 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:inspect_ripeness t06 row2 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row2 depot | 0.00263158 × γ^1 → 0.0025 | 0.000836266 | 0.000723864 | 14 | 0.0101341 / 14 | 0.000723864 |
| start:navigate row2 row1 | 0 × γ^1 → 0 | 0.000648296 | 0.000550562 | 14 | 0.00770787 / 14 | 0.000550562 |
| **start:navigate row2 packing** | 0 × γ^1 → 0 | 0.0013249 | 0.00113975 | 15 | 0.0170962 / 15 | 0.00113975 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000695845 | 0.000595268 | 14 | 0.00833376 / 14 | 0.000595268 |
| start:press_water_switch stem2 row2 | 0 × γ^1 → 0 | 0.00101808 | 0.000865038 | 14 | 0.0121105 / 14 | 0.000865038 |
| start:inspect_ripeness t04 row2 | 0 × γ^1 → 0 | 0.00127919 | 0.00109513 | 15 | 0.0164269 / 15 | 0.00109513 |
| start:inspect_ripeness t05 row2 | 0.00263158 × γ^1 → 0.0025 | 0.000622816 | 0.000554654 | 14 | 0.00776516 / 14 | 0.000554654 |
| start:inspect_ripeness t06 row2 | 0 × γ^1 → 0 | 0.000689834 | 0.000586176 | 14 | 0.00820647 / 14 | 0.000586176 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000983526 | 0.000870989 | 14 | 0.0121938 / 14 | 0.000870989 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row2 depot | 1 × γ^1 → 0.95 | 0.6 | 0.515035 | 15 | 6.91101 / 15 | 0.460734 |
| start:navigate row2 row1 | 0 × γ^1 → 0 | 0.5 | 0.422563 | 14 | 5.91589 / 14 | 0.422563 |
| start:navigate row2 packing | 0 × γ^1 → 0 | 0.285714 | 0.245125 | 14 | 3.43176 / 14 | 0.245125 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.5 | 0.410783 | 14 | 4.93645 / 14 | 0.352604 |
| start:press_water_switch stem2 row2 | 0 × γ^1 → 0 | 0.357143 | 0.300396 | 14 | 4.20554 / 14 | 0.300396 |
| start:inspect_ripeness t04 row2 | 0 × γ^1 → 0 | 0.285714 | 0.245287 | 14 | 3.43401 / 14 | 0.245287 |
| start:inspect_ripeness t05 row2 | 1 × γ^1 → 0.95 | 0.428571 | 0.374224 | 14 | 5.23913 / 14 | 0.374224 |
| start:inspect_ripeness t06 row2 | 0 × γ^1 → 0 | 0.285714 | 0.241902 | 14 | 3.38663 / 14 | 0.241902 |
| **end:__calendar_600** | 0 × γ^1 → 0 | 0.6 | 0.535483 | 15 | 8.03225 / 15 | 0.535483 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row2 depot** | 8.06452e-05 × γ^1 → 7.66129e-05 | 5.0107e-05 | 4.27286e-05 | 15 | 0.000640929 / 15 | 4.27286e-05 |
| start:navigate row2 row1 | 0 × γ^1 → 0 | 3.5142e-05 | 2.98809e-05 | 14 | 0.000418332 / 14 | 2.98809e-05 |
| start:navigate row2 packing | 0 × γ^1 → 0 | 4.10839e-05 | 3.49754e-05 | 14 | 0.000489655 / 14 | 3.49754e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 3.1016e-05 | 2.52457e-05 | 14 | 0.000287435 / 14 | 2.05311e-05 |
| start:press_water_switch stem2 row2 | 0 × γ^1 → 0 | 2.3414e-05 | 2.0863e-05 | 14 | 0.000292082 / 14 | 2.0863e-05 |
| start:inspect_ripeness t04 row2 | 0 × γ^1 → 0 | 2.34066e-05 | 2.05963e-05 | 14 | 0.000288348 / 14 | 2.05963e-05 |
| start:inspect_ripeness t05 row2 | 8.06452e-05 × γ^1 → 7.66129e-05 | 4.90686e-05 | 4.20976e-05 | 15 | 0.000631464 / 15 | 4.20976e-05 |
| start:inspect_ripeness t06 row2 | 0 × γ^1 → 0 | 2.32259e-05 | 1.96586e-05 | 14 | 0.00027522 / 14 | 1.96586e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 3.63941e-05 | 3.22759e-05 | 14 | 0.000451863 / 14 | 3.22759e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row2 depot | 0.00196078 × γ^1 → 0.00186275 | 0.00115815 | 0.000994422 | 15 | 0.0149163 / 15 | 0.000994422 |
| start:navigate row2 row1 | 0 × γ^1 → 0 | 0.000568978 | 0.000494147 | 14 | 0.00691806 / 14 | 0.000494147 |
| start:navigate row2 packing | 0 × γ^1 → 0 | 0.000571186 | 0.000490318 | 14 | 0.00686445 / 14 | 0.000490318 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000954502 | 0.000784036 | 14 | 0.00954755 / 14 | 0.000681968 |
| start:press_water_switch stem2 row2 | 0 × γ^1 → 0 | 0.000693878 | 0.000590293 | 14 | 0.00826411 / 14 | 0.000590293 |
| start:inspect_ripeness t04 row2 | 0 × γ^1 → 0 | 0.000964636 | 0.000815753 | 14 | 0.0114205 / 14 | 0.000815753 |
| start:inspect_ripeness t05 row2 | 0.0017762 × γ^1 → 0.00168739 | 0.000843011 | 0.000735244 | 14 | 0.0102934 / 14 | 0.000735244 |
| start:inspect_ripeness t06 row2 | 0 × γ^1 → 0 | 0.000563577 | 0.000477192 | 14 | 0.00668069 / 14 | 0.000477192 |
| **end:__calendar_600** | 0 × γ^1 → 0 | 0.00116007 | 0.0010355 | 15 | 0.0155325 / 15 | 0.0010355 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row2 depot** | 3.86085e-05 × γ^1 → 3.66781e-05 | 2.38985e-05 | 2.04904e-05 | 15 | 0.000307355 / 15 | 2.04904e-05 |
| start:navigate row2 row1 | 0 × γ^1 → 0 | 1.6871e-05 | 1.43475e-05 | 14 | 0.000200866 / 14 | 1.43475e-05 |
| start:navigate row2 packing | 0 × γ^1 → 0 | 1.97412e-05 | 1.68082e-05 | 14 | 0.000235315 / 14 | 1.68082e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 1.48095e-05 | 1.20551e-05 | 14 | 0.000137316 / 14 | 9.80827e-06 |
| start:press_water_switch stem2 row2 | 0 × γ^1 → 0 | 1.12915e-05 | 9.81763e-06 | 14 | 0.000137447 / 14 | 9.81763e-06 |
| start:inspect_ripeness t04 row2 | 0 × γ^1 → 0 | 2.35717e-05 | 2.02206e-05 | 15 | 0.000303309 / 15 | 2.02206e-05 |
| start:inspect_ripeness t05 row2 | 3.89772e-05 × γ^1 → 3.70284e-05 | 1.12433e-05 | 9.90623e-06 | 14 | 0.000138687 / 14 | 9.90623e-06 |
| start:inspect_ripeness t06 row2 | 0 × γ^1 → 0 | 1.11288e-05 | 9.42008e-06 | 14 | 0.000131881 / 14 | 9.42008e-06 |
| end:__calendar_600 | 0 × γ^1 → 0 | 1.78693e-05 | 1.58368e-05 | 14 | 0.000221715 / 14 | 1.58368e-05 |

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
