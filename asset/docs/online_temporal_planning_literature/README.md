# 온라인 행동 계획과 시간 제약: 관련 연구 지도

> 최초 조사: 2026-10-14 · 추가 조사: 2026-10-15 · 연구 논문 47편 + survey 2편
> 목적: 실행 중 관측과 환경 변화에 대응하면서 시간 제약을 고려하는 방법을 비교하기.

[초기 논문별 상세](PAPERS.md) · [Temporal replanning·repair 추가 조사](REPLANNING_AND_REPAIR.md) · [PDF 확보 현황](DOWNLOADS.md) · [BibLaTeX](references.bib) · [연구 아이디어 노트](../online_temporal_planning_research_notes.md)

**2026-10-15 추가:** 이벤트가 들어오는 temporal replanning·repair 관련 자료 14편(P34–P47)을 추가하고 전부 내려받았다. 최근 자료로 T-RO 2025, Janeway·TSM-CTR·AUSPEX 2026, FlexSIPP의 2026-10-06 수정본을 포함한다. [추가 조사와 비교표](REPLANNING_AND_REPAIR.md)에서 실제 지원 범위를 확인할 수 있다.

## 1. 조사한 질문

로봇이 커피 추출을 시작한 뒤 다른 일을 하다가, 추출 완료를 확인하고 서빙한다고 생각한다. 이때 필요한 것은 행동의 선택·순서뿐 아니라 진행 중인 외부 과정, 완료 조건, 자원 점유, 시간 제약, 실행 지연을 함께 고려하는 의사결정이다.

문헌을 찾을 때 다음 세 조건을 기준으로 삼았다.

1. 실행 중 정보를 바탕으로 다음 행동·실행 시각·남은 계획을 결정하거나 수정한다.
2. Duration, deadline, time window, 시간적 중첩·동기화 가운데 적어도 하나를 명시적으로 다룬다.
3. 관측된 결과·지연·환경 정보·새 요구가 계획 또는 실행에 반영된다.

이 세 조건의 교집합에 가까운 논문을 먼저 배치하고, 일부 조건만 충족하는 관련 연구는 이유를 명시해 따로 배치했다. 아래 목록은 주제 중심의 폭넓은 선별 조사이며 분야 전체의 전수 목록은 아니다. 로봇 학회·저널뿐 아니라 모델과 탐색 알고리즘이 직접 연결되는 ICAPS·IJCAI·AAAI 연구도 포함했다.

## 2. 먼저 구분할 네 가지 Online

| 유형 | 실행 중 무엇을 결정하는가? | 대표 |
|---|---|---|
| Online action search | 현재 상태에서 다음 행동과 시점을 새로 탐색 | P02 TP-MCTS, P03 TV-SMDP-GP |
| Situated replanning / plan repair | 진행 중 행동과 기존 제약을 반영해 남은 계획 생성·수정 | P01 Situated Robots, P04 IxTeT |
| Concurrent planning and execution | 더 계산할지, 완성 전 행동을 dispatch할지 결정 | P08–P09 CoPE |
| Observation-based dispatch / policy execution | 준비된 네트워크·정책에서 관측에 맞춰 실행 시각·행동 선택 | P12 STNU, P14–P15 PSTN, P16–P17 시간 의존 정책 |

**Planning과 execution의 concurrency**는 계산하면서 행동한다는 의미일 수 있다. **물리적 행동들의 concurrency**는 세탁기와 로봇이 동시에 작동하는 의미다. 두 가지를 같은 지원 기능으로 표시하지 않았다.

또한 변화는 서로 다르다. 미리 알려진 가게 마감 시각(TIL), 확률적 행동 결과, 불확실한 완료 시각, 계속 변하는 duration 모델, 새 deadline·작업의 도착은 각각 별도의 능력이다. 특히 TIL을 지원한다는 사실만으로 예상하지 못한 환경 변화까지 처리한다고 볼 수 없다.

## 3. 우선 읽을 논문과 중요한 차이

다음 표의 읽는 순서와 관련성 판단은 이 조사자의 제안이다. 기능과 가정은 연결한 원문에 근거한다.

| 순서 | 논문 | 온라인에서 결정하는 것 | 시간·불확실성 | 반드시 확인할 제한 |
|---|---|---|---|---|
| 1 | [P01 · Replanning for Situated Robots](https://www.cs.unh.edu/~ruml/papers/situated-replanning-icaps-19.pdf) | 진행 중 행동이 있는 상태의 재계획, bail out 선택 | Deadline, concurrency, 중단 시점 의존 duration | 이전 계획 재사용은 수행하지 않음; 확률적 duration 추정은 별도 |
| 2 | [P02 · TP-MCTS](https://www.ijcai.org/proceedings/2025/0941.pdf) | 행동 선택과 dispatch 시점 | 확률적 효과, 동시 실행, deadline | Duration deterministic; 탐색 중 시간 정지; 중단 불가 |
| 3 | [P03 · Time-Varying Semi-MDP + GP](https://proceedings.mlr.press/v155/duckworth21a/duckworth21a.pdf) | 관측으로 모델 갱신 후 다음 행동 탐색 | 시변·확률적 duration, deadline | 기본 실행은 한 행동씩; 여러 진행 중 skill의 동시성은 별도 |
| 4 | [P32 · Planning, Execution, and Adaptation / TPMACU](https://ifmas.csc.liv.ac.uk/Proceedings/aamas2022/pdfs/p217.pdf) | 하위 실행 적응과 모델 갱신, 상위 temporal plan 수정 | Temporal/numeric 제약, duration·capability feedback | 하위 정책은 offline; 상위 재계획은 모든 로봇의 임무 종료 후 |
| 5 | [P12 · Dynamic Control / STNU](https://www.ijcai.org/Proceedings/01/IJCAI-2001-e.pdf#page=76) | 완료 관측에 따른 실행 시각과 wait | 제어 불가능한 duration 구간 | 주어진 network의 실행; 행동 생성 search 자체가 아님 |
| 6 | [P08 · Planning and Acting While the Clock Ticks](https://ojs.aaai.org/index.php/ICAPS/article/view/31465) → [P09 · Dispatch-Dependent Values](https://www.ijcai.org/proceedings/2025/943) | 더 탐색할지 먼저 실행할지 | Wall-clock deadline, 계산 시간 | 물리적인 duration uncertainty 및 새 외부 사건은 별도 |
| 7 | [P14 · Robust Execution](https://ojs.aaai.org/index.php/AAAI/article/view/11019) → [P15 · DREAM](https://ojs.aaai.org/index.php/ICAPS/article/view/3454) | 관측 후 dispatch 수정, reschedule 필요성 | 확률적 duration, 시간 제약 만족 확률 | 주어진 temporal network의 재조정 |
| 8 | [P19 · Temporal Platform Constraints](https://www.ijcai.org/proceedings/2021/287) | Task plan을 플랫폼 행동으로 변환 | 상위·하위 행동 간 시간 관계 | 변환 계층이며 online action planner 자체는 아님 |

## 4. 전체 논문 목록

### 1. 온라인 행동 선택과 진행 중 행동의 재계획

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [P01](PAPERS.md#p01) | 2019 · ICAPS | [Replanning for Situated Robots](https://ojs.aaai.org/index.php/ICAPS/article/view/3534) | 진행 중 행동과 중단을 반영한 로봇 재계획 |
| [P02](PAPERS.md#p02) | 2025 · IJCAI | [Online Planning in MDPs with Stochastic Durative Actions](https://www.ijcai.org/proceedings/2025/941) | 확률적 효과·동시성·deadline을 고려한 온라인 MCTS |
| [P03](PAPERS.md#p03) | 2021 · CoRL 2020; PMLR 155 published in 2021 | [Time-Bounded Mission Planning in Time-Varying Domains with Semi-MDPs and Gaussian Processes](https://proceedings.mlr.press/v155/duckworth21a.html) | 시변 환경 관측 + 확률적 duration + 제한 시간 MCTS |
| [P04](PAPERS.md#p04) | 2004 · AAAI | [Interleaving Temporal Planning and Execution in Robotics Domains](https://aaai.org/Papers/AAAI/2004/AAAI04-098.pdf) | Temporal plan repair와 로봇 실행의 교차 |
| [P05](PAPERS.md#p05) | 2023 · 2023 public manuscript; WI-IAT project materials | [Implementing BDI Continual Temporal Planning for Robotic Agents](https://arxiv.org/abs/2309.00327) | BDI·ROS2와 continual temporal planning 통합 |
| [P32](PAPERS.md#p32) | 2022 · AAMAS | [Planning, Execution, and Adaptation for Multi-Robot Systems using Probabilistic and Temporal Planning](https://researchportal.hw.ac.uk/en/publications/planning-execution-and-adaptation-for-multi-robot-systems-using-p/) | 실행 모델 갱신·하위 적응·상위 temporal plan feedback |

### 2. 계산 중에도 흐르는 시간과 계획·실행의 교차

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [P06](PAPERS.md#p06) | 2018 · ICAPS | [Temporal Planning while the Clock Ticks](https://ojs.aaai.org/index.php/ICAPS/article/view/13878) | 계산 중 흐르는 시간이 실행 가능성을 바꾸는 문제 |
| [P07](PAPERS.md#p07) | 2021 · ICAPS | [Situated Temporal Planning Using Deadline-aware Metareasoning](https://ojs.aaai.org/index.php/ICAPS/article/view/15979) | Deadline을 고려한 탐색 계산량 배분 |
| [P08](PAPERS.md#p08) | 2024 · ICAPS | [Planning and Acting While the Clock Ticks](https://ojs.aaai.org/index.php/ICAPS/article/view/31465) | 완성 전 계획의 행동 dispatch |
| [P09](PAPERS.md#p09) | 2025 · IJCAI | [Concurrent Planning and Execution Using Dispatch-Dependent Values](https://www.ijcai.org/proceedings/2025/943) | Dispatch를 반영한 CoPE value와 search |

### 3. Duration uncertainty와 관측 기반 시간 실행

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [P10](PAPERS.md#p10) | 2006 · AAAI | [Probabilistic Temporal Planning with Uncertain Durations](https://homes.cs.washington.edu/~weld/papers/mausam-aaai06.pdf) | 확률적 duration·동시성을 함께 고려한 정책 탐색 |
| [P11](PAPERS.md#p11) | 2008 · Journal of Artificial Intelligence Research 31 | [Planning with Durative Actions in Stochastic Domains](https://www.cse.iitd.ac.in/~mausam/papers/jair08.pdf) | Concurrent durative stochastic planning의 모델·알고리즘 |
| [P12](PAPERS.md#p12) | 2001 · IJCAI | [Dynamic Control Of Plans With Temporal Uncertainty](https://www.ijcai.org/Proceedings/01/IJCAI-2001-e.pdf#page=76) | 외부 과정 완료를 관측하며 시간 제약을 지키는 전략 |
| [P13](PAPERS.md#p13) | 2023 · Information and Computation 293, 105063 | [A faster algorithm for converting simple temporal networks with uncertainty into dispatchable form](https://doi.org/10.1016/j.ic.2023.105063) | 불확실한 시간 네트워크를 빠르게 실행할 형태로 변환 |
| [P14](PAPERS.md#p14) | 2017 · AAAI | [Robust Execution of Probabilistic Temporal Plans](https://ojs.aaai.org/index.php/AAAI/article/view/11019) | 확률적 temporal plan의 동적 dispatch |
| [P15](PAPERS.md#p15) | 2019 · ICAPS | [DREAM: An Algorithm for Mitigating the Overhead of Robust Rescheduling](https://ojs.aaai.org/index.php/ICAPS/article/view/3454) | 언제 reschedule할지와 계산·통신 overhead |
| [P27](PAPERS.md#p27) | 2025 · Information and Computation 307, 105356 | [Recent algorithmic advances in simple temporal networks with uncertainty: From faster controllability checking to faster execution](https://doi.org/10.1016/j.ic.2025.105356) | 최근 STNU controllability·dispatchability 알고리즘 |
| [P30](PAPERS.md#p30) | 2010 · ECAI | [Planning with Concurrency under Resources and Time Uncertainty](https://ericbeaudry.uqam.ca/publications/ebeaudry-ecai2010.pdf) | Continuous duration·resource uncertainty와 Bayesian network |
| [P31](PAPERS.md#p31) | 2005 · AAAI | [Prottle: A Probabilistic Temporal Planner](https://aaai.org/Papers/AAAI/2005/AAAI05-187.pdf) | 확률적 duration·effect timing의 초기 temporal planner |

### 4. 시간 제한 로봇 임무와 task→execution 연결

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [P16](PAPERS.md#p16) | 2025 · Robotics and Autonomous Systems 186, 104926 | [Time-bounded planning with uncertain task duration distributions](https://ora.ox.ac.uk/objects/uuid%3A756ee734-6d39-40bf-b017-884bcf0f313d) | Context에 따른 duration과 시간 예산 내 reward |
| [P17](PAPERS.md#p17) | 2017 · ICAPS | [Multi-Objective Policy Generation for Mobile Robots Under Probabilistic Time-Bounded Guarantees](https://www.prismmodelchecker.org/papers/icaps17.pdf) | 시간 제한 성공 가능성과 부가 목표의 정책 생성 |
| [P18](PAPERS.md#p18) | 2015 · ICAPS | [ROSPlan: Planning in the Robot Operating System](https://ojs.aaai.org/index.php/ICAPS/article/view/13699) | Temporal PDDL 계획·센서·dispatch·실행 연결 |
| [P19](PAPERS.md#p19) | 2021 · IJCAI | [Transforming Robotic Plans with Timed Automata to Solve Temporal Platform Constraints](https://www.ijcai.org/proceedings/2021/287) | Task plan과 저수준 플랫폼의 시간 제약 연결 |
| [P20](PAPERS.md#p20) | 2022 · Applied Sciences 12(8), 4018 | [An Online Task-Planning Framework Using Mixed Integer Programming for Multiple Cooking Tasks Using a Dual-Arm Robot](https://www.mdpi.com/2076-3417/12/8/4018) | 두 팔의 온라인 다중 요리 scheduling |
| [P21](PAPERS.md#p21) | 2025 · Robotics and Autonomous Systems 186 | [A Signal Temporal Logic approach for task-based coordination of multi-aerial systems: A wind turbine inspection case study](https://arxiv.org/abs/2409.12713) | STL 시간 요구와 UAV trajectory·event replanning |

### 5. Temporal logic·관측 분기 기반 온라인 계획과 실행

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [P22](PAPERS.md#p22) | 2023 · 2023 public manuscript | [Online Planning of Uncertain MDPs under Temporal Tasks and Safe-Return Constraints](https://arxiv.org/abs/2302.05152) | Unknown MDP model의 online update; LTL은 비정량 시간 |
| [P23](PAPERS.md#p23) | 2023 · 2023 public manuscript | [Sampling-based path planning under temporal logic constraints with real-time adaptation](https://arxiv.org/abs/2302.11114) | 실행 이력과 sampling tree 재사용; LTLf는 비정량 시간 |
| [P24](PAPERS.md#p24) | 2023 · Autonomous Robots 47 | [SpaTiaL: monitoring and planning of robotic tasks using spatio-temporal logic specifications](https://link.springer.com/article/10.1007/s10514-023-10145-1) | 공간·시간 monitoring; planner는 bounded operator 제외 |
| [P25](PAPERS.md#p25) | 2026 · Preprint; v2 2026-09-28 | [STeP: Signal Temporal Logic for Precise Specifications for Action Generation with Vision Language Models](https://arxiv.org/abs/2607.18580) | STL을 language→execution·monitor·replan 인터페이스로 사용 |
| [P26](PAPERS.md#p26) | 2026 · Preprint; v1 2026-04-20 | [DAG-STL: A Hierarchical Framework for Zero-Shot Trajectory Planning under Signal Temporal Logic Specifications](https://arxiv.org/abs/2604.18343) | STL 분해·timed waypoint·학습 궤적·온라인 recovery |
| [P33](PAPERS.md#p33) | 2022 · AREA 2022; EPTCS 362 | [Temporal Planning with Incomplete Knowledge and Perceptual Information](https://arxiv.org/abs/2207.09709) | Temporal/numeric planning과 불완전 지식의 sensing 분기 |

### 6. 동적 작업 할당과 경로 계획의 인접 연구

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [P28](PAPERS.md#p28) | 2026 · Applied Sciences 16(19), 9414; 2026-09-22 | [Assignment-Preserving Replanning for Dynamic Task Allocation in Multi-UAV Systems](https://www.mdpi.com/2076-3417/16/19/9414) | 새 작업·실패·time-window 변경에 대한 할당 재계획 |
| [P29](PAPERS.md#p29) | 2025 · AAAI | [Concurrent Planning and Execution in Lifelong Multi-Agent Path Finding with Delay Probabilities](https://ojs.aaai.org/index.php/AAAI/article/view/34506) | 새 goal과 이동 지연이 있는 lifelong MAPF |

### 7. 전체 구조를 이해하는 Survey

| ID | 연도·발표 | 논문 | 읽을 이유 |
|---|---|---|---|
| [S01](PAPERS.md#s01) | 2020 · Annual Review of Control, Robotics, and Autonomous Systems 3 | [Automated Planning for Robotics](https://doi.org/10.1146/annurev-control-082619-100135) | Planning 모델과 로봇 실행의 전체 구조 |
| [S02](PAPERS.md#s02) | 2025 · AI Magazine 46, e70034 | [Model-based AI planning and execution platforms for robotics](https://onlinelibrary.wiley.com/doi/10.1002/aaai.70034) | 플랫폼별 모델·monitoring·replanning 범위 비교 |

### 7. 이벤트를 반영하는 Temporal Replanning / Plan Repair 추가 조사

| ID | 연도·발표 | 논문 |
|---|---|---|
| [P34](REPLANNING_AND_REPAIR.md#p34) | 2013 · ICAPS | [Dynamic Online Planning and Scheduling Using a Static Invariant-Based Evaluation Model](https://ojs.aaai.org/index.php/ICAPS/article/view/13561) |
| [P35](REPLANNING_AND_REPAIR.md#p35) | 2014 · STAIRS 2014; Frontiers in Artificial Intelligence and Applications 264, pp. 41–50 | [Temporal Plan Quality Improvement and Repair using Local Search](https://kclpure.kcl.ac.uk/portal/en/publications/temporal-plan-quality-improvement-and-repair-using-local-search/) |
| [P36](REPLANNING_AND_REPAIR.md#p36) | 2023 · Engineering Applications of Artificial Intelligence 123, 106275 | [Plan commitment: Replanning versus plan repair](https://www.sciencedirect.com/science/article/pii/S0952197623004591) |
| [P37](REPLANNING_AND_REPAIR.md#p37) | 2020 · Autonomous Robots 44, pp. 505–531; first online 2019 | [Hybrid planning and distributed iterative repair for multi-robot missions with communication losses](https://doi.org/10.1007/s10514-019-09869-w) |
| [P38](REPLANNING_AND_REPAIR.md#p38) | 2022 · Aerospace 9(1), 40 | [Autonomous Recovery from Spacecraft Plan Failures by Regulatory Repair While Retaining Operability](https://www.mdpi.com/2226-4310/9/1/40) |
| [P39](REPLANNING_AND_REPAIR.md#p39) | 2019 · AAAI 33, pp. 7538–7545 | [Robustness Envelopes for Temporal Plans](https://ojs.aaai.org/index.php/AAAI/article/view/4745) |
| [P40](REPLANNING_AND_REPAIR.md#p40) | 2021 · TIME 2021; LIPIcs 206, Article 13 | [Efficient Anytime Computation and Execution of Decoupled Robustness Envelopes for Temporal Plans](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2021.13) |
| [P41](REPLANNING_AND_REPAIR.md#p41) | 2026 · ICAPS 2026 System Demonstration; 3-page demo paper | [Janeway: A Temporally Flexible Plan Executive](https://icaps26.icaps-conference.org/program/demos/) |
| [P42](REPLANNING_AND_REPAIR.md#p42) | 2026 · IEEE Access 14, pp. 88195–88208; published 2026-06-09 | [Temporal State-Aware Task Replanning for Multi-UAV Coordination](https://doi.org/10.1109/ACCESS.2026.3701895) |
| [P43](REPLANNING_AND_REPAIR.md#p43) | 2025 · IEEE Transactions on Robotics 41, pp. 6494–6513; published 2025-10-28 | [Heterogeneous Multirobot Task Allocation for Long-Endurance Missions in Dynamic Scenarios](https://ieeexplore.ieee.org/document/11219201) |
| [P44](REPLANNING_AND_REPAIR.md#p44) | 2026 · ICAPS 2026 System Demonstration; 3-page demo paper | [An Open-Source Framework for Closed-Loop Multi-UAV Planning and Execution](https://icaps26.icaps-conference.org/program/demos/) |
| [P45](REPLANNING_AND_REPAIR.md#p45) | 2006 · ICAPS, pp. 212–221 | [Plan Stability: Replanning versus Plan Repair](https://pureportal.strath.ac.uk/en/publications/plan-stability-replanning-versus-plan-repair/) |
| [P46](REPLANNING_AND_REPAIR.md#p46) | 2021 · TIME 2021; LIPIcs 206, Article 15 | [Olisipo: A Probabilistic Approach to the Adaptable Execution of Deterministic Temporal Plans](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2021.15) |
| [P47](REPLANNING_AND_REPAIR.md#p47) | 2026 · SoCS 2026; downloaded revised arXiv v4 dated 2026-10-06 | [Precomputing Multi-Agent Path Replanning Using Temporal Flexibility](https://arxiv.org/abs/2601.04884v4) |

지원하는 이벤트·시간 모델·repair 범위와 우선 읽을 순서는 [별도 비교 문서](REPLANNING_AND_REPAIR.md)에 정리했다.

## 5. 네 문제의식과 연결되는 읽기 경로

| 질문 | 먼저 읽을 자료 | 읽으며 구분할 것 |
|---|---|---|
| 커피 추출을 기다리면서 다른 일을 해도 되는가? | P12 → P14 → P02 | 완료 event를 관측하는 실행 전략과 새 행동의 선택 |
| 행동이 아직 끝나지 않았을 때 어떻게 다시 계획하는가? | P01 → P10 → P11 | 진행 중 행동의 invariant·end effect·잔여 시간 표현 |
| 환경 때문에 duration이 바뀐다면? | P03 → P16 → P32 | 모델의 online update, 정책 실행, action search의 차이 |
| 생각하는 동안 deadline이 다가오면? | P06 → P07 → P08 → P09 | 계산 시간이 실행 가능성을 바꾸는 방식 |
| 모든 관측마다 다시 계산해야 하나? | P14 → P15 → P27 | Rescheduling trigger와 temporal reasoning 비용 |
| 시간 요구를 task에서 motion으로 어떻게 전달하나? | P19 → P21 → P25 → P26 | 플랫폼 모델, STL 명세, 실행 feedback, 실제 지원하는 제약 |
| 새 요구·time window가 들어오면? | P05 → P28, 인접 비교 P29 | 행동 선택인지 고정 작업의 재할당·경로 조정인지 |
| 완료 상태를 아직 모르면 관측과 계획을 어떻게 엮나? | P33 → P24 → P25 | Sensing의 계획 분기와 시간 불확실성의 관측을 구분 |

LTL/LTLf의 “eventually”, “until”, 순서 조건만으로는 초 단위 deadline이 생기지 않는다. P22·P23은 환경 변화에 대한 반응을 읽기 위한 인접 문헌이다. P24는 표현·monitoring에서 시간 구간을 지원하지만 논문의 planning 절은 그 구간 연산자를 제외한다. 이러한 범위 차이는 [P22–P24 상세](PAPERS.md#p22)와 원문에 명시했다.

## 6. 현재 근거로 말할 수 있는 것

- **진행 중 행동, 관측 기반 시간 실행, 실제 계산 시간은 각각 이미 연구되어 있다.** 단순히 online + temporal + robotics를 결합했다는 사실로 novelty를 정할 수 없다.
- **가까운 논문들도 서로 다른 부분을 해결한다.** P02의 확률적 효과, P03의 시변 duration, P01의 진행 중 행동·중단, P09의 계산 지연을 같은 기능 묶음으로 볼 수 없다.
- **여기서는 research gap을 확정하지 않았다.** 위 논문들의 가정을 같은 작은 문제에 맞춰 비교한 뒤, 실제로 빠지는 기능이나 계산 병목을 검증해야 한다.

이 세 항목은 위 문헌 비교에 따른 조사자의 해석이다. 예를 들어 P02에 stochastic duration이 없다는 사실은 P10·P11·P03까지 고려하지 않고 새로운 공백으로 주장할 근거가 되지 않는다.

## 7. 정독할 때 채울 비교 항목

1. 어떤 행동을 선택하는가, 주어진 작업의 시점만 조절하는가?
2. Duration은 고정값·제어 가능한 범위·외부 결정 구간·확률 분포 중 무엇인가?
3. 진행 중 행동과 외부 과정은 state에 어떻게 들어가는가?
4. 미완료 관측으로 잔여 시간 판단을 갱신하는가?
5. 물리적 행동의 동시성, 자원 충돌, 시작·종료 조건을 어떻게 처리하는가?
6. 중단·재개·재시작과 안전한 bail out 중 무엇을 지원하는가?
7. 계획 계산·센싱·통신 지연이 실제 deadline에 포함되는가?
8. 기존 plan·search tree·temporal network 중 무엇을 재사용하는가?
9. 새 목표·deadline·환경 상태·duration distribution의 변화 중 무엇을 허용하는가?
10. 보장은 모델 안의 feasibility·dynamic controllability·확률적 시간 만족 중 무엇이며, 실제 물리적 성공과 어떻게 연결되는가?

## 8. 공개 구현과 기존 조사 연결

- [TP-MCTS 공식 구현](https://github.com/taliBerman5/TP_MCTS): P02. 로컬의 기존 TP_MCTS 코드와 연결해 읽을 출발점.
- [DREAM 공식 구현](https://github.com/HEATlab/DREAM): P15. 불확실한 사건에 대한 rescheduling 빈도 비교용.
- [ROSPlan 공식 구현](https://github.com/KCL-Planning/ROSPlan): P18. 계획·센서·행동 실행 연결의 아키텍처 참고.
- [BDI continual planning 공식 프로젝트](https://rti-bdi.github.io/wi-iat-2023/): P05. ROS2-BDI, JavaFF와 Webots 시나리오 링크 제공.
- [STL 다중 UAV 프로젝트](https://mrs.fel.cvut.cz/milp-stl): P21. 시간 명세와 실제 실행·재계획 사례.
- [기존 skill 모델과 temporal planning 조사](../learned_skill_temporal_planning/README.md): 학습된 duration·success 및 TAMP 쪽을 확장해 읽을 자료.
- [기초 문헌 안내](../README.md#기초-문헌-모음): STN, PDDL2.1, PDDL+, 기본 temporal planner 및 부분 관측 배경.

공개 구현 링크는 자료 존재를 확인한 것이며 설치·실행·재현 실험을 수행했다는 뜻은 아니다. **2026-10-15 기준 49편 중 47편의 PDF를 `pdfs/`에 확보했다.** P27은 서버 접근 차단, S01은 공개 원문 미확보 상태다. [PDF 목록과 판본·실패 기록](DOWNLOADS.md)에서 확인할 수 있다.
