# 09. x1 침지 도장 진행 중

모델 시각 14초 · prefix 이벤트 17개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 21 s | 0.610804 | end_buyimmersion_m0 | 0.41902 |
| temporal_landmark | — | 0 | end_buyimmersion_m0 | 0.0689149 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | 6 | 0.142857 | end_buyimmersion_m0 | 0.216017 |
| lpg_time_threats | 0 | 1 | end_buyimmersion_m0 | 0.731459 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 7 | 0.125 | end_buyimmersion_m0 | 0.225445 |
| sapa_sumduration | 6 | 0.142857 | end_buyimmersion_m0 | 0.25675 |
| variant:sapa_goal_time_sum | 20 | 0.047619 | end_buyimmersion_m0 | 0.19166 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | 0 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 0.610804 × γ^1 → 0.580264 | 0.511316 | 0.41902 | 128 | 53.6345 / 128 | 0.41902 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 0 × γ^1 → 0 | 0 | 0.0689149 | 128 | 8.8211 / 128 | 0.0689149 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 0.142857 × γ^1 → 0.135714 | 0.231633 | 0.216017 | 128 | 27.6501 / 128 | 0.216017 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 1 × γ^1 → 0.95 | 0.957983 | 0.731459 | 128 | 93.6268 / 128 | 0.731459 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 0.125 × γ^1 → 0.11875 | 0.233208 | 0.225445 | 128 | 28.857 / 128 | 0.225445 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 0.142857 × γ^1 → 0.135714 | 0.304249 | 0.25675 | 128 | 32.864 / 128 | 0.25675 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_buyimmersion_m0** | 0.047619 × γ^1 → 0.0452381 | 0.172539 | 0.19166 | 128 | 24.5325 / 128 | 0.19166 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.
