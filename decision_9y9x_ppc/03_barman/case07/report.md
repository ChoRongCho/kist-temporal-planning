# 07. 지거 세척 직후

모델 시각 14초 · prefix 이벤트 12개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp left glass1 | 0 |
| optic | — | 0 | start:grasp left glass1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:grasp right glass1 | 0.707117 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 15 | 0.0625 | start:take-from-rinser left jigger1 rinser1 | 0.047606 |
| sapa_sumduration | 21 | 0.0454545 | start:grasp left glass1 | 0.0325617 |
| variant:sapa_goal_time_sum | 28 | 0.0344828 | start:take-from-rinser left jigger1 rinser1 | 0.0265037 |
| variant:optic_length_control | — | 0 | start:grasp left glass1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:grasp left glass1 | 0 |
| variant:optic_length_x_til_relaxed | — | — | response_timeout | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 1 × γ^1 → 0.95 | 0.733333 | 0.64695 | 15 | 9.70425 / 15 | 0.64695 |
| start:grasp left shaker1 | 1 × γ^1 → 0.95 | 0.642857 | 0.567455 | 14 | 7.94438 / 14 | 0.567455 |
| **start:grasp right glass1** | 1 × γ^1 → 0.95 | 0.8 | 0.707117 | 15 | 10.6067 / 15 | 0.707117 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.5 | 0.444973 | 14 | 6.22962 / 14 | 0.444973 |
| start:close-lid left shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| start:close-lid right shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| start:take-from-rinser left jigger1 rinser1 | 1 × γ^1 → 0.95 | 0.642857 | 0.564232 | 14 | 7.89925 / 14 | 0.564232 |
| start:take-from-rinser right jigger1 rinser1 | 1 × γ^1 → 0.95 | 0.714286 | 0.63192 | 14 | 8.84688 / 14 | 0.63192 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 0.0555556 × γ^1 → 0.0527778 | 0.0388322 | 0.0340418 | 14 | 0.476586 / 14 | 0.0340418 |
| start:grasp left shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.039966 | 0.0352154 | 14 | 0.493015 / 14 | 0.0352154 |
| start:grasp right glass1 | 0.0625 × γ^1 → 0.059375 | 0.0468604 | 0.0413291 | 14 | 0.578607 / 14 | 0.0413291 |
| start:grasp right shaker1 | 0.0526316 × γ^1 → 0.05 | 0.0335213 | 0.0298496 | 14 | 0.417894 / 14 | 0.0298496 |
| start:close-lid left shaker1 | 0.0625 × γ^1 → 0.059375 | 0.0454223 | 0.039738 | 14 | 0.556332 / 14 | 0.039738 |
| start:close-lid right shaker1 | 0.0625 × γ^1 → 0.059375 | 0.0434382 | 0.0381712 | 14 | 0.534396 / 14 | 0.0381712 |
| **start:take-from-rinser left jigger1 rinser1** | 0.0625 × γ^1 → 0.059375 | 0.0541667 | 0.047606 | 15 | 0.71409 / 15 | 0.047606 |
| start:take-from-rinser right jigger1 rinser1 | 0.0625 × γ^1 → 0.059375 | 0.0520503 | 0.0457915 | 15 | 0.686872 / 15 | 0.0457915 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0.05 × γ^1 → 0.0475 | 0.0371212 | 0.0325617 | 15 | 0.488426 / 15 | 0.0325617 |
| start:grasp left shaker1 | 0.0454545 × γ^1 → 0.0431818 | 0.0266775 | 0.0233345 | 14 | 0.326683 / 14 | 0.0233345 |
| start:grasp right glass1 | 0.05 × γ^1 → 0.0475 | 0.0364646 | 0.0322472 | 15 | 0.483708 / 15 | 0.0322472 |
| start:grasp right shaker1 | 0.0357143 × γ^1 → 0.0339286 | 0.0249613 | 0.0220917 | 14 | 0.309284 / 14 | 0.0220917 |
| start:close-lid left shaker1 | 0.0454545 × γ^1 → 0.0431818 | 0.0309704 | 0.0273407 | 14 | 0.38277 / 14 | 0.0273407 |
| start:close-lid right shaker1 | 0.05 × γ^1 → 0.0475 | 0.033676 | 0.0296905 | 14 | 0.415668 / 14 | 0.0296905 |
| start:take-from-rinser left jigger1 rinser1 | 0.05 × γ^1 → 0.0475 | 0.0328957 | 0.0291333 | 14 | 0.407867 / 14 | 0.0291333 |
| start:take-from-rinser right jigger1 rinser1 | 0.05 × γ^1 → 0.0475 | 0.0344041 | 0.0303336 | 14 | 0.42467 / 14 | 0.0303336 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 0.030303 × γ^1 → 0.0287879 | 0.0213674 | 0.0187292 | 14 | 0.262208 / 14 | 0.0187292 |
| start:grasp left shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.02206 | 0.0194342 | 14 | 0.272078 / 14 | 0.0194342 |
| start:grasp right glass1 | 0.0344828 × γ^1 → 0.0327586 | 0.0257405 | 0.0227016 | 14 | 0.317822 / 14 | 0.0227016 |
| start:grasp right shaker1 | 0.0285714 × γ^1 → 0.0271429 | 0.0183865 | 0.0163708 | 14 | 0.229192 / 14 | 0.0163708 |
| start:close-lid left shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.0251202 | 0.0219744 | 14 | 0.307641 / 14 | 0.0219744 |
| start:close-lid right shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.0239459 | 0.0210392 | 14 | 0.294548 / 14 | 0.0210392 |
| **start:take-from-rinser left jigger1 rinser1** | 0.0344828 × γ^1 → 0.0327586 | 0.0301609 | 0.0265037 | 15 | 0.397555 / 15 | 0.0265037 |
| start:take-from-rinser right jigger1 rinser1 | 0.0344828 × γ^1 → 0.0327586 | 0.028868 | 0.0253952 | 15 | 0.380927 / 15 | 0.0253952 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation
