# 09. 벌통을 닫을 수 있는 TIL 직후

모델 시각 12600초 · prefix 이벤트 68개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | start:close_hive hive1 depot | 0.854724 |
| temporal_landmark | — | 0 | start:close_hive hive1 depot | 0.771875 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 580 | 0.00172117 | start:close_hive hive1 depot | 0.831405 |
| lpg_time_threats | 0 | 1 | start:close_hive hive1 depot | 0.915934 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 20 | 0.047619 | start:close_hive hive1 depot | 0.775626 |
| sapa_sumduration | 20 | 0.047619 | start:close_hive hive1 depot | 0.862863 |
| variant:sapa_goal_time_sum | 40 | 0.0243902 | start:close_hive hive1 depot | 0.802584 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.501183 × γ^1 → 0.476124 | 0.498491 | 0.412706 | 32 | 13.2066 / 32 | 0.412706 |
| start:navigate depot row2 | 0.501183 × γ^1 → 0.476124 | 0.498897 | 0.417377 | 32 | 13.3561 / 32 | 0.417377 |
| start:navigate depot packing | 0.501183 × γ^1 → 0.476124 | 0.497796 | 0.412005 | 32 | 13.1841 / 32 | 0.412005 |
| **start:close_hive hive1 depot** | 0.505236 × γ^1 → 0.479975 | 0.501848 | 0.854724 | 32 | 27.3512 / 32 | 0.854724 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:navigate depot row2 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| **start:close_hive hive1 depot** | 0 × γ^1 → 0 | 0 | 0.771875 | 32 | 24.7 / 32 | 0.771875 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.00188324 × γ^1 → 0.00178908 | 0.00195006 | 0.0015518 | 32 | 0.0496576 / 32 | 0.0015518 |
| start:navigate depot row2 | 0.00188324 × γ^1 → 0.00178908 | 0.00172889 | 0.00140862 | 32 | 0.0450758 / 32 | 0.00140862 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.00171446 | 0.0013857 | 32 | 0.0443424 / 32 | 0.0013857 |
| **start:close_hive hive1 depot** | 0 × γ^1 → 0 | 0.00142411 | 0.831405 | 32 | 26.605 / 32 | 0.831405 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 1 × γ^1 → 0.95 | 0.96875 | 0.776934 | 32 | 24.8619 / 32 | 0.776934 |
| start:navigate depot row2 | 1 × γ^1 → 0.95 | 0.9375 | 0.767975 | 32 | 24.5752 / 32 | 0.767975 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.875 | 0.705931 | 32 | 22.5898 / 32 | 0.705931 |
| **start:close_hive hive1 depot** | 0 × γ^1 → 0 | 0.666667 | 0.915934 | 32 | 29.3099 / 32 | 0.915934 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.0140845 × γ^1 → 0.0133803 | 0.0219874 | 0.0411052 | 32 | 1.31537 / 32 | 0.0411052 |
| start:navigate depot row2 | 0.0140845 × γ^1 → 0.0133803 | 0.0199326 | 0.0161855 | 32 | 0.517935 / 32 | 0.0161855 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.0193355 | 0.0392984 | 32 | 1.25755 / 32 | 0.0392984 |
| **start:close_hive hive1 depot** | 0 × γ^1 → 0 | 0.0229153 | 0.775626 | 32 | 24.82 / 32 | 0.775626 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.0217391 × γ^1 → 0.0206522 | 0.0563691 | 0.067087 | 32 | 2.14679 / 32 | 0.067087 |
| start:navigate depot row2 | 0.0217391 × γ^1 → 0.0206522 | 0.0585601 | 0.0466604 | 32 | 1.49313 / 32 | 0.0466604 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.052555 | 0.0412551 | 32 | 1.32016 / 32 | 0.0412551 |
| **start:close_hive hive1 depot** | 0 × γ^1 → 0 | 0.0231194 | 0.862863 | 32 | 27.6116 / 32 | 0.862863 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate depot row1 | 0.00414938 × γ^1 → 0.00394191 | 0.00884001 | 0.0310853 | 32 | 0.994729 / 32 | 0.0310853 |
| start:navigate depot row2 | 0.00414938 × γ^1 → 0.00394191 | 0.00656702 | 0.00534315 | 32 | 0.170981 / 32 | 0.00534315 |
| start:navigate depot packing | 0 × γ^1 → 0 | 0.00695441 | 0.00563623 | 32 | 0.180359 / 32 | 0.00563623 |
| **start:close_hive hive1 depot** | 0 × γ^1 → 0 | 0.00736768 | 0.802584 | 32 | 25.6827 / 32 | 0.802584 |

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
