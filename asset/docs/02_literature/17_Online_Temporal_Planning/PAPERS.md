# 논문별 의미와 지원 범위

> 조사일: 2026-10-14 · 연구 논문 33편 + survey 2편

[전체 지도와 읽는 순서](README.md) · [추가 14편: Replanning·Repair](REPLANNING_AND_REPAIR.md) · [서지](references.bib)

공식 proceedings, 출판사, 저자 공개 원문, 대학 저장소와 공식 프로젝트를 근거로 정리했다. 아래의 **확인 범위**는 실제 열람 범위다. 초록만 확인한 논문을 정독한 것으로 간주하지 않는다. **한계·구분**에는 원문이 명시한 제한과, 확인된 기능을 기준으로 한 이 조사자의 분류를 함께 적었다. 확인되지 않은 기능은 부재가 입증된 것이 아니라 확인 보류다.

> 이 문서는 최초 33편과 survey 2편의 설명이다. 2026-10-15 추가한 P34–P47의 설명과 PDF는 [추가 조사](REPLANNING_AND_REPAIR.md)에 있다.

## 1. 온라인 행동 선택과 진행 중 행동의 재계획

<a id="p01"></a>

### P01 · Replanning for Situated Robots

**2019 · ICAPS**  
Michael Cashmore; Andrew Coles; Bence Cserna; Erez Karpas; Daniele Magazzeni; Wheeler Ruml  
[공식/저자 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/3534) · [공개 원문](https://www.cs.unh.edu/~ruml/papers/situated-replanning-icaps-19.pdf) · [로컬 PDF](pdfs/P01_2019_Replanning_for_Situated_Robots.pdf)

- **어떤 결정을 하는가:** 이미 행동이 진행 중인 상태에서 다시 행동을 선택하고 계획한다. 실행 중 행동의 invariant와 종료 효과를 재계획 문제에 보존하고, 저수준 상태로부터 bail out 행동을 생성해 중단 가능한 방식을 탐색한다.
- **어떤 시간을 다루는가:** Durative actions, deadline/TIL, 진행 중 행동, 중단 시점에 따라 달라지는 duration.
- **변화에 어떻게 대응하는가:** 재계획이 호출된 현재 상태와 진행 중 행동을 반영한다. RCLL 시뮬레이션과 실제 로봇 실험이 있다.
- **한계·구분:** 확률적 duration 분포를 갱신하는 방법은 아니다. 결론에서 이전 계획을 활용하지 않았다고 명시한다. 중단 지원을 일반적인 진행률 보존·재개 지원과 동일시하면 안 된다.
- **확인 범위:** 본문의 재계획 정식화, bail out generator, 실제 로봇 실험 및 결론 확인.

<a id="p02"></a>

### P02 · Online Planning in MDPs with Stochastic Durative Actions

**2025 · IJCAI**  
Tal Berman; Ronen I. Brafman; Erez Karpas  
[공식/저자 출처](https://www.ijcai.org/proceedings/2025/941) · [공개 원문](https://www.ijcai.org/proceedings/2025/0941.pdf) · [공식 구현/자료](https://github.com/taliBerman5/TP_MCTS) · [로컬 PDF](pdfs/P02_2025_Online_Planning_in_MDPs_with_Stochastic_Durative_Actions.pdf)

- **어떤 결정을 하는가:** TP-MCTS가 현재 상태에서 다음 행동과 dispatch 시점을 함께 탐색한다. Start/End 분해, STN, 확률적 temporal relaxed planning graph, 시간 구간을 다루는 backpropagation을 결합한다.
- **어떤 시간을 다루는가:** 동시 실행, 시작·종료 조건과 효과, invariant, deadline 및 TIL로 표현 가능한 time window. Duration은 deterministic이며 확률성은 행동 효과에 있다.
- **변화에 어떻게 대응하는가:** 샘플링한 행동 결과를 반영해 현재 상태와 STN을 갱신하고 다음 결정을 내린다.
- **한계·구분:** §5는 실행 중 행동 중단 불가, 탐색 중 시간 정지 가정을 명시한다. 부분 관측도 다루지 않는다. 따라서 stochastic duration, 실제 계산 지연, 임의의 새 deadline을 모두 처리하는 방법으로 해석하면 안 된다.
- **확인 범위:** 본문 §4–5의 모델·가정·온라인 루프 및 공식 구현 README 확인.

<a id="p03"></a>

### P03 · Time-Bounded Mission Planning in Time-Varying Domains with Semi-MDPs and Gaussian Processes

**2021 · CoRL 2020; PMLR 155 published in 2021**  
Paul Duckworth; Bruno Lacerda; Nick Hawes  
[공식/저자 출처](https://proceedings.mlr.press/v155/duckworth21a.html) · [공개 원문](https://proceedings.mlr.press/v155/duckworth21a/duckworth21a.pdf) · [로컬 PDF](pdfs/P03_2021_Time_Bounded_Mission_Planning_in_Time_Varying_Domains_with_Semi_MDPs_and_Gaussian_Processes.pdf)

- **어떤 결정을 하는가:** 변하는 환경의 잠재 변수를 GP로 추정하고, 그 환경이 행동의 duration과 결과에 주는 영향을 TV-SMDP로 모델링한다. MCTS에서 실행 시간을 샘플링해 제한 시간 안의 임무 성공 가능성을 평가한다.
- **어떤 시간을 다루는가:** 연속 확률적 duration, 시변 duration 모델, 전체 임무 deadline, co-safe LTL 임무.
- **변화에 어떻게 대응하는가:** 매 의사결정 시 환경 관측으로 belief를 갱신하고 MCTS 후 한 행동을 실행한다. 실제 해류 데이터를 이용한 해양 로봇 시뮬레이터로 평가한다.
- **한계·구분:** §3·5의 기본 모델과 실행 루프는 순차적 행동 선택이다. 여러 진행 중 skill의 병렬 실행이나 중단·재개를 직접 지원한다고 볼 수 없다. 잠재 환경 함수에는 smooth/time-varying 가정이 있다.
- **확인 범위:** 본문 §3–5, Algorithm 1 및 출판사 서지 확인.

<a id="p04"></a>

### P04 · Interleaving Temporal Planning and Execution in Robotics Domains

**2004 · AAAI**  
Solange Lemai; Félix Ingrand  
[공식/저자 출처](https://aaai.org/Papers/AAAI/2004/AAAI04-098.pdf) · [로컬 PDF](pdfs/P04_2004_Interleaving_Temporal_Planning_and_Execution_in_Robotics_Domains.pdf)

- **어떤 결정을 하는가:** IxTeT의 유연한 partial-order temporal plan을 실행하면서 필요한 부분을 repair한다. Temporal planner와 temporal executive가 상태 업데이트, 실패 및 timeout을 함께 처리한다.
- **어떤 시간을 다루는가:** Deadline, 자원 제약, STN 기반 시간적 유연성.
- **변화에 어떻게 대응하는가:** 실행 메시지와 자원 상태 변화로 계획을 수정한다. 로봇 플랫폼에 통합한 연구다.
- **한계·구분:** Plan repair와 실행의 교차에는 논문이 정한 조건이 있다. 임의의 환경 변화에 대한 완전한 확률적 정책이나 범용 duration learning 방법은 아니다.
- **확인 범위:** 공개 원문의 초록·서론 및 프레임워크 설명 확인.

<a id="p05"></a>

### P05 · Implementing BDI Continual Temporal Planning for Robotic Agents

**2023 · 2023 public manuscript; WI-IAT project materials**  
Alex Zanetti; Devis Dal Moro; Redi Vreto; Marco Robol; Marco Roveri; Paolo Giorgini  
[공식/저자 출처](https://arxiv.org/abs/2309.00327) · [공식 구현/자료](https://rti-bdi.github.io/wi-iat-2023/) · [로컬 PDF](pdfs/P05_2023_Implementing_BDI_Continual_Temporal_Planning_for_Robotic_Agents.pdf)

- **어떤 결정을 하는가:** BDI control loop와 continual temporal planning을 연결해 실행 중 부분 탐색으로 다음 행동을 선택하고 계획을 재고한다. ROS2와 JavaFF를 통합한다.
- **어떤 시간을 다루는가:** Temporal constraints를 고려한 planning/execution interleaving.
- **변화에 어떻게 대응하는가:** 예측하지 못한 사건과 belief 변화에 대응하는 로봇 아키텍처. 공식 자료는 Webots 검증 시나리오와 소스 코드를 제공한다.
- **한계·구분:** 초록과 프로젝트 자료만으로 확률적 duration, deadline 만족 보장 또는 진행 중 행동의 잔여 시간 갱신을 확인할 수 없다.
- **확인 범위:** 저자 초록 및 공식 프로젝트·구현 링크 확인; 상세 temporal semantics는 추가 정독 필요.

<a id="p32"></a>

### P32 · Planning, Execution, and Adaptation for Multi-Robot Systems using Probabilistic and Temporal Planning

**2022 · AAMAS**  
Yaniel Carreno; Jun Hao Alvin Ng; Yvan Petillot; Ronald P. A. Petrick  
[공식/저자 출처](https://researchportal.hw.ac.uk/en/publications/planning-execution-and-adaptation-for-multi-robot-systems-using-p/) · [공개 원문](https://ifmas.csc.liv.ac.uk/Proceedings/aamas2022/pdfs/p217.pdf) · [로컬 PDF](pdfs/P32_2022_Planning_Execution_and_Adaptation_for_Multi_Robot_Systems_using_Probabilistic_and_Temporal_Planning.pdf)

- **어떤 결정을 하는가:** TPMACU는 상위 temporal/numeric planning과 하위 로봇별 model-based RL을 분리한다. 실행 관측으로 모델을 갱신하고 duration·로봇 capability·남은 goal을 상위 계획에 반영한다.
- **어떤 시간을 다루는가:** PDDL2.1 duration·TIL/time window, joint goal의 동기화, 예상 duration과 repair time.
- **변화에 어떻게 대응하는가:** 예상하지 못한 결과로 계획이 무효화되면 하위 정책으로 전환한다. 학습한 피드백으로 이후 임무와 할당을 수정한다.
- **한계·구분:** §5는 하위 policy/Q-function을 offline으로 계산하고, 상위 재계획은 모든 로봇의 임무 완료·종료 뒤 수행한다고 명시한다. 진행 중 행동마다 상위 temporal search를 다시 하는 모델과 구분해야 한다.
- **확인 범위:** 공식 원문 §3–5·Algorithm 2–3 및 대학 공식 서지 확인.

## 2. 계산 중에도 흐르는 시간과 계획·실행의 교차

<a id="p06"></a>

### P06 · Temporal Planning while the Clock Ticks

**2018 · ICAPS**  
Michael Cashmore; Andrew Coles; Bence Cserna; Erez Karpas; Daniele Magazzeni; Wheeler Ruml  
[공식/저자 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/13878) · [공개 원문](https://www.cs.unh.edu/~ruml/papers/time-aware-icaps-18.pdf) · [로컬 PDF](pdfs/P06_2018_Temporal_Planning_while_the_Clock_Ticks.pdf)

- **어떤 결정을 하는가:** 계획 계산 중에도 시간이 흐르므로, 탐색이 끝난 뒤 실제 실행할 수 있는 계획을 찾도록 search를 조절한다.
- **어떤 시간을 다루는가:** Absolute deadline, timed initial literals, 행동 duration 및 남은 탐색 시간 추정.
- **변화에 어떻게 대응하는가:** 알려진 외부 사건의 시각에 비해 현재 시각이 진행되는 상황을 고려한다.
- **한계·구분:** 완성된 계획을 찾은 뒤 실행한다. 알려진 시간표상의 변화와 실행 중 새로 관측되는 예상 밖 변화는 구분해야 한다.
- **확인 범위:** 출판사 초록과 원문 서론·문제 정의 확인.

<a id="p07"></a>

### P07 · Situated Temporal Planning Using Deadline-aware Metareasoning

**2021 · ICAPS**  
Shahaf S. Shperberg; Andrew Coles; Erez Karpas; Wheeler Ruml; Solomon E. Shimony  
[공식/저자 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/15979) · [공개 원문](https://www.cs.unh.edu/~ruml/papers/dda-icaps21.pdf) · [로컬 PDF](pdfs/P07_2021_Situated_Temporal_Planning_Using_Deadline_aware_Metareasoning.pdf)

- **어떤 결정을 하는가:** 어느 탐색 가지에 계산 시간을 배분해야 기한 안에 실행 가능한 계획을 찾을지 결정한다. Delay Damage Aware metareasoning을 실제 situated planner에 적용한다.
- **어떤 시간을 다루는가:** 계산 시간, 행동·계획의 실행 가능 deadline, scheduled exogenous events.
- **변화에 어떻게 대응하는가:** 탐색에 시간을 쓸수록 실행 기회가 사라지는 상황에 대응한다.
- **한계·구분:** 알려지지 않은 search-process deadline에 대한 추정은 환경에서 새 deadline을 관측하는 일반적인 적응 문제와 다르다. Skill duration 분포 학습 연구도 아니다.
- **확인 범위:** 출판사 초록, 원문의 문제 정의와 OPTIC 기반 구현·평가 설명 확인.

<a id="p08"></a>

### P08 · Planning and Acting While the Clock Ticks

**2024 · ICAPS**  
Andrew Coles; Erez Karpas; Andrey Lavrinenko; Wheeler Ruml; Solomon Eyal Shimony; Shahaf Shperberg  
[공식/저자 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/31465) · [공개 원문](https://ojs.aaai.org/index.php/ICAPS/article/download/31465/33625/35522) · [로컬 PDF](pdfs/P08_2024_Planning_and_Acting_While_the_Clock_Ticks.pdf)

- **어떤 결정을 하는가:** 전체 계획이 완성되기 전에 행동을 dispatch하는 Concurrent Planning and Execution(CoPE)를 다룬다. 지금 실행할지 더 탐색할지를 판단한다.
- **어떤 시간을 다루는가:** 실제 wall-clock deadline과 행동 applicability에 영향을 주는 시간 제약.
- **변화에 어떻게 대응하는가:** 계획을 끝까지 기다릴 시간이 없는 상황에서 실행과 계산을 겹친다.
- **한계·구분:** 계획 계산과 행동 실행의 concurrency가 핵심이다. 이것만으로 여러 물리적 행동의 동시 실행, stochastic duration, 예상 밖 환경 변화 지원을 주장할 수 없다.
- **확인 범위:** 출판사 초록과 원문 서론 확인. 상세 모델은 후속 P09와 함께 정독할 것.

<a id="p09"></a>

### P09 · Concurrent Planning and Execution Using Dispatch-Dependent Values

**2025 · IJCAI**  
Andrew Coles; Erez Karpas; Eyal Shimony; Shahaf Shperberg; Wheeler Ruml  
[공식/저자 출처](https://www.ijcai.org/proceedings/2025/943) · [공개 원문](https://www.ijcai.org/proceedings/2025/0943.pdf) · [로컬 PDF](pdfs/P09_2025_Concurrent_Planning_and_Execution_Using_Dispatch_Dependent_Values.pdf)

- **어떤 결정을 하는가:** 행동을 순차적으로 dispatch할 수 있다는 사실을 value estimation에 반영해 CoPE의 탐색·실행 결정을 개선한다.
- **어떤 시간을 다루는가:** Wall-clock 시간, fixed action duration, TIL로 주어진 외부 시간표와 deadline.
- **변화에 어떻게 대응하는가:** 환경 시간표가 알려진 상황에서도 계산 지연 때문에 실행 기회를 놓치는 문제를 다룬다.
- **한계·구분:** §2의 모델은 deterministic duration과 미리 알려진 TIL이다. 확률적인 계산 완료 추정을 확률적인 로봇 duration과 혼동하면 안 된다. 임의의 새 사건·분포 변화에 적응하는 모델은 별도 확인이 필요하다.
- **확인 범위:** 본문 초록·§2의 CoPE 모델, 이전 연구와의 비교 확인.

## 3. Duration uncertainty와 관측 기반 시간 실행

<a id="p10"></a>

### P10 · Probabilistic Temporal Planning with Uncertain Durations

**2006 · AAAI**  
Mausam; Daniel S. Weld  
[공식/저자 출처](https://homes.cs.washington.edu/~weld/papers/mausam-aaai06.pdf) · [로컬 PDF](pdfs/P10_2006_Probabilistic_Temporal_Planning_with_Uncertain_Durations.pdf)

- **어떤 결정을 하는가:** Concurrent actions의 확률적 duration과 확률적 효과를 함께 다룬다. 최적 정책 탐색과 duration을 근사하고 재계획하는 여러 알고리즘을 비교한다.
- **어떤 시간을 다루는가:** Duration distribution, 진행 중 행동의 시간 정보, 동시 실행.
- **변화에 어떻게 대응하는가:** 예상 duration과 실제 종료 시간이 달라질 때 duration estimate를 수정하는 접근이 포함된다.
- **한계·구분:** 전체를 현대적인 제한 예산 online MCTS와 동일시하면 안 된다. Decision epoch, required concurrency, deadline의 정확한 지원 범위는 모델을 정독해야 한다.
- **확인 범위:** 저자 공개 원문의 초록·서론과 duration 근사/재계획 설명 확인.

<a id="p11"></a>

### P11 · Planning with Durative Actions in Stochastic Domains

**2008 · Journal of Artificial Intelligence Research 31**  
Mausam; Daniel S. Weld  
[공식/저자 출처](https://www.cse.iitd.ac.in/~mausam/papers/jair08.pdf) · [로컬 PDF](pdfs/P11_2008_Planning_with_Durative_Actions_in_Stochastic_Domains.pdf)

- **어떤 결정을 하는가:** Concurrent MDP 계열을 확장해 동시 실행, durative action, stochastic duration을 다룬다. Pruning, sampling, heuristic, hybridization, 근사와 replanning을 비교한다.
- **어떤 시간을 다루는가:** 여러 진행 중 행동을 포함하는 확장 상태와 확률적 실행 시간.
- **변화에 어떻게 대응하는가:** 알려진 확률 모델 내의 서로 다른 결과와 종료 시간에 대응하는 정책·근사 방법.
- **한계·구분:** 기본적인 pivot-point 제약과 상태·행동 조합 증가가 P02와의 주요 비교점이다. 일반적인 비정상 환경 모델의 온라인 학습을 제공하는 것으로 보아서는 안 된다.
- **확인 범위:** 정식 공개 원문의 표지·초록, 저자 프로젝트 및 P02의 related work 교차 확인.

<a id="p12"></a>

### P12 · Dynamic Control Of Plans With Temporal Uncertainty

**2001 · IJCAI**  
Paul Morris; Nicola Muscettola; Thierry Vidal  
[공식/저자 출처](https://www.ijcai.org/Proceedings/01/IJCAI-2001-e.pdf#page=76) · [로컬 PDF](pdfs/P12_2001_Dynamic_Control_Of_Plans_With_Temporal_Uncertainty.pdf)

- **어떤 결정을 하는가:** 외부 과정이 duration을 결정할 때, 완료 관측에 따라 제어 가능한 사건의 실행 시각을 정하면서 모든 시간 제약을 만족할 수 있는지 다룬다.
- **어떤 시간을 다루는가:** STNU, contingent duration interval, dynamic controllability, 관측에 따른 실행 전략과 wait 조건.
- **변화에 어떻게 대응하는가:** 모델에 들어 있는 duration 구간 내에서 실제 완료 시각이 달라지는 것에 대응한다.
- **한계·구분:** 주어진 temporal network의 실행 가능성 문제다. 새로운 상태 변경 행동을 탐색하거나 임의의 새 목표·제약을 처리하는 planner 자체는 아니다.
- **확인 범위:** 공식 proceedings의 해당 논문 도입·정의 확인. 합본 PDF 76쪽부터, 인쇄 494–499쪽.

<a id="p13"></a>

### P13 · A faster algorithm for converting simple temporal networks with uncertainty into dispatchable form

**2023 · Information and Computation 293, 105063**  
Luke Hunsberger; Roberto Posenato  
[공식/저자 출처](https://doi.org/10.1016/j.ic.2023.105063) · [공개 원문](https://www.cs.vassar.edu/~hunsberg/__papers__/stnu_dispatchability_journal_2023.pdf) · [로컬 PDF](pdfs/P13_2023_A_faster_algorithm_for_converting_simple_temporal_networks_with_uncertainty_into_dispatchable_form.pdf)

- **어떤 결정을 하는가:** 불확실한 duration을 가진 STNU를 관측에 반응하며 적은 계산으로 실행할 수 있는 dispatchable form으로 변환한다.
- **어떤 시간을 다루는가:** Contingent durations, 시간 제약의 만족과 실행 시각 선택의 유연성.
- **변화에 어떻게 대응하는가:** 미지의 완료 시각이 관측될 때 허용된 다음 실행 시각을 갱신한다.
- **한계·구분:** 네트워크 변환·실행 계층 연구다. 일반적인 action search나 새로운 작업의 삽입 정책과는 구분해야 한다.
- **확인 범위:** 출판사 초록, 저자 원문 §2의 STNU/DC 설명 확인.

<a id="p14"></a>

### P14 · Robust Execution of Probabilistic Temporal Plans

**2017 · AAAI**  
Kyle Lund; Sam Dietrich; Scott Chow; James C. Boerkoel Jr.  
[공식/저자 출처](https://ojs.aaai.org/index.php/AAAI/article/view/11019) · [공개 원문](https://ojs.aaai.org/index.php/AAAI/article/download/11019/10878) · [로컬 PDF](pdfs/P14_2017_Robust_Execution_of_Probabilistic_Temporal_Plans.pdf)

- **어떤 결정을 하는가:** 확률적 temporal network의 시간 제약 만족 가능성을 높이는 dispatch strategy를 계산한다. 정적인 전략과 관측 후 동적으로 조절하는 전략을 비교한다.
- **어떤 시간을 다루는가:** PSTN의 duration distribution과 시간적 성공 가능성.
- **변화에 어떻게 대응하는가:** 실행 중 드러나는 기회와 지연에 따라 dispatch 전략을 조절한다.
- **한계·구분:** Temporal execution success는 grasp 등의 물리적 성공 확률과 다르다. 주어진 작업 네트워크의 dispatch가 중심이며 행동 자체의 선택은 아니다.
- **확인 범위:** 출판사 초록 및 원문 도입·문제 설명 확인.

<a id="p15"></a>

### P15 · DREAM: An Algorithm for Mitigating the Overhead of Robust Rescheduling

**2019 · ICAPS**  
Jordan R. Abrahams; David A. Chu; Grace Diehl; Marina Knittel; Judy Lin; William Lloyd; James C. Boerkoel Jr.; Jeremy Frank  
[공식/저자 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/3454) · [공개 원문](https://mknittel.github.io/files/Abrahams_et_al_ICAPS_2019.pdf) · [공식 구현/자료](https://github.com/HEATlab/DREAM) · [로컬 PDF](pdfs/P15_2019_DREAM_An_Algorithm_for_Mitigating_the_Overhead_of_Robust_Rescheduling.pdf)

- **어떤 결정을 하는가:** 불확실한 사건마다 reschedule하면 발생하는 계산·통신 비용을 줄이기 위해, 위험과 변화 크기에 따라 rescheduling 및 통신 여부를 선택한다.
- **어떤 시간을 다루는가:** 확률적 temporal network의 실행 성공률과 rescheduling overhead의 trade-off.
- **변화에 어떻게 대응하는가:** Contingent event의 완료가 관측될 때 재계산 필요성을 판단한다.
- **한계·구분:** 주어진 네트워크의 시간 재조정 연구다. 일반적인 symbolic plan repair와 다르다. “언제 다시 계획할까”라는 가설은 이 연구와 먼저 비교해야 한다.
- **확인 범위:** 출판사 초록, 저자 공개 원문의 알고리즘 설명 및 공식 코드 확인. 마지막 저자 이름은 PDF의 Jeremy Frank를 따름.

<a id="p27"></a>

### P27 · Recent algorithmic advances in simple temporal networks with uncertainty: From faster controllability checking to faster execution

**2025 · Information and Computation 307, 105356**  
Luke Hunsberger; Roberto Posenato  
[공식/저자 출처](https://doi.org/10.1016/j.ic.2025.105356) · [공개 원문](https://iris.univr.it/retrieve/15a4fb96-a853-43fa-966f-0806da440c5c/1-s2.0-S0890540125000926-main.pdf) · [PDF 미확보 · 사유](DOWNLOADS.md)

- **어떤 결정을 하는가:** STNU의 DC 검사와 최소 dispatchable network 계산을 개선한다. 비제어 가능성의 negative-cycle 설명, 효율적인 실시간 실행을 위한 변환과 구현을 다룬다.
- **어떤 시간을 다루는가:** Uncertain timing constraints, dynamic controllability, dispatchability.
- **변화에 어떻게 대응하는가:** 주어진 temporal network 안의 contingent outcome에 반응하는 실행을 효율화한다.
- **한계·구분:** Temporal reasoning engine의 알고리즘 연구다. 새 행동 선택, context 해석, 임의의 목표·deadline 변경을 포함한 전체 online planner는 아니다.
- **확인 범위:** 출판사 초록과 대학 저장소 원문의 표지·도입 확인.

<a id="p30"></a>

### P30 · Planning with Concurrency under Resources and Time Uncertainty

**2010 · ECAI**  
Éric Beaudry; Froduald Kabanza; François Michaud  
[공식/저자 출처](https://ericbeaudry.uqam.ca/publications/ebeaudry-ecai2010.pdf) · [프로젝트](https://ericbeaudry.uqam.ca/actuplan/) · [로컬 PDF](pdfs/P30_2010_Planning_with_Concurrency_under_Resources_and_Time_Uncertainty.pdf)

- **어떤 결정을 하는가:** 연속 random variable과 탐색 중 생성되는 Bayesian network로 duration·resource의 의존 관계를 유지한다. Forward search가 계획의 성공 가능성과 기대 비용을 평가한다.
- **어떤 시간을 다루는가:** 동시 실행, 확률적 duration과 numeric resource, 시간 discretization의 상태 폭발 회피.
- **변화에 어떻게 대응하는가:** 불확실한 duration·자원 소비에 강건한 non-conditional plan을 생성한다.
- **한계·구분:** 원문은 외생 사건이 없고 계획한 행동만 상태를 바꾼다고 가정한다. Bayesian network를 dynamically 생성한다는 표현은 실행 중 환경 모델을 갱신한다는 뜻이 아니다.
- **확인 범위:** 저자 공개 원문 초록·서론·state-variable 모델 가정 확인.

<a id="p31"></a>

### P31 · Prottle: A Probabilistic Temporal Planner

**2005 · AAAI**  
Iain Little; Douglas Aberdeen; Sylvie Thiébaux  
[공식/저자 출처](https://aaai.org/Papers/AAAI/2005/AAAI05-187.pdf) · [로컬 PDF](pdfs/P31_2005_Prottle_A_Probabilistic_Temporal_Planner.pdf)

- **어떤 결정을 하는가:** Concurrent durative action의 효과, 효과 발생 시각, duration을 확률적으로 표현하는 모델과 heuristic search를 제시한다.
- **어떤 시간을 다루는가:** Probabilistic timed effects, stochastic duration, concurrency, 확장 PDDL.
- **변화에 어떻게 대응하는가:** 여러 가능한 행동 결과와 발생 시각에 대한 contingent temporal plan을 만든다.
- **한계·구분:** 정책·계획 생성 계열 배경이다. 현대적인 제한 시간 online search나 unknown environment 학습과 동일하지 않으며, P02는 pivot-point 제한을 비교한다.
- **확인 범위:** 공식 원문 초록·서론·입력 언어 및 저자 연구 프로젝트 확인.

## 4. 시간 제한 로봇 임무와 task→execution 연결

<a id="p16"></a>

### P16 · Time-bounded planning with uncertain task duration distributions

**2025 · Robotics and Autonomous Systems 186, 104926**  
M. Staniaszek; L. Brudermüller; Y. You; R. Bhattacharyya; B. Lacerda; N. Hawes  
[공식/저자 출처](https://ora.ox.ac.uk/objects/uuid%3A756ee734-6d39-40bf-b017-884bcf0f313d) · [로컬 PDF](pdfs/P16_2025_Time_bounded_planning_with_uncertain_task_duration_distributions.pdf)

- **어떤 결정을 하는가:** 작업의 난이도·환경 context가 실행 시간을 바꾸는 상황에서, 시간 예산 안에 얻을 reward를 최적화하는 MDP 정책을 생성한다.
- **어떤 시간을 다루는가:** Context-dependent duration distribution, 전체 시간 예산, discrete time-in-state.
- **변화에 어떻게 대응하는가:** 실행 시 알려지는 context에 대응하는 정책을 사용한다. 청소·UV 소독 시뮬레이션과 quadruped의 모의 검사 작업 실험이 있다.
- **한계·구분:** 반응적인 정책 실행과 매번 새 탐색하는 online planner를 구분해야 한다. 임의의 동시 durative action이나 변경된 deadline의 지원은 초록에서 확인되지 않는다.
- **확인 범위:** 대학 공식 저장소의 초록·출판 정보 확인; 전체 알고리즘은 정독 전.

<a id="p17"></a>

### P17 · Multi-Objective Policy Generation for Mobile Robots Under Probabilistic Time-Bounded Guarantees

**2017 · ICAPS**  
Bruno Lacerda; David Parker; Nick Hawes  
[공식/저자 출처](https://www.prismmodelchecker.org/papers/icaps17.pdf) · [로컬 PDF](pdfs/P17_2017_Multi_Objective_Policy_Generation_for_Mobile_Robots_Under_Probabilistic_Time_Bounded_Guarantees.pdf)

- **어떤 결정을 하는가:** 주요 임무를 제한 시간 안에 달성할 확률과 선택적인 soft goal을 함께 고려하는 모바일 로봇 정책을 생성한다.
- **어떤 시간을 다루는가:** 확률적 행동 시간, time-bounded task satisfaction, 시간 의존 정책.
- **변화에 어떻게 대응하는가:** 상태와 시간이 달라질 때 정책의 선택이 달라진다. Care-home 배송과 부가 활동 시나리오로 평가한다.
- **한계·구분:** 정책 합성과 실행이 핵심이다. Unknown/time-varying model을 온라인 학습하거나 concurrency를 탐색하는 방법과는 다르다.
- **확인 범위:** 저자 공개 원문 초록 및 소속 기관 공식 서지 확인.

<a id="p18"></a>

### P18 · ROSPlan: Planning in the Robot Operating System

**2015 · ICAPS**  
Michael Cashmore; Maria Fox; Derek Long; Daniele Magazzeni; Bram Ridder; Arnau Carrera; Narcis Palomeras; Natalia Hurtos; Marc Carreras  
[공식/저자 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/13699) · [공식 구현/자료](https://github.com/KCL-Planning/ROSPlan) · [로컬 PDF](pdfs/P18_2015_ROSPlan_Planning_in_the_Robot_Operating_System.pdf)

- **어떤 결정을 하는가:** PDDL 계획, 센서 기반 knowledge base, 행동 dispatch와 로봇 실행 인터페이스를 연결한다. Temporal planner를 로봇 시스템에서 사용하는 출발점이다.
- **어떤 시간을 다루는가:** PDDL2.1 temporal/numeric 모델과 temporal plan의 실행.
- **변화에 어떻게 대응하는가:** 환경 정보 업데이트와 실행 결과를 상위 계획 시스템으로 연결한다. AUV 사례가 있다.
- **한계·구분:** 실행 아키텍처의 지원 범위는 연결한 planner·dispatcher·model에 의존한다. ROSPlan이 있다고 stochastic duration과 모든 deadline 보장이 자동으로 생기는 것은 아니다.
- **확인 범위:** 출판사 초록, 공식 저장소 및 2025 플랫폼 survey 교차 확인.

<a id="p19"></a>

### P19 · Transforming Robotic Plans with Timed Automata to Solve Temporal Platform Constraints

**2021 · IJCAI**  
Tarik Viehmann; Till Hofmann; Gerhard Lakemeyer  
[공식/저자 출처](https://www.ijcai.org/proceedings/2021/287) · [공개 원문](https://kbsg.rwth-aachen.de/papers/ijcai21-ta-transformation.pdf) · [로컬 PDF](pdfs/P19_2021_Transforming_Robotic_Plans_with_Timed_Automata_to_Solve_Temporal_Platform_Constraints.pdf)

- **어떤 결정을 하는가:** 상위 작업 계획에 빠져 있는 플랫폼의 시간 제약을 별도의 timed automata와 MTL로 표현하고, 필요한 저수준 행동을 추가한 실행 시퀀스로 변환한다.
- **어떤 시간을 다루는가:** 상위·하위 행동 사이의 시간 관계, 플랫폼 상태와 동작 순서.
- **변화에 어떻게 대응하는가:** 로봇 플랫폼 모델을 상위 도메인에서 분리한다. 물류와 가정용 서비스 로봇 시나리오를 평가한다.
- **한계·구분:** 주어진 abstract plan의 변환이 중심이다. 그 자체가 unknown environment에서의 온라인 행동 재탐색 또는 duration distribution 갱신 방법은 아니다.
- **확인 범위:** 출판사 초록과 저자 원문의 서론·변환 가정 확인.

<a id="p20"></a>

### P20 · An Online Task-Planning Framework Using Mixed Integer Programming for Multiple Cooking Tasks Using a Dual-Arm Robot

**2022 · Applied Sciences 12(8), 4018**  
June-sup Yi; Tuan Anh Luong; Hosik Chae; Min Sung Ahn; Donghun Noh; Huy Nguyen Tran; Myeongyun Doh; Eugene Auh; Nabih Pico; Francisco Yumbla; Dennis Hong; Hyungpil Moon  
[공식/저자 출처](https://www.mdpi.com/2076-3417/12/8/4018) · [로컬 PDF](pdfs/P20_2022_An_Online_Task_Planning_Framework_Using_Mixed_Integer_Programming_for_Multiple_Cooking_Tasks_Using_a_Dual_Arm_Robot.pdf)

- **어떤 결정을 하는가:** 두 팔의 요리 작업을 MIP로 scheduling한다. 작업들을 부분 문제로 나눠 계산량을 줄여 online 적용을 가능하게 한다.
- **어떤 시간을 다루는가:** 주어진 processing time, 작업 dependency, 필요한 팔 수, 기구학적 제약과 makespan. 두 팔이 필요한 작업과 물이 끓기를 기다려 팔을 점유하지 않는 작업을 구분한다.
- **변화에 어떻게 대응하는가:** 제어된 환경의 다중 요리 작업을 온라인으로 scheduling하는 사례다. 계산 시간과 실행 makespan을 함께 고려한다.
- **한계·구분:** 주어진 작업의 scheduling에 가깝다. “Online”이라는 제목만으로 확률적 duration·모델 변화·실행 중 임의의 새 제약을 처리한다고 주장할 수 없다.
- **확인 범위:** 출판사 공식 topic 페이지의 서지·초록과 로컬 PDF의 초록·서론(1–2쪽) 확인. 나머지 본문 정독 전; 개별 웹 페이지는 429 응답.

<a id="p21"></a>

### P21 · A Signal Temporal Logic approach for task-based coordination of multi-aerial systems: A wind turbine inspection case study

**2025 · Robotics and Autonomous Systems 186**  
Giuseppe Silano; Alvaro Caballero; Davide Liuzza; Luigi Iannelli; Stjepan Bogdan; Martin Saska  
[공식/저자 출처](https://arxiv.org/abs/2409.12713) · [공개 원문](https://giuseppesilano.net/publications/2409.12713v1.pdf) · [프로젝트](https://mrs.fel.cvut.cz/milp-stl) · [로컬 PDF](pdfs/P21_2025_A_Signal_Temporal_Logic_approach_for_task_based_coordination_of_multi_aerial_systems_A_wind_turbine_inspection_case_study.pdf)

- **어떤 결정을 하는가:** 여러 UAV의 task assignment와 trajectory generation을 연결한다. STL 시간 요구, 물리적 한계와 충돌 회피를 고려하고 event-triggered replanning을 추가한다.
- **어떤 시간을 다루는가:** Time-bound STL specifications, 차량 동역학 제약, 지연 후의 시간 보상.
- **변화에 어떻게 대응하는가:** 예상하지 못한 사건을 계기로 재계획한다. MATLAB·Gazebo와 실제 다중 로봇 mock-up 실험이 있다.
- **한계·구분:** 검사 임무의 할당·궤적 생성이 중심이다. 범용 PDDL action search나 stochastic skill duration 분포 모델과 동일하지 않다.
- **확인 범위:** 저자 초록·공식 프로젝트·저자 서지 확인; 상세 재계획 조건은 정독 전. Preprint 2024, 저널 2025.

## 5. Temporal logic·관측 분기 기반 온라인 계획과 실행

<a id="p22"></a>

### P22 · Online Planning of Uncertain MDPs under Temporal Tasks and Safe-Return Constraints

**2023 · 2023 public manuscript**  
Yuyang Zhang; Meng Guo  
[공식/저자 출처](https://arxiv.org/abs/2302.05152) · [공개 원문](https://mengguo.github.io/personal_site/papers/pdf/guo2022online.pdf) · [로컬 PDF](pdfs/P22_2023_Online_Planning_of_Uncertain_MDPs_under_Temporal_Tasks_and_Safe_Return_Constraints.pdf)

- **어떤 결정을 하는가:** 알려지지 않은 MDP transition/label 모델을 Bayesian 방식으로 갱신하며 LTL 임무와 높은 확률의 safe return을 함께 만족하도록 정책을 재합성한다.
- **어떤 시간을 다루는가:** LTL 임무 순서·반복·안전과 정책의 만족 확률. 이 LTL 자체에는 초 단위 bounded operator가 없다.
- **변화에 어떻게 대응하는가:** 새 관측으로 시스템 모델을 업데이트하고 outgoing/return policy를 조정한다. 수치 시뮬레이션으로 평가한다.
- **한계·구분:** 알려지지 않은 모델을 학습하는 것과 시간에 따라 계속 변하는 모델을 추적하는 것은 다르다. Metric deadline 및 concurrent durative actions의 직접 선행연구로 분류하지 않는다.
- **확인 범위:** 저자 초록과 공개 원문의 LTL syntax·온라인 policy update 설명 확인.

<a id="p23"></a>

### P23 · Sampling-based path planning under temporal logic constraints with real-time adaptation

**2023 · 2023 public manuscript**  
Yizhou Chen; Ruoyu Wang; Xinyi Wang; Ben M. Chen  
[공식/저자 출처](https://arxiv.org/abs/2302.11114) · [공개 원문](https://arxiv.org/pdf/2302.11114) · [로컬 PDF](pdfs/P23_2023_Sampling_based_path_planning_under_temporal_logic_constraints_with_real_time_adaptation.pdf)

- **어떤 결정을 하는가:** LTLf 임무의 실행 이력을 유지하면서 sampling tree와 solution library를 재사용해 남은 경로를 개선·수정한다.
- **어떤 시간을 다루는가:** LTLf의 순서·유지 조건과 경로 비용. 초 단위 deadline을 갖는 durative-action planning은 아니다.
- **변화에 어떻게 대응하는가:** 예상하지 못한 장애물과 사전 지식 오류에 대응한다. 이동 로봇·멀티콥터의 실제 실험이 있다.
- **한계·구분:** 본문은 perception error 없음, 수행 가능한 경로 존재, region proposition이 실제로 동적으로 바뀌지는 않는 등의 가정을 둔다. 임의의 변화에도 성공한다는 뜻이 아니다.
- **확인 범위:** 본문 §II–III의 LTLf·환경 가정 및 저자 초록 확인.

<a id="p24"></a>

### P24 · SpaTiaL: monitoring and planning of robotic tasks using spatio-temporal logic specifications

**2023 · Autonomous Robots 47**  
Christian Pek; Georg Friedrich Schuppe; Francesco Esposito; Jana Tumova; Danica Kragic  
[공식/저자 출처](https://link.springer.com/article/10.1007/s10514-023-10145-1) · [로컬 PDF](pdfs/P24_2023_SpaTiaL_monitoring_and_planning_of_robotic_tasks_using_spatio_temporal_logic_specifications.pdf)

- **어떤 결정을 하는가:** 물체 사이의 공간 관계와 temporal specification을 연결한다. 실시간 monitoring, 다음 high-level action 선택, 실행 실패 후 재계획을 제공한다.
- **어떤 시간을 다루는가:** 언어와 monitor는 bounded temporal operator를 지원한다. 그러나 §5의 planning 방법은 bounded operator와 next operator를 제외하고 LTLf로 변환한다.
- **변화에 어떻게 대응하는가:** 관측 상태와 실행 가능성에 따라 다음 행동을 다시 정한다. 실제 manipulation 실험이 있다.
- **한계·구분:** 표현 언어가 지원하는 시간 제약과 planner가 실제로 푸는 시간 제약이 다르다. Online deadline planner로 바로 분류하면 안 된다.
- **확인 범위:** 출판사 원문 초록·§5의 명시적 planning subset 확인.

<a id="p25"></a>

### P25 · STeP: Signal Temporal Logic for Precise Specifications for Action Generation with Vision Language Models

**2026 · Preprint; v2 2026-09-28**  
Kasra Torshizi; Anukriti Singh; Sidharth Mathur; Khuzema Habib; Leo Du; Pratap Tokekar  
[공식/저자 출처](https://arxiv.org/abs/2607.18580) · [로컬 PDF](pdfs/P25_2026_STeP_Signal_Temporal_Logic_for_Precise_Specifications_for_Action_Generation_with_Vision_Language_Models.pdf)

- **어떤 결정을 하는가:** STL을 자연어 고수준 추론과 로봇 실행 사이의 공통 명세로 사용한다. 명세를 분해하고 실행 중 monitor의 구조화된 피드백으로 재계획한다.
- **어떤 시간을 다루는가:** 공간·시간·논리 제약을 실행 정책과 monitoring에 연결.
- **변화에 어떻게 대응하는가:** LIBERO 계열의 perturbation 실험과 실제 tabletop manipulation으로 평가한다.
- **한계·구분:** Task→motion 인터페이스에 가까운 인접 연구다. 초록만으로 stochastic duration search, 동시성 scheduling, 새로운 temporal heuristic을 제공한다고 볼 수 없다.
- **확인 범위:** 저자 공개 v2 초록·서지 확인; 알고리즘과 제약별 평가 상세는 정독 전.

<a id="p26"></a>

### P26 · DAG-STL: A Hierarchical Framework for Zero-Shot Trajectory Planning under Signal Temporal Logic Specifications

**2026 · Preprint; v1 2026-04-20**  
Ruijia Liu; Ancheng Hou; Xiao Yu; Xiang Yin  
[공식/저자 출처](https://arxiv.org/abs/2604.18343) · [로컬 PDF](pdfs/P26_2026_DAG_STL_A_Hierarchical_Framework_for_Zero_Shot_Trajectory_Planning_under_Signal_Temporal_Logic_Specifications.pdf)

- **어떤 결정을 하는가:** STL을 진행 조건과 공통 시간 제약으로 분해하고, 학습한 reachability time으로 timed waypoint를 배치한 뒤 diffusion으로 궤적을 생성한다.
- **어떤 시간을 다루는가:** STL 시간 제약, waypoint timing, reachability time estimate.
- **변화에 어떻게 대응하는가:** Execution-time recovery를 위한 hierarchical online replanning을 포함한다. Maze2D·AntMaze·Cube 시뮬레이션으로 평가한다.
- **한계·구분:** 중심 문제는 trajectory data를 활용한 offline STL planning이며 online recovery는 추가 계층이다. Symbolic durative-action concurrency와 같은 모델이라고 단정할 수 없다.
- **확인 범위:** 저자 공개 초록·서지 확인; 재계획·보장 범위는 정독 전.

<a id="p33"></a>

### P33 · Temporal Planning with Incomplete Knowledge and Perceptual Information

**2022 · AREA 2022; EPTCS 362**  
Yaniel Carreno; Yvan Petillot; Ronald P. A. Petrick  
[공식/저자 출처](https://arxiv.org/abs/2207.09709) · [공개 원문](https://cgi.cse.unsw.edu.au/~eptcs/paper.cgi?AREA2022.6.pdf=) · [로컬 PDF](pdfs/P33_2022_Temporal_Planning_with_Incomplete_Knowledge_and_Perceptual_Information.pdf)

- **어떤 결정을 하는가:** Temporal planning에 contingent plan construction을 결합해 미지의 proposition을 sensing하고 관측 결과별로 행동 경로를 분기한다.
- **어떤 시간을 다루는가:** Temporal·numeric constraints와 knowledge sensing action을 함께 표현하는 확장 PDDL.
- **변화에 어떻게 대응하는가:** 불완전한 지식을 관측으로 해소하고 contingent branch를 선택하는 접근이다.
- **한계·구분:** 관측에 따른 준비된 계획의 분기와 online 재탐색을 구분해야 한다. Stochastic skill duration이나 계속 변하는 deadline을 푸는지 초록에서는 확인되지 않는다.
- **확인 범위:** 저자 초록, 공식 workshop 원문 도입과 대학 서지 확인; 상세 temporal execution semantics는 정독 전.

## 6. 동적 작업 할당과 경로 계획의 인접 연구

<a id="p28"></a>

### P28 · Assignment-Preserving Replanning for Dynamic Task Allocation in Multi-UAV Systems

**2026 · Applied Sciences 16(19), 9414; 2026-09-22**  
Se-Yun Hwang; Seunghoon Oh; Jae-Chul Lee; Soonsup Lee; Jong-Hyun Lee; Ho-Jin Hwang  
[공식/저자 출처](https://www.mdpi.com/2076-3417/16/19/9414) · [로컬 PDF](pdfs/P28_2026_Assignment_Preserving_Replanning_for_Dynamic_Task_Allocation_in_Multi_UAV_Systems.pdf)

- **어떤 결정을 하는가:** 기존 할당을 보존하는 dynamic task allocation replanning을 연구한다.
- **어떤 시간을 다루는가:** 작업 time window와 시간 제약을 고려한 UAV 임무 업데이트.
- **변화에 어떻게 대응하는가:** 새 작업 도착, UAV failure, task time-window 변화가 재계획의 입력이다.
- **한계·구분:** Task allocation/routing 계열 인접 연구다. Symbolic action effects, concurrent stochastic duration 및 모든 상황의 최적성은 확인하지 않았다.
- **확인 범위:** 출판사 검색 결과의 저자·날짜·초록 도입 확인. 본문은 429로 미확인; 비교표의 상세 기능은 보류.

<a id="p29"></a>

### P29 · Concurrent Planning and Execution in Lifelong Multi-Agent Path Finding with Delay Probabilities

**2025 · AAAI**  
Yue Zhang; Zhe Chen; Daniel Harabor; Pierre Le Bodic; Peter J. Stuckey  
[공식/저자 출처](https://ojs.aaai.org/index.php/AAAI/article/view/34506) · [로컬 PDF](pdfs/P29_2025_Concurrent_Planning_and_Execution_in_Lifelong_Multi_Agent_Path_Finding_with_Delay_Probabilities.pdf)

- **어떤 결정을 하는가:** 실행 지연이 발생하는 lifelong MAPF에서 실행을 계속하면서 남은 궤적을 재계획하는 PIE framework를 확장한다.
- **어떤 시간을 다루는가:** 시간에 따른 다중 로봇의 이동 충돌·실행 지연과 throughput.
- **변화에 어떻게 대응하는가:** 새 goal이 계속 도착하고 로봇이 지연되는 상황에서 execution/replanning 전략을 비교한다.
- **한계·구분:** 고정된 이동 action space의 경로 조정이 중심이다. 가사 작업의 상태 변경 effects, coffee process의 완료 조건, 일반적인 task deadline은 별도다.
- **확인 범위:** 출판사 초록·저자·서지 확인; 상세 delay 모델은 정독 전.

## 7. 전체 구조를 이해하는 Survey

<a id="s01"></a>

### S01 · Automated Planning for Robotics

**2020 · Annual Review of Control, Robotics, and Autonomous Systems 3**  
Erez Karpas; Daniele Magazzeni  
[공식/저자 출처](https://doi.org/10.1146/annurev-control-082619-100135) · [PDF 미확보 · 사유](DOWNLOADS.md)

- **어떤 결정을 하는가:** 로봇 skill을 계획 모델로 추상화하고 planning·execution·uncertainty를 연결하는 survey.
- **어떤 시간을 다루는가:** Temporal planning, STN/STNU 실행, 모델과 실제 실행 사이의 차이.
- **변화에 어떻게 대응하는가:** Execution monitoring, dispatch, replanning의 역할을 분리해 읽기 위한 안내다.
- **한계·구분:** 단일 새 online planning 알고리즘 논문은 아니다.
- **확인 범위:** 출판사 초록·temporal plan execution 설명 확인. Advance publication 2019, volume year 2020.

<a id="s02"></a>

### S02 · Model-based AI planning and execution platforms for robotics

**2025 · AI Magazine 46, e70034**  
Or Wertheim; Ronen I. Brafman  
[공식/저자 출처](https://onlinelibrary.wiley.com/doi/10.1002/aaai.70034) · [로컬 PDF · 저자 preprint](pdfs/S02_2025_Model_based_AI_planning_and_execution_platforms_for_robotics.pdf)

- **어떤 결정을 하는가:** Model-based planning/execution 플랫폼의 skill model, state update, 의사결정, 통합 부담을 비교한다.
- **어떤 시간을 다루는가:** 플랫폼별 temporal·concurrent·probabilistic model의 차이.
- **변화에 어떻게 대응하는가:** 센서와 실행 결과가 planner state로 반영되는 방식, replanning 및 monitoring을 비교한다.
- **한계·구분:** Platform이 online이라는 사실과 특정 temporal model을 지원한다는 사실을 구분해야 한다. 플랫폼 기능을 알고리즘 보장으로 해석하지 않는다.
- **확인 범위:** 출판사 본문의 modeling·decision making·ROSPlan·AOS 절 확인.
