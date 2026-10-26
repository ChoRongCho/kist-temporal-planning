# 이벤트가 들어오는 Temporal Replanning / Plan Repair: 추가 조사

> 조사일: 2026-10-15 · 기존 목록과 중복되지 않는 14편 추가 · P34–P47 PDF 14편 확보

[전체 연구 지도](README.md) · [기존 33편 설명](PAPERS.md) · [PDF 전체 현황](DOWNLOADS.md) · [서지](references.bib)

## 지금 문제와의 연결

**실행 도중 새 사건이 들어오고 시간 제약을 고려해 남은 계획을 수정하는 연구는 이미 존재한다.** 직접적인 축은 continual temporal planning, temporal plan repair, execution-aware replanning이다. 시간 여유로 사건을 흡수하는 flexible execution과, 재계획이 필요한 시점을 판단하는 monitoring 연구도 함께 읽어야 한다.

현재 문제의 각 요소가 실제로 어떻게 다뤄졌는지를 비교하기 위해 아래 자료를 추가했다. 최신 자료만으로 범위를 좁히지 않고, 직접적인 알고리즘 선행연구와 2025–2026년 로봇 응용·실행기를 함께 포함했다. 이는 선별 조사이며 전수조사는 아니다.

- **진행 중 실행을 유지하면서 수리:** 기존 P04 IxTeT-Exec → P38 IRPF → P37 HiPOP.
- **바뀐 문제에 기존 계획을 재사용:** P45 LPG-adapt → P35 local search → P36 C-TFLAP.
- **재계획 없이 흡수할 수 있는 변화 판단:** P39 robustness envelope → P40 DRE, P46 Olisipo → P41 Janeway.
- **최근 로봇 응용의 사건 처리:** P43 T-RO 2025 → P42 TSM-CTR 2026, P44 AUSPEX 2026.
- **인접한 경로 계획의 시간 여유 활용:** P47 FlexSIPP, 2026년 10월 수정본.

여기서 읽는 순서와 우리 문제와의 관련성은 조사자의 판단이다. 논문이 직접 구현·평가한 기능과 이 연구에 가져올 수 있는 아이디어를 구분했다. PDF 확보와 아래 명시한 부분의 검토를 수행했으며, 모든 원문 정독·설치·재현 실험을 마쳤다는 뜻은 아니다.

## 한눈에 비교

| ID | 연도·발표 | 들어오는 변화 | 시간적으로 다루는 것 | 대응 방식·위치 |
|---|---|---|---|---|
| [P34](#p34) InCELL | 2013 · ICAPS | 실행 중 드러나는 데이터량 등 | 시간·자원 제약, sliding horizon | 제약의 증분 재평가·local search |
| [P35](#p35) Local repair | 2014 · STAIRS | 상태·goal·문제 변경 | Temporal/numeric plan | Seed plan 이웃 탐색 |
| [P36](#p36) C-TFLAP | 2023 · EAAI | 실행 예상과 실제 상태 불일치 | Temporal partial-order plan | 자원 commitment를 보존하는 repair |
| [P37](#p37) HiPOP | 2020 · Autonomous Robots | 새 목표·고장·지연·통신 손실 | Temporal flexibility, 시간 제약 | 지연 흡수 후 필요하면 분산 repair |
| [P38](#p38) IRPF | 2022 · Aerospace | 실행 실패·상태 불일치 | Durative concurrency, 자원, 수리 계산 시간 | 유효 부분 실행과 결함 부분 repair 병행 |
| [P39](#p39) Robustness envelopes | 2019 · AAAI | Duration·소비율 등 매개변수 변화 | 계획 유효성을 보존하는 시간·수치 범위 | 현재 계획 유지 가능 범위 계산 |
| [P40](#p40) DRE | 2021 · TIME | 관측한 duration·소비율 편차 | STN 및 보수적 robustness 범위 | 범위 안 실행, 벗어나면 replanning 요청 |
| [P41](#p41) Janeway | 2026 · ICAPS demo | 완료 시각·세계 상태 변화 | PDDL 2.1, STNU, causal links | 재정렬·reschedule·실패 감지 |
| [P42](#p42) TSM-CTR | 2026 · IEEE Access | 새 task·UAV 고장 | 현재 위치/시간, task deadline | 작업 할당·경로의 계층적 증분 재계획 |
| [P43](#p43) Long-endurance MRTA | 2025 · IEEE T-RO | 지연·고장·새 task | Duration, 충전·동기화, deadline 지연 비용 | Waiting time repair 또는 남은 임무 replan |
| [P44](#p44) AUSPEX | 2026 · ICAPS demo | 새 관측·동적 goal | 실행 feedback과 planning 연결 | Closed-loop 아키텍처; 시간 의미론은 별도 확인 |
| [P45](#p45) LPG-adapt | 2006 · ICAPS | 상태·goal 변경 | PDDL 2.1 temporal plan | Plan stability를 고려하는 repair |
| [P46](#p46) Olisipo | 2021 · TIME | 외부 상태 변화·행동 실패 | Temporal plan의 실행 순서·시점 | 성공 가능성 기반 skip/repeat/reorder |
| [P47](#p47) FlexSIPP | 2026 · SoCS / arXiv v4 | 이동 agent의 지연 | 경로 충돌·시간 여유 | 영향 전파를 제한하는 path replanning |

**Replanning**은 넓게는 실행 중 다시 계획하는 전체 과정을 뜻한다. 그 안에서 기존 계획을 재사용하는 **repair**, 기존 행동과 허용 관계 안에서 시점을 바꾸는 **rescheduling**, 더 유연한 순서로 실행하는 **dispatching**이 구분된다. 각 논문이 쓰는 정의를 따라 비교해야 한다.

## 논문별로 볼 내용

<a id="p34"></a>

### P34. InCELL: 변화한 문제를 빠르게 다시 평가하기

**Dynamic Online Planning and Scheduling Using a Static Invariant-Based Evaluation Model**

Cédric Pralet, Gérard Verfaillie · ICAPS · 2013

[1차 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/13561) · [로컬 PDF](pdfs/P34_2013_Dynamic_Online_Planning_and_Scheduling_Using_a_Static_Invariant_Based_Evaluation_Model.pdf)

- **문제와 시간 모델:** 시간·자원 제약을 포함한 constraint-based local search. 새 정보를 얻으면 sliding horizon에서 계획을 수정하거나 다시 구성한다.
- **실행 중 대응:** 변수 할당이 조금 바뀌었을 때 제약과 목적함수를 증분적으로 재평가하는 데 초점을 둔다. 위성 데이터 다운로드에서 관측 후 알게 되는 데이터량을 다룬다.
- **우리 문제에 읽을 지점과 범위:** 현재 계획을 seed로 쓰고 변경 영향만 빠르게 평가하는 접근의 배경이다. 일반적인 PDDL durative action의 온라인 실행 의미론과 같은 것으로 보지는 않는다. 제목의 invariant는 제약 평가용 계산 구조이며 행동의 over-all invariant와 다르다.
- **확인 범위:** 초록·도입부·문제 적용 부분.

<a id="p35"></a>

### P35. Temporal/numeric plan 자체의 local repair

**Temporal Plan Quality Improvement and Repair using Local Search**

Josef Bajada, Maria Fox, Derek Long · STAIRS 2014; Frontiers in Artificial Intelligence and Applications 264, pp. 41–50 · 2014

[1차 출처](https://kclpure.kcl.ac.uk/portal/en/publications/temporal-plan-quality-improvement-and-repair-using-local-search/) · [로컬 PDF](pdfs/P35_2014_Temporal_Plan_Quality_Improvement_and_Repair_using_Local_Search.pdf)

- **문제와 시간 모델:** PDDL의 temporal·numeric constructs를 포함하는 기존 계획을 입력받아 이웃 계획을 탐색한다.
- **실행 중 대응:** Seed plan에 행동을 삽입·제거하는 방식으로 유효성 및 지정한 비용함수를 개선한다. 외부 사건이나 goal 변경으로 기존 계획이 무효가 되는 상황도 동기로 제시한다.
- **우리 문제에 읽을 지점과 범위:** Makespan만 줄이는 대신 명시한 품질 기준으로 수리한다는 점이 유용하다. 다만 이 논문의 초기 실험만으로 계속 유입되는 사건·진행 중 행동·계산 지연 전체가 처리된다고 판단할 수는 없다. 발표는 ECAI 본회의가 아니라 STAIRS 2014다.
- **확인 범위:** 초록·도입부·알고리즘 설명·초기 실험.

<a id="p36"></a>

### P36. C-TFLAP: 약속을 덜 깨뜨리는 temporal repair

**Plan commitment: Replanning versus plan repair**

Mohannad Babli, Óscar Sapena, Eva Onaindia · Engineering Applications of Artificial Intelligence 123, 106275 · 2023

[1차 출처](https://www.sciencedirect.com/science/article/pii/S0952197623004591) · [로컬 PDF](pdfs/P36_2023_Plan_commitment_Replanning_versus_plan_repair.pdf)

- **문제와 시간 모델:** Temporal forward partial-order planner TFLAP을 기반으로 기존 계획을 seed로 사용해 실패한 계획을 수정한다.
- **실행 중 대응:** 다른 agent와 공유하는 자원·예약·commitment를 가능한 한 보존하도록 heuristic을 설계한다. 환경이 달라졌을 때 목표 달성뿐 아니라 다른 agent에게 전파되는 피해도 평가한다.
- **우리 문제에 읽을 지점과 범위:** 기존 계획 보존의 목적을 action 개수의 유사성보다 자원 사용 약속으로 정의한 사례다. 우리 문제를 단일 로봇으로 시작한다면 다중 agent의 commitment 목적은 선택 사항이며, 진행 중 행동 보존과 동일한 개념도 아니다.
- **확인 범위:** 출판사 초록·도입부·저자 공개 원고의 모델/repair 부분.

<a id="p37"></a>

### P37. HiPOP: 실제 멀티로봇의 temporal plan repair

**Hybrid planning and distributed iterative repair for multi-robot missions with communication losses**

Patrick Bechon, Charles Lesire, Magali Barbier · Autonomous Robots 44, pp. 505–531; first online 2019 · 2020

[1차 출처](https://doi.org/10.1007/s10514-019-09869-w) · [로컬 PDF](pdfs/P37_2020_Hybrid_planning_and_distributed_iterative_repair_for_multi_robot_missions_with_communication_losses.pdf)

- **문제와 시간 모델:** POP와 HTN 방식의 행동 분해를 결합하고, 시간적 여유를 남기는 계획을 만든 뒤 실행 중 수정한다.
- **실행 중 대응:** 로봇 고장, 새 목표, 행동 지연, 통신 단절을 다룬다. 작은 지연은 temporal flexibility로 흡수하고, 불일치가 생기면 기존 계획의 일부를 점진적으로 제거한 뒤 다시 계획해 복구한다.
- **우리 문제에 읽을 지점과 범위:** 현재 문제와 직접적인 선행연구다. 8대 로봇 현장 실험도 보고한다. 단, 핵심 설정은 분산 멀티로봇·부분 통신이며 우리의 단일 의사결정자·유한 horizon 목적과 차이가 있다. 계획 수리 중 실행을 다루는 세부 조건은 모델을 맞춰 비교해야 한다.
- **확인 범위:** 출판사 초록·공개 원고의 아키텍처/repair 설명·실험 개요.

<a id="p38"></a>

### P38. IRPF: 실행을 계속하면서 고장 난 부분만 수리하기

**Autonomous Recovery from Spacecraft Plan Failures by Regulatory Repair While Retaining Operability**

Rui Xu, Chao Chen, Siyao Lu, Zhaoyu Li · Aerospace 9(1), 40 · 2022

[1차 출처](https://www.mdpi.com/2226-4310/9/1/40) · [로컬 PDF](pdfs/P38_2022_Autonomous_Recovery_from_Spacecraft_Plan_Failures_by_Regulatory_Repair_While_Retaining_Operability.pdf)

- **문제와 시간 모델:** 지속 시간, concurrency, 자원 의존성이 있는 행동으로 이루어진 spacecraft plan을 대상으로 한다.
- **실행 중 대응:** 실패한 계획에서 완료된 부분·계속 실행 가능한 부분·결함이 있는 부분을 구분한다. 실행 가능한 행동을 수행하는 동안 결함 부분을 수리하고 적절한 시점에 합친다.
- **우리 문제에 읽을 지점과 범위:** 특히 중요한 비교 대상이다. 수리 계산 중에도 상태가 바뀐다는 문제를 다루고, 수리 시간 제한과 탐색 규제 인자를 둔다. 위성·다중 rover 시뮬레이션이며, 새 서비스 요청을 보상에 따라 수락·거절하는 문제까지 평가한 것은 아니다.
- **확인 범위:** 초록·모델·실행/repair 결합·시간 규제 인자 부분.

<a id="p39"></a>

### P39. Robustness envelope: 재계획이 필요 없는 변화의 범위

**Robustness Envelopes for Temporal Plans**

Michael Cashmore, Alessandro Cimatti, Daniele Magazzeni, Andrea Micheli, Parisa Zehtabi · AAAI 33, pp. 7538–7545 · 2019

[1차 출처](https://ojs.aaai.org/index.php/AAAI/article/view/4745) · [로컬 PDF](pdfs/P39_2019_Robustness_Envelopes_for_Temporal_Plans.pdf)

- **문제와 시간 모델:** 주어진 temporal plan이 duration이나 자원 소비율 등의 변화에도 유효하게 실행될 수 있는 매개변수 영역을 계산한다.
- **실행 중 대응:** Boolean/numeric 상태와 discrete/continuous change를 포함한 모델에서 SMT 기반으로 robustness envelope를 구한다.
- **우리 문제에 읽을 지점과 범위:** 새 행동을 만드는 repair 알고리즘이 아니라 현재 계획을 유지할 수 있는 범위를 판단하는 방법이다. 예상하지 못한 새 goal의 삽입과 임의의 도메인 변경을 자동으로 해결하는 것은 아니다.
- **확인 범위:** 초록·도입부·envelope 정의.

<a id="p40"></a>

### P40. DRE: 유지할지 재계획할지 실행 중 판단하기

**Efficient Anytime Computation and Execution of Decoupled Robustness Envelopes for Temporal Plans**

Michael Cashmore, Alessandro Cimatti, Daniele Magazzeni, Andrea Micheli, Parisa Zehtabi · TIME 2021; LIPIcs 206, Article 13 · 2021

[1차 출처](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2021.13) · [로컬 PDF](pdfs/P40_2021_Efficient_Anytime_Computation_and_Execution_of_Decoupled_Robustness_Envelopes_for_Temporal_Plans.pdf)

- **문제와 시간 모델:** P39의 envelope를 실행에 쓰기 쉬운 독립 구간의 조합으로 근사한다. Anytime 방식으로 보수적인 영역을 점차 넓힌다.
- **실행 중 대응:** Deterministic temporal plan을 STN으로 바꾸고, 관측된 duration·소비율이 envelope 안에 있으면 실행을 이어간다. 밖으로 나가면 보장이 사라졌음을 감지하고 replanning을 요청한다.
- **우리 문제에 읽을 지점과 범위:** ROSPlan 실행 흐름에서 재계획 횟수와 성공률을 평가했다. Envelope 밖이라는 사실은 곧바로 실제 실패가 확정되었다는 뜻은 아니다. 새 요청에 대한 action-level repair와는 별개이며, 정식 발표는 TIME 2021이다.
- **확인 범위:** 초록·도입부·정의·ROSPlan 실행 흐름.

<a id="p41"></a>

### P41. Janeway: 최근의 유연한 temporal executive

**Janeway: A Temporally Flexible Plan Executive**

Jake Olkin, Ian Lee, Kristoff Misquitta, Brian Williams · ICAPS 2026 System Demonstration; 3-page demo paper · 2026

[1차 출처](https://icaps26.icaps-conference.org/program/demos/) · [로컬 PDF](pdfs/P41_2026_Janeway_A_Temporally_Flexible_Plan_Executive.pdf)

- **문제와 시간 모델:** PDDL 2.1 계획을 필요한 ordering만 남기는 형태로 완화하고, STNU 기반 scheduler로 실행 시점과 순서를 조정한다. 제어 가능한/불가능한 duration을 구분한다.
- **실행 중 대응:** 진행 중 causal link를 계속 감시하고, 완료 사건을 관측하면서 dispatch한다. 시간 여유 안에서 기존 행동들을 재조정하는 방식이다.
- **우리 문제에 읽을 지점과 범위:** 2026년의 직접적인 실행 계층 참고자료다. Causal link 위반 시에는 실행을 멈추고 실패를 알린다. 새 goal을 받아 새 행동을 생성하는 완결된 repair planner로 소개하면 안 된다. ICAPS system demonstration 3쪽 논문이다.
- **확인 범위:** 3쪽 demo 본문 전체.

<a id="p42"></a>

### P42. TSM-CTR: 최신 deadline 기반 증분 재계획

**Temporal State-Aware Task Replanning for Multi-UAV Coordination**

Xueqing Li, Xinpeng Lu, Jun Dai, Mingxuan Liang, Zhan Zhang · IEEE Access 14, pp. 88195–88208; published 2026-06-09 · 2026

[1차 출처](https://doi.org/10.1109/ACCESS.2026.3701895) · [로컬 PDF](pdfs/P42_2026_Temporal_State_Aware_Task_Replanning_for_Multi_UAV_Coordination.pdf)

- **문제와 시간 모델:** 현재 UAV 위치·에너지·작업 순서를 연결하며, task의 latest completion time을 명시한다.
- **실행 중 대응:** 새 작업과 UAV 고장에 대해 4단계의 계층적 증분 재계획을 수행하고, 가능한 작은 범위에서 변경하도록 한다. 동적 clustering으로 협력 범위를 조정한다.
- **우리 문제에 읽을 지점과 범위:** 이벤트별로 repair 범위를 늘린다는 설계가 참고된다. 다만 UAV 작업 할당·경로/순서 재계획이 중심이며 일반적인 PDDL precondition/effect 기반 temporal planner와는 다르다. Deadline을 표현한다는 사실만으로 모든 시간 제약의 형식적 만족 보장을 주장하지 않는다.
- **확인 범위:** 초록·문제 모델·계층적 재계획 부분·실험 개요.

<a id="p43"></a>

### P43. T-RO 2025: 장기 로봇 임무의 repair/replan 분기

**Heterogeneous Multirobot Task Allocation for Long-Endurance Missions in Dynamic Scenarios**

Álvaro Calvo, Jesús Capitán · IEEE Transactions on Robotics 41, pp. 6494–6513; published 2025-10-28 · 2025

[1차 출처](https://ieeexplore.ieee.org/document/11219201) · [로컬 PDF](pdfs/P43_2025_Heterogeneous_Multirobot_Task_Allocation_for_Long_Endurance_Missions_in_Dynamic_Scenarios.pdf)

- **문제와 시간 모델:** 배터리 재충전, 여러 로봇의 동시 협업, task 분할·교대를 포함하는 시간 스케줄을 MILP와 heuristic으로 구성한다.
- **실행 중 대응:** 지연은 waiting time 및 동기화 시점 조정으로 수리하고, 수리가 어려운 변화·고장·새 작업은 남은 임무를 다시 계획한다. 현재 상태에서 계속 임무를 수행하는 아키텍처다.
- **우리 문제에 읽을 지점과 범위:** 로봇 저널의 최근 사례로 우선 읽을 가치가 크다. 일반 symbolic temporal search 대신 MRTA/scheduling 문제이며, task duration은 주어진다. 임의의 precedence/time window를 두지 않고 deadline 지연량은 목적함수에서 벌점으로 처리하므로, 우리의 hard deadline 문제와 구분해야 한다.
- **확인 범위:** 초록·문제 정의·목적함수·Mission Replanning and Execution 부분.

<a id="p44"></a>

### P44. AUSPEX: 최근의 closed-loop 로봇 실행 아키텍처

**An Open-Source Framework for Closed-Loop Multi-UAV Planning and Execution**

Maximilian Schnell, Nico Michel, Björn Döschl, Kai Sommer, Jane Jean Kiam · ICAPS 2026 System Demonstration; 3-page demo paper · 2026

[1차 출처](https://icaps26.icaps-conference.org/program/demos/) · [로컬 PDF](pdfs/P44_2026_An_Open_Source_Framework_for_Closed_Loop_Multi_UAV_Planning_and_Execution.pdf)

- **문제와 시간 모델:** 현재 세계 상태·사용 가능한 UAV·동적 goal을 기준으로 계획 문제를 구성하고 실행 feedback을 받아 replanning한다.
- **실행 중 대응:** 수색 중 목표 발견 같은 새 관측이 재계획을 촉발한다. Unified Planning 등 복수 planning 방법을 연결하고 ROS 2로 실행하며 SAR HIL/SIL 사례를 제시한다.
- **우리 문제에 읽을 지점과 범위:** Task planner와 실행기 사이의 관측·재계획 연결을 참고하기 좋다. 3쪽 demo만으로 deadline·invariant·시간 불확실성을 모두 처리하는 새로운 temporal search 알고리즘이라고 볼 수는 없다. ICAPS system demonstration이다.
- **확인 범위:** 3쪽 demo 본문 전체.

<a id="p45"></a>

### P45. LPG-adapt: plan stability의 기본 비교 대상

**Plan Stability: Replanning versus Plan Repair**

Maria Fox, Alfonso Gerevini, Derek Long, Ivan Serina · ICAPS, pp. 212–221 · 2006

[1차 출처](https://pureportal.strath.ac.uk/en/publications/plan-stability-replanning-versus-plan-repair/) · [로컬 PDF](pdfs/P45_2006_Plan_Stability_Replanning_versus_Plan_Repair.pdf)

- **문제와 시간 모델:** PDDL 2.1 문제의 상태·goal이 달라졌을 때 기존 temporal plan을 seed로 local search한다.
- **실행 중 대응:** 처음부터 다시 계획하는 방법과 기존 계획을 수리하는 방법을 계산 시간·품질·stability 측면에서 비교한다. 평가한 stability는 기존 계획과 달라진 행동들의 수에 기반한다.
- **우리 문제에 읽을 지점과 범위:** Repair의 평가 기준을 정할 때 먼저 볼 고전이다. Stability가 높다는 것과 deadline 만족·실행 중 행동 보존·안전성이 자동으로 같아지는 것은 아니다. 이 논문의 replanning은 from-scratch를 뜻하지만 모든 문헌이 그 용어를 그렇게 좁게 쓰는 것은 아니다.
- **확인 범위:** 초록·dynamic problem/stability 정의·실험 설정.

<a id="p46"></a>

### P46. Olisipo: 환경 변화에 따라 실행 행동을 바꾸기

**Olisipo: A Probabilistic Approach to the Adaptable Execution of Deterministic Temporal Plans**

Tomás Ribeiro, Oscar Lima, Michael Cashmore, Andrea Micheli, Rodrigo Ventura · TIME 2021; LIPIcs 206, Article 15 · 2021

[1차 출처](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2021.15) · [로컬 PDF](pdfs/P46_2021_Olisipo_A_Probabilistic_Approach_to_the_Adaptable_Execution_of_Deterministic_Temporal_Plans.pdf)

- **문제와 시간 모델:** Deterministic temporal planner가 만든 계획의 실행 단계에 Dynamic Bayesian Network 기반 확률 추론을 넣는다.
- **실행 중 대응:** 현재 관측과 행동 성공 가능성을 고려해 기존 계획의 행동을 건너뛰거나, 반복하거나, 재정렬한다. ROSPlan dispatcher와 비교하며 불필요한 replanning을 줄이려 한다.
- **우리 문제에 읽을 지점과 범위:** 행동 성공 가능성으로 실행 결정을 바꾸는 점이 초기 skill 모델 관심과도 연결된다. 다만 처음부터 임의의 새 goal에 대해 모든 행동을 탐색하는 online temporal planner는 아니다. 기존 계획을 적응시켜 원래 goal을 달성하는 실행 방법이다.
- **확인 범위:** 초록·도입부·실행 적응 설명.

<a id="p47"></a>

### P47. FlexSIPP: temporal flexibility를 활용한 최신 path replanning

**Precomputing Multi-Agent Path Replanning Using Temporal Flexibility**

Issa Hanou, Eric Kemmeren, Devin Wild Thomas, Mathijs de Weerdt · SoCS 2026; downloaded revised arXiv v4 dated 2026-10-06 · 2026

[1차 출처](https://arxiv.org/abs/2601.04884v4) · [로컬 PDF](pdfs/P47_2026_Precomputing_Multi_Agent_Path_Replanning_Using_Temporal_Flexibility.pdf)

- **문제와 시간 모델:** 다중 agent 경로에서 한 agent의 지연이 다른 agent와의 충돌·연쇄 지연을 일으키는 상황을 다룬다.
- **실행 중 대응:** 다른 agent가 허용할 수 있는 시간 여유를 계산·활용해 지연된 agent의 경로를 재계획하고, 다른 경로들의 변경을 제한한다. 철도 사례와 MAPF 벤치마크를 사용한다.
- **우리 문제에 읽을 지점과 범위:** 시간 여유를 이용해 repair 영향을 국소화하는 알고리즘 참고자료다. 일반적인 symbolic action/goal 생성 문제와는 다른 경로 계획이다. SoCS 2026 관련 논문이며, 저장한 arXiv v4는 코드 오류 수정 후 결과를 반영한 2026-10-06 판본이다.
- **확인 범위:** arXiv 버전 이력·초록·도입부·문제/알고리즘 개요.

## 기존 목록과 함께 먼저 읽을 순서

1. **P04 IxTeT-Exec → P01 Replanning for Situated Robots:** 실행 중 행동·새 목표·자원 변화가 temporal planning 문제로 어떻게 들어가는지 확인한다. P01은 이전 계획 재사용을 하지 않는다는 점을 기준으로 둔다.
2. **P38 IRPF → P37 HiPOP:** 실행 가능한 부분을 남기고 수리하는 구조와, 시간 여유가 부족할 때 repair 범위를 확장하는 방식을 비교한다.
3. **P43 T-RO 2025 → P42 TSM-CTR:** 최근 로봇 응용에서 어떤 이벤트에 local repair와 넓은 replan을 사용하는지 본다. Symbolic planning과 MRTA의 모델 차이를 기록한다.
4. **P41 Janeway → P40 DRE → P46 Olisipo:** 실행기만으로 흡수할 수 있는 변화와 planner를 다시 호출해야 하는 변화를 나눈다.
5. **P45 → P35 → P36:** Repair의 목적이 계산량·계획 품질·변경량·기존 약속 보존 중 무엇인지 비교한다.
6. **P34와 P47:** 변경된 제약의 증분 계산과 시간 여유 활용을 알고리즘 후보로 읽는다.

## 다음 토의에서 확인할 구체적인 질문

| 질문 | 비교할 자료 | 확인할 차이 |
|---|---|---|
| 새로운 요청을 받으면 기존 goal과 실행을 얼마나 보존하는가? | P04, P37, P43 | 상태 변경 복구인지, 새 goal/task 삽입인지 |
| 계산 중 실행이 진행되면 새 계획의 시작 상태를 어떻게 잡는가? | P01, P38, 기존 P06–P09 | 세계가 멈춘 가정인지, 미래 연결 상태와 계산 시간을 다루는지 |
| 지연을 시간 여유로 흡수할지 행동을 바꿀지 어떻게 결정하는가? | P37, P40, P41, P43 | Reschedule 실패·위반 예측·품질 저하 등 전환 조건 |
| Repair에서 무엇을 재사용하는가? | P35, P36, P37, P45 | 행동·인과관계·자원 예약·계산된 제약 중 어느 것인지 |
| 새 요청이 기존 hard deadline과 충돌하면 어떻게 하는가? | P38, P42, P43 및 현재 문제 설정 | 지연 벌점, goal 완수, 요청 거절, infeasible 판정의 차이 |
| 시간 여유와 성공 가능성은 어느 계층에서 쓰는가? | P40, P41, P46 | Planner의 행동 선택과 executive의 실행 적응 구분 |

이 표는 **검증할 비교 질문**이다. 기존 방법이 위 요소들을 모두 지원하지 않는다는 결론이나 새로운 알고리즘의 필요성을 미리 확정하지 않는다. 첫 실험에서는 deterministic duration을 유지한 채 새 goal·실행 가능성 변경부터 넣어도 위 비교를 시작할 수 있다.

## 공개 구현과 판본

- **TSM-CTR:** [저자가 본문에 제시한 코드](https://github.com/Agentyzu/TSM_CTR).
- **AUSPEX:** [공식 구현](https://github.com/UniBwM-IFS-AILab/AUSPEX).
- **Olisipo:** [논문에 연결된 구현](https://github.com/TomasRibeiro96/Olisipo-planner).

링크는 논문이 제공한 구현 위치이며 이번 조사에서 설치·실행하지 않았다. P41·P44는 **ICAPS 2026 system demonstration**으로 본회의 full paper와 구분한다. P47은 SoCS 2026 관련 논문의 **오류 수정 후 arXiv v4**를 저장했고, P36·P37·P40·P43은 대학/저자 공개 원고다. 세부 판본과 실제 다운로드 출처는 [PDF 현황](DOWNLOADS.md)과 [_metadata/downloads.json](_metadata/downloads.json)에 기록했다.
