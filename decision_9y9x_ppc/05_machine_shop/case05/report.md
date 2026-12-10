# 05. 연삭과 연마가 동시에 진행 중

모델 시각 4초 · prefix 이벤트 8개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 18 s | 0.66954 | start_buyimmersion_m0 | 0.528899 |
| temporal_landmark | — | 0 | end_grind_x0_m0 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | 9 | 0.1 | end_grind_x0_m0 | 0.101426 |
| lpg_time_threats | 0 | 1 | end_grind_x0_m0 | 0.697341 |
| til_relaxed | — | 0 | unsupported_input | — |
| sapa_maxspan | 14 | 0.0666667 | end_grind_x0_m0 | 0.0717759 |
| sapa_sumduration | 17 | 0.0555556 | start_buyimmersion_m1 | 0.0481672 |
| variant:sapa_goal_time_sum | 51 | 0.0192308 | end_grind_x0_m0 | 0.0301228 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | 0 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | 0 | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_grind_x0_m0 | 0.66954 × γ^1 → 0.636063 | 0.612832 | 0.528051 | 43 | 22.7062 / 43 | 0.528051 |
| **start_buyimmersion_m0** | 0.66954 × γ^1 → 0.636063 | 0.645515 | 0.528899 | 42 | 22.2138 / 42 | 0.528899 |
| start_buyimmersion_m1 | 0.66954 × γ^1 → 0.636063 | 0.653586 | 0.532611 | 43 | 22.5156 / 43 | 0.523619 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_grind_x0_m0** | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0 | 0 | 43 | 0 / 43 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 42 | 0 / 42 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_grind_x0_m0** | 0.1 × γ^1 → 0.095 | 0.118282 | 0.101426 | 43 | 4.36134 / 43 | 0.101426 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.077584 | 0.0630583 | 43 | 2.71151 / 43 | 0.0630583 |
| start_buyimmersion_m1 | 0.1 × γ^1 → 0.095 | 0.0755952 | 0.0618702 | 42 | 2.59855 / 42 | 0.0618702 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_grind_x0_m0** | 1 × γ^1 → 0.95 | 0.813953 | 0.697341 | 43 | 29.9857 / 43 | 0.697341 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.744186 | 0.602854 | 43 | 25.9227 / 43 | 0.602854 |
| start_buyimmersion_m1 | 1 × γ^1 → 0.95 | 0.714286 | 0.586805 | 42 | 24.6458 / 42 | 0.586805 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (past0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_grind_x0_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.0837503 | 0.0717759 | 43 | 3.08637 / 43 | 0.0717759 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.0726098 | 0.0585592 | 43 | 2.51805 / 43 | 0.0585592 |
| start_buyimmersion_m1 | 0.0666667 × γ^1 → 0.0633333 | 0.0702003 | 0.0576657 | 42 | 2.42196 / 42 | 0.0576657 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| end_grind_x0_m0 | 0.0555556 × γ^1 → 0.0527778 | 0.0531977 | 0.0458919 | 43 | 1.97335 / 43 | 0.0458919 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.055011 | 0.0448056 | 42 | 1.88184 / 42 | 0.0448056 |
| **start_buyimmersion_m1** | 0.0769231 × γ^1 → 0.0730769 | 0.0591182 | 0.0481672 | 43 | 2.07119 / 43 | 0.0481672 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **end_grind_x0_m0** | 0.0294118 × γ^1 → 0.0279412 | 0.0351879 | 0.0301228 | 43 | 1.29528 / 43 | 0.0301228 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.0252083 | 0.0204025 | 43 | 0.877306 / 43 | 0.0204025 |
| start_buyimmersion_m1 | 0.0192308 × γ^1 → 0.0182692 | 0.0247876 | 0.0202301 | 42 | 0.849664 / 42 | 0.0202301 |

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

`decision` · COLIN-TRH preprocessing removed (past0); the requested prefix has no reference heuristic value.
