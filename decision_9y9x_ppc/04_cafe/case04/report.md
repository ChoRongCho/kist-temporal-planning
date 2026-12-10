# 04. 티슈를 트레이에 서빙한 뒤

모델 시각 8초 · prefix 이벤트 8개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | — | 0 | start:pick-spoon right spoon1 | 0 |
| optic | — | 0 | start:pick-spoon right spoon1 | 0 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:pick right cookie1 cookieplate1 | 0.692674 |
| til_relaxed | — | 0 | evaluator_input_error | — |
| sapa_maxspan | 12 | 0.0769231 | instant:hold-cup left cup1 | 0.0496021 |
| sapa_sumduration | 26 | 0.037037 | start:pick right cookie1 cookieplate1 | 0.0330377 |
| variant:sapa_goal_time_sum | 16 | 0.0588235 | instant:hold-cup left cup1 | 0.0305011 |
| variant:optic_length_control | — | 0 | start:pick-spoon right spoon1 | 0 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | — | 0 | start:pick-spoon right spoon1 | 0 |
| variant:optic_length_x_til_relaxed | — | 0 | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 1 × γ^1 → 0.95 | 0.807692 | 0.670423 | 26 | 17.431 / 26 | 0.670423 |
| instant:hold-cup left cup1 | 1 × γ^1 → 0.95 | 0.72 | 0.597803 | 25 | 14.9451 / 25 | 0.597803 |
| instant:hold-cup right cup1 | 1 × γ^1 → 0.95 | 0.769231 | 0.631443 | 26 | 16.4175 / 26 | 0.631443 |
| start:pick left cookie1 cookieplate1 | 1 × γ^1 → 0.95 | 0.48 | 0.407023 | 25 | 10.1756 / 25 | 0.407023 |
| **start:pick right cookie1 cookieplate1** | 1 × γ^1 → 0.95 | 0.846154 | 0.692674 | 26 | 18.0095 / 26 | 0.692674 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
39% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 27.000
b (24.000 | 3.000)b (23.000 | 8.001)b (22.000 | 8.001)b (20.000 | 16.002)b (18.000 | 16.002)b (15.000 | 16.002)b (14.000 | 16.002)b (13.000 | 16.002)b (12.000 | 16.006)b (11.000 | 24.007)
Resorting to best-first search
b (26.000 | 1.000)b (24.000 | 3.000)b (23.000 | 8.001)b (23.000 | 3.000)b (22.000 | 8.001)b (20.000 | 11.001)b (18.000 | 11.001)b (15.000 | 11.001)b (14.000 | 11.001)b (13.000 | 11.001)b (12.000 | 11.005)b (11.000 | 19.002)b (10.000 | 19.002)b (9.000 | 19.002)b (8.000 | 20.008)b (8.000 | 19.002)b (7.000 | 20.008)b (7.000 | 20.007)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0.0769231 × γ^1 → 0.0730769 | 0.0581942 | 0.0490156 | 26 | 1.27441 / 26 | 0.0490156 |
| **instant:hold-cup left cup1** | 0.0714286 × γ^1 → 0.0678571 | 0.0603769 | 0.0496021 | 26 | 1.28966 / 26 | 0.0496021 |
| instant:hold-cup right cup1 | 0.047619 × γ^1 → 0.0452381 | 0.0579484 | 0.0472296 | 26 | 1.22797 / 26 | 0.0472296 |
| start:pick left cookie1 cookieplate1 | 0.0769231 × γ^1 → 0.0730769 | 0.0364908 | 0.0306723 | 25 | 0.766808 / 25 | 0.0306723 |
| start:pick right cookie1 cookieplate1 | 0.0588235 × γ^1 → 0.0558824 | 0.0574434 | 0.046934 | 25 | 1.17335 / 25 | 0.046934 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0.037037 × γ^1 → 0.0351852 | 0.0241749 | 0.0204851 | 25 | 0.512127 / 25 | 0.0204851 |
| instant:hold-cup left cup1 | 0.04 × γ^1 → 0.038 | 0.0378991 | 0.0311481 | 26 | 0.809851 / 26 | 0.0311481 |
| instant:hold-cup right cup1 | 0.0526316 × γ^1 → 0.05 | 0.033516 | 0.0274578 | 26 | 0.713903 / 26 | 0.0274578 |
| start:pick left cookie1 cookieplate1 | 0.0333333 × γ^1 → 0.0316667 | 0.031675 | 0.0266164 | 25 | 0.66541 / 25 | 0.0266164 |
| **start:pick right cookie1 cookieplate1** | 0.0344828 × γ^1 → 0.0327586 | 0.0404122 | 0.0330377 | 26 | 0.858979 / 26 | 0.0330377 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:pick-spoon right spoon1 | 0.047619 × γ^1 → 0.0452381 | 0.0298255 | 0.0251418 | 26 | 0.653687 / 26 | 0.0251418 |
| **instant:hold-cup left cup1** | 0.0384615 × γ^1 → 0.0365385 | 0.0366689 | 0.0305011 | 26 | 0.793029 / 26 | 0.0305011 |
| instant:hold-cup right cup1 | 0.0243902 × γ^1 → 0.0231707 | 0.0284284 | 0.0231006 | 25 | 0.577515 / 25 | 0.0231006 |
| start:pick left cookie1 cookieplate1 | 0.04 × γ^1 → 0.038 | 0.0172805 | 0.0146752 | 25 | 0.36688 / 25 | 0.0146752 |
| start:pick right cookie1 cookieplate1 | 0.04 × γ^1 → 0.038 | 0.0347329 | 0.0285685 | 26 | 0.742782 / 26 | 0.0285685 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:pick-spoon right spoon1** | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup left cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| instant:hold-cup right cup1 | 0 × γ^1 → 0 | 0 | 0 | 26 | 0 / 26 | 0 |
| start:pick left cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |
| start:pick right cookie1 cookieplate1 | 0 × γ^1 → 0 | 0 | 0 | 25 | 0 / 25 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`decision` · COLIN subproblem solver exited with code -9.
39% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 27.000
b (24.000 | 3.000)b (23.000 | 8.001)b (22.000 | 8.001)b (20.000 | 16.002)b (18.000 | 16.002)b (15.000 | 16.002)b (14.000 | 16.002)b (13.000 | 16.002)b (12.000 | 16.006)b (11.000 | 24.007)
Resorting to best-first search
b (26.000 | 1.000)b (24.000 | 3.000)b (23.000 | 8.001)b (23.000 | 3.000)b (22.000 | 8.001)b (20.000 | 11.001)b (18.000 | 11.001)b (15.000 | 11.001)b (14.000 | 11.001)b (13.000 | 11.001)b (12.000 | 11.005)b (11.000 | 19.002)b (10.000 | 19.002)b (9.000 | 19.002)b (8.000 | 20.008)b (8.000 | 19.002)b (7.000 | 20.008)b (7.000 | 20.007)
