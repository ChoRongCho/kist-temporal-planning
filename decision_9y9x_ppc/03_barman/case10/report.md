# 10. 칵테일을 잔에 담은 뒤

모델 시각 39초 · prefix 이벤트 34개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp left jigger1 | 0 |
| optic | — | 0 | start:grasp left jigger1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:place-on-rinser right shaker1 rinser1 | 0.599039 |
| til_relaxed | — | — | evaluator_input_error | — |
| sapa_maxspan | 4 | 0.2 | start:grasp left glass1 | 0.141792 |
| sapa_sumduration | 4 | 0.2 | start:grasp left glass1 | 0.178241 |
| variant:sapa_goal_time_sum | 4 | 0.2 | start:grasp left glass1 | 0.141792 |
| variant:optic_length_control | — | 0 | start:grasp left jigger1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:grasp left jigger1 | 0 |
| variant:optic_length_x_til_relaxed | — | — | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:place-on-rinser right shaker1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:place-on-rinser right shaker1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 1 × γ^1 → 0.95 | 0.653846 | 0.562765 | 26 | 14.6319 / 26 | 0.562765 |
| start:grasp left glass1 | 1 × γ^1 → 0.95 | 0.692308 | 0.597477 | 26 | 15.5344 / 26 | 0.597477 |
| start:leave right shaker1 | 1 × γ^1 → 0.95 | 0.56 | 0.482301 | 25 | 12.0575 / 25 | 0.482301 |
| **start:place-on-rinser right shaker1 rinser1** | 1 × γ^1 → 0.95 | 0.692308 | 0.599039 | 26 | 15.575 / 26 | 0.599039 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Reference replay exited with status -6.
34: TIL 0
Heuristic value of initial state: 2028.000
TP_MCTS_TRH_RESULT 0 0.00000000000000000 2.02799999999993474
terminate called after throwing an instance of 'std::runtime_error'
  what():  COLIN completion has no matching open action

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.142857 × γ^1 → 0.135714 | 0.096 | 0.082582 | 25 | 2.06455 / 25 | 0.082582 |
| **start:grasp left glass1** | 0.2 × γ^1 → 0.19 | 0.16398 | 0.141792 | 26 | 3.6866 / 26 | 0.141792 |
| start:leave right shaker1 | 0.142857 × γ^1 → 0.135714 | 0.120147 | 0.102923 | 26 | 2.67599 / 26 | 0.102923 |
| start:place-on-rinser right shaker1 rinser1 | 0.2 × γ^1 → 0.19 | 0.142125 | 0.122849 | 26 | 3.19408 / 26 | 0.122849 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.2 × γ^1 → 0.19 | 0.107429 | 0.0927986 | 25 | 2.31996 / 25 | 0.0927986 |
| **start:grasp left glass1** | 0.333333 × γ^1 → 0.316667 | 0.205861 | 0.178241 | 26 | 4.63427 / 26 | 0.178241 |
| start:leave right shaker1 | 0.2 × γ^1 → 0.19 | 0.164835 | 0.142779 | 26 | 3.71224 / 26 | 0.142779 |
| start:place-on-rinser right shaker1 rinser1 | 0.2 × γ^1 → 0.19 | 0.151648 | 0.130246 | 26 | 3.3864 / 26 | 0.130246 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.142857 × γ^1 → 0.135714 | 0.096 | 0.082582 | 25 | 2.06455 / 25 | 0.082582 |
| **start:grasp left glass1** | 0.2 × γ^1 → 0.19 | 0.16398 | 0.141792 | 26 | 3.6866 / 26 | 0.141792 |
| start:leave right shaker1 | 0.142857 × γ^1 → 0.135714 | 0.120147 | 0.102923 | 26 | 2.67599 / 26 | 0.102923 |
| start:place-on-rinser right shaker1 rinser1 | 0.2 × γ^1 → 0.19 | 0.142125 | 0.122849 | 26 | 3.19408 / 26 | 0.122849 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:place-on-rinser right shaker1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:place-on-rinser right shaker1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · Reference replay exited with status -6.
34: TIL 0
Heuristic value of initial state: 2028.000
TP_MCTS_TRH_RESULT 0 0.00000000000000000 2.02799999999993474
terminate called after throwing an instance of 'std::runtime_error'
  what():  COLIN completion has no matching open action
