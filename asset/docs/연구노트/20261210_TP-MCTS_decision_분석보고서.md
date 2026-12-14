# TP-MCTS의 leaf 평가와 action 선택 분석

2026년 12월 10일 서버 실행 `decision_9y9x_ppc`를 대상으로, 같은 state와 STN에서 계산한 **첫 leaf score**, **평균 root return**, **최종 action score**를 대조했다. 후보가 둘 이상인 422건 중 **159건에서 첫 leaf score가 전 후보 동점**이었다. 전체 root return의 평균으로 1위였던 후보가 `rootInterval` 적용 후 엄격히 밀린 경우는 **13건**이었다. 현행 TIL-Relaxed 단독은 60개 상황 중 1개에서 decision을 마쳤고, 그 상황에는 후보가 하나였다. [원본 보고서](../../../decision_9y9x_ppc/report.md) · [후보별 점수 CSV](../../../decision_9y9x_ppc/candidates.csv)

## 1. 실험 설정과 기록 검증

Tomato, Butler, Barman, Cafe, Machine Shop, Prob Match Cellar에서 각 10개의 고정 상황을 재생했다. 여러 작업 단계의 상황을 포함하기 위해 Prob Match Cellar는 p2, 나머지는 p1을 사용했다. 각 상황에 현행 휴리스틱 13개를 적용했다. 서버 설정은 seed 1, decision당 128 MCTS iterations, 탐색 깊이 40, UCT 상수 10, 할인율 0.95, `rootInterval`이며, `EVALUATE`와 `DECIDE` 각각의 response timeout은 120초다. 서버는 worker를 20개로 설정했다. [서버 설정](../../../decision_9y9x_ppc/settings.json)

개별 결과 780개를 CSV와 대조했다. decision이 끝난 475건 모두 root의 fact 집합, STN, 직전 이벤트와 후보 목록이 상황 정의와 일치했다. raw trace에서 60,800개 MCTS iteration의 할인 반환값을 재계산했다. 후보 2,328개의 방문 수, 평균 root return, 그리고 최종 선택에 쓰인 시각과 양립하는 반환값의 합을 모두 재현했다. 이 중 49,380회는 휴리스틱 평가, 7,591회는 goal 도달, 3,829회는 후보 없는 상태에서 끝났다. [상황 재생 코드](../../../code/01_tp_mcts/tools/diagnostics/debug_decisions.py#L103) · [trace 검증 코드](../../../code/01_tp_mcts/tools/diagnostics/debug_decisions.py#L157)

## 2. 디버거가 기록한 값의 의미

1. **Root score.** `EVALUATE`로 현재 state를 별도로 평가한 값이다. C++은 RNG를 복사해 계산하고, 실제 선택은 다음 `DECIDE`의 탐색에서 이뤄진다. 예를 들어 Tomato 초기 상태의 PTRPG root 진단은 375초, 벌통 열기와 이동의 첫 leaf 진단은 각각 12,620초를 추정했다. 코드에서는 초기 진단과 후속 leaf에서 진행 중인 action의 종료 하한을 적용하는 조건이 다르므로, 375초를 두 후보의 점수와 직접 비교해 진척을 판단할 수 없다. [Root 평가 코드](../../../code/01_tp_mcts/src/core/c_api.cc#L121) · [PTRPG](../../../code/01_tp_mcts/src/heuristic/01_ptrpg.cc) · [Tomato 초기 상태](../../../decision_9y9x_ppc/01_tomato/case01/ptrpg/decision.json)
2. **첫 leaf score와 평균 root return.** 첫 leaf score는 그 후보를 처음 따라갔을 때 계산한 휴리스틱 값이다. 이후에는 더 깊은 leaf의 값이나 goal 도달 보상 1, 막다른 상태의 반환값 0도 포함된다. 각각 경로의 깊이에 따라 할인해 root로 보낸 뒤, 전체 방문의 반환값을 평균한 것이 평균 root return이다. Native search는 root의 시작·종료 endpoint를 각각 탐색 단계로 처리한다. [전이와 할인 코드](../../../code/01_tp_mcts/src/core/search.cc#L126)
3. **최종 action score.** 각 MCTS iteration의 반환값 $R_i$에 첫 action의 허용 시각 구간 $I_i$가 붙는다. `rootInterval`은 시작 시각 $t$를 하나 정했을 때 그 시각과 양립하는 반환값을 합하고, 합이 가장 큰 구간의 값을 해당 후보의 전체 방문 수 $N_a$로 나눈다. 최종 선택은 이 점수가 가장 큰 후보를 고른다. `rootInterval`은 UCT의 exploitation 항에도 들어가므로, 이번 분석에서 같은 trace를 평균으로 다시 집계하는 것은 탐색을 다시 돌리는 실험과 구분한다. [구간 합산](../../../code/01_tp_mcts/src/core/values.cc#L7) · [UCT와 최종 선택](../../../code/01_tp_mcts/src/core/search.cc#L103)

$$
\bar{R}(a)=\frac{1}{N_a}\sum_{i=1}^{N_a}R_i,\qquad
Q_{\mathrm{RI}}(a)=\frac{1}{N_a}\max_t\sum_{i=1}^{N_a}\mathbf{1}[t\in I_i]R_i.
$$

같은 상황에서 같은 후보에 대해 두 휴리스틱 모두 첫 leaf를 평가한 7,878쌍의 symbolic state 해시가 일치했다. 이 검사는 첫 leaf의 fact 집합을 비교한다. 더 깊은 탐색 경로와 휴리스틱 내부에서 샘플링하는 미래 효과는 달라질 수 있다.

## 3. 점수 차이가 생긴 단계

| 도메인 | 후보가 둘 이상인 decision | 첫 leaf 전 후보 동점 | 최종 최고점 동점 | `rootInterval` 순위 역전 |
| --- | ---: | ---: | ---: | ---: |
| Tomato | 63 | 12 | 6 | 4 |
| Butler | 63 | 18 | 8 | 2 |
| Barman | 80 | 32 | 35 | 0 |
| Cafe | 61 | 26 | 20 | 4 |
| Machine Shop | 67 | 19 | 16 | 1 |
| Prob Match Cellar | 88 | 52 | 0 | 2 |
| **전체** | **422** | **159** | **85** | **13** |

순위 역전은 **선택된 후보의 평균 root return이 1위보다 낮고, 최종 action score는 평균 1위 후보 모두보다 높은 경우**로 셌다. 13건은 같은 탐색 기록에서 집계 방식이 순위를 바꿨음을 보여준다. 각 선택이 실제 목표 도달 확률을 얼마나 바꾸는지는 해당 후보를 실행하거나 별도의 기준값으로 검증해야 한다.

**Tomato 1번 · 첫 leaf에서 구별하지 못한 경우.** PTRPG에서 벌통 열기와 재배 줄로 이동은 목표 도달 시각 12,620초, 첫 leaf score 0.505236으로 같았다. 후속 탐색의 평균 root return은 이동 0.425075, 벌통 열기 0.419308이었다. 두 후보 모두 평균이 그대로 최종 점수가 됐다. 이동이 앞선 순위는 후속 경로의 반환값을 모을 때 이미 생겼다. [Tomato 1번 PTRPG](../../../decision_9y9x_ppc/01_tomato/case01/ptrpg/decision.json)

**Tomato 2번 · 집계에서 순위가 뒤집힌 경우.** 벌통을 이미 연 시각 20초에서, 두 번째 재배 줄로 이동의 평균 root return은 0.427568로 600초 TIL 처리의 0.422538보다 높았다. 이동은 최종 평가에 쓰인 575초와 양립하는 24개 반환값만 분자에 들어가 $10.293729/26=0.395913$이었다. TIL 처리는 26개가 모두 600초에 맞아서 $10.985992/26=0.422538$을 유지했고, 최종 선택됐다. 동일 후보를 두고 계산 단계가 순위를 바꾼 경우다. [Tomato 2번 PTRPG](../../../decision_9y9x_ppc/01_tomato/case02/ptrpg/decision.json) · [backup 기록](../../../decision_9y9x_ppc/01_tomato/case02/ptrpg/trace.jsonl)

**Butler 6번과 8번 · 같은 첫 점수 이후 다른 선택.** 장바구니를 든 6번 상황(10:26:45)에서 PTRPG는 현관으로 이동과 12:00 폐점 이벤트의 첫 leaf에 모두 0.536903을 줬다. 평균 root return은 이동 0.443123, 폐점 0.459702로 이 단계에서 이미 폐점이 앞섰다. 8번 상황(10:47:30)에서 결제와 폐점의 첫 leaf도 둘 다 0.536903이었다. 여기서는 평균 root return이 결제 0.425657, 폐점 0.390203이었고, 최종 점수도 이 순위를 유지해 결제를 골랐다. 첫 leaf 동점 뒤의 선택은 후속 경로가 어떤 값을 받았는지까지 봐야 설명할 수 있다. [Butler 6번](../../../decision_9y9x_ppc/02_butler/case06/ptrpg/decision.json) · [Butler 8번](../../../decision_9y9x_ppc/02_butler/case08/ptrpg/decision.json)

**Barman · 후보 순서가 최종 선택을 정한 경우.** 3–10번 상황에서 Temporal Landmarks, OPTIC, OPTIC Length 대조군, OPTIC Length × LPG-td TimeThreats의 32개 decision은 모든 후보의 최종 점수가 0이었다. 이 조합의 4,096개 MCTS iteration이 모두 휴리스틱 0점에서 끝났다. C++의 최종 선택은 더 큰 점수를 만났을 때만 후보를 바꾸므로, 32건 모두 후보 목록의 첫 행동을 골랐다. 예를 들어 7번 상황에서 OPTIC은 지거를 세척한 뒤 린서에서 꺼내는 행동과 잔·셰이커를 잡는 행동을 모두 0점으로 평가했고, 목록 첫 후보인 왼손으로 잔 잡기를 골랐다. 같은 상황에서 Sapa Sum-Duration은 후보별 반환값에 차이가 있었고, 최종 1위는 같은 행동이었다. OPTIC이 이 상태의 후속 leaf에서 계속 0을 반환한 이유는 표본의 PDDL 입력을 대조해야 확인할 수 있다. [Barman 7번 OPTIC](../../../decision_9y9x_ppc/03_barman/case07/optic/decision.json) · [같은 상황의 Sapa Sum-Duration](../../../decision_9y9x_ppc/03_barman/case07/sapa_sumduration/decision.json) · [동점 처리 코드](../../../code/01_tp_mcts/src/core/search.cc#L186)

이번 설정에서는 완료한 475건 모두 **root 후보 간 방문 수 차이가 최대 1회**였다. Tomato 2번의 마지막 MCTS iteration에서 UCT는 방문이 한 번 적은 후보를 먼저 탐색했다. 당시 UCT의 exploration 항은 약 4.32–4.40, exploitation 항은 약 0.014–0.016이었다. 따라서 이 실험에서 휴리스틱별 선택 차이를 “특정 root 후보에 MCTS iteration을 훨씬 더 많이 배정해서 생겼다”고 설명하기는 어렵다. [Tomato 2번 UCT 기록](../../../decision_9y9x_ppc/01_tomato/case02/ptrpg/trace.jsonl)

## 4. TIL-Relaxed와 결합 휴리스틱의 비교 범위

| 휴리스틱 | Action 선택 | 입력 미지원 | 평가기 오류 | 응답 시간 초과 |
| --- | ---: | ---: | ---: | ---: |
| PTRPG | 40 | 20 | 0 | 0 |
| Temporal Landmarks | 58 | 0 | 2 | 0 |
| OPTIC Length | 28 | 32 | 0 | 0 |
| Sapa Minimum Slack | 40 | 20 | 0 | 0 |
| LPG-td TimeThreats | 60 | 0 | 0 | 0 |
| TIL-Relaxed | 1 | 30 | 19 | 10 |
| Sapa Max-Span | 60 | 0 | 0 | 0 |
| Sapa Sum-Duration | 60 | 0 | 0 | 0 |
| Sum of Sapa Goal Reach Times | 60 | 0 | 0 | 0 |
| OPTIC Length 대조군 | 28 | 32 | 0 | 0 |
| OPTIC Length × Sapa Minimum Slack | 11 | 49 | 0 | 0 |
| OPTIC Length × LPG-td TimeThreats | 28 | 32 | 0 | 0 |
| OPTIC Length × TIL-Relaxed | 1 | 30 | 22 | 7 |
| **전체** | **475** | **245** | **43** | **17** |

**TIL-Relaxed가 후보를 구별했는지는 이 배치에서 검증할 수 없다.** 단독 방식과 곱셈 방식이 모두 끝난 유일한 경우는 Cafe 10번이다. 이때는 집은 컵을 트레이에 놓는 후보 하나만 있었다. 두 방식 모두 휴리스틱을 호출한 1회에서 0점을 반환했고, 나머지 127회는 탐색 중 goal에 도달했다. 최종 점수 0.942578은 goal 반환값의 할인에서 나왔다. 따라서 이번 실행에서 TIL-Relaxed가 두 후보를 동점으로 평가했는지, 또는 TIL-Relaxed의 후보 순위가 `rootInterval`에서 바뀌었는지 확인할 수 있는 사례는 0건이다. [Cafe 10번 TIL decision](../../../decision_9y9x_ppc/04_cafe/case10/til_relaxed/decision.json) · [목표 도달과 leaf 평가 기록](../../../decision_9y9x_ppc/04_cafe/case10/til_relaxed/trace.jsonl)

**OPTIC Length × LPG-td TimeThreats가 OPTIC 단독과 같았던 이유는 component 값에 있었다.** 두 방식 모두 decision을 마친 28개 상황에서 후보 131개의 최종 점수가 모두 일치했다. 결합 방식이 수행한 leaf 평가 2,711회 중 OPTIC의 raw 값이 유한한 경우가 171회였고, 이 171회에서 LPG-td의 threat count는 모두 0이었다. threat count가 0일 때 LPG-td score는 1이므로 곱해도 OPTIC score는 그대로다. 나머지 2,540회는 OPTIC raw 값이 비어 있어 결합 점수도 0이었다. OPTIC Length 대조군도 단독 OPTIC과 28개 상황의 후보별 점수와 방문 수가 일치했다. Sapa Minimum Slack을 곱한 방식은 함께 비교할 수 있었던 11개 상황 중 Prob Match Cellar p2의 2번에서 한 번 선택을 바꿨다. [LPG 결합식](../../../code/01_tp_mcts/src/heuristic/12_optic_length_x_lpg_threats.cc) · [Prob Match Cellar 2번](../../../decision_9y9x_ppc/06_prob_match_cellar/case02/report.md)

## 5. 실행 중단의 원인과 코드에서 확인할 부분

| 단계 | 입력 미지원 | 평가기 오류 | 응답 시간 초과 |
| --- | ---: | ---: | ---: |
| 평가기 설정 | 180 | 0 | 0 |
| 탐색 전 root 진단 | 12 | 9 | 11 |
| MCTS decision 실행 중 | 53 | 34 | 6 |
| **전체** | **245** | **43** | **17** |

- 입력 미지원 245건 중 120건은 Tomato·Butler의 trigger-relative 자동 시작을 reference PDDL로 보존할 수 없는 조합이다. 60건은 Barman·Cafe에서 요구되는 유한한 deadline의 부재, 40건은 Machine Shop에서 이미 시작한 이동의 조건부 종료 효과를 reference PDDL로 넘기는 경로의 제한에 해당한다. 나머지 25건은 reference planner의 전처리에서 replay에 필요한 행동이 제거됐다. [자동 시작 검사](../../../code/01_tp_mcts/tp_mcts_cpp/leaf_evaluation.py) · [조건부 종료 처리](../../../code/01_tp_mcts/tp_mcts_cpp/leaf_pddl.py#L181)
- 평가기 오류 43건 중 24건은 COLIN-TRH의 abort였다. Prob Match Cellar 20건에서 relaxed plan의 초기 STN 불일치 assertion, Barman 4건에서 종료 이벤트와 매칭되는 시작 이벤트를 찾지 못한 오류가 기록됐다. 17건은 COLIN 하위 플래너가 SIGKILL로 종료됐으며, 로그로는 종료를 일으킨 자원이나 정책을 특정할 수 없다. 나머지 2건은 Cafe의 Temporal Landmarks가 `hold-cup` 시작에 대응하는 종료 시각을 찾지 못한 경우였다. [Prob Match Cellar COLIN 오류](../../../decision_9y9x_ppc/06_prob_match_cellar/case01/til_relaxed/decision.json) · [Cafe Landmark 오류](../../../decision_9y9x_ppc/04_cafe/case05/temporal_landmark/decision.json)
- **탐색 전 root 진단에서 멈춘 32건은 디버거의 호출 순서에서 발생했다.** `EVALUATE` 결과는 `DECIDE`에 전달되지 않지만, 현재 래퍼는 `EVALUATE` 실패나 timeout을 받으면 다음 호출로 진행하지 않는다. 이 32건에서는 실제 탐색의 수행 여부를 따로 검사할 필요가 있다. root 진단 오류와 MCTS 실행 오류를 각각 기록할 수 있도록 준비 단계를 분리하면 이 차이를 확인할 수 있다. [디버거의 호출 순서](../../../code/01_tp_mcts/tools/diagnostics/debug_decisions.py#L241)

## 6. 연구에서 바로 이어서 확인할 것

첫째, **실제로 성공 기회가 줄어드는 상태를 고른 다음**, TIL-Relaxed의 raw 값이 두 후보를 구별하는지 확인해야 한다. 이번 배치의 유일한 TIL-Relaxed 완료 상황에서는 그 질문을 시험할 수 없었다. Tomato·Butler에서 논문 방식의 TIL-Relaxed를 확인하려면 reference 입력 변환부터 검증해야 한다.

둘째, **점수가 0으로만 나오는 Barman 상황을 먼저 재생**하는 것이 반복 행동을 분석하는 데 구체적이다. 같은 Barman 7번 첫 successor에서 native MDP의 실행 가능한 후속 경로와 OPTIC에 전달된 결정론적 PDDL을 대조하면, 전이 샘플 선택과 입력 변환, reference heuristic 각각의 영향을 좁힐 수 있다.

셋째, **`rootInterval`에 따른 순위 변화는 13건에서 확인했다.** Tomato 2번처럼 같은 반환값과 시작 시각 구간을 재사용하면 집계에 따른 차이를 계산할 수 있다. 이러한 차이가 실제 실패와 이어지는지는 두 action과 시작 시각을 고정한 뒤 deadline 내 도달 여부를 비교해야 한다. 이 데이터는 seed 1에서 결정 하나를 실행한 결과이며, 성공률이나 반복 행동의 감소를 평가하려면 decision을 실제로 이어서 실행한 결과가 필요하다.
