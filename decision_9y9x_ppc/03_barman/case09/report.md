# 09. 칵테일을 흔든 뒤

모델 시각 31초 · prefix 이벤트 26개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp left jigger1 | 0 |
| optic | — | 0 | start:grasp left jigger1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:leave right shaker1 | 0.514922 |
| til_relaxed | — | — | evaluator_input_error | — |
| sapa_maxspan | 8 | 0.111111 | start:leave right shaker1 | 0.0586618 |
| sapa_sumduration | 12 | 0.0769231 | start:leave right shaker1 | 0.0514353 |
| variant:sapa_goal_time_sum | 14 | 0.0666667 | start:leave right shaker1 | 0.0366212 |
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
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 1 × γ^1 → 0.95 | 0.40625 | 0.350075 | 32 | 11.2024 / 32 | 0.350075 |
| start:grasp left glass1 | 1 × γ^1 → 0.95 | 0.4375 | 0.368689 | 32 | 11.798 / 32 | 0.368689 |
| **start:leave right shaker1** | 1 × γ^1 → 0.95 | 0.59375 | 0.514922 | 32 | 16.4775 / 32 | 0.514922 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Reference replay exited with status -6.
26: TIL 0
Heuristic value of initial state: 27.000
TP_MCTS_TRH_RESULT 0 0.00000000000000000 0.02699999999993707
terminate called after throwing an instance of 'std::runtime_error'
  what():  COLIN completion has no matching open action

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.111111 × γ^1 → 0.105556 | 0.0525794 | 0.0447449 | 32 | 1.43184 / 32 | 0.0447449 |
| start:grasp left glass1 | 0.111111 × γ^1 → 0.105556 | 0.0500992 | 0.0422626 | 32 | 1.3524 / 32 | 0.0422626 |
| **start:leave right shaker1** | 0.111111 × γ^1 → 0.105556 | 0.0685516 | 0.0586618 | 32 | 1.87718 / 32 | 0.0586618 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0769231 × γ^1 → 0.0730769 | 0.0408168 | 0.0348428 | 32 | 1.11497 / 32 | 0.0348428 |
| start:grasp left glass1 | 0.0909091 × γ^1 → 0.0863636 | 0.0360542 | 0.0307505 | 32 | 0.984017 / 32 | 0.0307505 |
| **start:leave right shaker1** | 0.0909091 × γ^1 → 0.0863636 | 0.0600649 | 0.0514353 | 32 | 1.64593 / 32 | 0.0514353 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0666667 × γ^1 → 0.0633333 | 0.032197 | 0.0273898 | 32 | 0.876472 / 32 | 0.0273898 |
| start:grasp left glass1 | 0.0666667 × γ^1 → 0.0633333 | 0.0308712 | 0.0260326 | 32 | 0.833043 / 32 | 0.0260326 |
| **start:leave right shaker1** | 0.0666667 × γ^1 → 0.0633333 | 0.0428241 | 0.0366212 | 32 | 1.17188 / 32 | 0.0366212 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:leave right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · Reference replay exited with status -6.
26: TIL 0
Heuristic value of initial state: 27.000
TP_MCTS_TRH_RESULT 0 0.00000000000000000 0.02699999999993707
terminate called after throwing an instance of 'std::runtime_error'
  what():  COLIN completion has no matching open action
