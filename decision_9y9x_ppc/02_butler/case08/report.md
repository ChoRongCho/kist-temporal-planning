# 08. 식료품을 담은 뒤 결제 전

모델 시각 10050초 · prefix 이벤트 71개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 30460 s | 0.536903 | start:pay_for_groceries groceries1 shop | 0.425657 |
| temporal_landmark | — | 0 | start:navigate shop entrance | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 1940 | 0.000515198 | start:pick_up shopping_bag1 shop | 0.000287054 |
| lpg_time_threats | 0 | 1 | start:pick_up shopping_bag1 shop | 0.557171 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 20410 | 4.89932e-05 | end:__calendar_14400 | 3.68444e-05 |
| sapa_sumduration | 3790 | 0.000263783 | start:pay_for_groceries groceries1 shop | 0.000155405 |
| variant:sapa_goal_time_sum | 45445 | 2.20041e-05 | start:pay_for_groceries groceries1 shop | 1.63017e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 0.536903 × γ^1 → 0.510058 | 0.520125 | 0.420918 | 32 | 11.742 / 32 | 0.366937 |
| start:pick_up shopping_bag1 shop | 0.536903 × γ^1 → 0.510058 | 0.520125 | 0.420883 | 32 | 11.7628 / 32 | 0.367586 |
| **start:pay_for_groceries groceries1 shop** | 0.536903 × γ^1 → 0.510058 | 0.536903 | 0.425657 | 32 | 13.621 / 32 | 0.425657 |
| end:__calendar_14400 | 0.536903 × γ^1 → 0.510058 | 0.46969 | 0.390203 | 32 | 12.4865 / 32 | 0.390203 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate shop entrance** | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:pick_up shopping_bag1 shop | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| start:pay_for_groceries groceries1 shop | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0 | 0 | 32 | 0 / 32 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 0.000515198 × γ^1 → 0.000489438 | 0.000354199 | 0.000288503 | 32 | 0.00883345 / 32 | 0.000276045 |
| **start:pick_up shopping_bag1 shop** | 0.000515198 × γ^1 → 0.000489438 | 0.000402499 | 0.000325738 | 32 | 0.00918571 / 32 | 0.000287054 |
| start:pay_for_groceries groceries1 shop | 0.000515198 × γ^1 → 0.000489438 | 0.000305899 | 0.000244364 | 32 | 0.00781964 / 32 | 0.000244364 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.000273699 | 0.000227973 | 32 | 0.00729515 / 32 | 0.000227973 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 1 × γ^1 → 0.95 | 0.6875 | 0.559984 | 32 | 17.1457 / 32 | 0.535804 |
| **start:pick_up shopping_bag1 shop** | 1 × γ^1 → 0.95 | 0.78125 | 0.632258 | 32 | 17.8295 / 32 | 0.557171 |
| start:pay_for_groceries groceries1 shop | 1 × γ^1 → 0.95 | 0.59375 | 0.47431 | 32 | 15.1779 / 32 | 0.47431 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.53125 | 0.442496 | 32 | 14.1599 / 32 | 0.442496 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 4.89932e-05 × γ^1 → 4.65435e-05 | 4.73356e-05 | 3.78276e-05 | 32 | 0.00112813 / 32 | 3.52541e-05 |
| start:pick_up shopping_bag1 shop | 4.89932e-05 × γ^1 → 4.65435e-05 | 4.36603e-05 | 3.51168e-05 | 32 | 0.000965575 / 32 | 3.01742e-05 |
| start:pay_for_groceries groceries1 shop | 4.89932e-05 × γ^1 → 4.65435e-05 | 3.74876e-05 | 2.9926e-05 | 32 | 0.000957631 / 32 | 2.9926e-05 |
| **end:__calendar_14400** | 0 × γ^1 → 0 | 4.45726e-05 | 3.68444e-05 | 32 | 0.00117902 / 32 | 3.68444e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 0.000263783 × γ^1 → 0.000250594 | 0.000189465 | 0.000153959 | 32 | 0.00452164 / 32 | 0.000141301 |
| start:pick_up shopping_bag1 shop | 0.000263783 × γ^1 → 0.000250594 | 0.000181416 | 0.000146988 | 32 | 0.00407974 / 32 | 0.000127492 |
| **start:pay_for_groceries groceries1 shop** | 0.000268025 × γ^1 → 0.000254623 | 0.00019572 | 0.000155405 | 32 | 0.00497297 / 32 | 0.000155405 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 0.000140267 | 0.000116831 | 32 | 0.00373859 / 32 | 0.000116831 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate shop entrance | 2.08938e-05 × γ^1 → 1.98491e-05 | 1.663e-05 | 1.34324e-05 | 32 | 0.000391985 / 32 | 1.22495e-05 |
| start:pick_up shopping_bag1 shop | 2.19462e-05 × γ^1 → 2.08489e-05 | 1.78056e-05 | 1.43768e-05 | 32 | 0.000404789 / 32 | 1.26497e-05 |
| **start:pay_for_groceries groceries1 shop** | 2.18312e-05 × γ^1 → 2.07396e-05 | 2.0818e-05 | 1.63017e-05 | 32 | 0.000521656 / 32 | 1.63017e-05 |
| end:__calendar_14400 | 0 × γ^1 → 0 | 1.81851e-05 | 1.50252e-05 | 32 | 0.000480807 / 32 | 1.50252e-05 |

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
