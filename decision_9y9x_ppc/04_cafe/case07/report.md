# 07. 왼손이 컵을 지지하는 중

모델 시각 13초 · prefix 이벤트 16개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:return-spoon right spoon1 | 0 |
| optic | — | 0 | start:return-spoon right spoon1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | end:hold-cup left cup1 | 0.652032 |
| til_relaxed | — | 0 | response_timeout | — |
| sapa_maxspan | 13 | 0.0714286 | end:hold-cup left cup1 | 0.0540416 |
| sapa_sumduration | 14 | 0.0666667 | start:stir-fast-held right spoon1 cup1 | 0.05594 |
| variant:sapa_goal_time_sum | 22 | 0.0434783 | start:return-spoon right spoon1 | 0.0394703 |
| variant:optic_length_control | — | 0 | start:return-spoon right spoon1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:return-spoon right spoon1 | 0 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 1 × γ^1 → 0.95 | 0.8125 | 0.668369 | 32 | 20.5733 / 32 | 0.642915 |
| **end:hold-cup left cup1** | 1 × γ^1 → 0.95 | 0.78125 | 0.652032 | 32 | 20.865 / 32 | 0.652032 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0.6875 | 0.545297 | 32 | 17.4495 / 32 | 0.545297 |
| start:stir-slow-task right spoon1 cup1 | 1 × γ^1 → 0.95 | 0.6875 | 0.562664 | 32 | 16.4169 / 32 | 0.51303 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0714286 × γ^1 → 0.0678571 | 0.0599245 | 0.0489768 | 32 | 1.38146 / 32 | 0.0431706 |
| **end:hold-cup left cup1** | 0.0833333 × γ^1 → 0.0791667 | 0.0651957 | 0.0540416 | 32 | 1.72933 / 32 | 0.0540416 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0.0598577 | 0.0473279 | 32 | 1.51449 / 32 | 0.0473279 |
| start:stir-slow-task right spoon1 cup1 | 0.0714286 × γ^1 → 0.0678571 | 0.0772073 | 0.0629678 | 32 | 1.67753 / 32 | 0.0524228 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:return-spoon right spoon1 | 0.0666667 × γ^1 → 0.0633333 | 0.0489777 | 0.0400293 | 32 | 1.12714 / 32 | 0.0352231 |
| end:hold-cup left cup1 | 0.0344828 × γ^1 → 0.0327586 | 0.0467391 | 0.0383444 | 32 | 1.22702 / 32 | 0.0383444 |
| **start:stir-fast-held right spoon1 cup1** | 0 × γ^1 → 0 | 0.0697425 | 0.05594 | 32 | 1.79008 / 32 | 0.05594 |
| start:stir-slow-task right spoon1 cup1 | 0.111111 × γ^1 → 0.105556 | 0.0797268 | 0.0651752 | 32 | 1.67574 / 32 | 0.0523668 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0.0434783 × γ^1 → 0.0413043 | 0.0515446 | 0.0419614 | 32 | 1.26305 / 32 | 0.0394703 |
| end:hold-cup left cup1 | 0.0769231 × γ^1 → 0.0730769 | 0.0474871 | 0.0390231 | 32 | 1.24874 / 32 | 0.0390231 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0.0460442 | 0.0367402 | 32 | 1.17569 / 32 | 0.0367402 |
| start:stir-slow-task right spoon1 cup1 | 0.0344828 × γ^1 → 0.0327586 | 0.0568469 | 0.0471024 | 32 | 1.22729 / 32 | 0.0383528 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:return-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-fast-held right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
41% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 31.000
b (30.000 | 1.000)b (27.000 | 3.001)b (26.000 | 7.001)b (25.000 | 7.001)b (22.000 | 11.002)b (21.000 | 11.002)b (20.000 | 15.003)b (19.000 | 15.003)b (18.000 | 17.005)b (15.000 | 20.006)b (14.000 | 20.006)b (12.000 | 21.007)b (9.000 | 24.008)b (8.000 | 24.008)b (7.000 | 31.010)
Resorting to best-first search
b (30.000 | 8.000)b (30.000 | 1.000)b (29.000 | 1.000)b (28.000 | 3.000)b (27.000 | 3.000)b (26.000 | 3.000)b (23.000 | 4.002)b (22.000 | 4.002)b (19.000 | 11.001)b (18.000 | 11.001)b (17.000 | 11.001)b (16.000 | 11.001)b (13.000 | 11.001)b (12.000 | 11.001)b (11.000 | 11.001)b (10.000 | 15.006)b (10.000 | 11.006)b (9.000 | 11.007)b (8.000 | 17.007)b (8.000 | 11.007)b (7.000 | 17.007)
