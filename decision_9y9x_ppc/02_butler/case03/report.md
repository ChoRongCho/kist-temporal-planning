# 03. 아침 식사 접시에 담기 완료

모델 시각 1660초 · prefix 이벤트 10개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30580 s | 0.533691 | end:__calendar_3600 | 0.478163 |
| temporal_landmark | — | 0 | start:navigate kitchen bedroom | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:navigate kitchen bedroom | 0.000244248 |
| lpg_time_threats | 0 | 1 | start:navigate kitchen bedroom | 0.4666 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 28800 | 3.4721e-05 | start:navigate kitchen bedroom | 2.06838e-05 |
| sapa_sumduration | 11150 | 8.96781e-05 | start:navigate kitchen bedroom | 4.19237e-05 |
| variant:sapa_goal_time_sum | 80860 | 1.23669e-05 | start:navigate kitchen bedroom | 6.60086e-06 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate kitchen bedroom | 0.536903 × γ^1 → 0.510058 | 0.536884 | 0.459105 | 14 | 5.55285 / 14 | 0.396632 |
| start:navigate kitchen laundry_room | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.45427 | 14 | 5.92247 / 14 | 0.423034 |
| start:navigate kitchen entrance | 0.536903 × γ^1 → 0.510058 | 0.53621 | 0.456861 | 14 | 5.52144 / 14 | 0.394388 |
| start:pick_up shopping_bag1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536444 | 0.462111 | 14 | 6.46956 / 14 | 0.462111 |
| start:pick_up vacuum1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.460816 | 15 | 6.91224 / 15 | 0.460816 |
| start:pick_up mop1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536673 | 0.458933 | 14 | 5.98776 / 14 | 0.427697 |
| start:load_dishwasher pot1 kitchen | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.462495 | 14 | 6.47493 / 14 | 0.462495 |
| start:tidy_room kitchen | 0.536903 × γ^1 → 0.510058 | 0.536673 | 0.462308 | 14 | 6.47231 / 14 | 0.462308 |
| **end:__calendar_3600** | 0.536903 × γ^1 → 0.510058 | 0.536885 | 0.478163 | 15 | 7.17245 / 15 | 0.478163 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:navigate kitchen laundry_room | 0 × γ^1 → 0 | 0 | 0 | 15 | 0 / 15 | 0 |
| start:navigate kitchen entrance | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:load_dishwasher pot1 kitchen | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |
| end:__calendar_3600 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 0.000515198 × γ^1 → 0.000489438 | 0.000315765 | 0.000274067 | 15 | 0.00366372 / 15 | 0.000244248 |
| start:navigate kitchen laundry_room | 0.000515198 × γ^1 → 0.000489438 | 0.000184774 | 0.000160369 | 14 | 0.00224517 / 14 | 0.000160369 |
| start:navigate kitchen entrance | 0.000515198 × γ^1 → 0.000489438 | 0.000239061 | 0.000201493 | 14 | 0.00219962 / 14 | 0.000157116 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.000110686 | 9.33221e-05 | 14 | 0.00130651 / 14 | 9.33221e-05 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.000259651 | 0.000217823 | 14 | 0.00261302 / 14 | 0.000186644 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0.000110686 | 9.17445e-05 | 14 | 0.00128442 / 14 | 9.17445e-05 |
| start:load_dishwasher pot1 kitchen | 0.000515198 × γ^1 → 0.000489438 | 0.000208343 | 0.000177392 | 15 | 0.00266088 / 15 | 0.000177392 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0.0001104 | 8.99212e-05 | 14 | 0.0012589 / 14 | 8.99212e-05 |
| end:__calendar_3600 | 0 × γ^1 → 0 | 0.000183999 | 0.000162738 | 14 | 0.00227834 / 14 | 0.000162738 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 1 × γ^1 → 0.95 | 0.6 | 0.520901 | 15 | 6.99901 / 15 | 0.4666 |
| start:navigate kitchen laundry_room | 1 × γ^1 → 0.95 | 0.357143 | 0.309921 | 14 | 4.33889 / 14 | 0.309921 |
| start:navigate kitchen entrance | 1 × γ^1 → 0.95 | 0.428571 | 0.362129 | 14 | 4.25529 / 14 | 0.30395 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 0.214286 | 0.180661 | 14 | 2.52926 / 14 | 0.180661 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 0.5 | 0.419501 | 14 | 5.05851 / 14 | 0.361322 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 0.214286 | 0.180661 | 14 | 2.52926 / 14 | 0.180661 |
| start:load_dishwasher pot1 kitchen | 1 × γ^1 → 0.95 | 0.4 | 0.340551 | 15 | 5.10827 / 15 | 0.340551 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 0.214286 | 0.174537 | 14 | 2.44352 / 14 | 0.174537 |
| end:__calendar_3600 | 0 × γ^1 → 0 | 0.357143 | 0.315875 | 14 | 4.42225 / 14 | 0.315875 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 3.4721e-05 × γ^1 → 3.2985e-05 | 2.40026e-05 | 2.06838e-05 | 15 | 0.000310256 / 15 | 2.06838e-05 |
| start:navigate kitchen laundry_room | 3.4721e-05 × γ^1 → 3.2985e-05 | 1.65174e-05 | 1.3941e-05 | 14 | 0.000195174 / 14 | 1.3941e-05 |
| start:navigate kitchen entrance | 3.4721e-05 × γ^1 → 3.2985e-05 | 1.53023e-05 | 1.31303e-05 | 14 | 0.000154985 / 14 | 1.10704e-05 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 7.79975e-06 | 6.68731e-06 | 14 | 9.36224e-05 / 14 | 6.68731e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 1.87104e-05 | 1.56511e-05 | 15 | 0.000234766 / 15 | 1.56511e-05 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 7.79975e-06 | 6.57331e-06 | 14 | 9.20264e-05 / 14 | 6.57331e-06 |
| start:load_dishwasher pot1 kitchen | 3.4721e-05 × γ^1 → 3.2985e-05 | 1.52698e-05 | 1.30937e-05 | 14 | 0.000183311 / 14 | 1.30937e-05 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 7.82456e-06 | 6.48059e-06 | 14 | 9.07283e-05 / 14 | 6.48059e-06 |
| end:__calendar_3600 | 0 × γ^1 → 0 | 1.33004e-05 | 1.17634e-05 | 14 | 0.000164688 / 14 | 1.17634e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 8.96781e-05 × γ^1 → 8.51942e-05 | 5.39049e-05 | 4.67933e-05 | 15 | 0.000628856 / 15 | 4.19237e-05 |
| start:navigate kitchen laundry_room | 8.96781e-05 × γ^1 → 8.51942e-05 | 3.20279e-05 | 2.77931e-05 | 14 | 0.000389103 / 14 | 2.77931e-05 |
| start:navigate kitchen entrance | 8.96781e-05 × γ^1 → 8.51942e-05 | 3.84335e-05 | 3.2475e-05 | 14 | 0.000381606 / 14 | 2.72576e-05 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 1.92167e-05 | 1.62013e-05 | 14 | 0.000226819 / 14 | 1.62013e-05 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 4.17229e-05 | 3.5004e-05 | 15 | 0.00052506 / 15 | 3.5004e-05 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 1.91909e-05 | 1.61796e-05 | 14 | 0.000226514 / 14 | 1.61796e-05 |
| start:load_dishwasher pot1 kitchen | 8.96781e-05 × γ^1 → 8.51942e-05 | 3.83317e-05 | 3.26385e-05 | 14 | 0.000456939 / 14 | 3.26385e-05 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 1.9748e-05 | 1.60849e-05 | 14 | 0.000225188 / 14 | 1.60849e-05 |
| end:__calendar_3600 | 0 × γ^1 → 0 | 3.20279e-05 | 2.83271e-05 | 14 | 0.000396579 / 14 | 2.83271e-05 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate kitchen bedroom** | 1.22849e-05 × γ^1 → 1.16706e-05 | 7.61041e-06 | 6.60086e-06 | 15 | 9.90128e-05 / 15 | 6.60086e-06 |
| start:navigate kitchen laundry_room | 1.22638e-05 × γ^1 → 1.16506e-05 | 5.46595e-06 | 4.65007e-06 | 14 | 5.49981e-05 / 14 | 3.92843e-06 |
| start:navigate kitchen entrance | 1.22894e-05 × γ^1 → 1.16749e-05 | 5.38071e-06 | 4.58103e-06 | 14 | 4.43438e-05 / 14 | 3.16741e-06 |
| start:pick_up shopping_bag1 kitchen | 0 × γ^1 → 0 | 5.56916e-06 | 4.65455e-06 | 14 | 6.51636e-05 / 14 | 4.65455e-06 |
| start:pick_up vacuum1 kitchen | 0 × γ^1 → 0 | 2.69274e-06 | 2.30869e-06 | 14 | 3.23217e-05 / 14 | 2.30869e-06 |
| start:pick_up mop1 kitchen | 0 × γ^1 → 0 | 2.75384e-06 | 2.32095e-06 | 14 | 3.24933e-05 / 14 | 2.32095e-06 |
| start:load_dishwasher pot1 kitchen | 1.16549e-05 × γ^1 → 1.10721e-05 | 2.62065e-06 | 2.24733e-06 | 14 | 3.14627e-05 / 14 | 2.24733e-06 |
| start:tidy_room kitchen | 0 × γ^1 → 0 | 5.96486e-06 | 5.00138e-06 | 15 | 7.50206e-05 / 15 | 5.00138e-06 |
| end:__calendar_3600 | 0 × γ^1 → 0 | 5.01438e-06 | 4.48292e-06 | 14 | 6.27609e-05 / 14 | 4.48292e-06 |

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
