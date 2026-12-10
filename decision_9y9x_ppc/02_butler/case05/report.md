# 05. 세탁기 가동 중

모델 시각 4330초 · prefix 이벤트 38개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | end:washing_cycle laundry1 | 0.444616 |
| temporal_landmark | — | 0 | start:navigate laundry_room kitchen | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:navigate laundry_room kitchen | 0.000198523 |
| lpg_time_threats | 0 | 1 | start:navigate laundry_room kitchen | 0.385334 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 26130 | 3.82687e-05 | end:washing_cycle laundry1 | 2.2535e-05 |
| sapa_sumduration | 6990 | 0.000143041 | start:navigate laundry_room kitchen | 5.56399e-05 |
| variant:sapa_goal_time_sum | 70920 | 1.41002e-05 | end:washing_cycle laundry1 | 8.25627e-06 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate laundry_room kitchen | 0.533691 × γ^1 → 0.507006 | 0.536604 | 0.441269 | 43 | 16.3533 / 43 | 0.38031 |
| start:pick_up laundry_basket1 laundry_room | 0.536903 × γ^1 → 0.510058 | 0.536673 | 0.430552 | 42 | 15.5468 / 42 | 0.370162 |
| **end:washing_cycle laundry1** | 0.536903 × γ^1 → 0.510058 | 0.536822 | 0.444616 | 43 | 19.1185 / 43 | 0.444616 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate laundry_room kitchen** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start:pick_up laundry_basket1 laundry_room | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| end:washing_cycle laundry1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate laundry_room kitchen** | 0.000515198 × γ^1 → 0.000489438 | 0.000275571 | 0.0002278 | 43 | 0.0085365 / 43 | 0.000198523 |
| start:pick_up laundry_basket1 laundry_room | 0.000515198 × γ^1 → 0.000489438 | 0.000208533 | 0.000168224 | 42 | 0.00542884 / 42 | 0.000129258 |
| end:washing_cycle laundry1 | 0.000515198 × γ^1 → 0.000489438 | 0.000203683 | 0.0001712 | 43 | 0.00736159 / 43 | 0.0001712 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate laundry_room kitchen** | 1 × γ^1 → 0.95 | 0.534884 | 0.44216 | 43 | 16.5693 / 43 | 0.385334 |
| start:pick_up laundry_basket1 laundry_room | 1 × γ^1 → 0.95 | 0.404762 | 0.326523 | 42 | 10.5374 / 42 | 0.25089 |
| end:washing_cycle laundry1 | 1 × γ^1 → 0.95 | 0.395349 | 0.332299 | 43 | 14.2888 / 43 | 0.332299 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate laundry_room kitchen | 3.82687e-05 × γ^1 → 3.63553e-05 | 1.9529e-05 | 1.60462e-05 | 43 | 0.000564961 / 43 | 1.31386e-05 |
| start:pick_up laundry_basket1 laundry_room | 3.82687e-05 × γ^1 → 3.63553e-05 | 1.70047e-05 | 1.32689e-05 | 42 | 0.000496383 / 42 | 1.18186e-05 |
| **end:washing_cycle laundry1** | 4.10998e-05 × γ^1 → 3.90448e-05 | 2.74114e-05 | 2.2535e-05 | 43 | 0.000969006 / 43 | 2.2535e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate laundry_room kitchen** | 0.000143041 × γ^1 → 0.000135889 | 8.01352e-05 | 6.64778e-05 | 43 | 0.00239251 / 43 | 5.56399e-05 |
| start:pick_up laundry_basket1 laundry_room | 0.000143041 × γ^1 → 0.000135889 | 5.78782e-05 | 4.66918e-05 | 42 | 0.00150693 / 42 | 3.58792e-05 |
| end:washing_cycle laundry1 | 0.000143041 × γ^1 → 0.000135889 | 5.70766e-05 | 4.79915e-05 | 43 | 0.00206363 / 43 | 4.79915e-05 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate laundry_room kitchen | 1.40922e-05 × γ^1 → 1.33876e-05 | 7.56856e-06 | 6.21171e-06 | 43 | 0.000220808 / 43 | 5.13507e-06 |
| start:pick_up laundry_basket1 laundry_room | 1.40794e-05 × γ^1 → 1.33754e-05 | 6.51623e-06 | 5.09995e-06 | 42 | 0.000191699 / 42 | 4.56425e-06 |
| **end:washing_cycle laundry1** | 1.71465e-05 × γ^1 → 1.62892e-05 | 1.00283e-05 | 8.25627e-06 | 43 | 0.000355019 / 43 | 8.25627e-06 |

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
