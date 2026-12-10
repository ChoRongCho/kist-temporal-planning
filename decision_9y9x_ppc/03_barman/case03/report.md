# 03. 지거를 든 뒤

모델 시각 4초 · prefix 이벤트 4개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp right glass1 | 0 |
| optic | — | 0 | start:grasp right glass1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:fill-jigger jigger1 tonic left tonic-dispenser | 0.713687 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 15 | 0.0625 | start:grasp right glass1 | 0.0385303 |
| sapa_sumduration | 26 | 0.037037 | start:place-on-rinser left jigger1 rinser1 | 0.0239378 |
| variant:sapa_goal_time_sum | 28 | 0.0344828 | start:grasp right glass1 | 0.0211285 |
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
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.625 | 0.55293 | 16 | 8.84688 / 16 | 0.55293 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.6875 | 0.606516 | 16 | 9.70425 / 16 | 0.606516 |
| start:leave left jigger1 | 1 × γ^1 → 0.95 | 0.625 | 0.547289 | 16 | 8.75662 / 16 | 0.547289 |
| start:fill-jigger jigger1 gin left gin-dispenser | 1 × γ^1 → 0.95 | 0.6875 | 0.606516 | 16 | 9.70425 / 16 | 0.606516 |
| **start:fill-jigger jigger1 tonic left tonic-dispenser** | 1 × γ^1 → 0.95 | 0.8125 | 0.713687 | 16 | 11.419 / 16 | 0.713687 |
| start:close-lid right shaker1 | 1 × γ^1 → 0.95 | 0.625 | 0.55293 | 16 | 8.84688 / 16 | 0.55293 |
| start:place-on-rinser left jigger1 rinser1 | 1 × γ^1 → 0.95 | 0.75 | 0.660102 | 16 | 10.5616 / 16 | 0.660102 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0.0625 × γ^1 → 0.059375 | 0.0437715 | 0.0385303 | 16 | 0.616484 / 16 | 0.0385303 |
| start:grasp right shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0328136 | 0.028894 | 16 | 0.462303 / 16 | 0.028894 |
| start:leave left jigger1 | 0.0555556 × γ^1 → 0.0527778 | 0.0351562 | 0.0309338 | 16 | 0.49494 / 16 | 0.0309338 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0.05 × γ^1 → 0.0475 | 0.0398081 | 0.0350029 | 16 | 0.560046 / 16 | 0.0350029 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0.0588235 × γ^1 → 0.0558824 | 0.0331243 | 0.0293476 | 16 | 0.469562 / 16 | 0.0293476 |
| start:close-lid right shaker1 | 0.0625 × γ^1 → 0.059375 | 0.0433375 | 0.0382974 | 16 | 0.612758 / 16 | 0.0382974 |
| start:place-on-rinser left jigger1 rinser1 | 0.05 × γ^1 → 0.0475 | 0.0403646 | 0.0353201 | 16 | 0.565121 / 16 | 0.0353201 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp right glass1 | 0.037037 × γ^1 → 0.0351852 | 0.0264449 | 0.0233851 | 16 | 0.374162 / 16 | 0.0233851 |
| start:grasp right shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.0250365 | 0.0220743 | 16 | 0.353189 / 16 | 0.0220743 |
| start:leave left jigger1 | 0.04 × γ^1 → 0.038 | 0.0254005 | 0.0223311 | 16 | 0.357297 / 16 | 0.0223311 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0.0357143 × γ^1 → 0.0339286 | 0.0213791 | 0.0189865 | 16 | 0.303784 / 16 | 0.0189865 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0.0416667 × γ^1 → 0.0395833 | 0.0270768 | 0.0238087 | 16 | 0.380939 / 16 | 0.0238087 |
| start:close-lid right shaker1 | 0.04 × γ^1 → 0.038 | 0.023318 | 0.0205311 | 16 | 0.328498 / 16 | 0.0205311 |
| **start:place-on-rinser left jigger1 rinser1** | 0.0322581 × γ^1 → 0.0306452 | 0.027345 | 0.0239378 | 16 | 0.383005 / 16 | 0.0239378 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0.0344828 × γ^1 → 0.0327586 | 0.0240023 | 0.0211285 | 16 | 0.338056 / 16 | 0.0211285 |
| start:grasp right shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0173279 | 0.0152703 | 16 | 0.244324 / 16 | 0.0152703 |
| start:leave left jigger1 | 0.030303 × γ^1 → 0.0287879 | 0.0189959 | 0.0167184 | 16 | 0.267495 / 16 | 0.0167184 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0.027027 × γ^1 → 0.0256757 | 0.0219253 | 0.0192708 | 16 | 0.308334 / 16 | 0.0192708 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0.0322581 × γ^1 → 0.0306452 | 0.0223788 | 0.0197043 | 16 | 0.315268 / 16 | 0.0197043 |
| start:close-lid right shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.0237411 | 0.0209796 | 16 | 0.335674 / 16 | 0.0209796 |
| start:place-on-rinser left jigger1 rinser1 | 0.027027 × γ^1 → 0.0256757 | 0.0198096 | 0.0173694 | 16 | 0.27791 / 16 | 0.0173694 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp right glass1** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:leave left jigger1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 gin left gin-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:fill-jigger jigger1 tonic left tonic-dispenser | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start:place-on-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · COLIN subproblem solver exited with code -9.
[01;34mNo analytic limits found, not considering limit effects of goal-only operators[00m
Not looking for earlier-is-better time-dependent rewards: no goal limits
13% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 23.000
b (22.000 | 2.000)b (21.000 | 2.001)b (20.000 | 9.005)b (19.000 | 9.005)b (18.000 | 11.005)b (17.000 | 18.009)b (16.000 | 21.010)b (15.000 | 23.011)
