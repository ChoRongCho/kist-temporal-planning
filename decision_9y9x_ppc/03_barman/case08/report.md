# 08. 토닉을 셰이커에 넣은 뒤

모델 시각 21초 · prefix 이벤트 18개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp right glass1 | 0 |
| optic | — | 0 | start:grasp right glass1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:place-on-rinser left jigger1 rinser1 | 0.596989 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 12 | 0.0769231 | start:place-on-rinser left jigger1 rinser1 | 0.0475 |
| sapa_sumduration | 16 | 0.0588235 | start:place-on-rinser left jigger1 rinser1 | 0.0364531 |
| variant:sapa_goal_time_sum | 22 | 0.0434783 | start:place-on-rinser left jigger1 rinser1 | 0.0272421 |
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
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.571429 | 0.496703 | 21 | 10.4308 / 21 | 0.496703 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.636364 | 0.552069 | 22 | 12.1455 / 22 | 0.552069 |
| start:leave left jigger1 | 1 × γ^1 → 0.95 | 0.619048 | 0.543762 | 21 | 11.419 / 21 | 0.543762 |
| start:close-lid right shaker1 | 1 × γ^1 → 0.95 | 0.666667 | 0.578358 | 21 | 12.1455 / 21 | 0.578358 |
| **start:place-on-rinser left jigger1 rinser1** | 1 × γ^1 → 0.95 | 0.681818 | 0.596989 | 22 | 13.1337 / 22 | 0.596989 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.0769231 × γ^1 → 0.0730769 | 0.0502831 | 0.043604 | 21 | 0.915684 / 21 | 0.043604 |
| start:grasp right shaker1 | 0.0769231 × γ^1 → 0.0730769 | 0.0469928 | 0.0407324 | 21 | 0.85538 / 21 | 0.0407324 |
| start:leave left jigger1 | 0.0909091 × γ^1 → 0.0863636 | 0.049284 | 0.0431818 | 21 | 0.906818 / 21 | 0.0431818 |
| start:close-lid right shaker1 | 0.0526316 × γ^1 → 0.05 | 0.0542042 | 0.0470291 | 22 | 1.03464 / 22 | 0.0470291 |
| **start:place-on-rinser left jigger1 rinser1** | 0.0769231 × γ^1 → 0.0730769 | 0.0540369 | 0.0475 | 22 | 1.045 / 22 | 0.0475 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.0588235 × γ^1 → 0.0558824 | 0.0385281 | 0.0334503 | 21 | 0.702456 / 21 | 0.0334503 |
| start:grasp right shaker1 | 0.0588235 × γ^1 → 0.0558824 | 0.0353344 | 0.0305989 | 21 | 0.642577 / 21 | 0.0305989 |
| start:leave left jigger1 | 0.0588235 × γ^1 → 0.0558824 | 0.038849 | 0.0341157 | 21 | 0.716429 / 21 | 0.0341157 |
| start:close-lid right shaker1 | 0.047619 × γ^1 → 0.0452381 | 0.0418232 | 0.0362984 | 22 | 0.798564 / 22 | 0.0362984 |
| **start:place-on-rinser left jigger1 rinser1** | 0.0666667 × γ^1 → 0.0633333 | 0.0417112 | 0.0364531 | 22 | 0.801968 / 22 | 0.0364531 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.0434783 × γ^1 → 0.0413043 | 0.0286586 | 0.024847 | 21 | 0.521787 / 21 | 0.024847 |
| start:grasp right shaker1 | 0.0434783 × γ^1 → 0.0413043 | 0.0257761 | 0.0223431 | 21 | 0.469205 / 21 | 0.0223431 |
| start:leave left jigger1 | 0.0526316 × γ^1 → 0.05 | 0.0283317 | 0.024823 | 21 | 0.521283 / 21 | 0.024823 |
| start:close-lid right shaker1 | 0.0285714 × γ^1 → 0.0271429 | 0.031151 | 0.0270175 | 22 | 0.594386 / 22 | 0.0270175 |
| **start:place-on-rinser left jigger1 rinser1** | 0.0434783 × γ^1 → 0.0413043 | 0.0309965 | 0.0272421 | 22 | 0.599326 / 22 | 0.0272421 |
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
