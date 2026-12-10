# 부분관측 온라인 시간계획과 휴리스틱 설계

작성: 2026-11-17. [논문·PDF 목록](README.md) · [수집 대상과 서지](sources.json) · [실제 다운로드·검증 기록](downloads.json) · [기존 부분관측 시간계획 리뷰](../12_Partially_Observable_Temporal_Planning/review.md)

## 1. 이번 조사의 질문과 결론

찾으려는 것은 **부분관측 환경에서 실행 중 계획하며, 행동의 지속시간과 동시 실행을 고려하는 목표 지향적 symbolic planner**다. 그런 방법의 휴리스틱이 어떤 정보를 입력으로 받아 무엇을 추정하는지 확인한다. 시간 모델이 가까운 연구와, 시간 모델은 다르지만 PO 온라인 휴리스틱을 직접 다루는 연구를 함께 비교했다.

우리 연구의 현재 범위는 **online PO temporal planning을 위한 새 휴리스틱**이다. Domain knowledge의 표현·encoding, temporal landmark, cost partitioning을 후보로 검토한다. 가지치기와 실행 중 목표 추가는 후순위이며, 이 문서는 두 요소를 새 기여로 확정하지 않는다.

확인한 결과는 다음과 같다.

1. **PO 온라인 symbolic planning에서 landmark를 쓰는 선행연구가 이미 있다.** HCP(H01·H02)가 직접적인 비교 대상이다.
2. **Symbolic 모델에서 정보 획득을 고려한 POMCP rollout 휴리스틱도 있다.** H03은 우리 휴리스틱의 중요한 비교 기준이다.
3. **PO·durative·concurrent 모델은 TraCE(H05)에 있지만, 중심 알고리즘은 조건부 시간계획 사전 생성이다.** 온라인 belief tree search와 구분해야 한다.
4. **PO 온라인 계획과 실제 경과시간의 연결은 SPARROW(H07)에 있다.** 다만 순차 POSMDP 탐색이며 일반적인 concurrent PDDL 시간계획은 아니다. 이번에 확인한 자료는 2026년 사전공개 원고다.
5. **TP-MCTS(H10)는 온라인·durative·concurrent이지만 FO다.** PO를 지원하는 기존 방법으로 분류하지 않는다.

검토한 문헌에서 모든 조건을 만족하는 일반적인 단일 방법을 확정하지 못했다. 이것은 분야 전체에 대한 부재 증명이나 “최초” 주장의 근거가 아니다.

## 2. 비교에 쓰는 용어

| 용어 | 이 문서의 의미 | 혼동하면 안 되는 것 |
|---|---|---|
| 부분관측, PO | 실제 상태를 직접 알 수 없어 관측 이력·belief로 결정 | 미래 결과가 확률적이기만 한 FO 문제 |
| 온라인 계획 | 실행 중 현재 정보에서 다음 행동·부분 정책을 계산하고 관측 후 반복 | 미리 만든 조건부 정책을 실행하는 것만으로 온라인 탐색이라 부르기 |
| Durative action | 행동이 실제 모델 시간 동안 진행 | 탐색 알고리즘의 계산시간, 행동 비용만 있는 모델 |
| Concurrent action | 여러 행동의 실행 구간이 겹침 | GPU/CPU 병렬 탐색, relaxed graph에서의 낙관적 병렬 적용 |
| Metric temporal constraint | 지속시간, 시작·종료 시각, 시간창, deadline 등 | LTL의 순서·안전 조건만으로 durative scheduling까지 지원한다고 해석하기 |
| Symbolic planning | 명제·객체·전제조건·효과 등의 구조를 계획에 활용 | 모든 POMDP 구현이 자동으로 PDDL symbolic planner인 것은 아님 |
| Contingent / POMDP | 전자는 가능한 상태 집합과 관측 분기, 후자는 확률까지 포함하는 모델이 흔함 | 확률 없는 contingent 휴리스틱의 보장을 POMDP에 그대로 옮기기 |

온라인의 계획/실행 교차 구조를 배우기 위한 보충 자료는 Ross 등의 [Online Planning Algorithms for POMDPs, 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2748358/)다. 이번 PDF 수집의 핵심 13개 항목에는 포함하지 않았다.

## 3. 요구 기능 비교

### 3.1. 우리 문제의 여섯 조건으로 비교

**Temporal constraint**는 duration 자체와 별개인 deadline·시간창 등의 제약을 뜻한다. **Online**은 실행 중 관측에 따라 다음 행동을 새로 계획하는 것을 뜻한다. **Goal-oriented**는 명시적 목표 상태 도달을 중심으로 하는 문제이며, 일반적인 기대효용 최대화와 구분한다.

○: 직접 다룸 / ×: 해당 논문의 모델·방법 범위 밖 / △: 일부 지원하거나 범위가 다름. ×는 그 방법을 확장하거나 추가 encoding하는 것이 원리적으로 불가능하다는 뜻이 아니다.

| 방법 | PO | Online | Durative action | Temporal constraint | Concurrent action | Goal-oriented |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| [HCP](https://mers-papers.csail.mit.edu/Conference/2014/maliah2014icaps/7913-37000-1-PB.pdf) (H01·H02) | ○ | ○ | × | × | × | ○ |
| [POMCP symbolic heuristics](https://link.springer.com/article/10.1007/s10472-024-09947-5) (H03) | ○ | ○ | × | × | × | ○ |
| [SS-Replan](https://arxiv.org/abs/1911.04577) (H09) | ○ | ○ | × | × | × | ○ |
| [TraCE](https://arxiv.org/html/2207.09709v1) (H05) | ○ | **△** | ○ | ○ | ○ | ○ |
| [HILP](https://doi.org/10.1609/aaai.v37i12.26743) (H06) | ○ | × | ○ | ○¹ | × | △² |
| [SPARROW](https://arxiv.org/html/2609.21008v1) (H07) | ○ | ○ | ○ | ×³ | × | ○ |
| [TP-MCTS](https://www.ijcai.org/proceedings/2025/941) (H10) | **×** | ○ | ○ | ○ | ○ | ○ |
| **우리의 목표 — 구현·검증 완료를 뜻하지 않음** | **○** | **○** | **○** | **○** | **○** | **○** |

1. HILP는 누적 duration과 유한 시간 horizon을 다룬다. 일반적인 concurrent scheduling이나 작업별 시간창을 모두 지원한다는 뜻은 아니다.
2. HILP의 중심 목적은 제약 아래 기대효용 최대화다. 명시적 목표 상태 도달 문제와 범위를 구분한다.
3. SPARROW는 실제 경과시간을 최소화하지만, 그것이 hard deadline·작업 시간창을 지원한다는 뜻은 아니다.

**TraCE의 Online을 단순히 ×로 표시하면 안 된다.** 중심 알고리즘은 조건부 시간계획을 사전에 생성하지만, 논문의 실행 프레임워크는 임무 중 재계획도 지원한다. 따라서 온라인을 넓게 정의하면 우리와 겹친다는 반론이 가능하다. [원문 §5–6](https://arxiv.org/html/2207.09709v1)

우리 연구에서 의도하는 온라인 동작은 다음과 같다.

> 전체 조건부 정책을 미리 완성하지 않고, 현재 belief와 진행 중인 행동의 시간 상태에서 제한된 계산 예산으로 다음 행동과 실행 시점을 결정한다.

현재 검토 범위에서는 여섯 조건을 모두 명확하게 만족하는 방법을 확인하지 못했다. 따라서 **문제·플래너 차원에서는 First 후보**, **휴리스틱 차원에서는 새로운 평가 방법과 성능 개선**을 검토할 수 있다. Best는 동일 문제·계산 예산에서 실험으로 입증할 성과다. 표의 빈칸만으로 First가 확정되지는 않는다. 시간과 진행 중 행동을 상태 변수로 encoding하는 일반 POMDP 접근, TraCE 같은 실행·재계획 시스템과의 비교가 추가로 필요하다.

### 3.2. 전체 문헌의 표현·방법 범위

`직접`은 논문이 해당 기능을 모델·방법의 중심에서 다룬다는 의미다. `범위 다름`은 지원 여부를 단순한 O/X로 판단하면 문제 설정을 왜곡한다는 뜻이다.

| ID / 방법 | PO | 실행 중 온라인 탐색 | 실제 행동 시간 | 실제 동시 실행 | Symbolic 구조 / 핵심 경계 |
|---|---|---|---|---|---|
| H01·H02 HCP | 직접: 초기 불확실성·sensing | 직접 | 일반 metric duration 모델 아님 | 일반 durative concurrency 아님 | Landmark·classical projection, deterministic contingent planning |
| H03 POMCP symbolic heuristics | 직접: 확률적 효과·sensing | 직접 | 평가의 중심은 행동 수 | 일반 durative concurrency 아님 | 구조화한 contingent 모델과 belief 기반 rollout |
| H04 RTDP-BEL heuristics | 직접 | 본 연구 평가는 offline | Unit cost 가정 | 일반 durative concurrency 아님 | Relaxed belief-space plan |
| H05 TraCE | 직접: unknown literal·sensing | 주된 계산은 offline contingent tree 생성 | 직접: durative·TIL·deadline | 직접 | PDDL 확장·OPTIC. 실행 프레임워크의 재계획과 구분 |
| H06 HILP | 직접: 확률적 belief | 주된 계산은 finite-horizon 정책 합성 | 직접: durative POMDP | 누적 duration 모델과 일반 overlapping action은 다름 | Partial ILP가 안내하는 history tree 탐색 |
| H07 SPARROW | 직접: 장애물 종류·해제 시간 등 | 직접 | 직접: POSMDP 경과시간 | 로봇은 직전 행동 완료 후 다음 행동 선택 | 그래프 탐색, 범용 PDDL scheduling 아님 |
| H08 Dec-POSMDP | 직접: local belief | 정책의 비동기 실행을 온라인 정책 재탐색과 구분 | 직접: macro-action 완료시간 | 로봇 간 비동기 macro-action | 다중 로봇 계층 모델; H08 PDF 확보 수준은 목록 참조 |
| H09 SS-Replan | 직접: hybrid belief | 직접 | Metric scheduling이 중심이 아님 | 일반 durative concurrency 아님 | Symbolic + continuous TAMP, 관측 후 재계획 |
| H10 TP-MCTS | **FO** | 직접 | 직접 | 직접 | Start/end·STN·PTRPG |
| H11 SDR | 직접: 초기 불확실성·sensing | 직접 | 일반 metric duration 모델 아님 | 일반 durative concurrency 아님 | Sampling·knowledge compilation·classical replanning |
| H12 Temporal Landmarks | **FO** | 주된 평가는 offline | 직접 | 직접 | 시간 landmark 추출·시간 제약·encoding |
| H13 Cost-optimal landmarks | **FO** | Offline classical search | 일반 metric duration 모델 아님 | Sequential cost 모델 | Landmark 비용 분할과 admissible cost estimate |

원문 링크와 판본 정보는 [논문 목록](README.md)에 있다. H06과 H08은 이번 로컬 PDF 확보 여부와 별개로 공식 초록·기존 문헌 검토의 확인 수준을 구분해 읽는다.

## 4. 휴리스틱은 탐색의 어디에 들어가는가?

휴리스틱을 쓴다는 말만으로 동일한 방법은 아니다.

| 위치 | 계산하는 것 | 가까운 연구 | 우리 설계에서 정할 것 |
|---|---|---|---|
| 다음 관측 선택 | 어떤 정보가 이후 목표 진행에 유용한가 | HCP | Temporal landmark를 열어주는 sensing과 그 준비시간 |
| Rollout policy | Leaf에서 어떤 행동으로 모의 실행을 이어갈까 | H03 | 관측 이력에 맞는 정보 수집·작업 순서 |
| Leaf value | 아직 탐색하지 않은 미래의 비용·성공 가능성 | SPARROW, TP-MCTS | Cost-to-go, earliest completion, deadline 만족 가능성 중 무엇인가 |
| Value 초기화 | 새 belief의 초기 비용 추정 | H04 | Belief relaxation의 계산비용과 정확도 |
| Frontier 평가 | 부분 정책을 어디부터 더 확장할까 | HILP | 시간·효용·위험의 bound를 만드는 방식 |
| Knowledge encoding | 기존 classical heuristic이 무엇을 볼 수 있게 할까 | SDR, SS-Replan | 관측의 필요성과 알려진 사실을 표현하는 방식 |

UCT의 exploration bonus, rollout 행동 선택, leaf의 terminal evaluation은 서로 다른 구성요소다. 실험에서 어느 부분을 바꾸는지 고정해야 새 휴리스틱의 효과를 해석할 수 있다.

## 5. 가장 직접적인 PO symbolic 휴리스틱 연구

### H01·H02 — HCP: 다음 sensing을 landmark로 선택

**서지:** H01은 Maliah·Brafman·Karpas·Shani의 ICAPS 2014 논문, H02는 Maliah·Shani·Brafman의 AAMAS 저널 2018 논문이다. [학회판 원문](https://mers-papers.csail.mit.edu/Conference/2014/maliah2014icaps/7913-37000-1-PB.pdf) · [저널판](https://doi.org/10.1007/s10458-018-9389-9).

- **문제:** 숨은 사실을 관측하며 목표를 달성한다. 전체 정책 트리를 사전에 완성하는 대신 다음 유용한 관측을 고른다.
- **방법:** 현재 정보에서 도달 가능한 sensing 후보를 찾고, 각 관측 결과가 이후 어떤 landmark를 가능하게 하는지 classical projection으로 근사한다. 관측 전제조건을 달성하는 부분 계획을 실행한 뒤 관측·재계획을 반복한다.
- **휴리스틱:** 관측 이후 가능한 landmark, 사실, 추가 sensing의 수와 관측 준비 행동 수를 비교한다. 단순한 entropy 감소보다 목표와 관련된 정보의 가치를 평가한다.
- **저널판의 추가 논의:** Plan tree의 여러 landmark 정의와 knowledge landmark, non-simple domain을 위한 제한 깊이 belief search를 다룬다. 결과별 belief 크기를 이용한 가중 평가는 균등한 가능한 상태에 대한 가정을 확인해야 한다.
- **한계:** Projection의 근사와 다음 관측에 집중하는 선택이 포함된다. 일반적인 metric deadline·진행 중 durative action의 동시 실행을 다루는 방법으로 확대해 해석하지 않는다.
- **우리와의 관계:** “PO 온라인에 landmark를 처음 적용”은 기여로 삼을 수 없다. Temporal information과 관측 준비시간을 결합한 평가의 차이를 구체화해야 한다.

먼저 볼 곳: H01 Algorithm 3와 §5, H02 §4의 landmark 정의와 §6의 sensing 선택. 저널판이 classical landmark cost partitioning을 언급한다는 것과, 제안 HCP가 PO temporal cost partitioning을 구현했다는 것은 다르다.

### H03 — Domain-independent POMCP rollout heuristics

**서지:** Oded Blumenthal·Guy Shani. 저널은 2024년 온라인 공개, 2025년 권호. [저널 원문](https://doi.org/10.1007/s10472-024-09947-5). 2023년 [Rollout Heuristics for Online Stochastic Contingent Planning](https://arxiv.org/abs/2310.02345)은 같은 연구 계열의 선행 원고다.

- **문제:** Goal-POMDP의 긴 행동열에서는 random rollout이 목표를 거의 만나지 못해 유용한 평가를 주기 어렵다.
- **표현:** 명제·전제조건·확률적 효과·관측으로 문제를 구조화한다.
- **단일 상태 휴리스틱:** Delete relaxation의 `h_add`로 rollout 행동을 안내한다. 표본 상태 하나에서 목표까지의 거리를 보므로 정보 획득 필요성을 놓치기 쉽다.
- **Belief 휴리스틱:** 가능한 여러 상태에 fact layer를 두고, 공통으로 가능한 행동과 sensing 결과에 따른 상태 제거를 반영해 relaxed graph를 만든다.
- **평가 위치:** 핵심은 rollout policy다. Leaf에서 값 하나만 즉시 계산하는 PTRPG와 계산 경로가 같지 않다.
- **한계:** 원문의 시간척도는 일반적인 durative/concurrent scheduling이 아니다. Belief graph의 계산비용을 온라인 예산 안에서 감당해야 한다.

먼저 볼 곳: 저널 §5.1·5.2와 Algorithm 3, §6의 stochastic contingent benchmarks. 기존 POMCP와의 value backup 차이도 있어, 논문 구현을 완전히 동일한 기본 POMCP로 간주하지 않는다.

### H04 — RTDP-BEL용 relaxed belief heuristic

**서지:** Guy Shani, *Heuristics for Partially Observable Stochastic Contingent Planning*, ECAI 2024. 확보한 파일은 [arXiv 저자 원고](https://arxiv.org/html/2410.05870v1)다.

- **문제:** 상태별 FO 거리를 합치는 평가가 필요한 sensing의 비용을 충분히 설명하지 못한다.
- **방법:** 가능한 상태를 함께 유지하는 relaxed belief graph에서 관측을 포함한 목표 도달을 계산한다. 확률적 효과도 평가에 반영한다.
- **적용 위치:** RTDP-BEL에서 새 belief의 value 초기화와 trajectory 안내에 사용한다.
- **범위:** 본문은 offline RTDP-BEL을 평가하고 unit action cost를 가정한다. `real-time dynamic programming`이라는 이름만 보고 온라인 실행 평가로 분류하면 안 된다.
- **우리와의 관계:** Belief에서 직접 추정하는 방식과 정보 획득 비용을 배우기 좋다. Duration·진행 중 행동·deadline을 반영하는 것은 별도 설계다.

먼저 볼 곳: §4.1–4.3, 특히 belief relaxation Algorithm 3. H03과 저자가 겹치지만 온라인 rollout과 offline value 초기화라는 평가 위치가 다르다.

## 6. 시간 모델이 가까운 연구

### H05 — TraCE

[Temporal Planning with Incomplete Knowledge and Perceptual Information, 2022](https://arxiv.org/html/2207.09709v1).

Unknown literal·sensing 분기와 durative·numeric temporal planning을 결합한다. OPTIC으로 observation outcome별 temporal branch를 만들고 조건부 트리를 구성한다. 내부 temporal search를 새 PO 휴리스틱으로 대체하는 방식은 아니다.

우리에게는 **PO 시간계획의 표현·벤치마크**가 중요하다. 관측에 따라 달라지는 행동과 충전 시간창·자원을 함께 다루는 Valve Manipulation 등이 있다. 중심 계산은 offline이며, 로봇 실행 프레임워크에 재계획이 있다는 사실과 매 결정 온라인 belief search를 구분한다. 먼저 §3의 모델과 §4의 branch construction을 읽는다.

### H06 — HILP / durative constrained POMDP

[Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions, AAAI 2023](https://doi.org/10.1609/aaai.v37i12.26743).

관측 이력별 정책을 duration·효용·제약과 함께 계산하고, successive partial ILP로 탐색을 안내한다. 우리에게는 **시간 제약을 포함한 frontier bound**의 예다. 임의의 action start/end를 겹쳐 배치하는 PDDL concurrency와 동일하지 않고, 실행 중 매번 다음 행동을 새로 계산하는 실증으로도 간주하지 않는다.

이번 다운로드에서 PDF를 확보하지 못했다면 [기존 리뷰 PT04](../12_Partially_Observable_Temporal_Planning/review.md#pt04)와 공식 공개 초록을 확인 범위로 남긴다. 같은 계열 AIJ 2023 논문을 독립 알고리즘 baseline으로 중복 계산하지 않는다.

### H07 — SPARROW: PO 온라인에서 실제 경과시간을 leaf에 반영

[SPARROW: Survival-POMCP for Adaptive Robot Routing, Observation, and Waiting, arXiv 2026](https://arxiv.org/html/2609.21008v1). 학회·저널 심사 완료 여부는 이번 조사에서 확정하지 않았다.

- **문제:** 일시적으로 막힌 경로에서 기다리기·우회·관측을 선택한다. 장애물 종류와 남은 해제시간 등이 숨겨져 있다.
- **모델:** 다음 상태와 경과시간을 함께 다루는 POSMDP. 실제 duration은 비용과 belief 갱신에 사용하고, 트리 인덱싱에는 duration 양자화를 사용한다.
- **Leaf 평가:** 해당 history에서 얻은 정보로 각 간선의 예상 잔여 지연을 계산하고, 도착 예정 시각에 따라 달라지는 기대비용 최단경로를 구한다. 내부 A*는 장애물 없는 경로 길이를 하한으로 사용한다.
- **중요한 표현 규칙:** Leaf 평가에 아직 관측하지 않은 간선의 latent particle state를 직접 노출하지 않는다.
- **우리와의 차이:** 로봇은 행동 완료 시 다음 행동을 선택한다. 일반적인 동시 실행·symbolic resource·deadline scheduling의 해결책은 아니다.

먼저 §IV-B·IV-C를 읽는다. 환경 모델 학습과 episode 간 value-of-learning도 있지만, 우리 현재 기여 범위로 자동 채택하지 않는다.

### H08·S01 — Dec-POSMDP와 비동기 macro-action

[IJRR 2017 논문](https://doi.org/10.1177/0278364917692864) · [2015년 네 저자 선행 원고](https://arxiv.org/abs/1502.06030).

여러 로봇이 서로 다른 local belief에서 길이가 다른 macro-action을 비동기로 수행하는 계층 모델이다. Belief-space controller와 상위 macro-action 완료시간·보상을 연결한다. 이 구조는 **PO에서 실행시간과 동시 수행을 모델링하는 선례**지만, 정책 실행 중 feedback과 새 정책의 온라인 탐색을 동일시하지 않는다.

2017년 여섯 저자 저널판과 2015년 네 저자 10쪽 원고는 다르다. S01은 보충 자료이며 H08을 확보한 것으로 세지 않는다. H08 PDF가 미확보라면 세부 실험 수치·정책 탐색 전체를 완독했다고 주장하지 않는다. 우리 단일 로봇과 자동 설비의 concurrency를 다중 로봇 macro-action 모델로 옮길 때도 정보·자원 가정을 다시 검토해야 한다.

### H10 — TP-MCTS: 현재 구현과 연결되는 FO 시간계획 기준

[Online Planning in MDPs with Stochastic Durative Actions, IJCAI 2025](https://www.ijcai.org/proceedings/2025/941).

Durative action을 start/end로 다루고 STN으로 시점을 추론하며 MCTS로 다음 실행을 고른다. PTRPG는 시간과 확률을 반영하는 leaf 평가다. **FO MDP**이므로 표본 상태에서의 PTRPG를 belief에 평균내는 것만으로 sensing 가치가 해결됐다고 가정하면 안 된다.

우리 연구에서는 기존 core를 비교 기준으로 보존하고, PO용 평가 입력과 새로운 휴리스틱을 명시적으로 분리해야 한다. 이 문헌 수집 과정에서 C++ 알고리즘을 변경하거나 성능을 재실험하지 않았다. 확보한 PDF는 IJCAI 본문 **9쪽**이며, 저장소의 과거 보충본·다른 길이의 PDF와 구분한다.

## 7. 온라인 symbolic 재계획의 표현을 배우는 연구

### H11 — SDR

[Replanning in Domains with Partial Information and Sensing Actions, JAIR 2012](https://arxiv.org/abs/1401.6048). arXiv 업로드는 2014년이지만 논문 출판연도는 2012년이다.

현재 belief와 양립하는 상태를 표본 추출하고, 지식 명제·관측 가정을 classical problem으로 컴파일해 계획한다. 실행 중 전제조건과 관측을 검증하고 필요할 때 다시 계획한다. History regression은 믿음에 대한 질의를 지원한다.

우리에게 중요한 점은 **실제 상태의 사실과 로봇이 아는 사실을 분리해 표현하면 기존 classical planner도 sensing의 필요성을 볼 수 있다**는 것이다. 일반적인 stochastic effect·noisy sensing·durative overlap까지 이 논문의 실험이 지원했다고 확대하지 않는다. 독자적인 PO temporal heuristic보다 knowledge compilation을 참고한다.

### H09 — SS-Replan

[Online Replanning in Belief Space for Partially Observable Task and Motion Problems, ICRA 2020](https://arxiv.org/abs/1911.04577v2).

숨겨진 물체를 관측·조작하는 hybrid belief TAMP다. 확률적 문제를 비용 기반 결정적 문제로 근사하고 PDDLStream으로 계획한 뒤 첫 행동을 실행한다. 관측 후 belief를 갱신하고, 이전 계획의 미실행 skeleton을 재사용한다.

우리에게는 **실행–관측–갱신–재계획 인터페이스와 계획 재사용**이 유용하다. 새로운 scalar temporal heuristic을 제시한 논문으로 분류하지 않으며, 일반 deadline·concurrent durative scheduling은 평가 범위와 다르다. 먼저 Algorithms 1–2와 계획 tail 재사용 부분을 읽는다.

## 8. Temporal landmark와 cost partitioning의 기반

### H12 — Temporal Landmarks

[Temporal Landmarks: What Must Happen, and When, ICAPS 2015](https://groups.csail.mit.edu/mers/publication_uploads/Publications/2015/Karpas_Wang_Williams_Haslum_ICAPS_2015/TemporalLandmarks_ICAPS_2015.pdf).

필수 사실이 유지되어야 하는 구간과 필수 행동 start/end의 시간점을 정의하고, 그 사이의 시간 제약을 추론한다. FO temporal planning에서 required concurrency를 이해하는 데 가깝다.

논문은 남은 필수 행동의 수·비용 평가와 action cost partitioning을 논의하며, 알려진 시간 제약으로 simple temporal problem을 풀어 makespan 하한을 얻는 방법도 설명한다. 따라서 **temporal landmark와 cost partitioning의 결합 자체도 FO 문헌에 논의된 바 있다.** PO·관측·온라인 계산으로 무엇을 추가하는지 구체화해야 한다.

기존 플래너에 landmark를 넣는 compilation도 다룬다. **실험에서 landmark를 컴파일했다는 것과 관련 시간 제약 전부를 encoding했다는 것은 다르다.** 해당 본문은 시간 제약 전체의 compilation에 한계를 명시한다. 따라서 우리 encoding 제안도 어느 temporal information이 실제 heuristic에 도달하는지 점검해야 한다.

### H13 — Cost-Optimal Planning with Landmarks

[Cost-Optimal Planning with Landmarks, IJCAI 2009](https://www.ijcai.org/Proceedings/09/Papers/288.pdf).

한 행동이 여러 landmark를 달성할 때 그 비용을 반복해서 더하는 문제를 action cost partitioning으로 다룬다. 비음수 분할 비용의 전형적 조건은 다음과 같다.

\[
\sum_i c_i(a)\le c(a),\qquad h(s)=\sum_i h_i(s;c_i).
\]

해당 하한 성질은 각 부분 문제가 원문 문제의 적절한 완화이고 비용 조건이 성립해야 한다. 이를 PO policy의 관측 분기 비용이나 concurrent makespan에 그대로 적용하는 것은 별도 증명이 필요하다.

예를 들어 30분 작업 두 개를 동시에 수행할 수 있다면 duration 합계 60분을 완료시간의 하한이라고 부를 수 없다. **비용 중복 방지, 시간 중첩, belief의 분기별 비용은 각각 구분해 설계해야 한다.**

## 9. 가져와 볼 문제와 벤치마크

| 문제 묶음 | 무엇이 숨겨져 있나 / 시간은 무엇인가 | 가져올 목적 | 원문·공개 경로 |
|---|---|---|---|
| TraCE Valve Manipulation | 밸브 상태, 조작·보고·충전 시간창 | 관측 결과가 후속 행동과 일정을 바꾸는 작은 예 | [H05](https://arxiv.org/html/2207.09709v1), [저자 도메인](https://github.com/YanielCarreno/tcp-domains) |
| TraCE Offshore Energy Platform / Manufacturing Plant | 임무별 hidden literal과 temporal-numeric 제약 | PO + durative + concurrency 표현 참고 | [H05 실험](https://arxiv.org/html/2207.09709v1) |
| H03 Doors | 열린 문을 모르며 sensing·확률적 문 열기 중 선택 | 정보 수집과 물리적 우회/시도 비용의 trade-off | H03 §6.1 |
| H03 Wumpus / Localize / MedPks / Blocks World / Unix | 도메인별 숨은 사실과 관측 | PO symbolic rollout 휴리스틱의 작은 비교 기준 | H03 §6.1 |
| SPARROW 경로 그래프 | 장애물 종류·남은 해제시간, 실제 기다림·이동 시간 | Duration-aware leaf와 정보 누출 방지 참고 | H07 §III–V |
| SS-Replan 주방 조작 | 가려진 물체 pose 등 | Butler와 가까운 온라인 belief 갱신 예 | [H09](https://arxiv.org/abs/1911.04577v2), [저자 구현](https://github.com/caelan/SS-Replan) |

이 표는 논문에 제시된 문제를 정리한 것이다. 벤치마크 파일을 우리 프로젝트로 반입하거나 현재 C++ 입력으로 변환·실행한 것은 아니다. 시간 없는 문제에 duration을 새로 붙이면 **우리가 만든 확장 벤치마크**로 표시해야 한다.

## 10. 우리 문제에 연결할 설계 질문

이 절은 문헌의 결과가 아닌 **우리의 설계 후보**다. 기존 baseline의 알고리즘 변경을 승인하거나 구현을 완료했다는 의미가 아니다.

### 10.1. 평가 입력을 먼저 정의한다

\[
h(b_t,R_t,\mathcal T_t,\mathcal G;K)
\]

| 입력 | 의미 |
|---|---|
| \(b_t\) | 관측 이력에 따른 hidden world state의 belief |
| \(R_t\) | 실행 중 행동과 알려진 시작시각·남은 시간 정보 |
| \(\mathcal T_t\) | 시간 제약, 현재 시각, STN 등 temporal context |
| \(\mathcal G\) | 고정 목표·deadline·필수 작업 |
| \(K\) | 로봇에 공개된 domain knowledge와 작업 규칙 |

고정·관측 가능한 duration을 쓰면 진행 중 행동의 종료시각을 정확히 알 수 있다. 앞으로 duration까지 숨기거나 확률적으로 만들면 belief의 대상에 진행 상태·잔여시간도 포함해야 하는지 다시 정해야 한다.

평가 출력은 **남은 행동 수, 기대 비용, makespan 하한, deadline 만족 확률** 중 무엇인지 정해야 한다. 단위가 다른 값을 근거 없이 합치거나, 임의 점수를 보정된 성공 확률이라고 부르지 않는다.

### 10.2. Domain knowledge와 hidden 정답을 분리한다

- Tomato의 위치·작업 전제조건·바구니/상자 용량·공개된 급수 규칙은 사용할 수 있다.
- 익음·상품성의 실제 값은 관측 전에는 사용할 수 없다. 환경에만 고정한 상품성 토마토 총수도 로봇의 공개 지식으로 정하지 않았다면 사용할 수 없다.
- Butler에서도 관측하지 않은 hidden 사실을 heuristic에 직접 넣으면 FO oracle과의 비교가 된다.
- 시뮬레이션의 latent state를 쓴다는 것과, 로봇의 선택이 그 정보를 아는 것처럼 달라진다는 것은 구분해야 한다. 정보 집합이 같은 history에서 허용되는 선택 규칙을 명시해야 한다.

### 10.3. Landmark를 세 종류로 구분한다

| 후보 | 예시 | 설계할 내용 |
|---|---|---|
| 작업 landmark | 포장 전 토마토가 바구니에 있어야 함 | Domain model로부터 필수성·선후관계를 추출 |
| Knowledge landmark | 올바른 수확을 위해 필요한 상품성 정보 | 개별 토마토의 특정 사실을 반드시 알아야 하는지, 대체 관측이 있는지 검토 |
| Temporal landmark | 식사가 deadline까지 접시에 담겨야 함 | 관측·준비·진행 중 행동을 포함해 가능한 달성 시각 추정 |

관측은 그 자체를 많이 수행할수록 좋은 것이 아니다. Tomato는 필요한 수량 확보에, Butler는 마감 내 식사·빨래 완료에 도움이 되는 관측인지 평가해야 한다. 행동 전제조건이 “실제로 참이면 됨”인지 “참임을 알아야 함”인지에 따라 knowledge landmark의 필요성도 달라진다.

### 10.4. Temporal consistency와 휴리스틱의 보장을 구분한다

Hard deadline의 실제 만족은 실행 의미론·시간 제약 검사로 확인해야 한다. 낙관적인 휴리스틱 값이 높다고 deadline 준수가 보장되지는 않는다. 반대로 admissible하지 않은 점수가 낮다는 이유만으로 실행 가능한 분기를 제거하는 것도 별도 판단이다. 현재 단계에서는 **휴리스틱 안내의 효과**를 연구하고 가지치기는 후순위로 둔다.

### 10.5. 작은 반례부터 비교한다

1. **같은 물리적 거리, 다른 정보:** FO 표본 거리는 같지만 한쪽은 추가 관측이 있어야 목표에 도달하는 문제.
2. **같은 정보량, 다른 목표 관련성:** Entropy는 비슷하게 줄지만 deadline이 있는 작업에 필요한 정보를 주는 관측은 한쪽뿐인 문제.
3. **같은 작업량, 다른 concurrency:** 설비가 자동 동작하는 동안 관측·이동할 수 있는 경우와 없는 경우.
4. **같은 미달성 목표, 다른 시간 여유:** 진행 중 행동의 종료시각과 deadline 때문에 가능한 후속 행동이 달라지는 경우.
5. **공유 관측·공유 작업:** 관측 또는 준비 행동 하나가 여러 landmark에 기여하여 단순 합이 비용을 중복 계산하는 경우.

우선 random rollout, 단일 상태 relaxed heuristic, belief relaxed heuristic을 비교하고, temporal context가 필요한 반례에서 새 평가가 추가로 구분하는 내용을 확인한다. 실험에서는 결정당 wall time, 목표 달성, deadline 위반, 휴리스틱 호출 수·총 계산시간을 함께 기록한다. 더 비싼 휴리스틱이 simulation 수를 줄이므로 전체 온라인 예산 안에서 비교해야 한다.

## 11. 읽는 순서와 아직 확인하지 않은 것

| 순서 | 읽을 자료 | 읽고 답할 질문 |
|---|---|---|
| 1 | H01, 이어서 H02 | 관측 선택에 landmark를 어떻게 쓰며, 무엇을 근사하는가? |
| 2 | H03 §5 | State heuristic과 belief rollout은 어떻게 다른가? |
| 3 | H12, H13 | 시간 필수성과 비용 중복 방지를 어떻게 표현하는가? |
| 4 | H10 PTRPG | 현재 FO 시간 평가에 어떤 temporal information이 들어가는가? |
| 5 | H04, H07 | Belief relaxation과 실제 경과시간 leaf에서 배울 점은 무엇인가? |
| 6 | H05, H11, H09 | 입력 표현·벤치마크·온라인 실행 인터페이스를 어떻게 구성하는가? |
| 보충 | H06, H08·S01 | 정책 합성의 시간 제약과 비동기 macro-action을 어떻게 비교할 것인가? |

이번 작업에서 수행한 것은 논문 수집·형식 확인과 방법론 정리다. 다음 항목은 미완료다.

- 전체 분야에 대한 체계적 전수조사와 novelty의 최종 확정.
- 모든 논문의 모든 증명·실험표에 대한 재검증.
- 원저자 구현 실행과 우리 tomato·butler 입력 호환성 검증.
- PO planner 및 새 휴리스틱 구현·정량 성능 비교.

PDF 확보 여부, 판본, 쪽수, SHA-256은 [목록](README.md)과 [기록](downloads.json)을 따른다. 이전 문헌 폴더에서 확보했다고 기록된 PDF도 현재 체크아웃에 없으면 실제 파일이 존재하는 것으로 간주하지 않는다.
