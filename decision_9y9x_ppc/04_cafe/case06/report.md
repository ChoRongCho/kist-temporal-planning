# 06. 스푼을 든 뒤

모델 시각 13초 · prefix 이벤트 14개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | evaluator_input_error | — |
| optic | — | 0 | start:return-spoon right spoon1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:return-spoon right spoon1 | 0.658931 |
| til_relaxed | — | 0 | response_timeout | — |
| sapa_maxspan | 11 | 0.0833333 | start:stir-slow-task right spoon1 cup1 | 0.0568727 |
| sapa_sumduration | 22 | 0.0434783 | start:stir-slow-task right spoon1 cup1 | 0.050107 |
| variant:sapa_goal_time_sum | 12 | 0.0769231 | start:stir-slow-task right spoon1 cup1 | 0.0484907 |
| variant:optic_length_control | — | 0 | start:return-spoon right spoon1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:return-spoon right spoon1 | 0 |
| variant:optic_length_x_til_relaxed | — | 0 | response_timeout | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

`decision` · No fixed end for realized start 4 in the landmark prefix

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 1 × γ^1 → 0.95 | 0.813953 | 0.658931 | 43 | 28.334 / 43 | 0.658931 |
| instant:hold-cup left cup1 | 1 × γ^1 → 0.95 | 0.642857 | 0.523937 | 42 | 22.0053 / 42 | 0.523937 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0.767442 | 0.602162 | 43 | 25.893 / 43 | 0.602162 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0714286 × γ^1 → 0.0678571 | 0.0524594 | 0.0423484 | 42 | 1.77863 / 42 | 0.0423484 |
| instant:hold-cup left cup1 | 0.0714286 × γ^1 → 0.0678571 | 0.0663323 | 0.0533673 | 43 | 2.2948 / 43 | 0.0533673 |
| **start:stir-slow-task right spoon1 cup1** | 0 × γ^1 → 0 | 0.0718147 | 0.0568727 | 43 | 2.44553 / 43 | 0.0568727 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0434783 × γ^1 → 0.0413043 | 0.0397503 | 0.031701 | 42 | 1.33144 / 42 | 0.031701 |
| instant:hold-cup left cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0528322 | 0.0419361 | 43 | 1.80325 / 43 | 0.0419361 |
| **start:stir-slow-task right spoon1 cup1** | 0 × γ^1 → 0 | 0.0642985 | 0.050107 | 43 | 2.1546 / 43 | 0.050107 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0666667 × γ^1 → 0.0633333 | 0.042057 | 0.0342618 | 42 | 1.439 / 42 | 0.0342618 |
| instant:hold-cup left cup1 | 0.0434783 × γ^1 → 0.0413043 | 0.0529819 | 0.0419938 | 43 | 1.80573 / 43 | 0.0419938 |
| **start:stir-slow-task right spoon1 cup1** | 0 × γ^1 → 0 | 0.0615986 | 0.0484907 | 43 | 2.0851 / 43 | 0.0484907 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Decision time limit reached during reference leaf evaluation
