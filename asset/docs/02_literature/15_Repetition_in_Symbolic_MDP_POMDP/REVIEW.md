# Symbolic MDP와 POMDP에서 반복 행동을 다루는 연구

2026-11-26

[2026-12-10 추가 문헌 검토](REVIEW_20261210.md)에 실행 반복과 가치 평가 중복의 원인, 기존 방법과 적용 한계, 새로 확보한 원문을 정리했다.

Butler에서 장바구니를 내려놓고 다시 드는 현상은 **실행에서의 반복**이다. 같은 상태를 서로 다른 탐색 경로에서 다시 계산하는 **탐색의 중복**과, 진척 행동에 기존 상태와 비슷한 점수를 주는 **휴리스틱의 plateau**도 문헌에 나온다. 세 현상은 한 실행에서 같이 나타날 수 있다. 각각을 관찰해야 어느 방법이 우리 사례에 해당하는지 판단할 수 있다. [Butler에서 관찰한 행동과 평가값](../../04_연구노트/20261126_temporal_heuristics.md)

## 먼저 읽을 논문

1. **Hansen과 Zilberstein 2001, LAO\*.** 실패하면 다시 시도하는 정책을 예로 든다. 목표로 나갈 수 있는 순환을 남겨두고도, 상태 그래프에서 정책의 가치를 갱신할 수 있다. 확률적 재시도를 허용하는 이유부터 보면 된다. [PDF 2쪽](papers/01_Hansen_2001_LAO_Star.pdf#page=2)
2. **Kolobov 등 2012, LRTDP 대 UCT.** 제한 시간 안에서 탐색 범위를 정하는 문제가 온라인 확률 계획의 성능에 어떤 영향을 주는지 비교한다. 상태와 남은 horizon을 함께 표현하고, LRTDP의 수렴 판정을 써서 lookahead를 점차 늘린다. [PDF 2–5쪽](papers/03_Kolobov_2012_LRTDP_vs_UCT.pdf#page=2)
3. **Leurent과 Maillard 2020, Monte-Carlo Graph Search.** 여러 행동 경로에서 같은 상태에 도달할 때 정보를 합치는 방법을 연구한다. 먼저 결정론적 MDP에서 분석하고, 확률적 전이에는 별도 변형을 제시한다. [PDF 3쪽부터](papers/06_Leurent_2020_Monte_Carlo_Graph_Search.pdf#page=3)
4. **Ross 등 2008 §5.4와 Avalos 등 2024 §4.** Ross 등은 온라인 POMDP의 트리가 같은 posterior belief를 복제하는 이유와 그래프의 갱신 비용을 설명한다. Avalos 등은 비용을 내면 전체 상태를 알 수 있는 모델에서, 반복해서 도달하는 확정 belief를 순환 그래프에서 공유했다. [Ross PDF 37쪽](papers/14_Ross_2008_Online_Planning_Algorithms_POMDPs.pdf#page=37) · [Avalos PDF 4–6쪽](papers/15_Avalos_2024_AEMS_SR.pdf#page=4)
5. **Muise 등 2014, PO-PRP §3.2.** 센서가 정확하고 관측한 fact가 그대로 유지되는 모형에서는 값을 이미 알 때 같은 sensing이 다시 필요 없음을 조건으로 표현한다. Tomato에 적용하려면 해당 토마토의 익음이 이미 확인됐는지와 이후에 그 값이 바뀔 수 있는지를 확인해야 한다. [PDF 4쪽](papers/23_Muise_2014_PO_PRP.pdf#page=4)
6. **Blumenthal과 Shani 2025.** 온라인 POMCP에 symbolic rollout을 넣고 상태 기반 \(h_{add}\)와 정보 획득을 고려하는 belief 기반 접근을 비교한다. 우리가 집중하는 휴리스틱 개선과 가장 가까운 비교 대상이다. [기존 PDF](../13_Online_PO_Temporal_Heuristics/papers/H03_2025_Domain_Independent_Heuristics_Online_Stochastic_Contingent_Planning.pdf) · [출판본](https://doi.org/10.1007/s10472-024-09947-5)

## 반복이 의미하는 것

| 무엇이 반복됐나 | 문헌에서 쓰는 개념 | 우리 로그에서 확인할 것 |
|---|---|---|
| 실패 뒤 같은 행동을 재시도 | Cyclic policy, proper policy, strong cyclic plan | 새 시도가 성공해서 진척할 확률과 마감 전 남은 시도 횟수 |
| 실행에서 잡기와 내려놓기가 이어짐 | Non-progress loop, looping execution | 한 바퀴 뒤 목표 관련 fact, 자원, 시간 여유, 관측 정보가 어떻게 바뀌는가 |
| 서로 다른 시뮬레이션 경로가 같은 상태 또는 belief에 도달 | Transposition, duplicate belief, graph search | 두 노드에서 앞으로 가능한 전이와 평가가 같은가 |
| 진척 행동도 되돌아가는 행동도 비슷한 평가를 받음 | Heuristic plateau, local minimum | 같은 상태에서 행동 직후 점수, 이후 시뮬레이션 반환값, 최종 선택 점수가 각각 어떻게 다른가 |

**정상적인 재시도.** LAO\*는 확률적 실패로 같은 상태에 돌아오더라도 계속 시도하면 목표에 도달하는 정책을 다룬다. Strong cyclic planning은 가능한 결과로 표현하는 FOND에서 공정성 가정 아래 진척할 수 있는 반복을 허용한다. FOND의 공정성은 무한히 반복할 때의 조건이다. Butler와 Tomato에는 마감이 있어 유한 횟수의 재시도만 가능하다. TP-MCTS 원 논문도 첫 쪽에서 마감에 따라 재시도 가능한 행동과 위험한 행동의 선호가 바뀌는 예를 든다. [LAO\*](papers/01_Hansen_2001_LAO_Star.pdf#page=2) · [조건부 공정성](papers/20_Rodriguez_2021_Flexible_FOND.pdf) · [TP-MCTS 원문](https://www.ijcai.org/proceedings/2025/0941.pdf)

**탐색에서 같은 노드를 알아보려면.** 시간 제약이 있는 MDP에서는 fact 집합과 함께 현재 시각, 실행 중 행동, 앞으로의 실행을 제한하는 STN과 달력을 봐야 한다. 예를 들어 집사는 장바구니를 들었다 놓아서 부엌의 fact가 원래대로 돌아와도, 폐점까지 남은 시간이 줄어든다. POMDP에서는 같은 로봇 위치에서 얻은 관측이 posterior를 바꿀 수 있다. 따라서 **fact만 같은 경우는 반복 진단에는 쓸 수 있지만, 가치나 노드를 그대로 공유할 근거로는 부족하다.** 최신 graph MCTS 원고의 기본 방식도 동일 상태의 값을 같은 탐색 깊이에서 공유한다. 이 조건을 우리 시간 모델에 적용하려면 실제로 남은 시간과 가능한 행동이 일치하는지 따로 봐야 한다. [Graph Search](papers/06_Leurent_2020_Monte_Carlo_Graph_Search.pdf#page=3) · [깊이별 상태 공유](papers/24_Tran_2026_Graph_Based_Stochastic_Power_UCT.pdf#page=4)

**휴리스틱이 같을 때와 같은 노드를 만날 때.** Hoffmann은 delete relaxation의 \(h^+\)가 도메인에 따라 넓은 plateau와 local minimum을 만든다는 점을 분석했다. Asai와 Fukunaga는 고전 계획에서 같은 점수의 노드를 탐색하는 순서를 바꾼다. 두 연구는 우리 점수 동점을 조사할 근거가 된다. Butler의 원인을 확인하려면 완화 계획이 어떤 행동과 자원을 중복 사용했는지 실제 leaf에서 꺼내 봐야 한다. [Hoffmann](papers/17_Hoffmann_2005_Delete_Relaxation_Topology.pdf#page=4) · [Asai와 Fukunaga](papers/18_Asai_2017_Exploration_Plateaus.pdf#page=3)

## 확보한 원문 23편

### MDP의 정책 순환과 온라인 탐색

| 논문 | 처리 방식과 적용 범위 | 원문 |
|---|---|---|
| Hansen과 Zilberstein 2001, *LAO\** | 순환을 허용하는 상태 그래프를 확장하고, 영향을 받은 상태에서 DP로 가치를 갱신한다. 상태가 관측되는 MDP에서의 결과다. | [PDF](papers/01_Hansen_2001_LAO_Star.pdf) |
| Bonet과 Geffner 2003, *Labeled RTDP* | 상태별 값을 유지하며 trial을 돌린다. 선택된 정책의 reachable 부분에서 일관성을 검사해 해결된 상태를 표시한다. | [PDF](papers/02_Bonet_2003_Labeled_RTDP.pdf) |
| Kolobov 등 2012, *LRTDP Versus UCT for Online Probabilistic Planning* | GOURMAND가 LRTDP 수렴 기준으로 유한 horizon을 점차 늘린다. 제한 시간에서 실행 행동을 고르는 직접 비교다. | [PDF](papers/03_Kolobov_2012_LRTDP_vs_UCT.pdf) |
| Keller와 Eyerich 2012, *PROST* | factored RDDL MDP에서 UCT의 Q 초기화, 행동 동등성, 깊이 한도, reward lock을 다룬다. 동등 후보 제거는 같은 후보 상태의 행동 간 비교다. | [PDF](papers/04_Keller_2012_PROST.pdf) |
| Keller와 Helmert 2013, *Trial-Based Heuristic Tree Search for Finite Horizon MDPs* | 휴리스틱, backup, 행동 선택, 결과 선택, trial 길이를 비교 가능한 구성 요소로 정의한다. UCT와 다른 backup을 비교할 때 기준이 된다. | [PDF](papers/05_Keller_2013_Trial_Based_Heuristic_Tree_Search.pdf) |
| Kolobov 등 2012, *A Theory of Goal-Oriented MDPs with Dead Ends* | proper policy와 회피 가능·불가능 dead end를 구분한다. 도달 가능성, 비용, 실패를 어떻게 측정할지 정하는 데 쓸 수 있다. | [PDF](papers/08_Kolobov_2012_Goal_Oriented_MDPs_with_Dead_Ends.pdf) |
| Camacho 등 2016, *From FOND to Robust Probabilistic Planning* | ProbPRP는 FOND 기법을 확률적 목표 계획으로 가져와 회피 가능한 dead end를 피하는 정책을 구성한다. Offline HighProb 방식이다. | [PDF](papers/21_Camacho_2016_ProbPRP.pdf) |
| Busatto-Gaston 등 2020, *Monte Carlo Tree Search Guided by Symbolic Advice for MDPs* | 논리식으로 제한한 경로를 MCTS selection과 simulation에 반영한다. 적용 사례는 평균 보상 MDP이며, 제약에 따른 후보 선택까지 바꾼다. | [PDF](papers/19_Busatto_Gaston_2020_Symbolic_Advice.pdf) |

### 탐색 트리의 중복과 순환 그래프

| 논문 | 처리 방식과 적용 범위 | 원문 |
|---|---|---|
| Saffidine 등 2012, *UCD* | 여러 경로의 공통 노드를 DAG에서 공유하고 방문 수와 평균의 계산 방식을 조정한다. 근거는 게임의 DAG에 대한 분석과 실험이다. | [저자 원고](papers/07_Saffidine_2012_UCD.pdf) |
| Leurent과 Maillard 2020, *Monte-Carlo Graph Search* | 상태가 겹치는 경로에서 계산을 공유해 표본 사용량을 줄인다. 결정론적 분석과 MDP 확률 전이용 변형을 함께 본다. | [PDF](papers/06_Leurent_2020_Monte_Carlo_Graph_Search.pdf) |
| Tran 등 2026, *Graph-Based Stochastic Power-UCT* | 기본 변형은 같은 깊이의 동일 상태를 공유하며, 깊이를 무시할 때 생기는 편향을 별도 변형에서 분석한다. | [arXiv v2](papers/24_Tran_2026_Graph_Based_Stochastic_Power_UCT.pdf) |
| Ross 등 2008, *Online Planning Algorithms for POMDPs* | §5.4는 중복 belief를 그래프로 공유하는 설계와 그때 발생하는 backup 및 확장 비용을 분석한다. 해당 그래프 방법을 실험 비교한 범위는 없다. | [PDF §5.4](papers/14_Ross_2008_Online_Planning_Algorithms_POMDPs.pdf#page=37) |
| Avalos 등 2024, *Online Planning in POMDPs with State-Requests* | AEMS-SR는 정확한 전체 상태를 요청할 수 있을 때 반복되는 확정 belief를 순환 그래프에서 재사용한다. | [RLC 2024 PDF](papers/15_Avalos_2024_AEMS_SR.pdf) |

### 부분관측과 진척 평가

| 논문 | 처리 방식과 적용 범위 | 원문 |
|---|---|---|
| Bonet과 Geffner 2009, *Solving POMDPs: RTDP-Bel vs. Point-based Algorithms* | 이산화한 belief를 해시 키로 삼아 값을 다시 쓴다. 목표 지향 문제의 도달 가능성과 가치 초기화 조건을 설명한다. | [PDF](papers/13_Bonet_2009_RTDP_Bel.pdf) |
| Kim 등 2019, *POMHDP* | Goal POMDP에 복수 휴리스틱을 써서 belief 탐색을 안내한다. 지식 기반 휴리스틱의 병행과 수렴 조건을 다룬다. | [PDF](papers/16_Kim_2019_POMHDP.pdf) |
| Bonet 등 2017, *Completeness of Online Planners for Partially Observable Deterministic Tasks* | 목표에 도달 가능한 연결 그래프에서도 온라인 행동 선택이 좌우로 반복할 수 있음을 보인다. 행동열을 실행하는 조건과 belief가 줄어드는 조건을 분석한다. 전이와 sensing은 결정론적이다. | [PDF 3–5쪽](papers/12_Bonet_2017_Completeness_Online_PO.pdf#page=3) |
| Bertoli 등 2006, *Towards Strong Cyclic Planning under Partial Observability* | 목표로 나갈 가능성이 있는 loop를 허용하고, 목표에 도달한 시점과 이를 알아차린 시점의 지연에 따라 해의 기준을 비교한다. 비결정론적 PO 계획이다. | [PDF](papers/11_Bertoli_2006_Strong_Cyclic_Partial_Observability.pdf) |
| Muise 등 2014, *Computing Contingent Plans via Fully Observable Non-Deterministic Planning* | PO-PRP는 knowledge fact를 써서 오프라인 조건부 계획을 만든다. 같은 sensing의 재실행을 막는 조건은 정확한 관측과 유지되는 knowledge를 이용한다. | [PDF](papers/23_Muise_2014_PO_PRP.pdf) |

### Symbolic 계획의 정책 진척과 plateau

| 논문 | 처리 방식과 적용 범위 | 원문 |
|---|---|---|
| Cimatti 등 1998, *Automatic OBDD-Based Generation of Universal Plans in Non-Deterministic Domains* | 상태 집합을 OBDD로 처리하고 목표로 가는 정책을 역방향으로 구성한다. Strong cyclic 절차가 Figure 4에 있다. | [PDF 4쪽](papers/22_Cimatti_1998_Universal_Plans_Strong_Cyclic.pdf#page=4) |
| Muise 등 2012, *Improved Non-Deterministic Planning by Exploiting State Relevance* | PRP가 관련 fact를 쓰는 조건–행동 정책을 만들고, 피해야 할 상태–행동 쌍과 strong cyclic 확인을 다룬다. | [PDF](papers/10_Muise_2012_PRP.pdf) |
| Rodriguez 등 2021, *Flexible FOND Planning with Explicit Fairness Assumptions* | 어떤 행동의 반복에 공정성을 적용할지를 명시한다. 반복이 허용될 조건을 모델링하는 참고 자료다. | [저자 원고](papers/20_Rodriguez_2021_Flexible_FOND.pdf) |
| Hoffmann 2005, *Where “Ignoring Delete Lists” Works* | 고전 STRIPS·ADL에서 delete relaxation의 plateau, local minimum, dead end와 탈출 거리를 분석한다. | [PDF](papers/17_Hoffmann_2005_Delete_Relaxation_Topology.pdf) |
| Asai와 Fukunaga 2017, *Exploration Among and Within Plateaus in Greedy Best-First Search* | 희소한 진척 신호에 대응해 plateau 사이와 내부의 탐색을 다양화한다. 고전 GBFS를 평가한다. | [PDF](papers/18_Asai_2017_Exploration_Plateaus.pdf) |

2003년 확대판 *Weak, Strong, and Strong Cyclic Planning via Symbolic Model Checking*은 출판사 PDF가 HTTP 403을 반환했고 기관 서지에 첨부 파일이 없다. 위 표의 1998년 AAAI 논문은 동일 연구 계열의 별도 원문이다. [2003년 논문 서지](https://iris.unitn.it/handle/11572/74586) · [다운로드 기록](downloads.json)

## 기존 자료에서 함께 볼 원문

- **TP-MCTS**는 재시도와 마감의 상호작용을 문제로 제시한다. PTRPG로 leaf를 평가하고, 시작 가능 시각 구간을 반영해 행동을 고른다. [Berman 등 2025](../13_Online_PO_Temporal_Heuristics/papers/H10_2025_TP_MCTS_Online_Planning_Stochastic_Durative_Actions.pdf)
- **POMCP**는 action–observation history를 탐색 트리의 노드로 사용한다. 후속 논문의 belief 그래프와 비교할 기준이다. [Silver와 Veness 2010](../14_Temporal_Heuristic_Comparisons/papers/08_Silver_2010_POMCP.pdf)
- **HCP**는 결정론적 부분관측 계획에서 landmark를 활용해 어떤 관측을 먼저 할지 고른다. [Maliah 등 2018](../13_Online_PO_Temporal_Heuristics/papers/H02_2018_HCP_Landmark_Based_Online_Contingent_Planning.pdf)
- **Symbolic POMCP rollout**은 상태와 belief를 이용한 두 rollout 휴리스틱을 비교한다. Goal POMDP에서 확률적 효과까지 반영하는 별도의 연구는 relaxed belief 계획을 RTDP-BEL의 가치 초기화에 사용한다. [Blumenthal과 Shani 2025](../13_Online_PO_Temporal_Heuristics/papers/H03_2025_Domain_Independent_Heuristics_Online_Stochastic_Contingent_Planning.pdf) · [Shani 2024](../13_Online_PO_Temporal_Heuristics/papers/H04_2024_Heuristics_Partially_Observable_Stochastic_Contingent_Planning.pdf)
- **Temporal landmarks**는 어떤 사실이 어느 구간에 유지되어야 하는지와 어떤 행동이 언제 시작·종료되어야 하는지를 표현한다. Butler의 장보기 선행 작업과 폐점을 함께 평가할 때 출발점으로 삼을 수 있다. [Karpas 등 2015](../13_Online_PO_Temporal_Heuristics/papers/H12_2015_Temporal_Landmarks_What_Must_Happen_and_When.pdf)

## 우리 실험에 가져올 비교

**Butler에서 무엇이 높은 값을 받았는지 재현한다.** 같은 상태·시각·STN에서 현관 이동과 장바구니 내려놓기를 다시 평가한다. 두 후보의 직후 점수, 같은 깊이에서 얻은 leaf 점수, 할인 후 반환값, `rootInterval` 집계 후 점수를 나란히 기록한다. 기존 노트에서는 내려놓기 쪽 완화 계획이 한 대의 로봇을 서로 다른 곳에 동시에 보낸 사례와, 별도 상태에서 시간 구간 집계가 장바구니의 순위를 뒤집은 사례를 각각 확인했다. 두 현상에 맞는 수정은 달라진다. [Butler 장보기 진단](../../04_연구노트/20261126_temporal_heuristics.md#133510에-장바구니를-들고도-왜-다시-내려놓았나) · [시간 구간별 집계 분석](../../04_연구노트/20261125.md)

**Tomato에서 같은 검사의 정보 가치를 확인한다.** 첫 검사로 익음이 확인된 경우와, 아직 불확실하거나 관측 뒤 상태가 바뀔 수 있는 경우의 belief를 각각 고정한다. 같은 관측 이력에 기존 휴리스틱과 belief 기반 평가를 적용해 반복 sensing이 얼마나 앞서는지 본다. 정확하고 이미 알고 있는 검사 결과에는 PO-PRP의 분석을 참고하고, 남은 불확실성에는 symbolic POMCP rollout의 belief 평가를 비교 대상으로 쓸 수 있다. [PO-PRP의 sensing 조건](papers/23_Muise_2014_PO_PRP.pdf#page=4) · [Belief 기반 POMCP rollout](../13_Online_PO_Temporal_Heuristics/papers/H03_2025_Domain_Independent_Heuristics_Online_Stochastic_Contingent_Planning.pdf)

**지금 설계할 휴리스틱의 기준.** 반복 횟수만 벌점으로 주기 전에, `장바구니 확보 → 가게 이동 → 담기 → 결제` 같이 순서가 필요한 작업이 현재 시간, 자원, belief에서 얼마나 진행됐는지 추정한다. 같은 탐색 횟수로 후보 순위를 진단한 뒤, 실제 5초 예산으로 반복에 쓴 이벤트 수와 마감 내 목표 달성률을 측정한다. 상태 공유나 가지치기에 손대기 전에 평가값 자체가 달라지는지 확인할 수 있다.
