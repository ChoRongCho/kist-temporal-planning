# 08. 빠른 젓기 종료 후 컵 지지 중

모델 시각 15초 · prefix 이벤트 18개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:return-spoon right spoon1 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:return-spoon right spoon1 | 0.615437 |
| til_relaxed | — | 0 | response_timeout | — |
| sapa_maxspan | 11 | 0.0833333 | start:stir-slow-task right spoon1 cup1 | 0.0574659 |
| sapa_sumduration | 12 | 0.0769231 | start:stir-slow-task right spoon1 cup1 | 0.077081 |
| variant:sapa_goal_time_sum | 18 | 0.0526316 | start:stir-slow-task right spoon1 cup1 | 0.0456243 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | 0 | response_timeout | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| end:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · OPTIC preprocessing removed (pick-cup left cup1); the requested prefix has no reference heuristic value.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 1 × γ^1 → 0.95 | 0.813953 | 0.652374 | 43 | 26.4638 / 43 | 0.615437 |
| end:hold-cup left cup1 | 1 × γ^1 → 0.95 | 0.744186 | 0.6047 | 43 | 26.0021 / 43 | 0.6047 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0.666667 | 0.531783 | 42 | 22.3349 / 42 | 0.531783 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0714286 × γ^1 → 0.0678571 | 0.0587171 | 0.0473997 | 42 | 1.80316 / 42 | 0.0429324 |
| end:hold-cup left cup1 | 0.0833333 × γ^1 → 0.0791667 | 0.0694054 | 0.0566568 | 43 | 2.43624 / 43 | 0.0566568 |
| **start:stir-slow-task right spoon1 cup1** | 0 × γ^1 → 0 | 0.0718332 | 0.0574659 | 43 | 2.47104 / 43 | 0.0574659 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0769231 × γ^1 → 0.0730769 | 0.0608527 | 0.0488949 | 42 | 1.76135 / 42 | 0.0419369 |
| end:hold-cup left cup1 | 0.0526316 × γ^1 → 0.05 | 0.0801467 | 0.0645505 | 43 | 2.77567 / 43 | 0.0645505 |
| **start:stir-slow-task right spoon1 cup1** | 0 × γ^1 → 0 | 0.0974103 | 0.077081 | 43 | 3.31448 / 43 | 0.077081 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.047619 × γ^1 → 0.0452381 | 0.051461 | 0.0418604 | 42 | 1.6695 / 42 | 0.03975 |
| end:hold-cup left cup1 | 0.0769231 × γ^1 → 0.0730769 | 0.0494455 | 0.0399451 | 43 | 1.71764 / 43 | 0.0399451 |
| **start:stir-slow-task right spoon1 cup1** | 0 × γ^1 → 0 | 0.0573792 | 0.0456243 | 43 | 1.96185 / 43 | 0.0456243 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`decision` · OPTIC preprocessing removed (pick-cup left cup1); the requested prefix has no reference heuristic value.

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`decision` · OPTIC preprocessing removed (pick-cup left cup1); the requested prefix has no reference heuristic value.

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Decision time limit reached during reference leaf evaluation
