# 05. 첫 토마토 숙성 확인 후

모델 시각 117초 · prefix 이벤트 11개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.44741 |
| temporal_landmark | — | 0 | start:navigate row1 depot | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 483 | 0.00206612 | start:navigate row1 depot | 0.000720719 |
| lpg_time_threats | 0 | 1 | start:inspect_ripeness t03 row1 | 0.378352 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12503 | 7.99744e-05 | start:inspect_ripeness t03 row1 | 3.0769e-05 |
| sapa_sumduration | 603 | 0.00165563 | start:navigate row1 depot | 0.000635408 |
| variant:sapa_goal_time_sum | 25831 | 3.87117e-05 | start:navigate row1 depot | 1.48602e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 0.505236 × γ^1 → 0.479975 | 0.504935 | 0.43058 | 16 | 6.06624 / 16 | 0.37914 |
| start:navigate row1 row2 | 0.505236 × γ^1 → 0.479975 | 0.505035 | 0.434865 | 16 | 6.95784 / 16 | 0.434865 |
| start:navigate row1 packing | 0.505236 × γ^1 → 0.479975 | 0.505035 | 0.43344 | 16 | 6.52352 / 16 | 0.40772 |
| start:pick_tomato t01 row1 | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.433608 | 16 | 6.52621 / 16 | 0.407888 |
| start:unload_basket basket1 | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.428238 | 16 | 6.44029 / 16 | 0.402518 |
| start:inspect_ripeness t02 row1 | 0.505236 × γ^1 → 0.479975 | 0.504934 | 0.431919 | 16 | 6.9107 / 16 | 0.431919 |
| start:inspect_ripeness t03 row1 | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.432097 | 16 | 6.91355 / 16 | 0.432097 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.505136 | 0.44741 | 16 | 7.15857 / 16 | 0.44741 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:pick_tomato t01 row1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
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
| **start:navigate row1 depot** | 0.00206612 × γ^1 → 0.00196281 | 0.000831756 | 0.000720719 | 16 | 0.0115315 / 16 | 0.000720719 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000458885 | 0.000390358 | 16 | 0.00624573 / 16 | 0.000390358 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000466729 | 0.000384765 | 16 | 0.00475434 / 16 | 0.000297146 |
| start:pick_tomato t01 row1 | 0 × γ^1 → 0 | 0.000722506 | 0.000614847 | 16 | 0.00983756 / 16 | 0.000614847 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000500217 | 0.000429009 | 16 | 0.00531079 / 16 | 0.000331925 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.000474482 | 0.000412903 | 16 | 0.00660645 / 16 | 0.000412903 |
| start:inspect_ripeness t03 row1 | 0.00206612 × γ^1 → 0.00196281 | 0.000451852 | 0.000385533 | 16 | 0.00616852 / 16 | 0.000385533 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000537866 | 0.000470861 | 16 | 0.00753378 / 16 | 0.000470861 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 1 × γ^1 → 0.95 | 0.25 | 0.217454 | 16 | 2.66475 / 16 | 0.166547 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.25 | 0.217164 | 16 | 3.47462 / 16 | 0.217164 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.25 | 0.208985 | 16 | 2.52926 / 16 | 0.158079 |
| start:pick_tomato t01 row1 | 0 × γ^1 → 0 | 0.3125 | 0.26525 | 16 | 3.4295 / 16 | 0.214344 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.375 | 0.311073 | 16 | 4.16267 / 16 | 0.260167 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.375 | 0.321798 | 16 | 5.14876 / 16 | 0.321798 |
| **start:inspect_ripeness t03 row1** | 1 × γ^1 → 0.95 | 0.4375 | 0.378352 | 16 | 6.05364 / 16 | 0.378352 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.25 | 0.219984 | 16 | 3.51975 / 16 | 0.219984 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate row1 depot | 7.99744e-05 × γ^1 → 7.59757e-05 | 3.06129e-05 | 2.6264e-05 | 16 | 0.000420224 / 16 | 2.6264e-05 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 2.52329e-05 | 2.16372e-05 | 16 | 0.000346195 / 16 | 2.16372e-05 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 2.06162e-05 | 1.72378e-05 | 16 | 0.000210403 / 16 | 1.31502e-05 |
| start:pick_tomato t01 row1 | 0 × γ^1 → 0 | 2.644e-05 | 2.19729e-05 | 16 | 0.000351567 / 16 | 2.19729e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 2.58324e-05 | 2.15088e-05 | 16 | 0.000278687 / 16 | 1.74179e-05 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 2.05969e-05 | 1.76737e-05 | 16 | 0.000282779 / 16 | 1.76737e-05 |
| **start:inspect_ripeness t03 row1** | 7.99744e-05 × γ^1 → 7.59757e-05 | 3.55937e-05 | 3.0769e-05 | 16 | 0.000492304 / 16 | 3.0769e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 2.14464e-05 | 1.88568e-05 | 16 | 0.000301709 / 16 | 1.88568e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 0.00165563 × γ^1 → 0.00157285 | 0.000734909 | 0.000635408 | 16 | 0.0101665 / 16 | 0.000635408 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 0.000426343 | 0.000375032 | 16 | 0.00600051 / 16 | 0.000375032 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 0.000435871 | 0.000364281 | 16 | 0.00443379 / 16 | 0.000277112 |
| start:pick_tomato t01 row1 | 0 × γ^1 → 0 | 0.000655257 | 0.000552465 | 16 | 0.00883943 / 16 | 0.000552465 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 0.000411282 | 0.000344793 | 16 | 0.00551669 / 16 | 0.000344793 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 0.000430854 | 0.000369646 | 16 | 0.00591433 / 16 | 0.000369646 |
| start:inspect_ripeness t03 row1 | 0.00166113 × γ^1 → 0.00157807 | 0.000530676 | 0.000450832 | 16 | 0.00721331 / 16 | 0.000450832 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.000423221 | 0.000372534 | 16 | 0.00596055 / 16 | 0.000372534 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate row1 depot** | 3.83039e-05 × γ^1 → 3.63887e-05 | 1.71896e-05 | 1.48602e-05 | 16 | 0.000237763 / 16 | 1.48602e-05 |
| start:navigate row1 row2 | 0 × γ^1 → 0 | 1.21331e-05 | 1.04058e-05 | 16 | 0.000166493 / 16 | 1.04058e-05 |
| start:navigate row1 packing | 0 × γ^1 → 0 | 9.91667e-06 | 8.18494e-06 | 16 | 9.92749e-05 / 16 | 6.20468e-06 |
| start:pick_tomato t01 row1 | 0 × γ^1 → 0 | 1.25843e-05 | 1.04573e-05 | 16 | 0.000167317 / 16 | 1.04573e-05 |
| start:unload_basket basket1 | 0 × γ^1 → 0 | 1.25915e-05 | 1.04766e-05 | 16 | 0.00013642 / 16 | 8.52626e-06 |
| start:inspect_ripeness t02 row1 | 0 × γ^1 → 0 | 9.89188e-06 | 8.4911e-06 | 16 | 0.000135858 / 16 | 8.4911e-06 |
| start:inspect_ripeness t03 row1 | 3.86414e-05 × γ^1 → 3.67093e-05 | 1.46813e-05 | 1.25983e-05 | 16 | 0.000201573 / 16 | 1.25983e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 1.02789e-05 | 9.0377e-06 | 16 | 0.000144603 / 16 | 9.0377e-06 |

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
