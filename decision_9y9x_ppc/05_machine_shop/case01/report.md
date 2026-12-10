# 01. 초기 상태

모델 시각 0초 · prefix 이벤트 0개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 14 s | 0.731059 | start_move_x1_m0_m1 | 0.593352 |
| temporal_landmark | 14 | 0.0666667 | start_buyimmersion_m1 | 0.039849 |
| optic | 32 | 0.030303 | unsupported_input | — |
| sapa_min_slack | 13 | 0.0714286 | start_buyimmersion_m0 | 0.0550615 |
| lpg_time_threats | 0 | 1 | start_move_x1_m0_m1 | 0.632063 |
| til_relaxed | 0.001 | 0.999001 | unsupported_input | — |
| sapa_maxspan | 14 | 0.0666667 | start_move_x1_m0_m1 | 0.0410685 |
| sapa_sumduration | 29 | 0.0333333 | start_buyimmersion_m1 | 0.0233203 |
| variant:sapa_goal_time_sum | 30 | 0.0322581 | start_place_x0_m0 | 0.0171034 |
| variant:optic_length_control | 32 | 0.030303 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | 461 | 0.0021645 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | 32 | 0.030303 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | 32.033 | 0.0302728 | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.731059 × γ^1 → 0.694506 | 0.654598 | 0.57339 | 21 | 12.0412 / 21 | 0.57339 |
| start_buyimmersion_m1 | 0.731059 × γ^1 → 0.694506 | 0.656846 | 0.575419 | 21 | 12.0838 / 21 | 0.575419 |
| start_place_x0_m0 | 0.731059 × γ^1 → 0.694506 | 0.681368 | 0.590898 | 21 | 12.4089 / 21 | 0.590898 |
| start_place_x1_m0 | 0.716761 × γ^1 → 0.680923 | 0.681624 | 0.58788 | 22 | 12.9334 / 22 | 0.58788 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.588936 | 0.509436 | 21 | 10.6982 / 21 | 0.509436 |
| **start_move_x1_m0_m1** | 0.686184 × γ^1 → 0.651875 | 0.687657 | 0.593352 | 22 | 13.0538 / 22 | 0.593352 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0666667 × γ^1 → 0.0633333 | 0.0427716 | 0.0373622 | 21 | 0.784607 / 21 | 0.0373622 |
| **start_buyimmersion_m1** | 0 × γ^1 → 0 | 0.0457071 | 0.039849 | 22 | 0.876678 / 22 | 0.039849 |
| start_place_x0_m0 | 0.0666667 × γ^1 → 0.0633333 | 0.031746 | 0.0275266 | 21 | 0.578059 / 21 | 0.0275266 |
| start_place_x1_m0 | 0.0625 × γ^1 → 0.059375 | 0.0436275 | 0.0379524 | 22 | 0.834954 / 22 | 0.0379524 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0396397 | 0.0343443 | 21 | 0.721229 / 21 | 0.0343443 |
| start_move_x1_m0_m1 | 0.0666667 × γ^1 → 0.0633333 | 0.0430839 | 0.0370361 | 21 | 0.777759 / 21 | 0.0370361 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0.0714286 × γ^1 → 0.0678571 | 0.0633111 | 0.0550615 | 22 | 1.21135 / 22 | 0.0550615 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.061274 | 0.0533999 | 22 | 1.1748 / 22 | 0.0533999 |
| start_place_x0_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0508547 | 0.0440312 | 21 | 0.924656 / 21 | 0.0440312 |
| start_place_x1_m0 | 0.0769231 × γ^1 → 0.0730769 | 0.0410589 | 0.0353363 | 21 | 0.742063 / 21 | 0.0353363 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0581049 | 0.0499913 | 21 | 1.04982 / 21 | 0.0499913 |
| start_move_x1_m0_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.0544218 | 0.047443 | 21 | 0.996304 / 21 | 0.047443 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 1 × γ^1 → 0.95 | 0.571429 | 0.500786 | 21 | 10.5165 / 21 | 0.500786 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.47619 | 0.416869 | 21 | 8.75425 / 21 | 0.416869 |
| start_place_x0_m0 | 1 × γ^1 → 0.95 | 0.666667 | 0.57825 | 21 | 12.1433 / 21 | 0.57825 |
| start_place_x1_m0 | 1 × γ^1 → 0.95 | 0.666667 | 0.572019 | 21 | 12.0124 / 21 | 0.572019 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.727273 | 0.625802 | 22 | 13.7676 / 22 | 0.625802 |
| **start_move_x1_m0_m1** | 1 × γ^1 → 0.95 | 0.727273 | 0.632063 | 22 | 13.9054 / 22 | 0.632063 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0666667 × γ^1 → 0.0633333 | 0.0427716 | 0.0373622 | 21 | 0.784607 / 21 | 0.0373622 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.0457071 | 0.039849 | 22 | 0.876678 / 22 | 0.039849 |
| start_place_x0_m0 | 0.0666667 × γ^1 → 0.0633333 | 0.031746 | 0.0275266 | 21 | 0.578059 / 21 | 0.0275266 |
| start_place_x1_m0 | 0.0625 × γ^1 → 0.059375 | 0.0430594 | 0.0376049 | 21 | 0.789703 / 21 | 0.0376049 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0396397 | 0.0343443 | 21 | 0.721229 / 21 | 0.0343443 |
| **start_move_x1_m0_m1** | 0.0666667 × γ^1 → 0.0633333 | 0.0479437 | 0.0410685 | 22 | 0.903507 / 22 | 0.0410685 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0333333 × γ^1 → 0.0316667 | 0.0195258 | 0.017039 | 21 | 0.35782 / 21 | 0.017039 |
| **start_buyimmersion_m1** | 0 × γ^1 → 0 | 0.0267287 | 0.0233203 | 22 | 0.513047 / 22 | 0.0233203 |
| start_place_x0_m0 | 0.03125 × γ^1 → 0.0296875 | 0.0175036 | 0.015046 | 21 | 0.315967 / 21 | 0.015046 |
| start_place_x1_m0 | 0.030303 × γ^1 → 0.0287879 | 0.0244668 | 0.0213024 | 21 | 0.44735 / 21 | 0.0213024 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0224852 | 0.0193462 | 21 | 0.40627 / 21 | 0.0193462 |
| start_move_x1_m0_m1 | 0.037037 × γ^1 → 0.0351852 | 0.0267054 | 0.0230593 | 22 | 0.507305 / 22 | 0.0230593 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0322581 × γ^1 → 0.0306452 | 0.0150888 | 0.0132625 | 21 | 0.278512 / 21 | 0.0132625 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.013439 | 0.0117568 | 21 | 0.246893 / 21 | 0.0117568 |
| **start_place_x0_m0** | 0.0285714 × γ^1 → 0.0271429 | 0.019857 | 0.0171034 | 22 | 0.376275 / 22 | 0.0171034 |
| start_place_x1_m0 | 0.0227273 × γ^1 → 0.0215909 | 0.0177265 | 0.0154064 | 21 | 0.323534 / 21 | 0.0154064 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0177081 | 0.0152 | 21 | 0.319199 / 21 | 0.0152 |
| start_move_x1_m0_m1 | 0.0322581 × γ^1 → 0.0306452 | 0.0191262 | 0.0165544 | 22 | 0.364196 / 22 | 0.0165544 |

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

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.
