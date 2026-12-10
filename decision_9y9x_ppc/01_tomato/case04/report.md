# 04. 첫 줄 급수 직후

모델 시각 115초 · prefix 이벤트 9개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.44741 |
| temporal_landmark | — | 0 | start:navigate row1 depot | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 485 | 0.00205761 | start:navigate row1 depot | 0.000719201 |
| lpg_time_threats | 0 | 1 | start:inspect_ripeness t03 row1 | 0.378352 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12505 | 7.99616e-05 | start:inspect_ripeness t03 row1 | 3.07662e-05 |
| sapa_sumduration | 605 | 0.00165017 | start:navigate row1 depot | 0.000633281 |
| variant:sapa_goal_time_sum | 25835 | 3.87057e-05 | start:navigate row1 depot | 1.4858e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.429394 | 16 | 6.04727 / 16 | 0.377954 |
| start:navigate row1 row2 | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.432097 | 16 | 6.91355 / 16 | 0.432097 |
| start:navigate row1 packing | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.43488 | 16 | 6.54656 / 16 | 0.40916 |
| start:unload_basket basket1 | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.422824 | 16 | 5.96273 / 16 | 0.372671 |
| start:inspect_ripeness t01 row1 | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.432183 | 16 | 6.91493 / 16 | 0.432183 |
| start:inspect_ripeness t02 row1 | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.432097 | 16 | 6.91355 / 16 | 0.432097 |
| start:inspect_ripeness t03 row1 | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.432183 | 16 | 6.91493 / 16 | 0.432183 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.44741 | 16 | 7.15857 / 16 | 0.44741 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0.00205761 × γ^1 → 0.00195473 | 0.000830043 | 0.000719201 | 16 | 0.0115072 / 16 | 0.000719201 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000458294 | 0.000394436 | 16 | 0.00631098 / 16 | 0.000394436 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000495733 | 0.000414201 | 16 | 0.00522531 / 16 | 0.000326582 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000459781 | 0.000371608 | 16 | 0.00594573 / 16 | 0.000371608 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0.000731675 | 0.000627563 | 16 | 0.010041 / 16 | 0.000627563 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.000473411 | 0.00041196 | 16 | 0.00659137 / 16 | 0.00041196 |
| start:inspect_ripeness t03 row1 | 0.00205761 × γ^1 → 0.00195473 | 0.00045132 | 0.000385028 | 16 | 0.00616044 / 16 | 0.000385028 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000537866 | 0.000470861 | 16 | 0.00753378 / 16 | 0.000470861 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 1 × γ^1 → 0.95 | 0.375 | 0.321946 | 16 | 5.15114 / 16 | 0.321946 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.25 | 0.217164 | 16 | 3.47462 / 16 | 0.217164 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.25 | 0.208985 | 16 | 2.52926 / 16 | 0.158079 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.25 | 0.208985 | 16 | 3.34376 / 16 | 0.208985 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0.3125 | 0.262712 | 16 | 4.20339 / 16 | 0.262712 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.25 | 0.219984 | 16 | 3.51975 / 16 | 0.219984 |
| **start:inspect_ripeness t03 row1** | 1 × γ^1 → 0.95 | 0.4375 | 0.378352 | 16 | 6.05364 / 16 | 0.378352 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.25 | 0.219984 | 16 | 3.51975 / 16 | 0.219984 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 7.99616e-05 × γ^1 → 7.59635e-05 | 2.06061e-05 | 1.74717e-05 | 16 | 0.000279547 / 16 | 1.74717e-05 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 2.02221e-05 | 1.7341e-05 | 16 | 0.000277456 / 16 | 1.7341e-05 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 2.06053e-05 | 1.72207e-05 | 16 | 0.000275531 / 16 | 1.72207e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 2.54524e-05 | 2.09484e-05 | 16 | 0.000269731 / 16 | 1.68582e-05 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 2.14356e-05 | 1.79169e-05 | 16 | 0.00028667 / 16 | 1.79169e-05 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 3.05929e-05 | 2.6244e-05 | 16 | 0.000419904 / 16 | 2.6244e-05 |
| **start:inspect_ripeness t03 row1** | 7.99616e-05 × γ^1 → 7.59635e-05 | 3.55905e-05 | 3.07662e-05 | 16 | 0.000492259 / 16 | 3.07662e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 1.62472e-05 | 1.4428e-05 | 16 | 0.000230847 / 16 | 1.4428e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0.00165017 × γ^1 → 0.00156766 | 0.000732448 | 0.000633281 | 16 | 0.0101325 / 16 | 0.000633281 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000632774 | 0.000542921 | 16 | 0.00868673 / 16 | 0.000542921 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000434355 | 0.000363014 | 16 | 0.00441828 / 16 | 0.000276143 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000424449 | 0.000346265 | 16 | 0.00554023 / 16 | 0.000346265 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0.000422737 | 0.000358015 | 16 | 0.00572824 / 16 | 0.000358015 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.000429006 | 0.000368061 | 16 | 0.00588897 / 16 | 0.000368061 |
| start:inspect_ripeness t03 row1 | 0.00165563 × γ^1 → 0.00157285 | 0.00052888 | 0.000449307 | 16 | 0.00718891 / 16 | 0.000449307 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000427352 | 0.000376043 | 16 | 0.00601668 / 16 | 0.000376043 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 3.82922e-05 × γ^1 → 3.63776e-05 | 1.71871e-05 | 1.4858e-05 | 16 | 0.000237728 / 16 | 1.4858e-05 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 9.70949e-06 | 8.32793e-06 | 16 | 0.000133247 / 16 | 8.32793e-06 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 9.87867e-06 | 8.25658e-06 | 16 | 0.000132105 / 16 | 8.25658e-06 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 1.21582e-05 | 1.00076e-05 | 16 | 0.000128922 / 16 | 8.0576e-06 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 1.02881e-05 | 8.60089e-06 | 16 | 0.000137614 / 16 | 8.60089e-06 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 1.02297e-05 | 8.76621e-06 | 16 | 0.000140259 / 16 | 8.76621e-06 |
| start:inspect_ripeness t03 row1 | 3.86354e-05 × γ^1 → 3.67036e-05 | 1.46732e-05 | 1.25914e-05 | 16 | 0.000201462 / 16 | 1.25914e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 7.83972e-06 | 6.9616e-06 | 16 | 0.000111386 / 16 | 6.9616e-06 |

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
