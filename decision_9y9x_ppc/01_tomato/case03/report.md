# 03. 첫 번째 토마토 재배 줄에 도착

모델 시각 105초 · prefix 이벤트 6개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.448935 |
| temporal_landmark | — | 0 | start:navigate row1 depot | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 495 | 0.00201613 | start:navigate row1 row2 | 0.000659462 |
| lpg_time_threats | 0 | 1 | start:press_water_switch stem1 row1 | 0.337821 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12515 | 7.98977e-05 | start:navigate row1 packing | 0.000263208 |
| sapa_sumduration | 615 | 0.00162338 | start:inspect_ripeness t01 row1 | 0.000564733 |
| variant:sapa_goal_time_sum | 25865 | 3.86608e-05 | start:navigate row1 packing | 6.80587e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.505236 × γ^1 → 0.479975 | 0.504083 | 0.432698 | 15 | 6.49047 / 15 | 0.432698 |
| start:navigate row1 row2 | 0.502002 × γ^1 → 0.476901 | 0.50489 | 0.434904 | 14 | 6.08865 / 14 | 0.434904 |
| start:navigate row1 packing | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.435217 | 14 | 6.09304 / 14 | 0.435217 |
| start:unload_basket basket1 | 0.505236 × γ^1 → 0.479975 | 0.502233 | 0.425241 | 14 | 5.54185 / 14 | 0.395847 |
| start:press_water_switch stem1 row1 | 0.505236 × γ^1 → 0.479975 | 0.505006 | 0.421247 | 14 | 5.89745 / 14 | 0.421247 |
| start:inspect_ripeness t01 row1 | 0.503627 × γ^1 → 0.478446 | 0.50466 | 0.433079 | 14 | 6.0631 / 14 | 0.433079 |
| start:inspect_ripeness t02 row1 | 0.505236 × γ^1 → 0.479975 | 0.505121 | 0.43349 | 14 | 6.06886 / 14 | 0.43349 |
| start:inspect_ripeness t03 row1 | 0.505236 × γ^1 → 0.479975 | 0.505006 | 0.433391 | 14 | 6.06748 / 14 | 0.433391 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.504083 | 0.448935 | 15 | 6.73403 / 15 | 0.448935 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:press_water_switch stem1 row1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.00201613 × γ^1 → 0.00191532 | 0.000295662 | 0.000266832 | 14 | 0.00373565 / 14 | 0.000266832 |
| **start:navigate row1 row2** | 0 × γ^1 → 0 | 0.000768863 | 0.000659462 | 15 | 0.00989194 / 15 | 0.000659462 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000549188 | 0.000465589 | 14 | 0.00651825 / 14 | 0.000465589 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000440048 | 0.000366903 | 14 | 0.00380483 / 14 | 0.000271773 |
| start:press_water_switch stem1 row1 | 0 × γ^1 → 0 | 0.000539826 | 0.000447618 | 14 | 0.00626665 / 14 | 0.000447618 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0.000289184 | 0.00024794 | 14 | 0.00347115 / 14 | 0.00024794 |
| start:inspect_ripeness t02 row1 | 0.00201613 × γ^1 → 0.00191532 | 0.000633804 | 0.000556116 | 15 | 0.00834174 / 15 | 0.000556116 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0.000433777 | 0.000371909 | 14 | 0.00520673 / 14 | 0.000371909 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000502819 | 0.000442449 | 14 | 0.00619429 / 14 | 0.000442449 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 1 × γ^1 → 0.95 | 0.142857 | 0.129098 | 14 | 1.80737 / 14 | 0.129098 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.285714 | 0.248187 | 14 | 3.47462 / 14 | 0.248187 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.4 | 0.334376 | 15 | 5.01564 / 15 | 0.334376 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.214286 | 0.183884 | 14 | 1.75987 / 14 | 0.125705 |
| **start:press_water_switch stem1 row1** | 0 × γ^1 → 0 | 0.4 | 0.337821 | 15 | 5.06731 / 15 | 0.337821 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 0.285714 | 0.241902 | 14 | 3.38663 / 14 | 0.241902 |
| start:inspect_ripeness t02 row1 | 1 × γ^1 → 0.95 | 0.142857 | 0.132321 | 14 | 1.8525 / 14 | 0.132321 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0.214286 | 0.183723 | 14 | 2.57212 / 14 | 0.183723 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.285714 | 0.257857 | 14 | 3.61 / 14 | 0.257857 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 7.98977e-05 × γ^1 → 7.59028e-05 | 1.14254e-05 | 1.03244e-05 | 14 | 0.000144542 / 14 | 1.03244e-05 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 2.30972e-05 | 2.00711e-05 | 14 | 0.000280995 / 14 | 2.00711e-05 |
| **start:navigate row1 packing** | 0 × γ^1 → 0 | 0.000322297 | 0.000263208 | 15 | 0.00394813 / 15 | 0.000263208 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 1.73971e-05 | 1.49282e-05 | 14 | 0.000143604 / 14 | 1.02574e-05 |
| start:press_water_switch stem1 row1 | 0 × γ^1 → 0 | 2.33071e-05 | 1.94991e-05 | 14 | 0.000272987 / 14 | 1.94991e-05 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 3.26197e-05 | 2.7254e-05 | 15 | 0.000408811 / 15 | 2.7254e-05 |
| start:inspect_ripeness t02 row1 | 7.98977e-05 × γ^1 → 7.59028e-05 | 1.1649e-05 | 1.07843e-05 | 14 | 0.00015098 / 14 | 1.07843e-05 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 1.71237e-05 | 1.46814e-05 | 14 | 0.00020554 / 14 | 1.46814e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 2.37679e-05 | 2.14506e-05 | 14 | 0.000300308 / 14 | 2.14506e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.00162338 × γ^1 → 0.00154221 | 0.000233824 | 0.000216534 | 14 | 0.00303148 / 14 | 0.000216534 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000473518 | 0.000400939 | 14 | 0.00561315 / 14 | 0.000400939 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000477892 | 0.00040468 | 14 | 0.00566552 / 14 | 0.00040468 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000346601 | 0.000288054 | 14 | 0.00279113 / 14 | 0.000199366 |
| start:press_water_switch stem1 row1 | 0 × γ^1 → 0 | 0.000676867 | 0.000552057 | 15 | 0.00828086 / 15 | 0.000552057 |
| **start:inspect_ripeness t01 row1** | 0 × γ^1 → 0 | 0.000675466 | 0.000564733 | 15 | 0.00847099 / 15 | 0.000564733 |
| start:inspect_ripeness t02 row1 | 0.00162866 × γ^1 → 0.00154723 | 0.000232666 | 0.000210258 | 14 | 0.00294361 / 14 | 0.000210258 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0.00023953 | 0.000205367 | 14 | 0.00287514 / 14 | 0.000205367 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.00047979 | 0.00043301 | 14 | 0.00606215 / 14 | 0.00043301 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 3.81752e-05 × γ^1 → 3.62665e-05 | 5.59796e-06 | 5.18168e-06 | 14 | 7.25435e-05 / 14 | 5.18168e-06 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 1.10368e-05 | 9.59149e-06 | 14 | 0.000134281 / 14 | 9.59149e-06 |
| **start:navigate row1 packing** | 0 × γ^1 → 0 | 8.31497e-05 | 6.80587e-05 | 15 | 0.00102088 / 15 | 6.80587e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 8.34617e-06 | 6.92558e-06 | 14 | 6.61069e-05 / 14 | 4.72192e-06 |
| start:press_water_switch stem1 row1 | 0 × γ^1 → 0 | 1.56759e-05 | 1.28936e-05 | 15 | 0.000193404 / 15 | 1.28936e-05 |
| start:inspect_ripeness t01 row1 | 0 × γ^1 → 0 | 1.1e-05 | 9.30977e-06 | 14 | 0.000130337 / 14 | 9.30977e-06 |
| start:inspect_ripeness t02 row1 | 3.85877e-05 × γ^1 → 3.66583e-05 | 5.4839e-06 | 4.95706e-06 | 14 | 6.93988e-05 / 14 | 4.95706e-06 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 8.16723e-06 | 7.00238e-06 | 14 | 9.80333e-05 / 14 | 7.00238e-06 |
| end:__calendar_600 | 0 × γ^1 → 0 | 1.13292e-05 | 1.02246e-05 | 14 | 0.000143145 / 14 | 1.02246e-05 |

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
