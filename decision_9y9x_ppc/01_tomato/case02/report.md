# 02. 벌통을 연 뒤

모델 시각 20초 · prefix 이벤트 2개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.422538 |
| temporal_landmark | 12600 | 7.93588e-05 | end:__calendar_600 | 0.000269596 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 580 | 0.00172117 | start:load_basket basket1 depot | 0.000509623 |
| lpg_time_threats | 0 | 1 | end:__calendar_600 | 0.234303 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12600 | 7.93588e-05 | end:__calendar_600 | 0.000348348 |
| sapa_sumduration | 675 | 0.00147929 | start:navigate depot row2 | 0.000445585 |
| variant:sapa_goal_time_sum | 26425 | 3.78415e-05 | end:__calendar_600 | 5.81288e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.505236 × γ^1 → 0.479975 | 0.503979 | 0.424083 | 26 | 9.38008 / 26 | 0.360772 |
| start:navigate depot row2 | 0.505236 × γ^1 → 0.479975 | 0.504059 | 0.427568 | 26 | 10.2937 / 26 | 0.395913 |
| start:navigate depot packing | 0.503627 × γ^1 → 0.478446 | 0.501029 | 0.415677 | 25 | 9.15738 / 25 | 0.366295 |
| start:load_basket basket1 depot | 0.505236 × γ^1 → 0.479975 | 0.504416 | 0.422559 | 25 | 8.91921 / 25 | 0.356768 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.492279 | 0.422538 | 26 | 10.986 / 26 | 0.422538 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0 × γ^1 → 0 | 0.000117668 | 9.59785e-05 | 26 | 0.00249544 / 26 | 9.59785e-05 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0.00012687 | 0.000103473 | 26 | 0.00269031 / 26 | 0.000103473 |
| start:navigate depot packing | 0 × γ^1 → 0 | 3.32751e-06 | 2.85292e-06 | 25 | 7.13231e-05 / 25 | 2.85292e-06 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| **end:__calendar_600** | 0 × γ^1 → 0 | 0.000314275 | 0.000269596 | 26 | 0.0070095 / 26 | 0.000269596 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.00172117 × γ^1 → 0.00163511 | 0.000356908 | 0.0003062 | 25 | 0.00765501 / 25 | 0.0003062 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0.000544723 | 0.000461502 | 26 | 0.0105288 / 26 | 0.000404955 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.000216119 | 0.000182066 | 25 | 0.00455164 / 25 | 0.000182066 |
| **start:load_basket basket1 depot** | 0 × γ^1 → 0 | 0.000617271 | 0.000509623 | 26 | 0.0132502 / 26 | 0.000509623 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000477249 | 0.000412318 | 26 | 0.0107203 / 26 | 0.000412318 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 1 × γ^1 → 0.95 | 0.2 | 0.171751 | 25 | 4.29376 / 25 | 0.171751 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0.307692 | 0.259031 | 26 | 5.92029 / 26 | 0.227703 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.346154 | 0.282109 | 26 | 5.78728 / 26 | 0.222588 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 0.12 | 0.102975 | 25 | 2.57438 / 25 | 0.102975 |
| **end:__calendar_600** | 0 × γ^1 → 0 | 0.269231 | 0.234303 | 26 | 6.09187 / 26 | 0.234303 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 7.93588e-05 × γ^1 → 7.53908e-05 | 0.000142304 | 0.000116721 | 26 | 0.00303473 / 26 | 0.000116721 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 2.2121e-05 | 1.84245e-05 | 26 | 0.000479036 / 26 | 1.84245e-05 |
| start:navigate depot packing | 0 × γ^1 → 0 | 2.62061e-05 | 2.13524e-05 | 25 | 0.000404804 / 25 | 1.61922e-05 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 9.70659e-06 | 8.32347e-06 | 25 | 0.000208087 / 25 | 8.32347e-06 |
| **end:__calendar_600** | 0 × γ^1 → 0 | 0.000421141 | 0.000348348 | 26 | 0.00905706 / 26 | 0.000348348 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.00147929 × γ^1 → 0.00140533 | 0.00030161 | 0.000258917 | 25 | 0.00647292 / 25 | 0.000258917 |
| **start:navigate depot row2** | 0 × γ^1 → 0 | 0.000522471 | 0.000445585 | 26 | 0.0115852 / 26 | 0.000445585 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.000182011 | 0.000156148 | 25 | 0.0039037 / 25 | 0.000156148 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 0.000573375 | 0.000454007 | 26 | 0.0104376 / 26 | 0.000401445 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000418722 | 0.000353852 | 26 | 0.00920016 / 26 | 0.000353852 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 3.71733e-05 × γ^1 → 3.53147e-05 | 9.04895e-06 | 7.96406e-06 | 25 | 0.000199101 / 25 | 7.96406e-06 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 3.61329e-05 | 2.97452e-05 | 26 | 0.000773375 / 26 | 2.97452e-05 |
| start:navigate depot packing | 0 × γ^1 → 0 | 4.56995e-06 | 3.91998e-06 | 25 | 9.79994e-05 / 25 | 3.91998e-06 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 5.41277e-05 | 4.23175e-05 | 26 | 0.00106905 / 26 | 4.11171e-05 |
| **end:__calendar_600** | 0 × γ^1 → 0 | 7.00413e-05 | 5.81288e-05 | 26 | 0.00151135 / 26 | 5.81288e-05 |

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
