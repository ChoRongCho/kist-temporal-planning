# 05. 진을 셰이커에 부은 뒤

모델 시각 9초 · prefix 이벤트 8개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp right glass1 | 0 |
| optic | — | 0 | start:grasp right glass1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:close-lid right shaker1 | 0.556068 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 18 | 0.0526316 | start:place-on-rinser left jigger1 rinser1 | 0.029636 |
| sapa_sumduration | 26 | 0.037037 | start:place-on-rinser left jigger1 rinser1 | 0.020177 |
| variant:sapa_goal_time_sum | 34 | 0.0285714 | start:place-on-rinser left jigger1 rinser1 | 0.0162156 |
| variant:optic_length_control | — | 0 | start:grasp right glass1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:grasp right glass1 | 0 |
| variant:optic_length_x_til_relaxed | — | — | response_timeout | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.428571 | 0.372072 | 21 | 7.81351 / 21 | 0.372072 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.636364 | 0.552069 | 22 | 12.1455 / 22 | 0.552069 |
| start:leave left jigger1 | 1 × γ^1 → 0.95 | 0.571429 | 0.502935 | 21 | 10.5616 / 21 | 0.502935 |
| **start:close-lid right shaker1** | 1 × γ^1 → 0.95 | 0.636364 | 0.556068 | 22 | 12.2335 / 22 | 0.556068 |
| start:place-on-rinser left jigger1 rinser1 | 1 × γ^1 → 0.95 | 0.571429 | 0.502935 | 21 | 10.5616 / 21 | 0.502935 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.0526316 × γ^1 → 0.05 | 0.0308452 | 0.026689 | 22 | 0.587158 / 22 | 0.026689 |
| start:grasp right shaker1 | 0.0526316 × γ^1 → 0.05 | 0.0291086 | 0.0253232 | 21 | 0.531788 / 21 | 0.0253232 |
| start:leave left jigger1 | 0.047619 × γ^1 → 0.0452381 | 0.0277298 | 0.0243853 | 21 | 0.51209 / 21 | 0.0243853 |
| start:close-lid right shaker1 | 0.0526316 × γ^1 → 0.05 | 0.0246414 | 0.0216876 | 21 | 0.45544 / 21 | 0.0216876 |
| **start:place-on-rinser left jigger1 rinser1** | 0.0526316 × γ^1 → 0.05 | 0.033915 | 0.029636 | 22 | 0.651993 / 22 | 0.029636 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.037037 × γ^1 → 0.0351852 | 0.0177548 | 0.0154654 | 21 | 0.324774 / 21 | 0.0154654 |
| start:grasp right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0210331 | 0.0182772 | 22 | 0.402098 / 22 | 0.0182772 |
| start:leave left jigger1 | 0.04 × γ^1 → 0.038 | 0.0204367 | 0.0180259 | 21 | 0.378544 / 21 | 0.0180259 |
| start:close-lid right shaker1 | 0.0322581 × γ^1 → 0.0306452 | 0.0217105 | 0.0190215 | 21 | 0.399452 / 21 | 0.0190215 |
| **start:place-on-rinser left jigger1 rinser1** | 0.04 × γ^1 → 0.038 | 0.0231396 | 0.020177 | 22 | 0.443894 / 22 | 0.020177 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.0285714 × γ^1 → 0.0271429 | 0.0180949 | 0.0156438 | 22 | 0.344165 / 22 | 0.0156438 |
| start:grasp right shaker1 | 0.0285714 × γ^1 → 0.0271429 | 0.0157721 | 0.0137218 | 21 | 0.288158 / 21 | 0.0137218 |
| start:leave left jigger1 | 0.025641 × γ^1 → 0.024359 | 0.0161781 | 0.014199 | 21 | 0.29818 / 21 | 0.014199 |
| start:close-lid right shaker1 | 0.0285714 × γ^1 → 0.0271429 | 0.0133624 | 0.0117605 | 21 | 0.24697 / 21 | 0.0117605 |
| **start:place-on-rinser left jigger1 rinser1** | 0.0285714 × γ^1 → 0.0271429 | 0.0185589 | 0.0162156 | 22 | 0.356743 / 22 | 0.0162156 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 22 | 0 / 22 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation
