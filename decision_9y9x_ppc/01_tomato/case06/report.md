# 06. 첫 토마토를 바구니에 담은 뒤

모델 시각 142초 · prefix 이벤트 15개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.443822 |
| temporal_landmark | — | 0 | start:navigate row1 depot | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 458 | 0.00217865 | start:navigate row1 packing | 0.000726263 |
| lpg_time_threats | 0 | 1 | end:__calendar_600 | 0.373 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12478 | 8.01346e-05 | start:navigate row1 depot | 2.91578e-05 |
| sapa_sumduration | 568 | 0.00175747 | end:__calendar_600 | 0.000664503 |
| variant:sapa_goal_time_sum | 25781 | 3.87868e-05 | start:navigate row1 row2 | 1.40516e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.505236 × γ^1 → 0.479975 | 0.504968 | 0.428446 | 18 | 6.47747 / 18 | 0.359859 |
| start:navigate row1 row2 | 0.505236 × γ^1 → 0.479975 | 0.505067 | 0.432319 | 19 | 8.21405 / 19 | 0.432319 |
| start:navigate row1 packing | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.433624 | 18 | 7.39371 / 18 | 0.410762 |
| start:unload_basket basket1 | 0.505236 × γ^1 → 0.479975 | 0.504968 | 0.420279 | 18 | 6.74199 / 18 | 0.374555 |
| start:inspect_ripeness t02 row1 | 0.505236 × γ^1 → 0.479975 | 0.504967 | 0.42966 | 18 | 7.32368 / 18 | 0.406871 |
| start:inspect_ripeness t03 row1 | 0.505236 × γ^1 → 0.479975 | 0.505147 | 0.429814 | 18 | 7.32514 / 18 | 0.406952 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.504982 | 0.443822 | 19 | 8.43261 / 19 | 0.443822 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.00217865 × γ^1 → 0.00206972 | 0.000568294 | 0.000486359 | 18 | 0.00875447 / 18 | 0.000486359 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000607653 | 0.000525302 | 18 | 0.00945543 / 18 | 0.000525302 |
| **start:navigate row1 packing** | 0 × γ^1 → 0 | 0.000847435 | 0.000726263 | 19 | 0.013799 / 19 | 0.000726263 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000669344 | 0.000533502 | 18 | 0.00960304 / 18 | 0.000533502 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.000677504 | 0.000581091 | 18 | 0.0104596 / 18 | 0.000581091 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0.000529993 | 0.000446205 | 18 | 0.00803168 / 18 | 0.000446205 |
| end:__calendar_600 | 0.00172117 × γ^1 → 0.00163511 | 0.000724703 | 0.000637909 | 19 | 0.0121203 / 19 | 0.000637909 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 1 × γ^1 → 0.95 | 0.277778 | 0.245938 | 18 | 4.42688 / 18 | 0.245938 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.421053 | 0.358981 | 19 | 6.82064 / 19 | 0.358981 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.333333 | 0.27651 | 18 | 4.16267 / 18 | 0.231259 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.388889 | 0.309965 | 18 | 5.57937 / 18 | 0.309965 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.333333 | 0.285917 | 18 | 5.14651 / 18 | 0.285917 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0.277778 | 0.233397 | 18 | 4.20114 / 18 | 0.233397 |
| **end:__calendar_600** | 1 × γ^1 → 0.95 | 0.421053 | 0.373 | 19 | 7.087 / 19 | 0.373 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 8.01346e-05 × γ^1 → 7.61279e-05 | 3.44182e-05 | 2.91578e-05 | 19 | 0.000553998 / 19 | 2.91578e-05 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 2.79755e-05 | 2.35754e-05 | 18 | 0.000424357 / 18 | 2.35754e-05 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 3.56538e-05 | 2.95808e-05 | 19 | 0.000496502 / 19 | 2.61317e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 3.33388e-05 | 2.71473e-05 | 18 | 0.000488652 / 18 | 2.71473e-05 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 2.35065e-05 | 1.99418e-05 | 18 | 0.000358953 / 18 | 1.99418e-05 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 2.73914e-05 | 2.28904e-05 | 18 | 0.000412027 / 18 | 2.28904e-05 |
| end:__calendar_600 | 8.31878e-05 × γ^1 → 7.90284e-05 | 2.42546e-05 | 2.14319e-05 | 18 | 0.000385774 / 18 | 2.14319e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.00175747 × γ^1 → 0.0016696 | 0.000594556 | 0.000510505 | 18 | 0.00918908 / 18 | 0.000510505 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000499086 | 0.00042379 | 18 | 0.00762822 / 18 | 0.00042379 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000757453 | 0.000628763 | 19 | 0.0104894 / 19 | 0.000552075 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000495183 | 0.000412738 | 18 | 0.00742928 / 18 | 0.000412738 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.000601204 | 0.000507013 | 18 | 0.00912623 / 18 | 0.000507013 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 0.000498703 | 0.000414749 | 18 | 0.00746547 / 18 | 0.000414749 |
| **end:__calendar_600** | 0.00175747 × γ^1 → 0.0016696 | 0.000750253 | 0.000664503 | 19 | 0.0126256 / 19 | 0.000664503 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 3.83774e-05 × γ^1 → 3.64585e-05 | 1.29718e-05 | 1.12248e-05 | 18 | 0.000202046 / 18 | 1.12248e-05 |
| **start:navigate row1 row2** | 0 × γ^1 → 0 | 1.64878e-05 | 1.40516e-05 | 19 | 0.000266981 / 19 | 1.40516e-05 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 1.66202e-05 | 1.39856e-05 | 19 | 0.000265727 / 19 | 1.39856e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 1.3743e-05 | 1.11919e-05 | 18 | 0.000201454 / 18 | 1.11919e-05 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 1.12982e-05 | 9.58616e-06 | 18 | 0.000172551 / 18 | 9.58616e-06 |
| start:inspect_ripeness t03 row1 | 0 × γ^1 → 0 | 1.31618e-05 | 1.09996e-05 | 18 | 0.000197992 / 18 | 1.09996e-05 |
| end:__calendar_600 | 4.01752e-05 × γ^1 → 3.81664e-05 | 1.16123e-05 | 1.02619e-05 | 18 | 0.000184714 / 18 | 1.02619e-05 |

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
