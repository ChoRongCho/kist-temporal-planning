# 01. 초기 상태

모델 시각 0초 · prefix 이벤트 0개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 375 s | 0.94326 | start:navigate depot row1 | 0.425075 |
| temporal_landmark | 12620 | 7.9233e-05 | start:open_hive hive1 depot | 1.0431e-05 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 580 | 0.00172117 | start:load_basket basket1 depot | 0.000507518 |
| lpg_time_threats | 0 | 1 | start:load_basket basket1 depot | 0.275761 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12620 | 7.9233e-05 | start:load_basket basket1 depot | 2.1879e-05 |
| sapa_sumduration | 695 | 0.00143678 | start:navigate depot row1 | 0.000376467 |
| variant:sapa_goal_time_sum | 13865 | 7.21189e-05 | start:navigate depot packing | 1.78174e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate depot row1** | 0.505236 × γ^1 → 0.479975 | 0.504926 | 0.425075 | 26 | 11.0519 / 26 | 0.425075 |
| start:navigate depot row2 | 0.503627 × γ^1 → 0.478446 | 0.505113 | 0.418674 | 26 | 10.8855 / 26 | 0.418674 |
| start:navigate depot packing | 0.505236 × γ^1 → 0.479975 | 0.505108 | 0.413078 | 25 | 10.327 / 25 | 0.413078 |
| start:load_basket basket1 depot | 0.505236 × γ^1 → 0.479975 | 0.505043 | 0.415484 | 25 | 10.3871 / 25 | 0.415484 |
| start:open_hive hive1 depot | 0.505236 × γ^1 → 0.479975 | 0.505113 | 0.419308 | 26 | 10.902 / 26 | 0.419308 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 7.9233e-05 × γ^1 → 7.52714e-05 | 6.1009e-06 | 5.65081e-06 | 26 | 0.000146921 / 26 | 5.65081e-06 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 6.10694e-06 | 5.51152e-06 | 26 | 0.000143299 / 26 | 5.51152e-06 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| **start:open_hive hive1 depot** | 0 × γ^1 → 0 | 1.27981e-05 | 1.0431e-05 | 26 | 0.000271206 / 26 | 1.0431e-05 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.00188324 × γ^1 → 0.00178908 | 0.000313155 | 0.000265128 | 25 | 0.00662821 / 25 | 0.000265128 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0.000603179 | 0.000503918 | 26 | 0.0131019 / 26 | 0.000503918 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.000536399 | 0.00044001 | 26 | 0.0114403 / 26 | 0.00044001 |
| **start:load_basket basket1 depot** | 0 × γ^1 → 0 | 0.000643691 | 0.000507518 | 26 | 0.0131955 / 26 | 0.000507518 |
| start:open_hive hive1 depot | 0 × γ^1 → 0 | 0.0002239 | 0.000188675 | 25 | 0.00471688 / 25 | 0.000188675 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 1 × γ^1 → 0.95 | 0.16 | 0.134197 | 25 | 3.35494 / 25 | 0.134197 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0.230769 | 0.19143 | 26 | 4.97717 / 26 | 0.19143 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.307692 | 0.250865 | 26 | 6.52248 / 26 | 0.250865 |
| **start:load_basket basket1 depot** | 0 × γ^1 → 0 | 0.346154 | 0.275761 | 26 | 7.1698 / 26 | 0.275761 |
| start:open_hive hive1 depot | 0 × γ^1 → 0 | 0.12 | 0.10117 | 25 | 2.52926 / 25 | 0.10117 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 7.9233e-05 × γ^1 → 7.52714e-05 | 1.2703e-05 | 1.06533e-05 | 25 | 0.000266332 / 25 | 1.06533e-05 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 2.44307e-05 | 1.99254e-05 | 26 | 0.000518061 / 26 | 1.99254e-05 |
| start:navigate depot packing | 0 × γ^1 → 0 | 1.83391e-05 | 1.52054e-05 | 26 | 0.00039534 / 26 | 1.52054e-05 |
| **start:load_basket basket1 depot** | 0 × γ^1 → 0 | 2.7614e-05 | 2.1879e-05 | 26 | 0.000568855 / 26 | 2.1879e-05 |
| start:open_hive hive1 depot | 0 × γ^1 → 0 | 9.53824e-06 | 8.04112e-06 | 25 | 0.000201028 / 25 | 8.04112e-06 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate depot row1** | 0.00143678 × γ^1 → 0.00136494 | 0.000452587 | 0.000376467 | 26 | 0.00978813 / 26 | 0.000376467 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0.000449601 | 0.000376143 | 26 | 0.00977971 / 26 | 0.000376143 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.000117481 | 0.000100725 | 25 | 0.00251812 / 25 | 0.000100725 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 0.000267387 | 0.00021515 | 25 | 0.00537874 / 25 | 0.00021515 |
| start:open_hive hive1 depot | 0 × γ^1 → 0 | 0.000411085 | 0.000342439 | 26 | 0.0089034 / 26 | 0.000342439 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 6.94879e-05 × γ^1 → 6.60135e-05 | 1.12665e-05 | 9.5616e-06 | 25 | 0.00023904 / 25 | 9.5616e-06 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 1.63749e-05 | 1.41771e-05 | 26 | 0.000368603 / 26 | 1.41771e-05 |
| **start:navigate depot packing** | 0 × γ^1 → 0 | 2.17195e-05 | 1.78174e-05 | 26 | 0.000463253 / 26 | 1.78174e-05 |
| start:load_basket basket1 depot | 0 × γ^1 → 0 | 2.11488e-05 | 1.67226e-05 | 26 | 0.000434789 / 26 | 1.67226e-05 |
| start:open_hive hive1 depot | 0 × γ^1 → 0 | 5.81026e-06 | 4.91556e-06 | 25 | 0.000122889 / 25 | 4.91556e-06 |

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
