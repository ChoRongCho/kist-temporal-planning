# 09. 느린 젓기와 컵 지지가 동시에 진행 중

모델 시각 15초 · prefix 이벤트 19개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | end:hold-cup left cup1 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | end:hold-cup left cup1 | 0.491664 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 12 | 0.0769231 | end:stir-slow-task right spoon1 cup1 | 0.0589914 |
| sapa_sumduration | 6 | 0.142857 | end:stir-slow-task right spoon1 cup1 | 0.0720618 |
| variant:sapa_goal_time_sum | 25 | 0.0384615 | end:stir-slow-task right spoon1 cup1 | 0.0453402 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:hold-cup left cup1** | 0 × γ^1 → 0 | 0 | 0 | 64 | 0 / 64 | 0 |
| end:stir-slow-task right spoon1 cup1 | 0 × γ^1 → 0 | 0 | 0 | 64 | 0 / 64 | 0 |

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
| **end:hold-cup left cup1** | 1 × γ^1 → 0.95 | 0.625 | 0.491664 | 64 | 31.4665 / 64 | 0.491664 |
| end:stir-slow-task right spoon1 cup1 | 1 × γ^1 → 0.95 | 0.53125 | 0.427518 | 64 | 27.3611 / 64 | 0.427518 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
55% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 16.000
b (15.000 | 8.000)b (14.000 | 8.000)b (13.000 | 8.000)b (12.000 | 12.002)b (11.000 | 17.003)b (10.000 | 17.003)b (8.000 | 17.003)b (7.000 | 17.003)
Resorting to best-first search
b (15.000 | 8.000)b (15.000 | 3.000)b (14.000 | 8.000)b (13.000 | 8.000)b (11.000 | 16.001)b (10.000 | 16.001)b (8.000 | 16.005)b (7.000 | 24.002)b (7.000 | 17.003)b (7.000 | 16.004)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end:hold-cup left cup1 | 0.142857 × γ^1 → 0.135714 | 0.069919 | 0.0545921 | 64 | 3.49389 / 64 | 0.0545921 |
| **end:stir-slow-task right spoon1 cup1** | 0.142857 × γ^1 → 0.135714 | 0.0744858 | 0.0589914 | 64 | 3.77545 / 64 | 0.0589914 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end:hold-cup left cup1 | 0.142857 × γ^1 → 0.135714 | 0.0929412 | 0.0719288 | 64 | 4.60344 / 64 | 0.0719288 |
| **end:stir-slow-task right spoon1 cup1** | 0.142857 × γ^1 → 0.135714 | 0.0902798 | 0.0720618 | 64 | 4.61196 / 64 | 0.0720618 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end:hold-cup left cup1 | 0.125 × γ^1 → 0.11875 | 0.0580557 | 0.0450386 | 64 | 2.88247 / 64 | 0.0450386 |
| **end:stir-slow-task right spoon1 cup1** | 0.125 × γ^1 → 0.11875 | 0.0562398 | 0.0453402 | 64 | 2.90177 / 64 | 0.0453402 |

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

`decision` · COLIN subproblem solver exited with code -9.
55% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 16.000
b (15.000 | 8.000)b (14.000 | 8.000)b (13.000 | 8.000)b (12.000 | 12.002)b (11.000 | 17.003)b (10.000 | 17.003)b (8.000 | 17.003)b (7.000 | 17.003)
Resorting to best-first search
b (15.000 | 8.000)b (15.000 | 3.000)b (14.000 | 8.000)b (13.000 | 8.000)b (11.000 | 16.001)b (10.000 | 16.001)b (8.000 | 16.005)b (7.000 | 24.002)b (7.000 | 17.003)b (7.000 | 16.004)
