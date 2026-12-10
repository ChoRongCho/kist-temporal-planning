# 04. 지거에 진을 따른 뒤

모델 시각 7초 · prefix 이벤트 6개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp right glass1 | 0 |
| optic | — | 0 | start:grasp right glass1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:grasp right shaker1 | 0.5535 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 20 | 0.047619 | start:grasp right glass1 | 0.0283142 |
| sapa_sumduration | 30 | 0.0322581 | start:close-lid right shaker1 | 0.0194176 |
| variant:sapa_goal_time_sum | 38 | 0.025641 | start:grasp right glass1 | 0.0152385 |
| variant:optic_length_control | — | 0 | start:grasp right glass1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:grasp right glass1 | 0 |
| variant:optic_length_x_til_relaxed | — | — | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:empty-shot left jigger1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:empty-shot left jigger1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.611111 | 0.539125 | 18 | 9.70425 / 18 | 0.539125 |
| **start:grasp right shaker1** | 1 × γ^1 → 0.95 | 0.631579 | 0.5535 | 19 | 10.5165 / 19 | 0.5535 |
| start:leave left jigger1 | 1 × γ^1 → 0.95 | 0.555556 | 0.488986 | 18 | 8.80175 / 18 | 0.488986 |
| start:empty-shot left jigger1 gin | 1 × γ^1 → 0.95 | 0.631579 | 0.5535 | 19 | 10.5165 / 19 | 0.5535 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 1 × γ^1 → 0.95 | 0.611111 | 0.526841 | 18 | 9.48314 / 18 | 0.526841 |
| start:close-lid right shaker1 | 1 × γ^1 → 0.95 | 0.444444 | 0.391215 | 18 | 7.04188 / 18 | 0.391215 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0.047619 × γ^1 → 0.0452381 | 0.0322373 | 0.0283142 | 19 | 0.537969 / 19 | 0.0283142 |
| start:grasp right shaker1 | 0.0434783 × γ^1 → 0.0413043 | 0.0207524 | 0.0181357 | 18 | 0.326442 / 18 | 0.0181357 |
| start:leave left jigger1 | 0.0434783 × γ^1 → 0.0413043 | 0.0246147 | 0.0216547 | 18 | 0.389785 / 18 | 0.0216547 |
| start:empty-shot left jigger1 gin | 0.047619 × γ^1 → 0.0452381 | 0.0303849 | 0.0267358 | 19 | 0.50798 / 19 | 0.0267358 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0.047619 × γ^1 → 0.0452381 | 0.0244633 | 0.0213441 | 18 | 0.384194 / 18 | 0.0213441 |
| start:close-lid right shaker1 | 0.047619 × γ^1 → 0.0452381 | 0.0255833 | 0.0223975 | 18 | 0.403155 / 18 | 0.0223975 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.0322581 × γ^1 → 0.0306452 | 0.0186583 | 0.0164184 | 18 | 0.295532 / 18 | 0.0164184 |
| start:grasp right shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.0160158 | 0.0140714 | 18 | 0.253286 / 18 | 0.0140714 |
| start:leave left jigger1 | 0.0344828 × γ^1 → 0.0327586 | 0.0208703 | 0.018384 | 19 | 0.349297 / 19 | 0.018384 |
| start:empty-shot left jigger1 gin | 0.030303 × γ^1 → 0.0287879 | 0.0178192 | 0.0156066 | 18 | 0.280919 / 18 | 0.0156066 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0.037037 × γ^1 → 0.0351852 | 0.0213086 | 0.018499 | 18 | 0.332982 / 18 | 0.018499 |
| **start:close-lid right shaker1** | 0.0344828 × γ^1 → 0.0327586 | 0.0222754 | 0.0194176 | 19 | 0.368934 / 19 | 0.0194176 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0.025641 × γ^1 → 0.024359 | 0.0173502 | 0.0152385 | 19 | 0.289532 / 19 | 0.0152385 |
| start:grasp right shaker1 | 0.0232558 × γ^1 → 0.022093 | 0.0111613 | 0.00975335 | 18 | 0.17556 / 18 | 0.00975335 |
| start:leave left jigger1 | 0.0232558 × γ^1 → 0.022093 | 0.0131849 | 0.011599 | 18 | 0.208782 / 18 | 0.011599 |
| start:empty-shot left jigger1 gin | 0.025641 × γ^1 → 0.024359 | 0.0163773 | 0.01441 | 19 | 0.273791 / 19 | 0.01441 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0.025641 × γ^1 → 0.024359 | 0.0132067 | 0.0115222 | 18 | 0.2074 / 18 | 0.0115222 |
| start:close-lid right shaker1 | 0.025641 × γ^1 → 0.024359 | 0.0137453 | 0.0120334 | 18 | 0.216601 / 18 | 0.0120334 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:empty-shot left jigger1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 19 | 0 / 19 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:empty-shot left jigger1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:pour-first-ingredient left jigger1 shaker1 gin | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 18 | 0 / 18 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · COLIN subproblem solver exited with code -9.
[01;34mNo analytic limits found, not considering limit effects of goal-only operators[00m
Not looking for earlier-is-better time-dependent rewards: no goal limits
13% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 23.000
b (22.000 | 2.000)b (21.000 | 2.001)b (20.000 | 9.005)b (19.000 | 9.005)b (18.000 | 11.005)b (17.000 | 18.009)b (16.000 | 21.010)b (15.000 | 23.011)
