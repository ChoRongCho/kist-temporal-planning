# 06. 지거를 린서에 놓은 뒤

모델 시각 11초 · prefix 이벤트 10개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:grasp left glass1 | 0 |
| optic | — | 0 | start:grasp left glass1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:press-rinser right rinser1 jigger1 | 0.741 |
| til_relaxed | — | — | response_timeout | — |
| sapa_maxspan | 16 | 0.0588235 | start:close-lid right shaker1 | 0.04197 |
| sapa_sumduration | 24 | 0.04 | start:press-rinser right rinser1 jigger1 | 0.0337075 |
| variant:sapa_goal_time_sum | 30 | 0.0322581 | start:close-lid right shaker1 | 0.0229501 |
| variant:optic_length_control | — | 0 | start:grasp left glass1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:grasp left glass1 | 0 |
| variant:optic_length_x_til_relaxed | — | — | response_timeout | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser left rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser right rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser left rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser right rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 1 × γ^1 → 0.95 | 0.75 | 0.662031 | 12 | 7.94438 / 12 | 0.662031 |
| start:grasp left shaker1 | 1 × γ^1 → 0.95 | 0.833333 | 0.73724 | 12 | 8.84688 / 12 | 0.73724 |
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.75 | 0.662031 | 12 | 7.94438 / 12 | 0.662031 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.75 | 0.665792 | 12 | 7.9895 / 12 | 0.665792 |
| start:close-lid left shaker1 | 1 × γ^1 → 0.95 | 0.833333 | 0.73724 | 12 | 8.84688 / 12 | 0.73724 |
| start:close-lid right shaker1 | 1 × γ^1 → 0.95 | 0.636364 | 0.56633 | 11 | 6.22963 / 11 | 0.56633 |
| start:press-rinser left rinser1 jigger1 | 1 × γ^1 → 0.95 | 0.636364 | 0.56633 | 11 | 6.22963 / 11 | 0.56633 |
| **start:press-rinser right rinser1 jigger1** | 1 × γ^1 → 0.95 | 0.833333 | 0.741 | 12 | 8.892 / 12 | 0.741 |
| start:take-from-rinser left jigger1 rinser1 | 1 × γ^1 → 0.95 | 0.75 | 0.665792 | 12 | 7.9895 / 12 | 0.665792 |
| start:take-from-rinser right jigger1 rinser1 | 1 × γ^1 → 0.95 | 0.545455 | 0.488386 | 11 | 5.37225 / 11 | 0.488386 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 0.0555556 × γ^1 → 0.0527778 | 0.0417527 | 0.0370292 | 12 | 0.44435 / 12 | 0.0370292 |
| start:grasp left shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0413636 | 0.0367079 | 12 | 0.440495 / 12 | 0.0367079 |
| start:grasp right glass1 | 0.0588235 × γ^1 → 0.0558824 | 0.0422973 | 0.0373235 | 12 | 0.447882 / 12 | 0.0373235 |
| start:grasp right shaker1 | 0.0526316 × γ^1 → 0.05 | 0.0461673 | 0.0408039 | 12 | 0.489647 / 12 | 0.0408039 |
| start:close-lid left shaker1 | 0.0588235 × γ^1 → 0.0558824 | 0.0357444 | 0.0317894 | 11 | 0.349684 / 11 | 0.0317894 |
| **start:close-lid right shaker1** | 0.0588235 × γ^1 → 0.0558824 | 0.0474716 | 0.04197 | 12 | 0.50364 / 12 | 0.04197 |
| start:press-rinser left rinser1 jigger1 | 0.0526316 × γ^1 → 0.05 | 0.029899 | 0.0267285 | 11 | 0.294013 / 11 | 0.0267285 |
| start:press-rinser right rinser1 jigger1 | 0.0526316 × γ^1 → 0.05 | 0.0471108 | 0.0416167 | 12 | 0.499401 / 12 | 0.0416167 |
| start:take-from-rinser left jigger1 rinser1 | 0.0526316 × γ^1 → 0.05 | 0.0454076 | 0.0401293 | 12 | 0.481551 / 12 | 0.0401293 |
| start:take-from-rinser right jigger1 rinser1 | 0.0526316 × γ^1 → 0.05 | 0.039372 | 0.0348475 | 11 | 0.383323 / 11 | 0.0348475 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 0.0434783 × γ^1 → 0.0413043 | 0.0355623 | 0.0315749 | 12 | 0.378899 / 12 | 0.0315749 |
| start:grasp left shaker1 | 0.04 × γ^1 → 0.038 | 0.0241141 | 0.0216197 | 11 | 0.237816 / 11 | 0.0216197 |
| start:grasp right glass1 | 0.0434783 × γ^1 → 0.0413043 | 0.0306793 | 0.027113 | 12 | 0.325356 / 12 | 0.027113 |
| start:grasp right shaker1 | 0.0322581 × γ^1 → 0.0306452 | 0.0211555 | 0.0189161 | 11 | 0.208077 / 11 | 0.0189161 |
| start:close-lid left shaker1 | 0.04 × γ^1 → 0.038 | 0.0294772 | 0.0261796 | 12 | 0.314155 / 12 | 0.0261796 |
| start:close-lid right shaker1 | 0.0434783 × γ^1 → 0.0413043 | 0.0307156 | 0.0273343 | 12 | 0.328011 / 12 | 0.0273343 |
| start:press-rinser left rinser1 jigger1 | 0.0454545 × γ^1 → 0.0431818 | 0.0285444 | 0.0251517 | 12 | 0.30182 / 12 | 0.0251517 |
| **start:press-rinser right rinser1 jigger1** | 0.0454545 × γ^1 → 0.0431818 | 0.0380682 | 0.0337075 | 12 | 0.404489 / 12 | 0.0337075 |
| start:take-from-rinser left jigger1 rinser1 | 0.0434783 × γ^1 → 0.0413043 | 0.02645 | 0.0235523 | 11 | 0.259076 / 11 | 0.0235523 |
| start:take-from-rinser right jigger1 rinser1 | 0.04 × γ^1 → 0.038 | 0.0282813 | 0.0251504 | 12 | 0.301805 / 12 | 0.0251504 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left glass1 | 0.030303 × γ^1 → 0.0287879 | 0.0227831 | 0.0202039 | 12 | 0.242446 / 12 | 0.0202039 |
| start:grasp left shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0225575 | 0.0200178 | 12 | 0.240214 / 12 | 0.0200178 |
| start:grasp right glass1 | 0.0322581 × γ^1 → 0.0306452 | 0.023109 | 0.0203909 | 12 | 0.244691 / 12 | 0.0203909 |
| start:grasp right shaker1 | 0.0285714 × γ^1 → 0.0271429 | 0.0251827 | 0.0222552 | 12 | 0.267062 / 12 | 0.0222552 |
| start:close-lid left shaker1 | 0.0322581 × γ^1 → 0.0306452 | 0.0195224 | 0.0173613 | 11 | 0.190974 / 11 | 0.0173613 |
| **start:close-lid right shaker1** | 0.0322581 × γ^1 → 0.0306452 | 0.0259601 | 0.0229501 | 12 | 0.275401 / 12 | 0.0229501 |
| start:press-rinser left rinser1 jigger1 | 0.0285714 × γ^1 → 0.0271429 | 0.0163089 | 0.0145775 | 11 | 0.160352 / 11 | 0.0145775 |
| start:press-rinser right rinser1 jigger1 | 0.0285714 × γ^1 → 0.0271429 | 0.0257545 | 0.022748 | 12 | 0.272976 / 12 | 0.022748 |
| start:take-from-rinser left jigger1 rinser1 | 0.0285714 × γ^1 → 0.0271429 | 0.0247312 | 0.0218542 | 12 | 0.26225 / 12 | 0.0218542 |
| start:take-from-rinser right jigger1 rinser1 | 0.0285714 × γ^1 → 0.0271429 | 0.0214292 | 0.0189651 | 11 | 0.208616 / 11 | 0.0189651 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser left rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser right rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left glass1** | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right glass1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:grasp right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid left shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:close-lid right shaker1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser left rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 12 | 0 / 12 | 0 |
| start:press-rinser right rinser1 jigger1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser left jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| start:take-from-rinser right jigger1 rinser1 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 11 | 0 / 11 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · Decision time limit reached during reference leaf evaluation
