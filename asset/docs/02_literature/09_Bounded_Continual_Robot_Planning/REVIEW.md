# 근무시간·동적 요청·확률적 실행에 가까운 연구

확인일: 2026-10-18. [문제 정의](../../03_review/02_연구_문제와_환경_정의.md) · [PDF·서지 목록](README.md) · [자료집 점검](../../03_review/07_문헌_자료집_점검_기록.md).

첨부 글에 나온 논문을 재확인하고, 기존 자료집에서 더 직접적인 비교 대상을 찾았다. **요양원이라는 응용, bounded time, stochastic duration, dynamic task arrival, 관측 기반 대응은 각각 이미 연구되어 있다.** 이들을 결합했다는 설명만으로 신규성을 확정할 수 없다. 한편 아래 어떤 한 논문도 사용자 문제 전체를 해결했다고 여기서 판정하지 않는다.

## 1. 확인 범위와 읽는 방법

Q01–Q06, Q08–Q12는 공개 PDF를 확보해 초록·문제 정의·알고리즘의 관련 가정·결론을 선별 확인했다. Q07은 출판사 초록과 서지만 확인했고 공개 PDF 확보에 실패했다. 기존 U02, M03, M05, B02, B04도 관련 절을 확인했다. 전 논문의 정독·구현 재현·성능 검증을 마친 리뷰는 아니다.

표의 ‘비교할 경계’는 본문에서 확인한 모델과 사용자의 요구를 대조한 **검토자의 해석**이다. 기능이 논문에 없다고 증명하는 표가 아니다. 특히 ‘online’은 실행 중 행동 선택, 새 요청 대응, 실행 관측에 따른 dispatch, 계획 계산과 실행의 병행이라는 서로 다른 뜻으로 쓰인다.

## 2. 가장 먼저 대조할 연구

| ID | 연구 | 직접 겹치는 부분 | 비교할 경계 |
|---|---|---|---|
| Q01 | Berman et al., IJCAI 2025 | Symbolic durative actions, concurrency, deadline, online MCTS | Deterministic duration, fixed goal set; search 중 시간 정지 가정 |
| Q02 | Staniaszek et al., RAS 2025 | 실제 time budget, context 관측, stochastic task duration | 위치별 task/reward 모델과 목표 생성·시간 중첩의 차이 |
| Q03 | Duckworth et al., CoRL 2020 / PMLR 2021 | Time-bounded mission, online MCTS, GP belief, stochastic duration | SMDP의 순차 action 결정과 일반 concurrent symbolic action의 차이 |
| Q04 | Lacerda et al., ICAPS 2017 | 요양원 배송, 확률적 실행시간, 제한시간 내 달성 확률 | 주어진 task specification/soft goals의 policy synthesis와 새 goal 유입의 차이 |
| M03 | Choudhury et al., Autonomous Robots 2022 | 운영 horizon, 동적 tasks, stochastic completion, time windows | Task allocation abstraction; online arrival 시 정리의 범위 |
| M05 | Street et al., JAIR 2024 | 확률적 task announcement와 duration, 미래 요청 대비 | Task identity가 알려진 announcement 모델, 대기시간 최소화 |
| Q08 | Lee, MIT MEng thesis 2026 | 새 plan 수신, 실행 이력·시간 제약 유지, receding horizon | Temporal-network execution과 symbolic action synthesis의 차이 |

‘가장 가까운 연구’는 하나의 순위로 정하기 어렵다. **환경과 시간 예산은 Q02/Q04, 동적 요청은 M03/M05, symbolic concurrent action은 Q01, 변경되는 plan의 실행 일관성은 Q08**이 각각 더 직접적이다.

## 3. 논문별 확인 메모

### Q01 — Online Planning in MDPs with Stochastic Durative Actions

[공식 출처](https://www.ijcai.org/proceedings/2025/941) · [로컬 PDF](Q01_2025_Berman_TP_MCTS.pdf). Tal Berman, Ronen I. Brafman, Erez Karpas; IJCAI 2025, 8465–8473, DOI 10.24963/ijcai.2025/941. PDF는 첫 저자를 Tali로, 학회 웹 서지는 Tal로 표기한다.

- **확인:** §3–5, 인쇄 8466–8468쪽. CoMDP+와 TP-MCTS는 확률적 효과, 시작·종료 조건/효과, overall condition과 concurrent execution을 다룬다. 구현의 duration은 outcome 사이에서도 동일한 deterministic 값이다. Start/End compilation과 STN으로 행동 선택과 시작 시점을 함께 다룬다.
- **첨부 글 보완:** 예정된 외생 이벤트에 대응하는 TIL을 지원한다(8467쪽 각주 2). 따라서 ‘외생 이벤트가 전혀 없다’고 비교하면 부정확하다. 진행 중 행동은 중단할 수 없고, 탐색 중 환경시간의 경과를 무시한다(§5).
- **사용할 관점:** Symbolic temporal search의 직접 출발점이다. Stochastic completion과 새 goal arrival가 들어올 때 기존 STN/heuristic/backpropagation의 어떤 가정이 깨지는지 확인해야 한다. 높은 성공률을 목표로 한다는 사실과 무실패 보장은 구분한다.

### Q02 — Time-bounded planning with uncertain task duration distributions

[Oxford 원문·서지](https://ora.ox.ac.uk/objects/uuid%3A756ee734-6d39-40bf-b017-884bcf0f313d) · [로컬 PDF](Q02_2025_Staniaszek_Time_Bounded.pdf). Michal Staniaszek et al.; RAS 186 (2025), 104926, DOI 10.1016/j.robot.2025.104926.

- **확인:** §1–4. 고정된 위치 집합을 서비스하며 time bound 안의 reward를 최대화한다. 도착해서 관측하는 context가 duration 분포에 영향을 준다. Ordering과 time allocation을 함께 다루고 TSP 순서 제약으로 모델을 줄인다.
- **중요한 구분:** 논문은 실제 운영 time bound가 있어도 가변 action 횟수 때문에 terminal states가 있는 acyclic MDP의 infinite-horizon optimisation으로 설명한다(§2). 물리적 근무시간과 MDP step horizon을 같은 뜻으로 쓰면 안 된다.
- **사용할 관점:** ‘관측에 따라 duration model을 활용하는 time-bounded robot mission’은 강한 선행연구다. 일반적인 concurrent PDDL action 및 도착하는 새 symbolic 의무까지 해결하는지는 별도의 비교 대상이다. 전체 필수 작업의 hard completion보다 reward 중심이라는 목적 차이도 남는다.

### Q03 — Time-Bounded Mission Planning in Time-Varying Domains with Semi-MDPs and Gaussian Processes

[PMLR](https://proceedings.mlr.press/v155/duckworth21a.html) · [로컬 PDF](Q03_2021_Duckworth_SMDP_GP.pdf). Paul Duckworth, Bruno Lacerda, Nick Hawes; CoRL 2020 논문집, PMLR 155 (2021), 1654–1668.

- **확인:** §1, §3–4. Time-varying latent dynamics가 action duration/outcome을 바꾼다. GP belief를 online 관측으로 갱신하고 MCTS에서 duration을 샘플링한다. Time-bounded co-safe LTL mission을 다룬다.
- **사용할 관점:** Duration 관측·모델 갱신·online search의 결합 자체를 새로운 아이디어라고 할 수 없다. 목표 집합의 동적 변경, 진행 중 여러 action의 겹침과 자원 점유, 근무 전체 의무에 대한 보장은 추가로 대조해야 한다. GP로 환경 dynamics를 배우는 문제와 단순 미종료 조건부 잔여 시간 갱신도 서로 다르다.

### Q04 — Multi-Objective Policy Generation for Mobile Robots under Probabilistic Time-Bounded Guarantees

[ICAPS](https://ojs.aaai.org/index.php/ICAPS/article/view/13865) · [로컬 PDF](Q04_2017_Lacerda_Care_Home.pdf). Bruno Lacerda, David Parker, Nick Hawes; ICAPS 2017, 504–512.

- **확인:** 모델·time-bounded policy generation 절, care-home 실험과 결론. 확률적 환경 및 action execution time을 모델링하고 primary co-safe LTL task와 soft goals를 함께 고려한다. 실제 시나리오가 요양원 배송과 입소자와의 상호작용이다.
- **사용할 관점:** ‘요양원에서 불확실한 시간 아래 제한시간 내 작업 성공 확률을 관리한다’는 적용·목적의 선행연구다. Policy가 실행 상태에 따라 행동을 바꾸는 것과, 실행 도중 새 task specification을 받고 재합성하는 것은 구분한다. 사용자의 mandatory/optional 구분과 보장 정의를 설계할 때 우선 읽을 논문이다.

### Q05 — Replanning for Situated Robots

[ICAPS](https://ojs.aaai.org/index.php/ICAPS/article/view/3534) · [로컬 PDF](Q05_2019_Cashmore_Situated_Replanning.pdf). Michael Cashmore et al.; ICAPS 2019, 665–673.

- **확인:** Situated replanning 및 interruptible/non-interruptible action 절. 현재 실행 중인 action을 TIL로 후속 계획에 반영하고, 중단을 허용할 때 저수준 모델로부터 bail-out action을 생성한다.
- **사용할 관점:** 재계획 시 진행 중 행동을 지우거나 초기 상태로 되돌리면 안 된다는 직접 근거다. 논문의 time-dependent duration은 시작 시각에 따라 중단 행동의 길이가 변하는 의미이므로 stochastic duration과 동일하지 않다. 안전한 중단·재개의 범위를 연구에 넣을 경우 중요해진다.

### Q06 — Choosing the Initial State for Online Replanning

[AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/17461) · [로컬 PDF](Q06_2021_Fickert_Online_Replanning.pdf). Maximilian Fickert et al.; AAAI 2021, 12311–12319.

- **확인:** 문제 정의와 multi-initial-state search. 기존 계획이 실행되는 동안 재계획하면, 새 계획의 시작 상태는 계산을 시작한 시점의 상태와 다르다. 여러 전환 후보 상태를 탐색에 포함하고 시간에 민감한 평가를 사용한다.
- **사용할 관점:** Replanning wall-clock cost를 실제 환경시간에 반영하기 위한 문헌이다. 여기서 불확실한 계산시간과 사용자가 관심 있는 stochastic skill duration은 별도 축이다. 이를 같은 보장으로 혼동하지 않는다.

### Q07 — Anticipation of goals in automated planning

[출판사 초록](https://journals.sagepub.com/doi/abs/10.3233/AIC-180753?download=true). Raquel Fuentetaja, Daniel Borrajo, Tomás de la Rosa; AI Communications 31(2) (2018), 117–135, DOI 10.3233/AIC-180753. **PDF 미확보.**

- **확인:** 실행 도중 goal이 추가되는 continual planning을 명시한다. 미래 goal arrival 정보로 anticipatory behavior를 만들고 domain-independent 접근을 reactive approach와 비교한다.
- **검증 한계:** 첨부 글의 ‘symbolic temporal action 지원 ✓’는 출판사 초록만으로 확정할 수 없다. Duration, concurrency, arrival independence, 정확한 cost model은 본문을 확보한 뒤 판단한다. 이 문서에서는 일반 durative temporal planning 지원 여부를 미확인으로 둔다.
- **사용할 관점:** 미래 goal 대비 자체의 선행연구다. 본문을 확보하기 전 세부 가정을 바탕으로 연구 공백을 주장하지 않는다.

### Q08 — Continuous Mission Execution over Infinite Time Horizon

[MIT](https://dspace.mit.edu/entities/publication/05033d17-e1eb-4088-a33d-55d77992d110) · [로컬 PDF](Q08_2026_Lee_Continuous_Mission.pdf). Ian Lee; **MIT EECS Master of Engineering 학위논문**, 2026년 2월, 66 PDF쪽. 첨부 글의 ‘박사학위논문’은 표지에 따라 정정한다.

- **확인:** 1·2장, 3장의 CRTE*, 4장의 execution system, 5장의 Rubato conflict extraction. 새 temporal plan과 event observation이라는 두 입력 스트림을 받아 이전 execution commitment를 유지한다. Rubato 관련 기여는 chance-constrained probabilistic network의 **strong controllability** 검사에서 conflict를 추출하는 별도 작업이다.
- **중요한 한계:** 1장 11–12쪽은 cumulative mission risk와 horizon별 계산 효율을 구분하고, 이 논문은 **후자에 초점**을 둔다고 명시한다. 이를 근무 전체 risk budget의 해결로 확대 해석하지 않는다. ‘새 plan이 들어옴’과 ‘새 symbolic goal로부터 action plan을 생성함’도 동일하지 않다.
- **사용할 관점:** Plan transition과 execution history의 핵심 비교 대상이다. Dynamic goal ✓ 한 칸으로 표시하는 것보다 입력·출력의 차이를 설명해야 정확하다.

### Q09 — Robust Execution of Probabilistic Temporal Plans

[AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/11019) · [로컬 PDF](Q09_2017_Lund_Robust_Execution.pdf). Kyle Lund, Sam Dietrich, Scott Chow, James C. Boerkoel Jr.; AAAI 2017, 3597–3604.

- **확인:** Robust Execution Problem, SREA/DREA. 주어진 probabilistic temporal network를 실행할 dispatch strategy의 성공확률을 다룬다. 실행 전에 정하는 static 접근과 실행 결과에 적응하는 dynamic 접근을 비교한다.
- **사용할 관점:** Stochastic duration 아래 실행 성공률과 언제 시작할지의 선행연구다. 새 goal을 위한 symbolic action 생성과 network dispatch를 분리해 비교한다. ‘Dynamic’이라는 명칭만으로 새 task arrival 지원으로 분류하지 않는다.

### Q10 — Robust Execution of Probabilistic STNs

[TIME 2024](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2024.12) · [로컬 PDF](Q10_2024_Hunsberger_Robust_PSTN.pdf). Luke Hunsberger, Roberto Posenato; LIPIcs 318, 12:1–12:19.

- **확인:** §1 및 PSTN→STNU approximation, RTE* 기반 실행. 연속 duration 분포를 interval로 근사하되 실행 중 interval 밖 duration이 나타나는 경우에도 유연한 dispatch로 대응한다. 이 근사에는 nonzero failure risk가 남는다.
- **사용할 관점:** Duration interval을 만들었다는 것과 실행 성공을 보장했다는 것의 차이, 관측에 따라 대응할 실행 전략의 중요성을 보여 준다. 사용자의 목표에서 temporal executor를 만들 경우 U01/U04/U05와 함께 읽는다.

### Q11 — An Approach to Temporal Planning and Scheduling in Domains with Predictable Exogenous Events

[원문·서지](https://arxiv.org/abs/1110.2728) · [로컬 PDF](Q11_2006_Gerevini_Exogenous_Events.pdf). Alfonso Gerevini, Alessandro Saetti, Ivan Serina; JAIR 25 (2006), 187–231. ArXiv 업로드는 2011년이다.

- **확인:** 초록·문제 정의. 알려진 시각의 외생 이벤트가 행동의 precondition을 바꾸고 실행 time window를 만든다. Local-search planning과 constraint-based temporal reasoning을 결합한다.
- **사용할 관점:** ‘정해진 외부 이벤트’에 대한 직접 문헌이다. 예정된 time window와 알려지지 않은 시각의 요청·장비 고장은 다른 모델링 문제다. PDDL+의 event 표현(F03)과도 함께 비교할 수 있지만 event 표현 자체가 online 대응 알고리즘은 아니다.

### Q12 — Proactive and Reactive Constraint Programming for Stochastic Project Scheduling with Maximal Time-Lags

[AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/34854) · [로컬 PDF](Q12_2025_Houten_Stochastic_Project_Scheduling.pdf). Kim van den Houten et al.; AAAI 2025, 26534–26541.

- **확인:** SRCPSP/max 정식화와 비교 방법. Stochastic duration, resource constraints, maximal time lags 아래 proactive CP, online rescheduling 및 STNU 기반 partial-order schedule을 비교한다.
- **사용할 관점:** ‘관측 후 다시 스케줄링’이 충분한지 검증하는 scheduling 비교군이다. 고정된 activity 집합과 symbolic goal/action synthesis의 경계를 명확히 해야 한다. 여기서 CP는 **Constraint Programming**이며 이전 노트의 conformal prediction과 다르다.

## 4. 기존 자료집에서 우선순위를 올릴 논문

### M03 — Dynamic Multi-Robot Task Allocation under Uncertainty and Temporal Constraints

[공개 서지](https://arxiv.org/abs/2005.13109) · [기존 PDF](../06_Multi_Robot_Allocation_and_Scheduling/M03_2022_Choudhury_SCoBA.pdf).

SCoBA는 finite operation horizon, task time windows와 completion CDF를 사용하고 미완료 task의 기대 penalty를 최소화한다(§3). 새 task가 오면 online으로 할당 정책을 다시 계산하므로 환경 수준에서 매우 가깝다. 다만 **Proposition 1의 기대 최적성에는 no new tasks online, full-horizon search, window 끝의 completion 판정 가정이 있다**(§4). Online 실행 실험과 정리의 가정은 구분해야 한다. 일반 symbolic action의 전제조건·효과를 탐색하는 문제와 task-level allocation도 구분한다.

### M05 — Right Place, Right Time: Proactive Multi-Robot Task Allocation Under Spatiotemporal Uncertainty

[저자 원문](https://www.robots.ox.ac.uk/~nickh/papers/street24jair.pdf) · [기존 PDF](../06_Multi_Robot_Allocation_and_Scheduling/M05_2024_Street_Proactive_MRTA.pdf).

Task announcement 시각·위치를 CTMC로 모델링하고, 발표 전에 적절한 위치로 이동해 대기시간을 줄인다. Navigation duration도 확률적이다. **모든 task가 알려져 있고 결국 발표된다**고 가정하며(§1, 138쪽), 임의의 새 symbolic task가 생성되는 모델과는 차이가 있다. 따라서 ‘미래 요청에 대비하는 proactive 결정’의 선행연구로 반드시 포함하되, task universe·arrival 지식·목적함수를 대조한다.

### U02 / B02 / B04 — Duration·관측·보장의 세 갈래

- [U02, Mausam & Weld 2006](../04_Temporal_Uncertainty/U02_2006_Mausam_Weld_Uncertain_Durations.pdf), [저자 원문](https://homes.cs.washington.edu/~weld/papers/mausam-aaai06.pdf): concurrent stochastic duration과 probabilistic effects, multi-modal duration, 정책 탐색을 이미 다룬다. 기대 makespan 중심과 현재의 전체 근무 의무를 대조한다. 단순 duration 추가의 신규성을 주장하기 전에 읽는다.
- [B02, TraCE 2022](../05_Partial_Observability/B02_2022_Carreno_TraCE.pdf), [원문 서지](https://arxiv.org/abs/2207.09709): temporal contingent planning과 sensing을 다룬다. §2–3의 duration은 알려져 있고 controllable하므로, sensing 지원과 stochastic completion 지원을 혼동하지 않는다.
- [B04, Bit-Monnot & Morris 2020](../05_Partial_Observability/B04_2020_BitMonnot_Morris_PO_Temporal_Plans.pdf), [NASA](https://ntrs.nasa.gov/citations/20200003134): 일부 시간 사건이 관측되지 않는 temporal plan의 dynamic controllability를 다룬다. Hidden world-state belief를 일반적으로 해결하는 POMDP와 비교 범위가 다르다.

기초 모델은 F02(PDDL2.1), F03(PDDL+), U01(STNU), U03(CSTNU), U06(resources), 실행 아키텍처는 O01/O02를 이어서 읽는다. 기존 파일을 새 논문으로 중복 수집하지 않았다.

## 5. 첨부 글의 주장에 대한 판정

| 첨부 글의 내용 | 이번 확인 |
|---|---|
| TP-MCTS의 duration은 deterministic | 공식 PDF §3–4에서 확인 |
| TP-MCTS를 외생 이벤트 미지원으로 이해 | TIL 지원을 반영해 보완 필요. 미지의 goal arrival와 구분 |
| Lee(2026)는 박사학위논문 | **MEng 석사논문**으로 정정 |
| Lee의 새 plan 도착을 dynamic goal ✓로 표시 | Plan/network 갱신과 symbolic goal 생성의 경계를 표시해야 함 |
| Lee가 장기 임무의 probabilistic risk까지 통합 해결 | Cumulative mission risk는 해결 범위라고 단정 불가; 1장에 초점 제한 명시 |
| Fuentetaja(2018)가 symbolic temporal action ✓ | 이번에는 본문 미확보. Durative/concurrent 지원은 미확인 |
| Duckworth 논문은 2021년 | 논문집 출판 2021, 학회 CoRL 2020으로 병기 |
| 관련성이 가장 높은 것은 최근 논문들 | 기존 자료집의 2006·2017·2022·2024 연구도 직접 비교 대상 |
| 아직 통합되지 않은 요소가 곧 novelty | 범위별 차이는 확인했지만 전수조사와 실패 사례 검증 전 신규성 확정 불가 |

## 6. 다음 독서와 검증 순서

1. **Q02 + Q04:** 실제 근무시간과 ‘필수 업무 성공’이 기존 reward/soft-goal 목적과 어떻게 다른지 정리한다.
2. **M03 + M05 + Q07:** 미래 요청을 모르는 정도, 알려진 task universe, online optimality/guarantee의 범위를 비교한다. Q07은 본문 확보가 남아 있다.
3. **Q01 + U02:** Symbolic start/end search와 stochastic duration policy의 차이를 이해한다.
4. **Q08 + Q09 + Q10 + U01:** 실행 중 commitment와 temporal feasibility를 지키는 방법을 정리한다.
5. **Q05 + Q06 + B02/B04:** 중단, 계산 지연, 관측을 초기 기여에 포함할지 결정한다. Q11/Q12는 예정 이벤트와 scheduling 비교군으로 읽는다.

연구 공백의 후보는 **계속 변하는 필수 의무, 진행 중인 stochastic action, causal observation, 실제 계산시간 아래 근무 전체의 실행 가능성·신뢰성을 유지하는 행동 선택**이다. 현재 확인은 이 질문이 검증할 가치가 있다는 근거이며, 기존 연구 전체에 해답이 없다는 증거는 아니다. 다음 단계는 작은 반례와 공정한 baseline으로 어떤 기존 가정이 실제 실패를 유발하는지 확인하는 것이다.

추가 심화 자료로 [Santana의 2016년 박사논문](https://dspace.mit.edu/entities/publication/ebc229c3-9329-4b1f-938a-ec344bf37687)은 sensing·CC-POMDP·risk-bounded temporal planning의 연결을, [Wang의 2022년 박사논문](https://dspace.mit.edu/entities/publication/7b3d958e-8bda-4056-9b6e-90c380b851c9)은 risk-bounded dynamic scheduling을 설명한다. 이번에는 저장소 초록을 확인한 후속 독서 링크이며 본문 검토·PDF 수집 완료 항목에는 포함하지 않았다.
