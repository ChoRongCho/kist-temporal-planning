# 02. 부품 x1을 기계 m1 쪽으로 옮긴 뒤

모델 시각 3초 · prefix 이벤트 2개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 14 s | 0.731059 | start_place_x0_m0 | 0.618614 |
| temporal_landmark | 11 | 0.0833333 | start_buyimmersion_m0 | 0.0367119 |
| optic | 28 | 0.0344828 | unsupported_input | — |
| sapa_min_slack | 13 | 0.0714286 | start_move_x1_m1_m0 | 0.0701917 |
| lpg_time_threats | 0 | 1 | start_move_x1_m1_m0 | 0.632063 |
| til_relaxed | 0.001 | 0.999001 | unsupported_input | — |
| sapa_maxspan | 11 | 0.0833333 | start_place_x0_m0 | 0.0499534 |
| sapa_sumduration | 23 | 0.0416667 | start_move_x0_m0_m1 | 0.0227268 |
| variant:sapa_goal_time_sum | 25 | 0.0384615 | start_buyimmersion_m1 | 0.0196016 |
| variant:optic_length_control | 28 | 0.0344828 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | 405 | 0.00246305 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | 28 | 0.0344828 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | 28.029 | 0.0344483 | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.731059 × γ^1 → 0.694506 | 0.68518 | 0.599185 | 22 | 13.1821 / 22 | 0.599185 |
| start_buyimmersion_m1 | 0.731059 × γ^1 → 0.694506 | 0.636569 | 0.555854 | 21 | 11.6729 / 21 | 0.555854 |
| **start_place_x0_m0** | 0.731059 × γ^1 → 0.694506 | 0.715889 | 0.618614 | 22 | 13.6095 / 22 | 0.618614 |
| start_place_x1_m1 | 0.731059 × γ^1 → 0.694506 | 0.669083 | 0.580597 | 21 | 12.1925 / 21 | 0.580597 |
| start_move_x0_m0_m1 | 0.686184 × γ^1 → 0.651875 | 0.615654 | 0.533117 | 21 | 11.1955 / 21 | 0.533117 |
| start_move_x1_m1_m0 | 0.632244 × γ^1 → 0.600632 | 0.539061 | 0.467811 | 21 | 9.82403 / 21 | 0.467811 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_buyimmersion_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.042011 | 0.0367119 | 22 | 0.807662 / 22 | 0.0367119 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.0412534 | 0.0355406 | 22 | 0.781893 / 22 | 0.0355406 |
| start_place_x0_m0 | 0.0833333 × γ^1 → 0.0791667 | 0.031746 | 0.0274247 | 21 | 0.575918 / 21 | 0.0274247 |
| start_place_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0 | 0 | 21 | 0 / 21 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0637618 | 0.0554851 | 21 | 1.16519 / 21 | 0.0554851 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.0711252 | 0.0619448 | 22 | 1.36278 / 22 | 0.0619448 |
| start_place_x0_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0525903 | 0.0455664 | 21 | 0.956894 / 21 | 0.0455664 |
| start_place_x1_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.0408163 | 0.0356246 | 21 | 0.748117 / 21 | 0.0356246 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0668677 | 0.0572806 | 21 | 1.20289 / 21 | 0.0572806 |
| **start_move_x1_m1_m0** | 0.125 × γ^1 → 0.11875 | 0.0803571 | 0.0701917 | 22 | 1.54422 / 22 | 0.0701917 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 1 × γ^1 → 0.95 | 0.571429 | 0.500786 | 21 | 10.5165 / 21 | 0.500786 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.52381 | 0.457696 | 21 | 9.61163 / 21 | 0.457696 |
| start_place_x0_m0 | 1 × γ^1 → 0.95 | 0.666667 | 0.580292 | 21 | 12.1861 / 21 | 0.580292 |
| start_place_x1_m1 | 1 × γ^1 → 0.95 | 0.666667 | 0.57406 | 21 | 12.0553 / 21 | 0.57406 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.727273 | 0.625802 | 22 | 13.7676 / 22 | 0.625802 |
| **start_move_x1_m1_m0** | 1 × γ^1 → 0.95 | 0.727273 | 0.632063 | 22 | 13.9054 / 22 | 0.632063 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN-TRH preprocessing removed (buyimmersion_m0 m0); the requested prefix has no reference heuristic value.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0833333 × γ^1 → 0.0791667 | 0.0486772 | 0.0427827 | 21 | 0.898436 / 21 | 0.0427827 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.0404762 | 0.0353837 | 21 | 0.743058 / 21 | 0.0353837 |
| **start_place_x0_m0** | 0.0833333 × γ^1 → 0.0791667 | 0.0578512 | 0.0499534 | 22 | 1.09897 / 22 | 0.0499534 |
| start_place_x1_m1 | 0.0833333 × γ^1 → 0.0791667 | 0.0486291 | 0.0421292 | 21 | 0.884713 / 21 | 0.0421292 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0551136 | 0.0473727 | 22 | 1.0422 / 22 | 0.0473727 |
| start_move_x1_m1_m0 | 0.0555556 × γ^1 → 0.0527778 | 0.044246 | 0.0382831 | 21 | 0.803946 / 21 | 0.0382831 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0416667 × γ^1 → 0.0395833 | 0.025862 | 0.0226418 | 22 | 0.498119 / 22 | 0.0226418 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0.0253276 | 0.022078 | 21 | 0.463637 / 21 | 0.022078 |
| start_place_x0_m0 | 0.0384615 × γ^1 → 0.0365385 | 0.0197193 | 0.0170863 | 21 | 0.358811 / 21 | 0.0170863 |
| start_place_x1_m1 | 0.0384615 × γ^1 → 0.0365385 | 0.0227292 | 0.0197361 | 21 | 0.414459 / 21 | 0.0197361 |
| **start_move_x0_m0_m1** | 0 × γ^1 → 0 | 0.026512 | 0.0227268 | 22 | 0.49999 / 22 | 0.0227268 |
| start_move_x1_m1_m0 | 0.0333333 × γ^1 → 0.0316667 | 0.0245743 | 0.0214403 | 21 | 0.450247 / 21 | 0.0214403 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_buyimmersion_m0 | 0.0384615 × γ^1 → 0.0365385 | 0.0200551 | 0.0175482 | 21 | 0.368511 / 21 | 0.0175482 |
| **start_buyimmersion_m1** | 0 × γ^1 → 0 | 0.0224555 | 0.0196016 | 22 | 0.431235 / 22 | 0.0196016 |
| start_place_x0_m0 | 0.0333333 × γ^1 → 0.0316667 | 0.0227909 | 0.019555 | 22 | 0.43021 / 22 | 0.019555 |
| start_place_x1_m1 | 0.0333333 × γ^1 → 0.0316667 | 0.0161388 | 0.0140133 | 21 | 0.294279 / 21 | 0.0140133 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0202792 | 0.0174691 | 21 | 0.366851 / 21 | 0.0174691 |
| start_move_x1_m1_m0 | 0.0238095 × γ^1 → 0.022619 | 0.0176325 | 0.0153943 | 21 | 0.32328 / 21 | 0.0153943 |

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
