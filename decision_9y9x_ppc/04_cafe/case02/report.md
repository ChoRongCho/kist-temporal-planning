# 02. 티슈를 왼손으로 든 뒤

모델 시각 1초 · prefix 이벤트 2개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | instant:hold-cup right cup1 | 0.0129839 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | — | 0 | start:place left napkin1 counter1 | 0.63046 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | — | 0 | start:pick right cookie1 cookieplate1 | 0.0395302 |
| sapa_sumduration | — | 0 | start:pick right cookie1 cookieplate1 | 0.0209356 |
| variant:sapa_goal_time_sum | — | 0 | start:pick right cookie1 cookieplate1 | 0.0211756 |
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
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.00520725 | 0.00435295 | 32 | 0.139294 / 32 | 0.00435295 |
| **instant:hold-cup right cup1** | 0.0476145 × γ^1 → 0.0452338 | 0.0149933 | 0.0129839 | 32 | 0.415486 / 32 | 0.0129839 |
| start:pick right cookie1 cookieplate1 | 0.0588166 × γ^1 → 0.0558758 | 0.00769666 | 0.00677358 | 32 | 0.216754 / 32 | 0.00677358 |
| start:place left napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · OPTIC preprocessing removed (hold-cup-outcome-1 right cup1); the requested prefix has no reference heuristic value.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.625 | 0.504706 | 32 | 16.1506 / 32 | 0.504706 |
| instant:hold-cup right cup1 | 1 × γ^1 → 0.95 | 0.75 | 0.603121 | 32 | 19.2999 / 32 | 0.603121 |
| start:pick right cookie1 cookieplate1 | 1 × γ^1 → 0.95 | 0.6875 | 0.563675 | 32 | 18.0376 / 32 | 0.563675 |
| **start:place left napkin1 counter1** | 1 × γ^1 → 0.95 | 0.75 | 0.63046 | 32 | 20.1747 / 32 | 0.63046 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
40% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 20.000
b (19.000 | 8.000)b (18.000 | 8.000)b (17.000 | 8.000)b (16.000 | 16.002)b (15.000 | 16.002)b (14.000 | 16.002)b (13.000 | 16.002)b (12.000 | 16.004)b (11.000 | 16.004)b (10.000 | 25.008)b (9.000 | 25.009)b (8.000 | 31.009)b (7.000 | 31.009)
Resorting to best-first search
b (19.000 | 8.000)b (19.000 | 3.000)b (18.000 | 8.000)b (17.000 | 8.000)b (16.000 | 16.001)b (15.000 | 16.001)b (14.000 | 16.001)b (13.000 | 16.001)b (12.000 | 16.005)b (11.000 | 24.002)b (10.000 | 24.002)b (9.000 | 24.002)b (8.000 | 25.008)b (8.000 | 24.002)b (7.000 | 25.008)b (6.000 | 32.003)b (6.000 | 27.010)b (6.000 | 25.008)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.046429 | 0.0369921 | 32 | 1.18375 / 32 | 0.0369921 |
| instant:hold-cup right cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0470097 | 0.0384245 | 32 | 1.22958 / 32 | 0.0384245 |
| **start:pick right cookie1 cookieplate1** | 0.0588235 × γ^1 → 0.0558824 | 0.0486274 | 0.0395302 | 32 | 1.26497 / 32 | 0.0395302 |
| start:place left napkin1 counter1 | 0.0769231 × γ^1 → 0.0730769 | 0.0460967 | 0.0393308 | 32 | 1.25858 / 32 | 0.0393308 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0210548 | 0.0170448 | 32 | 0.545434 / 32 | 0.0170448 |
| instant:hold-cup right cup1 | 0.03125 × γ^1 → 0.0296875 | 0.0230982 | 0.0184689 | 32 | 0.591006 / 32 | 0.0184689 |
| **start:pick right cookie1 cookieplate1** | 0.0277778 × γ^1 → 0.0263889 | 0.0257047 | 0.0209356 | 32 | 0.669939 / 32 | 0.0209356 |
| start:place left napkin1 counter1 | 0.0322581 × γ^1 → 0.0306452 | 0.0226021 | 0.0190015 | 32 | 0.608048 / 32 | 0.0190015 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0206769 | 0.0164631 | 32 | 0.52682 / 32 | 0.0164631 |
| instant:hold-cup right cup1 | 0.0178571 × γ^1 → 0.0169643 | 0.0211027 | 0.0167875 | 32 | 0.5372 / 32 | 0.0167875 |
| **start:pick right cookie1 cookieplate1** | 0.0277778 × γ^1 → 0.0263889 | 0.0258404 | 0.0211756 | 32 | 0.67762 / 32 | 0.0211756 |
| start:place left napkin1 counter1 | 0.037037 × γ^1 → 0.0351852 | 0.0230853 | 0.0198067 | 32 | 0.633816 / 32 | 0.0198067 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`decision` · OPTIC preprocessing removed (hold-cup-outcome-1 right cup1); the requested prefix has no reference heuristic value.

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`decision` · OPTIC preprocessing removed (hold-cup-outcome-1 right cup1); the requested prefix has no reference heuristic value.

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · Decision time limit reached during reference leaf evaluation
