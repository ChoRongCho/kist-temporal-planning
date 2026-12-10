# 03. 두 부품을 각 기계에 놓는 중

모델 시각 3초 · prefix 이벤트 4개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 14 s | 0.731059 | end_place_x0_m0 | 0.609574 |
| temporal_landmark | — | 0 | start_buyimmersion_m0 | 0 |
| optic | — | 0 | start_buyimmersion_m0 | 0 |
| sapa_min_slack | 13 | 0.0714286 | end_place_x1_m1 | 0.0584956 |
| lpg_time_threats | 0 | 1 | start_buyimmersion_m0 | 0.631331 |
| til_relaxed | — | 0 | unsupported_input | — |
| sapa_maxspan | 11 | 0.0833333 | start_buyimmersion_m0 | 0.0511677 |
| sapa_sumduration | 27 | 0.0357143 | end_place_x1_m1 | 0.0282768 |
| variant:sapa_goal_time_sum | 33 | 0.0294118 | start_buyimmersion_m1 | 0.0175867 |
| variant:optic_length_control | — | 0 | start_buyimmersion_m0 | 0 |
| variant:optic_length_x_sapa_slack | — | 0 | start_buyimmersion_m0 | 0 |
| variant:optic_length_x_lpg_threats | — | 0 | start_buyimmersion_m0 | 0 |
| variant:optic_length_x_til_relaxed | — | 0 | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.731059 × γ^1 → 0.694506 | 0.694356 | 0.583332 | 32 | 18.6666 / 32 | 0.583332 |
| start_buyimmersion_m1 | 0.731059 × γ^1 → 0.694506 | 0.670113 | 0.562817 | 32 | 18.0102 / 32 | 0.562817 |
| **end_place_x0_m0** | 0.731059 × γ^1 → 0.694506 | 0.710397 | 0.609574 | 32 | 19.5064 / 32 | 0.609574 |
| end_place_x1_m1 | 0.731059 × γ^1 → 0.694506 | 0.638119 | 0.549515 | 32 | 17.5845 / 32 | 0.549515 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0664062 | 0.0555 | 32 | 1.776 / 32 | 0.0555 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.044308 | 0.0367841 | 32 | 1.17709 / 32 | 0.0367841 |
| end_place_x0_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0486607 | 0.0418084 | 32 | 1.33787 / 32 | 0.0418084 |
| **end_place_x1_m1** | 0.0714286 × γ^1 → 0.0678571 | 0.0686384 | 0.0584956 | 32 | 1.87186 / 32 | 0.0584956 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 1 × γ^1 → 0.95 | 0.75 | 0.631331 | 32 | 20.2026 / 32 | 0.631331 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.625 | 0.523944 | 32 | 16.7662 / 32 | 0.523944 |
| end_place_x0_m0 | 1 × γ^1 → 0.95 | 0.71875 | 0.613986 | 32 | 19.6475 / 32 | 0.613986 |
| end_place_x1_m1 | 1 × γ^1 → 0.95 | 0.53125 | 0.453228 | 32 | 14.5033 / 32 | 0.453228 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.0610712 | 0.0511677 | 32 | 1.63737 / 32 | 0.0511677 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.058545 | 0.0487678 | 32 | 1.56057 / 32 | 0.0487678 |
| end_place_x0_m0 | 0.0909091 × γ^1 → 0.0863636 | 0.0429367 | 0.0367624 | 32 | 1.1764 / 32 | 0.0367624 |
| end_place_x1_m1 | 0.0909091 × γ^1 → 0.0863636 | 0.0485851 | 0.0420507 | 32 | 1.34562 / 32 | 0.0420507 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0357143 × γ^1 → 0.0339286 | 0.0258268 | 0.0216342 | 32 | 0.692294 / 32 | 0.0216342 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.0217743 | 0.0181749 | 32 | 0.581596 / 32 | 0.0181749 |
| end_place_x0_m0 | 0.0357143 × γ^1 → 0.0339286 | 0.0292094 | 0.0250311 | 32 | 0.800995 / 32 | 0.0250311 |
| **end_place_x1_m1** | 0.0357143 × γ^1 → 0.0339286 | 0.0331029 | 0.0282768 | 32 | 0.904859 / 32 | 0.0282768 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0294118 × γ^1 → 0.0279412 | 0.0176495 | 0.0148283 | 32 | 0.474506 / 32 | 0.0148283 |
| **start_buyimmersion_m1** | 0 × γ^1 → 0 | 0.0210443 | 0.0175867 | 32 | 0.562774 / 32 | 0.0175867 |
| end_place_x0_m0 | 0.0357143 × γ^1 → 0.0339286 | 0.0149779 | 0.0129131 | 32 | 0.413218 / 32 | 0.0129131 |
| end_place_x1_m1 | 0.0357143 × γ^1 → 0.0339286 | 0.0202508 | 0.0174544 | 32 | 0.558541 / 32 | 0.0174544 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end_place_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.
