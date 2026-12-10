# 02. 셰이커 뚜껑을 연 뒤

모델 시각 2초 · prefix 이벤트 2개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | 17.003 | 0.0555463 | start:grasp right jigger1 | 0.0137069 |
| optic | 24 | 0.04 | start:grasp right jigger1 | 0.00897503 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:grasp left jigger1 | 0.704108 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 17 | 0.0555556 | start:grasp left glass1 | 0.0410684 |
| sapa_sumduration | 26 | 0.037037 | start:grasp left jigger1 | 0.0259067 |
| variant:sapa_goal_time_sum | 32 | 0.030303 | start:grasp right jigger1 | 0.0231567 |
| variant:optic_length_control | 24 | 0.04 | start:grasp right jigger1 | 0.00897503 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | 24 | 0.04 | start:grasp right jigger1 | 0.00897503 |
| variant:optic_length_x_til_relaxed | — | — | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| **start:grasp right jigger1** | 0.0555463 × γ^1 → 0.052769 | 0.0153677 | 0.0137069 | 15 | 0.205603 / 15 | 0.0137069 |
| start:grasp right glass1 | 0.0555463 × γ^1 → 0.052769 | 0.0104361 | 0.00945772 | 15 | 0.141866 / 15 | 0.00945772 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| **start:grasp right jigger1** | 0.0357143 × γ^1 → 0.0339286 | 0.0100809 | 0.00897503 | 15 | 0.134625 / 15 | 0.00897503 |
| start:grasp right glass1 | 0.0384615 × γ^1 → 0.0365385 | 0.00735043 | 0.00653957 | 15 | 0.0980936 / 15 | 0.00653957 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 1 × γ^1 → 0.95 | 0.8 | 0.704108 | 15 | 10.5616 / 15 | 0.704108 |
| start:grasp left glass1 | 1 × γ^1 → 0.95 | 0.8 | 0.704108 | 15 | 10.5616 / 15 | 0.704108 |
| start:grasp left shaker1 | 1 × γ^1 → 0.95 | 0.785714 | 0.689937 | 14 | 9.65912 / 14 | 0.689937 |
| start:grasp right jigger1 | 1 × γ^1 → 0.95 | 0.642857 | 0.567455 | 14 | 7.94438 / 14 | 0.567455 |
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.785714 | 0.693161 | 14 | 9.70425 / 14 | 0.693161 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| start:close-lid left shaker1 | 1 × γ^1 → 0.95 | 0.571429 | 0.499768 | 14 | 6.99675 / 14 | 0.499768 |
| start:close-lid right shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0555556 × γ^1 → 0.0527778 | 0.0464815 | 0.0408511 | 15 | 0.612766 / 15 | 0.0408511 |
| **start:grasp left glass1** | 0.0555556 × γ^1 → 0.0527778 | 0.0467593 | 0.0410684 | 15 | 0.616026 / 15 | 0.0410684 |
| start:grasp left shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0309524 | 0.0274247 | 14 | 0.383945 / 14 | 0.0274247 |
| start:grasp right jigger1 | 0.0555556 × γ^1 → 0.0527778 | 0.0426587 | 0.0374793 | 14 | 0.52471 / 14 | 0.0374793 |
| start:grasp right glass1 | 0.0555556 × γ^1 → 0.0527778 | 0.0438492 | 0.0386432 | 14 | 0.541005 / 14 | 0.0386432 |
| start:grasp right shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0391595 | 0.0344612 | 14 | 0.482457 / 14 | 0.0344612 |
| start:close-lid left shaker1 | 0.05 × γ^1 → 0.0475 | 0.039881 | 0.035043 | 14 | 0.490602 / 14 | 0.035043 |
| start:close-lid right shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0322421 | 0.0281902 | 14 | 0.394662 / 14 | 0.0281902 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0.04 × γ^1 → 0.038 | 0.0294147 | 0.0259067 | 15 | 0.3886 / 15 | 0.0259067 |
| start:grasp left glass1 | 0.037037 × γ^1 → 0.0351852 | 0.0264842 | 0.0233196 | 14 | 0.326475 / 14 | 0.0233196 |
| start:grasp left shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0229928 | 0.0204291 | 14 | 0.286007 / 14 | 0.0204291 |
| start:grasp right jigger1 | 0.0322581 × γ^1 → 0.0306452 | 0.0293928 | 0.0258646 | 15 | 0.387968 / 15 | 0.0258646 |
| start:grasp right glass1 | 0.037037 × γ^1 → 0.0351852 | 0.0207221 | 0.0182518 | 14 | 0.255525 / 14 | 0.0182518 |
| start:grasp right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0212224 | 0.0186807 | 14 | 0.261529 / 14 | 0.0186807 |
| start:close-lid left shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.025572 | 0.0225041 | 14 | 0.315058 / 14 | 0.0225041 |
| start:close-lid right shaker1 | 0.04 × γ^1 → 0.038 | 0.0256483 | 0.0227172 | 14 | 0.31804 / 14 | 0.0227172 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.030303 × γ^1 → 0.0287879 | 0.0248343 | 0.0218758 | 14 | 0.306262 / 14 | 0.0218758 |
| start:grasp left glass1 | 0.030303 × γ^1 → 0.0287879 | 0.0256677 | 0.0225389 | 15 | 0.338083 / 15 | 0.0225389 |
| start:grasp left shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.016848 | 0.014928 | 14 | 0.208992 / 14 | 0.014928 |
| **start:grasp right jigger1** | 0.030303 × γ^1 → 0.0287879 | 0.0264716 | 0.0231567 | 15 | 0.347351 / 15 | 0.0231567 |
| start:grasp right glass1 | 0.030303 × γ^1 → 0.0287879 | 0.0239386 | 0.0210944 | 14 | 0.295322 / 14 | 0.0210944 |
| start:grasp right shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0213518 | 0.0187894 | 14 | 0.263052 / 14 | 0.0187894 |
| start:close-lid left shaker1 | 0.027027 × γ^1 → 0.0256757 | 0.0217741 | 0.0191299 | 14 | 0.267818 / 14 | 0.0191299 |
| start:close-lid right shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0176146 | 0.0154005 | 14 | 0.215606 / 14 | 0.0154005 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| **start:grasp right jigger1** | 0.0357143 × γ^1 → 0.0339286 | 0.0100809 | 0.00897503 | 15 | 0.134625 / 15 | 0.00897503 |
| start:grasp right glass1 | 0.0384615 × γ^1 → 0.0365385 | 0.00735043 | 0.00653957 | 15 | 0.0980936 / 15 | 0.00653957 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left glass1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| **start:grasp right jigger1** | 0.0357143 × γ^1 → 0.0339286 | 0.0100809 | 0.00897503 | 15 | 0.134625 / 15 | 0.00897503 |
| start:grasp right glass1 | 0.0384615 × γ^1 → 0.0365385 | 0.00735043 | 0.00653957 | 15 | 0.0980936 / 15 | 0.00653957 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · COLIN subproblem solver exited with code -9.
[01;34mNo analytic limits found, not considering limit effects of goal-only operators[00m
Not looking for earlier-is-better time-dependent rewards: no goal limits
13% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 23.000
b (22.000 | 2.000)b (21.000 | 2.001)b (20.000 | 9.005)b (19.000 | 9.005)b (18.000 | 11.005)b (17.000 | 18.009)b (16.000 | 21.010)b (15.000 | 23.011)
