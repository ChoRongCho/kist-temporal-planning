# 04. 두 부품 배치 후

모델 시각 4초 · prefix 이벤트 6개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 14 s | 0.731059 | start_move_x0_m0_m1 | 0.575377 |
| temporal_landmark | — | 0 | start_polish_x1_m1 | 0 |
| optic | — | 0 | unsupported_input | — |
| sapa_min_slack | 13 | 0.0714286 | start_polish_x1_m1 | 0.0947773 |
| lpg_time_threats | 0 | 1 | start_polish_x1_m1 | 0.8265 |
| til_relaxed | — | 0 | unsupported_input | — |
| sapa_maxspan | 10 | 0.0909091 | start_polish_x1_m1 | 0.0796021 |
| sapa_sumduration | 27 | 0.0357143 | start_polish_x1_m1 | 0.0473924 |
| variant:sapa_goal_time_sum | 27 | 0.0357143 | start_polish_x1_m1 | 0.0283094 |
| variant:optic_length_control | — | 0 | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | 0 | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | 0 | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start_polish_x1_m1 | 0.66954 × γ^1 → 0.636063 | 0.644334 | 0.567537 | 16 | 9.08059 / 16 | 0.567537 |
| start_spraypaint_x1_m1 | 0.632244 × γ^1 → 0.600632 | 0.583242 | 0.514416 | 16 | 8.23066 / 16 | 0.514416 |
| start_lathe_x0_m0 | 0.731059 × γ^1 → 0.694506 | 0.612053 | 0.542321 | 16 | 8.67714 / 16 | 0.542321 |
| start_grind_x0_m0 | 0.731059 × γ^1 → 0.694506 | 0.606943 | 0.53617 | 16 | 8.57872 / 16 | 0.53617 |
| start_buyimmersion_m0 | 0.731059 × γ^1 → 0.694506 | 0.604441 | 0.536766 | 16 | 8.58825 / 16 | 0.536766 |
| start_buyimmersion_m1 | 0.731059 × γ^1 → 0.694506 | 0.590786 | 0.524236 | 16 | 8.38777 / 16 | 0.524236 |
| **start_move_x0_m0_m1** | 0.731059 × γ^1 → 0.694506 | 0.652967 | 0.575377 | 16 | 9.20603 / 16 | 0.575377 |
| start_move_x1_m1_m0 | 0.632244 × γ^1 → 0.600632 | 0.559607 | 0.496284 | 16 | 7.94054 / 16 | 0.496284 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_polish_x1_m1** | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_spraypaint_x1_m1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_lathe_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_grind_x0_m0 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_buyimmersion_m1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0 | 0 | 16 | 0 / 16 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_polish_x1_m1** | 0.1 × γ^1 → 0.095 | 0.107813 | 0.0947773 | 16 | 1.51644 / 16 | 0.0947773 |
| start_spraypaint_x1_m1 | 0 × γ^1 → 0 | 0.078125 | 0.0683926 | 16 | 1.09428 / 16 | 0.0683926 |
| start_lathe_x0_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0774554 | 0.0678593 | 16 | 1.08575 / 16 | 0.0678593 |
| start_grind_x0_m0 | 0.0714286 × γ^1 → 0.0678571 | 0.0785714 | 0.0688162 | 16 | 1.10106 / 16 | 0.0688162 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.0435268 | 0.0378023 | 16 | 0.604836 / 16 | 0.0378023 |
| start_buyimmersion_m1 | 0.0714286 × γ^1 → 0.0678571 | 0.0573661 | 0.0504338 | 16 | 0.80694 / 16 | 0.0504338 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0846997 | 0.0738079 | 16 | 1.18093 / 16 | 0.0738079 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0.087155 | 0.0764415 | 16 | 1.22306 / 16 | 0.0764415 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_polish_x1_m1** | 1 × γ^1 → 0.95 | 0.9375 | 0.8265 | 16 | 13.224 / 16 | 0.8265 |
| start_spraypaint_x1_m1 | 0 × γ^1 → 0 | 0.6875 | 0.600727 | 16 | 9.61163 / 16 | 0.600727 |
| start_lathe_x0_m0 | 1 × γ^1 → 0.95 | 0.5 | 0.442937 | 16 | 7.087 / 16 | 0.442938 |
| start_grind_x0_m0 | 1 × γ^1 → 0.95 | 0.75 | 0.660102 | 16 | 10.5616 / 16 | 0.660102 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.6875 | 0.600727 | 16 | 9.61163 / 16 | 0.600727 |
| start_buyimmersion_m1 | 1 × γ^1 → 0.95 | 0.6875 | 0.614977 | 16 | 9.83962 / 16 | 0.614977 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.6875 | 0.600727 | 16 | 9.61163 / 16 | 0.600727 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0.4375 | 0.380742 | 16 | 6.09187 / 16 | 0.380742 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_polish_x1_m1** | 0.0666667 × γ^1 → 0.0633333 | 0.0909684 | 0.0796021 | 16 | 1.27363 / 16 | 0.0796021 |
| start_spraypaint_x1_m1 | 0 × γ^1 → 0 | 0.0463617 | 0.0405035 | 16 | 0.648056 / 16 | 0.0405035 |
| start_lathe_x0_m0 | 0.0909091 × γ^1 → 0.0863636 | 0.0345091 | 0.0301135 | 16 | 0.481817 / 16 | 0.0301135 |
| start_grind_x0_m0 | 0.0909091 × γ^1 → 0.0863636 | 0.0472938 | 0.0416851 | 16 | 0.666962 / 16 | 0.0416851 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.048262 | 0.0431804 | 16 | 0.690887 / 16 | 0.0431804 |
| start_buyimmersion_m1 | 0.0909091 × γ^1 → 0.0863636 | 0.0533725 | 0.0473191 | 16 | 0.757106 / 16 | 0.0473191 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0520945 | 0.0457876 | 16 | 0.732602 / 16 | 0.0457876 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0.0373133 | 0.0323944 | 16 | 0.51831 / 16 | 0.0323944 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_polish_x1_m1** | 0.047619 × γ^1 → 0.0452381 | 0.0538971 | 0.0473924 | 16 | 0.758278 / 16 | 0.0473924 |
| start_spraypaint_x1_m1 | 0 × γ^1 → 0 | 0.0320464 | 0.0279246 | 16 | 0.446794 / 16 | 0.0279246 |
| start_lathe_x0_m0 | 0.0384615 × γ^1 → 0.0365385 | 0.0338116 | 0.0297718 | 16 | 0.476349 / 16 | 0.0297718 |
| start_grind_x0_m0 | 0.04 × γ^1 → 0.038 | 0.0369617 | 0.0323395 | 16 | 0.517432 / 16 | 0.0323395 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.0232652 | 0.0206056 | 16 | 0.32969 / 16 | 0.0206056 |
| start_buyimmersion_m1 | 0.0357143 × γ^1 → 0.0339286 | 0.0361175 | 0.0318136 | 16 | 0.509018 / 16 | 0.0318136 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.0310281 | 0.0268378 | 16 | 0.429404 / 16 | 0.0268378 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0.0169268 | 0.014736 | 16 | 0.235775 / 16 | 0.014736 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start_polish_x1_m1** | 0.0217391 × γ^1 → 0.0206522 | 0.0323864 | 0.0283094 | 16 | 0.45295 / 16 | 0.0283094 |
| start_spraypaint_x1_m1 | 0 × γ^1 → 0 | 0.0213863 | 0.0185677 | 16 | 0.297083 / 16 | 0.0185677 |
| start_lathe_x0_m0 | 0.03125 × γ^1 → 0.0296875 | 0.0135482 | 0.0120964 | 16 | 0.193542 / 16 | 0.0120964 |
| start_grind_x0_m0 | 0.0294118 × γ^1 → 0.0279412 | 0.0192379 | 0.0170099 | 16 | 0.272158 / 16 | 0.0170099 |
| start_buyimmersion_m0 | 0 × γ^1 → 0 | 0.0182395 | 0.016102 | 16 | 0.257631 / 16 | 0.016102 |
| start_buyimmersion_m1 | 0.0357143 × γ^1 → 0.0339286 | 0.00871322 | 0.00767725 | 16 | 0.122836 / 16 | 0.00767725 |
| start_move_x0_m0_m1 | 0 × γ^1 → 0 | 0.017666 | 0.0155648 | 16 | 0.249037 / 16 | 0.0155648 |
| start_move_x1_m1_m0 | 0 × γ^1 → 0 | 0.0181174 | 0.0156906 | 16 | 0.25105 / 16 | 0.0156906 |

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

`decision` · Pending action 52 has conditional end effects with several possible guards in reference replay
