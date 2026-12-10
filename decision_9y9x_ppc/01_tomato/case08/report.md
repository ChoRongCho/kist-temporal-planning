# 08. 포장 장소에 바구니를 내려놓은 뒤

모델 시각 370초 · prefix 이벤트 50개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | 12620 s | 0.505236 | end:__calendar_600 | 0.454203 |
| temporal_landmark | — | 0 | start:navigate packing depot | 0 |
| optic | — | — | unsupported_input | — |
| sapa_min_slack | 230 | 0.004329 | start:pack_tomato t03 basket1 box1 packing | 0.00264318 |
| lpg_time_threats | 0 | 1 | start:pack_tomato t05 basket1 box1 packing | 0.795598 |
| til_relaxed | — | — | unsupported_input | — |
| sapa_maxspan | 12250 | 8.1626e-05 | start:pack_tomato t03 basket1 box1 packing | 6.56259e-05 |
| sapa_sumduration | 420 | 0.0023753 | start:pack_tomato t02 basket1 box1 packing | 0.00235994 |
| variant:sapa_goal_time_sum | 24840 | 4.0256e-05 | start:pack_tomato t05 basket1 box1 packing | 3.21781e-05 |
| variant:optic_length_control | — | — | unsupported_input | — |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | — | unsupported_input | — |
| variant:optic_length_x_til_relaxed | — | — | unsupported_input | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate packing depot | 0.503627 × γ^1 → 0.478446 | 0.504968 | 0.43342 | 12 | 4.78953 / 12 | 0.399127 |
| start:navigate packing row1 | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.438794 | 13 | 5.70432 / 13 | 0.438794 |
| start:navigate packing row2 | 0.505236 × γ^1 → 0.479975 | 0.504865 | 0.436716 | 13 | 5.6773 / 13 | 0.436716 |
| start:load_basket basket1 packing | 0.505236 × γ^1 → 0.479975 | 0.505113 | 0.436934 | 13 | 5.68014 / 13 | 0.436934 |
| start:pack_tomato t01 basket1 box1 packing | 0.505236 × γ^1 → 0.479975 | 0.504617 | 0.436509 | 13 | 5.67462 / 13 | 0.436509 |
| start:pack_tomato t02 basket1 box1 packing | 0.503627 × γ^1 → 0.478446 | 0.505102 | 0.435334 | 12 | 5.22401 / 12 | 0.435334 |
| start:pack_tomato t03 basket1 box1 packing | 0.505236 × γ^1 → 0.479975 | 0.505113 | 0.436928 | 13 | 5.68007 / 13 | 0.436928 |
| start:pack_tomato t04 basket1 box1 packing | 0.503627 × γ^1 → 0.478446 | 0.504741 | 0.434937 | 13 | 5.65419 / 13 | 0.434937 |
| start:pack_tomato t05 basket1 box1 packing | 0.505236 × γ^1 → 0.479975 | 0.505236 | 0.43362 | 13 | 5.63706 / 13 | 0.43362 |
| **end:__calendar_600** | 0.505236 × γ^1 → 0.479975 | 0.505113 | 0.454203 | 13 | 5.90463 / 13 | 0.454203 |

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:navigate packing depot** | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:navigate packing row1 | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:navigate packing row2 | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:load_basket basket1 packing | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:pack_tomato t01 basket1 box1 packing | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:pack_tomato t02 basket1 box1 packing | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:pack_tomato t03 basket1 box1 packing | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:pack_tomato t04 basket1 box1 packing | 0 × γ^1 → 0 | 0 | 0 | 13 | 0 / 13 | 0 |
| start:pack_tomato t05 basket1 box1 packing | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate packing depot | 0.004329 × γ^1 → 0.00411255 | 0.00286205 | 0.00250137 | 13 | 0.0325178 / 13 | 0.00250137 |
| start:navigate packing row1 | 0.004329 × γ^1 → 0.00411255 | 0.00224763 | 0.0019637 | 13 | 0.0255281 / 13 | 0.0019637 |
| start:navigate packing row2 | 0 × γ^1 → 0 | 0.00252905 | 0.00217982 | 13 | 0.0283377 / 13 | 0.00217982 |
| start:load_basket basket1 packing | 0 × γ^1 → 0 | 0.00203571 | 0.00176153 | 12 | 0.0211384 / 12 | 0.00176153 |
| start:pack_tomato t01 basket1 box1 packing | 0 × γ^1 → 0 | 0.0026934 | 0.00234977 | 13 | 0.030547 / 13 | 0.00234977 |
| start:pack_tomato t02 basket1 box1 packing | 0.004329 × γ^1 → 0.00411255 | 0.0025258 | 0.00221391 | 13 | 0.0287808 / 13 | 0.00221391 |
| **start:pack_tomato t03 basket1 box1 packing** | 0.004329 × γ^1 → 0.00411255 | 0.0030264 | 0.00264318 | 13 | 0.0343613 / 13 | 0.00264318 |
| start:pack_tomato t04 basket1 box1 packing | 0.004329 × γ^1 → 0.00411255 | 0.0030409 | 0.00263857 | 13 | 0.0343015 / 13 | 0.00263857 |
| start:pack_tomato t05 basket1 box1 packing | 0.004329 × γ^1 → 0.00411255 | 0.0030409 | 0.00263857 | 13 | 0.0343015 / 13 | 0.00263857 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.00157774 | 0.00141744 | 12 | 0.0170093 / 12 | 0.00141744 |

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate packing depot | 1 × γ^1 → 0.95 | 0.769231 | 0.656925 | 13 | 7.72552 / 13 | 0.594271 |
| start:navigate packing row1 | 1 × γ^1 → 0.95 | 0.769231 | 0.666991 | 13 | 7.85638 / 13 | 0.604337 |
| start:navigate packing row2 | 0 × γ^1 → 0 | 0.692308 | 0.593914 | 13 | 7.72089 / 13 | 0.593914 |
| start:load_basket basket1 packing | 0 × γ^1 → 0 | 0.416667 | 0.357428 | 12 | 4.28913 / 12 | 0.357428 |
| start:pack_tomato t01 basket1 box1 packing | 0 × γ^1 → 0 | 0.769231 | 0.663338 | 13 | 8.62339 / 13 | 0.663338 |
| start:pack_tomato t02 basket1 box1 packing | 1 × γ^1 → 0.95 | 0.923077 | 0.7923 | 13 | 10.2999 / 13 | 0.7923 |
| start:pack_tomato t03 basket1 box1 packing | 1 × γ^1 → 0.95 | 0.846154 | 0.729646 | 13 | 9.48539 / 13 | 0.729646 |
| start:pack_tomato t04 basket1 box1 packing | 1 × γ^1 → 0.95 | 0.769231 | 0.666991 | 13 | 8.67089 / 13 | 0.666991 |
| **start:pack_tomato t05 basket1 box1 packing** | 1 × γ^1 → 0.95 | 0.923077 | 0.795598 | 13 | 10.3428 / 13 | 0.795598 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.583333 | 0.526458 | 12 | 6.3175 / 12 | 0.526458 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`setup` · Reference PDDL projection cannot represent a trigger-relative mandatory automatic start at the same timestamp; it would allow delaying the timer.

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate packing depot | 8.1626e-05 × γ^1 → 7.75447e-05 | 5.78282e-05 | 4.95893e-05 | 13 | 0.000644661 / 13 | 4.95893e-05 |
| start:navigate packing row1 | 8.1626e-05 × γ^1 → 7.75447e-05 | 6.42272e-05 | 5.59227e-05 | 13 | 0.000726995 / 13 | 5.59227e-05 |
| start:navigate packing row2 | 0 × γ^1 → 0 | 6.35614e-05 | 5.42457e-05 | 13 | 0.000705194 / 13 | 5.42457e-05 |
| start:load_basket basket1 packing | 0 × γ^1 → 0 | 3.44682e-05 | 2.95635e-05 | 12 | 0.000354762 / 12 | 2.95635e-05 |
| start:pack_tomato t01 basket1 box1 packing | 0 × γ^1 → 0 | 5.51182e-05 | 4.69859e-05 | 12 | 0.000563831 / 12 | 4.69859e-05 |
| start:pack_tomato t02 basket1 box1 packing | 8.1626e-05 × γ^1 → 7.75447e-05 | 6.34516e-05 | 5.44444e-05 | 13 | 0.000707778 / 13 | 5.44444e-05 |
| **start:pack_tomato t03 basket1 box1 packing** | 8.1626e-05 × γ^1 → 7.75447e-05 | 7.61449e-05 | 6.56259e-05 | 13 | 0.000853137 / 13 | 6.56259e-05 |
| start:pack_tomato t04 basket1 box1 packing | 8.1626e-05 × γ^1 → 7.75447e-05 | 7.61449e-05 | 6.53419e-05 | 13 | 0.000849444 / 13 | 6.53419e-05 |
| start:pack_tomato t05 basket1 box1 packing | 8.1626e-05 × γ^1 → 7.75447e-05 | 6.34516e-05 | 5.47332e-05 | 13 | 0.000711532 / 13 | 5.47332e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 7.04163e-05 | 6.2972e-05 | 13 | 0.000818636 / 13 | 6.2972e-05 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate packing depot | 0.0023753 × γ^1 → 0.00225653 | 0.00200022 | 0.00174184 | 13 | 0.0226439 / 13 | 0.00174184 |
| start:navigate packing row1 | 0.00240385 × γ^1 → 0.00228365 | 0.00158367 | 0.00136889 | 12 | 0.0164267 / 12 | 0.00136889 |
| start:navigate packing row2 | 0 × γ^1 → 0 | 0.00194365 | 0.00166829 | 13 | 0.0216878 / 13 | 0.00166829 |
| start:load_basket basket1 packing | 0 × γ^1 → 0 | 0.00102602 | 0.000895321 | 12 | 0.0107438 / 12 | 0.000895321 |
| start:pack_tomato t01 basket1 box1 packing | 0 × γ^1 → 0 | 0.00171165 | 0.00148418 | 13 | 0.0192943 / 13 | 0.00148418 |
| **start:pack_tomato t02 basket1 box1 packing** | 0.00277008 × γ^1 → 0.00263158 | 0.00274971 | 0.00235994 | 13 | 0.0306793 / 13 | 0.00235994 |
| start:pack_tomato t03 basket1 box1 packing | 0.00277008 × γ^1 → 0.00263158 | 0.00267481 | 0.00229468 | 13 | 0.0298308 / 13 | 0.00229468 |
| start:pack_tomato t04 basket1 box1 packing | 0.00302115 × γ^1 → 0.00287009 | 0.00255826 | 0.00219958 | 13 | 0.0285945 / 13 | 0.00219958 |
| start:pack_tomato t05 basket1 box1 packing | 0.00277008 × γ^1 → 0.00263158 | 0.00230177 | 0.00199799 | 13 | 0.0259738 / 13 | 0.00199799 |
| end:__calendar_600 | 0 × γ^1 → 0 | 0.00193512 | 0.00172772 | 13 | 0.0224603 / 13 | 0.00172772 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:navigate packing depot | 3.96967e-05 × γ^1 → 3.77119e-05 | 3.08755e-05 | 2.6767e-05 | 13 | 0.000347971 / 13 | 2.6767e-05 |
| start:navigate packing row1 | 3.96574e-05 × γ^1 → 3.76745e-05 | 3.1395e-05 | 2.73361e-05 | 13 | 0.000355369 / 13 | 2.73361e-05 |
| start:navigate packing row2 | 0 × γ^1 → 0 | 2.68821e-05 | 2.30621e-05 | 12 | 0.000276745 / 12 | 2.30621e-05 |
| start:load_basket basket1 packing | 0 × γ^1 → 0 | 1.98304e-05 | 1.68767e-05 | 12 | 0.00020252 / 12 | 1.68767e-05 |
| start:pack_tomato t01 basket1 box1 packing | 0 × γ^1 → 0 | 2.78869e-05 | 2.39248e-05 | 13 | 0.000311022 / 13 | 2.39248e-05 |
| start:pack_tomato t02 basket1 box1 packing | 3.99186e-05 × γ^1 → 3.79226e-05 | 3.10913e-05 | 2.66804e-05 | 13 | 0.000346845 / 13 | 2.66804e-05 |
| start:pack_tomato t03 basket1 box1 packing | 3.99186e-05 × γ^1 → 3.79226e-05 | 3.71327e-05 | 3.20034e-05 | 13 | 0.000416044 / 13 | 3.20034e-05 |
| start:pack_tomato t04 basket1 box1 packing | 3.99186e-05 × γ^1 → 3.79226e-05 | 3.10707e-05 | 2.68059e-05 | 13 | 0.000348476 / 13 | 2.68059e-05 |
| **start:pack_tomato t05 basket1 box1 packing** | 3.99186e-05 × γ^1 → 3.79226e-05 | 3.71817e-05 | 3.21781e-05 | 13 | 0.000418316 / 13 | 3.21781e-05 |
| end:__calendar_600 | 0 × γ^1 → 0 | 3.43048e-05 | 3.06742e-05 | 13 | 0.000398765 / 13 | 3.06742e-05 |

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
