# 05. 쿠키를 트레이에 서빙한 뒤

모델 시각 12초 · prefix 이벤트 12개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | evaluator_input_error | — |
| optic | — | 0 | start:pick-spoon right spoon1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:pick-spoon right spoon1 | 0.629551 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 12 | 0.0769231 | start:pick-spoon right spoon1 | 0.0508425 |
| sapa_sumduration | 22 | 0.0434783 | start:pick-spoon right spoon1 | 0.0380128 |
| variant:sapa_goal_time_sum | 12 | 0.0769231 | instant:hold-cup right cup1 | 0.0367109 |
| variant:optic_length_control | — | 0 | start:pick-spoon right spoon1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:pick-spoon right spoon1 | 0 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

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
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 1 × γ^1 → 0.95 | 0.790698 | 0.629551 | 43 | 27.0707 / 43 | 0.629551 |
| instant:hold-cup left cup1 | 1 × γ^1 → 0.95 | 0.714286 | 0.568822 | 42 | 23.8905 / 42 | 0.568822 |
| instant:hold-cup right cup1 | 1 × γ^1 → 0.95 | 0.790698 | 0.591056 | 43 | 25.4154 / 43 | 0.591056 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
40% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 30.000
b (28.000 | 1.000)b (25.000 | 4.001)b (22.000 | 4.002)b (21.000 | 4.002)b (20.000 | 12.002)b (19.000 | 12.002)b (17.000 | 20.003)b (15.000 | 20.003)b (12.000 | 20.003)b (11.000 | 20.003)b (10.000 | 23.007)b (9.000 | 31.008)b (8.000 | 31.010)b (7.000 | 31.010)
Resorting to best-first search
b (29.000 | 8.000)b (28.000 | 1.000)b (27.000 | 3.000)b (25.000 | 3.000)b (22.000 | 4.002)b (21.000 | 4.002)b (18.000 | 11.001)b (17.000 | 11.001)b (15.000 | 11.001)b (12.000 | 11.001)b (11.000 | 11.001)b (10.000 | 15.006)b (10.000 | 11.006)b (9.000 | 11.007)b (8.000 | 17.007)b (8.000 | 11.007)b (7.000 | 17.007)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0.0769231 × γ^1 → 0.0730769 | 0.0631272 | 0.0508425 | 43 | 2.18623 / 43 | 0.0508425 |
| instant:hold-cup left cup1 | 0.0714286 × γ^1 → 0.0678571 | 0.0507588 | 0.0404709 | 42 | 1.69978 / 42 | 0.0404709 |
| instant:hold-cup right cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0594812 | 0.0446152 | 43 | 1.91845 / 43 | 0.0446152 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0.0434783 × γ^1 → 0.0413043 | 0.0477114 | 0.0380128 | 43 | 1.63455 / 43 | 0.0380128 |
| instant:hold-cup left cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0442154 | 0.0350835 | 43 | 1.50859 / 43 | 0.0350835 |
| instant:hold-cup right cup1 | 0.0666667 × γ^1 → 0.0633333 | 0.0418048 | 0.0317609 | 42 | 1.33396 / 42 | 0.0317609 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0.0666667 × γ^1 → 0.0633333 | 0.0420706 | 0.034115 | 42 | 1.43283 / 42 | 0.034115 |
| instant:hold-cup left cup1 | 0.0454545 × γ^1 → 0.0431818 | 0.0447989 | 0.0352228 | 43 | 1.51458 / 43 | 0.0352228 |
| **instant:hold-cup right cup1** | 0.0344828 × γ^1 → 0.0327586 | 0.0488761 | 0.0367109 | 43 | 1.57857 / 43 | 0.0367109 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
40% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 30.000
b (28.000 | 1.000)b (25.000 | 4.001)b (22.000 | 4.002)b (21.000 | 4.002)b (20.000 | 12.002)b (19.000 | 12.002)b (17.000 | 20.003)b (15.000 | 20.003)b (12.000 | 20.003)b (11.000 | 20.003)b (10.000 | 23.007)b (9.000 | 31.008)b (8.000 | 31.010)b (7.000 | 31.010)
Resorting to best-first search
b (29.000 | 8.000)b (28.000 | 1.000)b (27.000 | 3.000)b (25.000 | 3.000)b (22.000 | 4.002)b (21.000 | 4.002)b (18.000 | 11.001)b (17.000 | 11.001)b (15.000 | 11.001)b (12.000 | 11.001)b (11.000 | 11.001)b (10.000 | 15.006)b (10.000 | 11.006)b (9.000 | 11.007)b (8.000 | 17.007)b (8.000 | 11.007)b (7.000 | 17.007)
