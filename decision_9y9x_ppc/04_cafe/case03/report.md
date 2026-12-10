# 03. 티슈를 전달용 받침에 놓은 뒤

모델 시각 4초 · prefix 이벤트 4개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:pick-spoon right spoon1 | 0 |
| optic | — | 0 | start:pick-spoon right spoon1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | — | 0 | start:pick left napkin1 counter1 | 0.766051 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | — | 0 | start:pick left napkin1 counter1 | 0.0512748 |
| sapa_sumduration | — | 0 | start:pick right napkin1 counter1 | 0.0267332 |
| variant:sapa_goal_time_sum | — | 0 | start:pick right napkin1 counter1 | 0.0238035 |
| variant:optic_length_control | — | 0 | start:pick-spoon right spoon1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:pick-spoon right spoon1 | 0 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.611111 | 0.524202 | 18 | 9.43564 / 18 | 0.524202 |
| instant:hold-cup left cup1 | 1 × γ^1 → 0.95 | 0.555556 | 0.472064 | 18 | 8.49716 / 18 | 0.472064 |
| instant:hold-cup right cup1 | 1 × γ^1 → 0.95 | 0.611111 | 0.510408 | 18 | 9.18734 / 18 | 0.510408 |
| start:pick left cookie1 cookieplate1 | 1 × γ^1 → 0.95 | 0.789474 | 0.684594 | 19 | 13.0073 / 19 | 0.684594 |
| **start:pick left napkin1 counter1** | 1 × γ^1 → 0.95 | 0.894737 | 0.766051 | 19 | 14.555 / 19 | 0.766051 |
| start:pick right cookie1 cookieplate1 | 1 × γ^1 → 0.95 | 0.666667 | 0.567573 | 18 | 10.2163 / 18 | 0.567573 |
| start:pick right napkin1 counter1 | 0 × γ^1 → 0 | 0.722222 | 0.61721 | 18 | 11.1098 / 18 | 0.61721 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
38% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 24.000
b (21.000 | 3.000)b (20.000 | 8.001)b (19.000 | 8.001)b (17.000 | 16.002)b (16.000 | 16.002)b (15.000 | 16.002)b (14.000 | 16.002)b (13.000 | 16.002)b (12.000 | 16.006)b (11.000 | 24.007)
Resorting to best-first search
b (23.000 | 1.000)b (21.000 | 3.000)b (20.000 | 8.001)b (20.000 | 3.000)b (19.000 | 8.001)b (17.000 | 11.001)b (16.000 | 11.001)b (15.000 | 11.001)b (14.000 | 11.001)b (13.000 | 11.001)b (12.000 | 11.005)b (11.000 | 19.002)b (10.000 | 19.002)b (9.000 | 19.002)b (8.000 | 20.008)b (8.000 | 19.002)b (7.000 | 20.008)b (7.000 | 20.007)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0385753 | 0.0330894 | 18 | 0.59561 / 18 | 0.0330894 |
| instant:hold-cup left cup1 | 0.0714286 × γ^1 → 0.0678571 | 0.0393765 | 0.032792 | 18 | 0.590256 / 18 | 0.032792 |
| instant:hold-cup right cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0447293 | 0.0376756 | 18 | 0.67816 / 18 | 0.0376756 |
| start:pick left cookie1 cookieplate1 | 0.0769231 × γ^1 → 0.0730769 | 0.0408061 | 0.0352522 | 18 | 0.63454 / 18 | 0.0352522 |
| **start:pick left napkin1 counter1** | 0.0769231 × γ^1 → 0.0730769 | 0.0597441 | 0.0512748 | 19 | 0.974222 / 19 | 0.0512748 |
| start:pick right cookie1 cookieplate1 | 0.0588235 × γ^1 → 0.0558824 | 0.0576179 | 0.0490099 | 19 | 0.931187 / 19 | 0.0490099 |
| start:pick right napkin1 counter1 | 0 × γ^1 → 0 | 0.0445261 | 0.0378979 | 18 | 0.682161 / 18 | 0.0378979 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0168155 | 0.0144765 | 18 | 0.260577 / 18 | 0.0144765 |
| instant:hold-cup left cup1 | 0.0344828 × γ^1 → 0.0327586 | 0.0237484 | 0.0201111 | 18 | 0.361999 / 18 | 0.0201111 |
| instant:hold-cup right cup1 | 0.0434783 × γ^1 → 0.0413043 | 0.0297911 | 0.0252469 | 19 | 0.479692 / 19 | 0.0252469 |
| start:pick left cookie1 cookieplate1 | 0.0294118 × γ^1 → 0.0279412 | 0.0184563 | 0.0157825 | 18 | 0.284084 / 18 | 0.0157825 |
| start:pick left napkin1 counter1 | 0.0294118 × γ^1 → 0.0279412 | 0.0190508 | 0.0165683 | 18 | 0.298229 / 18 | 0.0165683 |
| start:pick right cookie1 cookieplate1 | 0.0333333 × γ^1 → 0.0316667 | 0.02044 | 0.0175581 | 18 | 0.316045 / 18 | 0.0175581 |
| **start:pick right napkin1 counter1** | 0 × γ^1 → 0 | 0.0317249 | 0.0267332 | 19 | 0.50793 / 19 | 0.0267332 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0162779 | 0.014134 | 18 | 0.254413 / 18 | 0.014134 |
| instant:hold-cup left cup1 | 0.0333333 × γ^1 → 0.0316667 | 0.0233778 | 0.0193807 | 19 | 0.368233 / 19 | 0.0193807 |
| instant:hold-cup right cup1 | 0.0188679 × γ^1 → 0.0179245 | 0.0209685 | 0.0176304 | 18 | 0.317348 / 18 | 0.0176304 |
| start:pick left cookie1 cookieplate1 | 0.0344828 × γ^1 → 0.0327586 | 0.0194516 | 0.0166743 | 18 | 0.300137 / 18 | 0.0166743 |
| start:pick left napkin1 counter1 | 0.0344828 × γ^1 → 0.0327586 | 0.0201538 | 0.0175929 | 18 | 0.316672 / 18 | 0.0175929 |
| start:pick right cookie1 cookieplate1 | 0.030303 × γ^1 → 0.0287879 | 0.0176549 | 0.0153691 | 18 | 0.276644 / 18 | 0.0153691 |
| **start:pick right napkin1 counter1** | 0 × γ^1 → 0 | 0.0281154 | 0.0238035 | 19 | 0.452267 / 19 | 0.0238035 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick left napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pick right napkin1 counter1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
38% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 24.000
b (21.000 | 3.000)b (20.000 | 8.001)b (19.000 | 8.001)b (17.000 | 16.002)b (16.000 | 16.002)b (15.000 | 16.002)b (14.000 | 16.002)b (13.000 | 16.002)b (12.000 | 16.006)b (11.000 | 24.007)
Resorting to best-first search
b (23.000 | 1.000)b (21.000 | 3.000)b (20.000 | 8.001)b (20.000 | 3.000)b (19.000 | 8.001)b (17.000 | 11.001)b (16.000 | 11.001)b (15.000 | 11.001)b (14.000 | 11.001)b (13.000 | 11.001)b (12.000 | 11.005)b (11.000 | 19.002)b (10.000 | 19.002)b (9.000 | 19.002)b (8.000 | 20.008)b (8.000 | 19.002)b (7.000 | 20.008)b (7.000 | 20.007)
