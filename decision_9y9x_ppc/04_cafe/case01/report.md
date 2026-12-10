# 01. 초기 상태

모델 시각 0초 · prefix 이벤트 0개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:pick right cookie1 cookieplate1 | 0.034424 |
| optic | — | 0 | start:pick left napkin1 tissuebox1 | 0.0326114 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | — | 0 | start:pick right cookie1 cookieplate1 | 0.624366 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | — | 0 | start:pick-spoon right spoon1 | 0.0458144 |
| sapa_sumduration | — | 0 | start:pick right cookie1 cookieplate1 | 0.0205175 |
| variant:sapa_goal_time_sum | — | 0 | start:pick right cookie1 cookieplate1 | 0.0185826 |
| variant:optic_length_control | — | 0 | start:pick left napkin1 tissuebox1 | 0.0326114 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:pick left napkin1 tissuebox1 | 0.0326114 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0381016 | 0.0328691 | 21 | 0.690252 / 21 | 0.0328691 |
| instant:hold-cup left cup1 | 0.0588097 × γ^1 → 0.0558692 | 0.0390508 | 0.0333658 | 21 | 0.700682 / 21 | 0.0333658 |
| instant:hold-cup right cup1 | 0.0476145 × γ^1 → 0.0452338 | 0.0202829 | 0.0169328 | 21 | 0.355589 / 21 | 0.0169328 |
| start:pick left cookie1 cookieplate1 | 0.0768994 × γ^1 → 0.0730544 | 0.0204735 | 0.0176256 | 21 | 0.370138 / 21 | 0.0176256 |
| start:pick left napkin1 tissuebox1 | 0 × γ^1 → 0 | 0.0380586 | 0.0324429 | 22 | 0.713743 / 22 | 0.0324429 |
| **start:pick right cookie1 cookieplate1** | 0.0588166 × γ^1 → 0.0558758 | 0.0402413 | 0.034424 | 22 | 0.757328 / 22 | 0.034424 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.02226 | 0.0193005 | 21 | 0.405312 / 21 | 0.0193005 |
| instant:hold-cup left cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0196006 | 0.0167083 | 21 | 0.350874 / 21 | 0.0167083 |
| instant:hold-cup right cup1 | 0.0588235 × γ^1 → 0.0558824 | 0.0294306 | 0.0250817 | 22 | 0.551798 / 22 | 0.0250817 |
| start:pick left cookie1 cookieplate1 | 0.0454545 × γ^1 → 0.0431818 | 0.0180289 | 0.0156897 | 21 | 0.329485 / 21 | 0.0156897 |
| **start:pick left napkin1 tissuebox1** | 0 × γ^1 → 0 | 0.0380923 | 0.0326114 | 22 | 0.71745 / 22 | 0.0326114 |
| start:pick right cookie1 cookieplate1 | 0.0526316 × γ^1 → 0.05 | 0.0223015 | 0.0193716 | 21 | 0.406804 / 21 | 0.0193716 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.428571 | 0.367871 | 21 | 7.72529 / 21 | 0.367871 |
| instant:hold-cup left cup1 | 1 × γ^1 → 0.95 | 0.727273 | 0.605081 | 22 | 13.3118 / 22 | 0.605081 |
| instant:hold-cup right cup1 | 1 × γ^1 → 0.95 | 0.714286 | 0.586921 | 21 | 12.3253 / 21 | 0.586921 |
| start:pick left cookie1 cookieplate1 | 1 × γ^1 → 0.95 | 0.47619 | 0.402886 | 21 | 8.46061 / 21 | 0.402886 |
| start:pick left napkin1 tissuebox1 | 0 × γ^1 → 0 | 0.619048 | 0.52699 | 21 | 11.0668 / 21 | 0.52699 |
| **start:pick right cookie1 cookieplate1** | 1 × γ^1 → 0.95 | 0.727273 | 0.624366 | 22 | 13.7361 / 22 | 0.624366 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
42% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 21.000
b (20.000 | 8.000)b (19.000 | 8.000)b (18.000 | 8.000)b (17.000 | 8.000)b (16.000 | 11.004)b (15.000 | 12.002)b (14.000 | 12.002)b (13.000 | 20.003)b (12.000 | 20.003)b (11.000 | 20.006)b (10.000 | 20.006)b (9.000 | 25.009)b (8.000 | 25.009)b (7.000 | 32.011)
Resorting to best-first search
b (20.000 | 1.000)b (19.000 | 8.001)b (19.000 | 4.001)b (18.000 | 8.001)b (17.000 | 8.001)b (16.000 | 11.003)b (16.000 | 8.001)b (15.000 | 8.001)b (14.000 | 13.004)b (14.000 | 8.001)b (13.000 | 13.004)b (12.000 | 13.004)b (11.000 | 13.004)b (10.000 | 13.004)b (9.000 | 18.007)b (8.000 | 18.007)b (7.000 | 25.009)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0.0532366 | 0.0458144 | 22 | 1.00792 / 22 | 0.0458144 |
| instant:hold-cup left cup1 | 0.0588235 × γ^1 → 0.0558824 | 0.046668 | 0.039732 | 21 | 0.834373 / 21 | 0.039732 |
| instant:hold-cup right cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0313987 | 0.0264661 | 21 | 0.555788 / 21 | 0.0264661 |
| start:pick left cookie1 cookieplate1 | 0.0769231 × γ^1 → 0.0730769 | 0.036726 | 0.0310549 | 21 | 0.652153 / 21 | 0.0310549 |
| start:pick left napkin1 tissuebox1 | 0 × γ^1 → 0 | 0.034787 | 0.0294503 | 21 | 0.618457 / 21 | 0.0294503 |
| start:pick right cookie1 cookieplate1 | 0.0588235 × γ^1 → 0.0558824 | 0.0533804 | 0.0446346 | 22 | 0.981962 / 22 | 0.0446346 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0117668 | 0.0101602 | 21 | 0.213363 / 21 | 0.0101602 |
| instant:hold-cup left cup1 | 0.030303 × γ^1 → 0.0287879 | 0.0224196 | 0.0188448 | 22 | 0.414585 / 22 | 0.0188448 |
| instant:hold-cup right cup1 | 0.037037 × γ^1 → 0.0351852 | 0.0222217 | 0.0184038 | 21 | 0.386479 / 21 | 0.0184038 |
| start:pick left cookie1 cookieplate1 | 0.0263158 × γ^1 → 0.025 | 0.0166965 | 0.014321 | 21 | 0.300741 / 21 | 0.014321 |
| start:pick left napkin1 tissuebox1 | 0 × γ^1 → 0 | 0.0153343 | 0.0129956 | 21 | 0.272907 / 21 | 0.0129956 |
| **start:pick right cookie1 cookieplate1** | 0.0294118 × γ^1 → 0.0279412 | 0.0240589 | 0.0205175 | 22 | 0.451385 / 22 | 0.0205175 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.0197465 | 0.0168776 | 22 | 0.371307 / 22 | 0.0168776 |
| instant:hold-cup left cup1 | 0.0238095 × γ^1 → 0.022619 | 0.017763 | 0.014532 | 21 | 0.305172 / 21 | 0.014532 |
| instant:hold-cup right cup1 | 0.0188679 × γ^1 → 0.0179245 | 0.0193547 | 0.0162085 | 21 | 0.340378 / 21 | 0.0162085 |
| start:pick left cookie1 cookieplate1 | 0.027027 × γ^1 → 0.0256757 | 0.0130789 | 0.0110324 | 21 | 0.23168 / 21 | 0.0110324 |
| start:pick left napkin1 tissuebox1 | 0 × γ^1 → 0 | 0.0151599 | 0.0129171 | 21 | 0.271259 / 21 | 0.0129171 |
| **start:pick right cookie1 cookieplate1** | 0.030303 × γ^1 → 0.0287879 | 0.02174 | 0.0185826 | 22 | 0.408818 / 22 | 0.0185826 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.02226 | 0.0193005 | 21 | 0.405312 / 21 | 0.0193005 |
| instant:hold-cup left cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0196006 | 0.0167083 | 21 | 0.350874 / 21 | 0.0167083 |
| instant:hold-cup right cup1 | 0.0588235 × γ^1 → 0.0558824 | 0.0294306 | 0.0250817 | 22 | 0.551798 / 22 | 0.0250817 |
| start:pick left cookie1 cookieplate1 | 0.0454545 × γ^1 → 0.0431818 | 0.0180289 | 0.0156897 | 21 | 0.329485 / 21 | 0.0156897 |
| **start:pick left napkin1 tissuebox1** | 0 × γ^1 → 0 | 0.0380923 | 0.0326114 | 22 | 0.71745 / 22 | 0.0326114 |
| start:pick right cookie1 cookieplate1 | 0.0526316 × γ^1 → 0.05 | 0.0223015 | 0.0193716 | 21 | 0.406804 / 21 | 0.0193716 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0 × γ^1 → 0 | 0.02226 | 0.0193005 | 21 | 0.405312 / 21 | 0.0193005 |
| instant:hold-cup left cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0196006 | 0.0167083 | 21 | 0.350874 / 21 | 0.0167083 |
| instant:hold-cup right cup1 | 0.0588235 × γ^1 → 0.0558824 | 0.0294306 | 0.0250817 | 22 | 0.551798 / 22 | 0.0250817 |
| start:pick left cookie1 cookieplate1 | 0.0454545 × γ^1 → 0.0431818 | 0.0180289 | 0.0156897 | 21 | 0.329485 / 21 | 0.0156897 |
| **start:pick left napkin1 tissuebox1** | 0 × γ^1 → 0 | 0.0380923 | 0.0326114 | 22 | 0.71745 / 22 | 0.0326114 |
| start:pick right cookie1 cookieplate1 | 0.0526316 × γ^1 → 0.05 | 0.0223015 | 0.0193716 | 21 | 0.406804 / 21 | 0.0193716 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
42% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 21.000
b (20.000 | 8.000)b (19.000 | 8.000)b (18.000 | 8.000)b (17.000 | 8.000)b (16.000 | 11.004)b (15.000 | 12.002)b (14.000 | 12.002)b (13.000 | 20.003)b (12.000 | 20.003)b (11.000 | 20.006)b (10.000 | 20.006)b (9.000 | 25.009)b (8.000 | 25.009)b (7.000 | 32.011)
Resorting to best-first search
b (20.000 | 1.000)b (19.000 | 8.001)b (19.000 | 4.001)b (18.000 | 8.001)b (17.000 | 8.001)b (16.000 | 11.003)b (16.000 | 8.001)b (15.000 | 8.001)b (14.000 | 13.004)b (14.000 | 8.001)b (13.000 | 13.004)b (12.000 | 13.004)b (11.000 | 13.004)b (10.000 | 13.004)b (9.000 | 18.007)b (8.000 | 18.007)b (7.000 | 25.009)
