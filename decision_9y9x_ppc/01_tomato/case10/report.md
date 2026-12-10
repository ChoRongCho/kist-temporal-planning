# 10. 벌통 닫기 진행 중

모델 시각 12600초 · prefix 이벤트 69개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:close_hive hive1 depot | 0.93117 |
| temporal_landmark | — | 0 | end:close_hive hive1 depot | 0.896152 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 580 | 0.00172117 | end:close_hive hive1 depot | 0.896284 |
| lpg_time_threats | 0 | 1 | end:close_hive hive1 depot | 0.963224 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 20 | 0.047619 | end:close_hive hive1 depot | 0.897734 |
| sapa_sumduration | 0 | 1 | end:close_hive hive1 depot | 0.904813 |
| variant:sapa_goal_time_sum | 60 | 0.0163934 | end:close_hive hive1 depot | 0.896746 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0.500044 | 0.93117 | 128 | 119.19 / 128 | 0.93117 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0 | 0.896152 | 128 | 114.708 / 128 | 0.896152 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0.00150948 | 0.896284 | 128 | 114.724 / 128 | 0.896284 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0.769231 | 0.963224 | 128 | 123.293 / 128 | 0.963224 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0.0177598 | 0.897734 | 128 | 114.91 / 128 | 0.897734 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0.095366 | 0.904813 | 128 | 115.816 / 128 | 0.904813 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end:close_hive hive1 depot** | 1 × γ^0 → 1 | 0.00660633 | 0.896746 | 128 | 114.784 / 128 | 0.896746 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.
