# 01. 초기 상태

모델 시각 0초 · prefix 이벤트 0개

Decision당 128 MCTS iterations · `rootInterval` · 할인율 0.95
최종 점수는 시작 시각별 반환값 합계의 최댓값 / 후보의 전체 방문 수입니다.
현재 state score는 같은 state/STN에서 별도로 계산한 값입니다. 탐색 중 사용된 값은 아래의 leaf score입니다. 목표·막다른 상태에서는 엔진의 종료 반환값을 표시합니다. leaf score 평균에는 실제 휴리스틱 평가만 포함합니다. 확률적 전이는 휴리스틱마다 다른 leaf를 만들 수 있습니다.

| 휴리스틱 | 현재 state raw 값 | 현재 state score | 선택된 후보 | 최종 점수 |
| --- | ---: | ---: | --- | ---: |
| ptrpg | — | — | unsupported_input | — |
| temporal_landmark | 17.003 | 0.0555463 | start:grasp right jigger1 | 0.0402701 |
| optic | 22 | 0.0434783 | start:grasp right jigger1 | 0.0265889 |
| sapa_min_slack | — | — | unsupported_input | — |
| lpg_time_threats | 0 | 1 | start:grasp left jigger1 | 0.704108 |
| til_relaxed | — | — | evaluator_input_error | — |
| sapa_maxspan | 17 | 0.0555556 | start:grasp left glass1 | 0.0406714 |
| sapa_sumduration | 26 | 0.037037 | start:grasp left jigger1 | 0.02593 |
| variant:sapa_goal_time_sum | 32 | 0.030303 | start:grasp left glass1 | 0.0221127 |
| variant:optic_length_control | 22 | 0.0434783 | start:grasp right jigger1 | 0.0265889 |
| variant:optic_length_x_sapa_slack | — | — | unsupported_input | — |
| variant:optic_length_x_lpg_threats | 22 | 0.0434783 | start:grasp right jigger1 | 0.0265889 |
| variant:optic_length_x_til_relaxed | — | — | evaluator_input_error | — |

## ptrpg

[leaf 평가와 backup 로그](ptrpg/trace.jsonl) · [decision.json](ptrpg/decision.json)

`setup` · Heuristic requires a finite deadline: ptrpg

## temporal_landmark

[leaf 평가와 backup 로그](temporal_landmark/trace.jsonl) · [decision.json](temporal_landmark/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0555463 × γ^1 → 0.052769 | 0.0452755 | 0.0398337 | 15 | 0.597505 / 15 | 0.0398337 |
| start:grasp left glass1 | 0.0555463 × γ^1 → 0.052769 | 0.0398731 | 0.0348939 | 14 | 0.488514 / 14 | 0.0348939 |
| start:grasp left shaker1 | 0.0555463 × γ^1 → 0.052769 | 0.0388183 | 0.0341686 | 14 | 0.47836 / 14 | 0.0341686 |
| **start:grasp right jigger1** | 0.0555463 × γ^1 → 0.052769 | 0.045765 | 0.0402701 | 15 | 0.604051 / 15 | 0.0402701 |
| start:grasp right glass1 | 0.0555463 × γ^1 → 0.052769 | 0.0318399 | 0.0281854 | 14 | 0.394596 / 14 | 0.0281854 |
| start:grasp right shaker1 | 0.0555463 × γ^1 → 0.052769 | 0.0352474 | 0.0309279 | 14 | 0.432991 / 14 | 0.0309279 |
| start:open-lid left shaker1 | 0.0499925 × γ^1 → 0.0474929 | 0.0274752 | 0.0244065 | 14 | 0.341691 / 14 | 0.0244065 |
| start:open-lid right shaker1 | 0.0555463 × γ^1 → 0.052769 | 0.0363033 | 0.0320123 | 14 | 0.448172 / 14 | 0.0320123 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## optic

[leaf 평가와 backup 로그](optic/trace.jsonl) · [decision.json](optic/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0454545 × γ^1 → 0.0431818 | 0.0290052 | 0.0256772 | 14 | 0.359481 / 14 | 0.0256772 |
| start:grasp left glass1 | 0.0416667 × γ^1 → 0.0395833 | 0.0284241 | 0.0251536 | 14 | 0.35215 / 14 | 0.0251536 |
| start:grasp left shaker1 | 0.0384615 × γ^1 → 0.0365385 | 0.021909 | 0.0191581 | 14 | 0.268213 / 14 | 0.0191581 |
| **start:grasp right jigger1** | 0.0357143 × γ^1 → 0.0339286 | 0.0302335 | 0.0265889 | 15 | 0.398833 / 15 | 0.0265889 |
| start:grasp right glass1 | 0.0384615 × γ^1 → 0.0365385 | 0.0238022 | 0.0211312 | 14 | 0.295837 / 14 | 0.0211312 |
| start:grasp right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0229541 | 0.0201806 | 14 | 0.282528 / 14 | 0.0201806 |
| start:open-lid left shaker1 | 0.0384615 × γ^1 → 0.0365385 | 0.0200356 | 0.0178097 | 14 | 0.249336 / 14 | 0.0178097 |
| start:open-lid right shaker1 | 0.04 × γ^1 → 0.038 | 0.0278909 | 0.024533 | 15 | 0.367995 / 15 | 0.024533 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## sapa_min_slack

[leaf 평가와 backup 로그](sapa_min_slack/trace.jsonl) · [decision.json](sapa_min_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## lpg_time_threats

[leaf 평가와 backup 로그](lpg_time_threats/trace.jsonl) · [decision.json](lpg_time_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 1 × γ^1 → 0.95 | 0.8 | 0.704108 | 15 | 10.5616 / 15 | 0.704108 |
| start:grasp left glass1 | 1 × γ^1 → 0.95 | 0.714286 | 0.63192 | 14 | 8.84688 / 14 | 0.63192 |
| start:grasp left shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| start:grasp right jigger1 | 1 × γ^1 → 0.95 | 0.642857 | 0.567455 | 14 | 7.94438 / 14 | 0.567455 |
| start:grasp right glass1 | 1 × γ^1 → 0.95 | 0.8 | 0.704108 | 15 | 10.5616 / 15 | 0.704108 |
| start:grasp right shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| start:open-lid left shaker1 | 1 × γ^1 → 0.95 | 0.571429 | 0.499768 | 14 | 6.99675 / 14 | 0.499768 |
| start:open-lid right shaker1 | 1 × γ^1 → 0.95 | 0.714286 | 0.628696 | 14 | 8.80175 / 14 | 0.628696 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## til_relaxed

[leaf 평가와 backup 로그](til_relaxed/trace.jsonl) · [decision.json](til_relaxed/decision.json)

`root_evaluation` · COLIN subproblem solver exited with code -9.
[01;34mNo analytic limits found, not considering limit effects of goal-only operators[00m
Not looking for earlier-is-better time-dependent rewards: no goal limits
13% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 23.000
b (22.000 | 2.000)b (21.000 | 2.001)b (20.000 | 9.005)b (19.000 | 9.005)b (18.000 | 11.005)b (17.000 | 18.009)b (16.000 | 21.010)b (15.000 | 23.011)

## sapa_maxspan

[leaf 평가와 backup 로그](sapa_maxspan/trace.jsonl) · [decision.json](sapa_maxspan/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0555556 × γ^1 → 0.0527778 | 0.0403478 | 0.0356636 | 14 | 0.49929 / 14 | 0.0356636 |
| **start:grasp left glass1** | 0.0555556 × γ^1 → 0.0527778 | 0.0462963 | 0.0406714 | 15 | 0.610072 / 15 | 0.0406714 |
| start:grasp left shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0309524 | 0.0274247 | 14 | 0.383945 / 14 | 0.0274247 |
| start:grasp right jigger1 | 0.0555556 × γ^1 → 0.0527778 | 0.0413749 | 0.0363786 | 14 | 0.5093 / 14 | 0.0363786 |
| start:grasp right glass1 | 0.0555556 × γ^1 → 0.0527778 | 0.0442593 | 0.0389249 | 15 | 0.583874 / 15 | 0.0389249 |
| start:grasp right shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0350198 | 0.030912 | 14 | 0.432768 / 14 | 0.030912 |
| start:open-lid left shaker1 | 0.05 × γ^1 → 0.0475 | 0.0394841 | 0.0347028 | 14 | 0.485839 / 14 | 0.0347028 |
| start:open-lid right shaker1 | 0.0555556 × γ^1 → 0.0527778 | 0.0322421 | 0.0281902 | 14 | 0.394662 / 14 | 0.0281902 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## sapa_sumduration

[leaf 평가와 backup 로그](sapa_sumduration/trace.jsonl) · [decision.json](sapa_sumduration/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **start:grasp left jigger1** | 0.04 × γ^1 → 0.038 | 0.029442 | 0.02593 | 15 | 0.388951 / 15 | 0.02593 |
| start:grasp left glass1 | 0.037037 × γ^1 → 0.0351852 | 0.0231985 | 0.0203861 | 14 | 0.285405 / 14 | 0.0203861 |
| start:grasp left shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0236855 | 0.0207924 | 14 | 0.291094 / 14 | 0.0207924 |
| start:grasp right jigger1 | 0.0322581 × γ^1 → 0.0306452 | 0.0201983 | 0.0179862 | 14 | 0.251806 / 14 | 0.0179862 |
| start:grasp right glass1 | 0.037037 × γ^1 → 0.0351852 | 0.0280599 | 0.0247114 | 15 | 0.370671 / 15 | 0.0247114 |
| start:grasp right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0254559 | 0.0225409 | 14 | 0.315572 / 14 | 0.0225409 |
| start:open-lid left shaker1 | 0.0344828 × γ^1 → 0.0327586 | 0.0231325 | 0.0204208 | 14 | 0.285891 / 14 | 0.0204208 |
| start:open-lid right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0234101 | 0.0206787 | 14 | 0.289502 / 14 | 0.0206787 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:sapa_goal_time_sum

[leaf 평가와 backup 로그](variant_sapa_goal_time_sum/trace.jsonl) · [decision.json](variant_sapa_goal_time_sum/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.030303 × γ^1 → 0.0287879 | 0.0220534 | 0.0194916 | 14 | 0.272882 / 14 | 0.0194916 |
| **start:grasp left glass1** | 0.030303 × γ^1 → 0.0287879 | 0.0251706 | 0.0221127 | 15 | 0.331691 / 15 | 0.0221127 |
| start:grasp left shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0152161 | 0.0136265 | 14 | 0.190771 / 14 | 0.0136265 |
| start:grasp right jigger1 | 0.030303 × γ^1 → 0.0287879 | 0.0226611 | 0.0199225 | 14 | 0.278915 / 14 | 0.0199225 |
| start:grasp right glass1 | 0.030303 × γ^1 → 0.0287879 | 0.0241445 | 0.021233 | 15 | 0.318494 / 15 | 0.021233 |
| start:grasp right shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0190771 | 0.0168392 | 14 | 0.235748 / 14 | 0.0168392 |
| start:open-lid left shaker1 | 0.027027 × γ^1 → 0.0256757 | 0.0215401 | 0.0189292 | 14 | 0.265009 / 14 | 0.0189292 |
| start:open-lid right shaker1 | 0.030303 × γ^1 → 0.0287879 | 0.0176146 | 0.0154005 | 14 | 0.215606 / 14 | 0.0154005 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_control

[leaf 평가와 backup 로그](variant_optic_length_control/trace.jsonl) · [decision.json](variant_optic_length_control/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0454545 × γ^1 → 0.0431818 | 0.0290052 | 0.0256772 | 14 | 0.359481 / 14 | 0.0256772 |
| start:grasp left glass1 | 0.0416667 × γ^1 → 0.0395833 | 0.0284241 | 0.0251536 | 14 | 0.35215 / 14 | 0.0251536 |
| start:grasp left shaker1 | 0.0384615 × γ^1 → 0.0365385 | 0.021909 | 0.0191581 | 14 | 0.268213 / 14 | 0.0191581 |
| **start:grasp right jigger1** | 0.0357143 × γ^1 → 0.0339286 | 0.0302335 | 0.0265889 | 15 | 0.398833 / 15 | 0.0265889 |
| start:grasp right glass1 | 0.0384615 × γ^1 → 0.0365385 | 0.0238022 | 0.0211312 | 14 | 0.295837 / 14 | 0.0211312 |
| start:grasp right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0229541 | 0.0201806 | 14 | 0.282528 / 14 | 0.0201806 |
| start:open-lid left shaker1 | 0.0384615 × γ^1 → 0.0365385 | 0.0200356 | 0.0178097 | 14 | 0.249336 / 14 | 0.0178097 |
| start:open-lid right shaker1 | 0.04 × γ^1 → 0.038 | 0.0278909 | 0.024533 | 15 | 0.367995 / 15 | 0.024533 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_x_sapa_slack

[leaf 평가와 backup 로그](variant_optic_length_x_sapa_slack/trace.jsonl) · [decision.json](variant_optic_length_x_sapa_slack/decision.json)

`setup` · Sapa Minimum Slack requires a finite goal deadline

## variant:optic_length_x_lpg_threats

[leaf 평가와 backup 로그](variant_optic_length_x_lpg_threats/trace.jsonl) · [decision.json](variant_optic_length_x_lpg_threats/decision.json)

| 행동 | 첫 leaf score → 첫 root return | leaf score 평균 | 평균 root return | 방문 수 | 최종 점수의 분자 / 분모 | 최종 점수 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| start:grasp left jigger1 | 0.0454545 × γ^1 → 0.0431818 | 0.0290052 | 0.0256772 | 14 | 0.359481 / 14 | 0.0256772 |
| start:grasp left glass1 | 0.0416667 × γ^1 → 0.0395833 | 0.0284241 | 0.0251536 | 14 | 0.35215 / 14 | 0.0251536 |
| start:grasp left shaker1 | 0.0384615 × γ^1 → 0.0365385 | 0.021909 | 0.0191581 | 14 | 0.268213 / 14 | 0.0191581 |
| **start:grasp right jigger1** | 0.0357143 × γ^1 → 0.0339286 | 0.0302335 | 0.0265889 | 15 | 0.398833 / 15 | 0.0265889 |
| start:grasp right glass1 | 0.0384615 × γ^1 → 0.0365385 | 0.0238022 | 0.0211312 | 14 | 0.295837 / 14 | 0.0211312 |
| start:grasp right shaker1 | 0.037037 × γ^1 → 0.0351852 | 0.0229541 | 0.0201806 | 14 | 0.282528 / 14 | 0.0201806 |
| start:open-lid left shaker1 | 0.0384615 × γ^1 → 0.0365385 | 0.0200356 | 0.0178097 | 14 | 0.249336 / 14 | 0.0178097 |
| start:open-lid right shaker1 | 0.04 × γ^1 → 0.038 | 0.0278909 | 0.024533 | 15 | 0.367995 / 15 | 0.024533 |
| end:__calendar_60 | 0 × γ^1 → 0 | 0 | 0 | 14 | 0 / 14 | 0 |

## variant:optic_length_x_til_relaxed

[leaf 평가와 backup 로그](variant_optic_length_x_til_relaxed/trace.jsonl) · [decision.json](variant_optic_length_x_til_relaxed/decision.json)

`root_evaluation` · COLIN subproblem solver exited with code -9.
[01;34mNo analytic limits found, not considering limit effects of goal-only operators[00m
Not looking for earlier-is-better time-dependent rewards: no goal limits
13% of the ground temporal actions in this problem are compression-safe
Initial heuristic = 23.000
b (22.000 | 2.000)b (21.000 | 2.001)b (20.000 | 9.005)b (19.000 | 9.005)b (18.000 | 11.005)b (17.000 | 18.009)b (16.000 | 21.010)b (15.000 | 23.011)
