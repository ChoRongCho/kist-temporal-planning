# 온라인 계획 baseline 7편 통합 리뷰

작성일: 2026-10-27. TP-MCTS·HOPS·OnPlan·RAE+UPOM·MRTA·PDTS/IPDTS·Modular Printers를 같은 기준으로 검토한다. 서지와 비교 표에서 일곱 논문을 함께 보고, 1–7절에서 각 논문의 문제·입출력·방법·한계를 살펴본다. [방법 간 비교](#comparison)와 [현재 구현 상태](#implementation-status)는 원 논문의 주장과 구분한다.

## 0. 원문과 읽는 기준

### 연구 목적과 방법 선택의 전제

우리 연구는 **확률적 행동 결과와 시간·자원 제약, 동시 실행이 있는 환경에서 외생 이벤트를 관측했을 때, 기존 작업의 계속 수행·조건부 중단·정리 행동·처음부터 재시작을 판단하며 모든 필수 목표와 제약을 만족시키는 온라인 계획 문제**를 다룬다. 다음 결정을 찾는 계산시간도 현실적으로 감당할 수 있어야 한다. 한 실행의 성공은 필수 목표와 제약을 모두 만족했는지로 판정한다.

**해결 방법은 미정이다.** TP-MCTS를 포함한 일곱 논문은 문제의 해결 범위와 한계를 확인하기 위한 비교 후보이다. 문제와 benchmark를 먼저 정의하고, 기존 방법의 적용 결과에서 드러난 어려움을 분석한 뒤 알고리즘을 선택한다. MCTS 사용이나 TP-MCTS 확장을 연구의 전제로 두지 않는다.

### 7편 전체 서지정보

| Baseline | 정식 논문 제목 | 저자 | 출판연도 | 학회·학술지 | 인용수 (Crossref) |
|---|---|---|---:|---|---:|
| **TP-MCTS** | *Online Planning in MDPs with Stochastic Durative Actions* | Tal Berman; Ronen I. Brafman; Erez Karpas | 2025 | IJCAI | [0](https://api.crossref.org/works/10.24963/ijcai.2025/941) |
| **HOPS** | *Hierarchical online automated planning for a flexible manufacturing system* | Xiaoting Dong; Guangxi Wan; Peng Zeng; Chunhe Song; Shijie Cui; Yiyang Liu | 2024 | *Robotics and Computer-Integrated Manufacturing* | [5](https://api.crossref.org/works/10.1016/j.rcim.2024.102807) |
| **OnPlan** | *OnPlan: A Framework for Simulation-Based Online Planning* | Lenz Belzner; Rolf Hennicker; Martin Wirsing | 2016 | FACS | [6](https://api.crossref.org/works/10.1007/978-3-319-28934-2_1) |
| **RAE+UPOM** | *Deliberative acting, planning and learning with hierarchical operational models* | Sunandita Patra; James Mason; Malik Ghallab; Dana Nau; Paolo Traverso | 2021 | *Artificial Intelligence* | [17](https://api.crossref.org/works/10.1016/j.artint.2021.103523) |
| **MRTA** | *Heterogeneous Multirobot Task Allocation for Long-Endurance Missions in Dynamic Scenarios* | Álvaro Calvo; Jesús Capitán | 2025 | *IEEE Transactions on Robotics* | [19](https://api.crossref.org/works/10.1109/TRO.2025.3626651) |
| **PDTS/IPDTS** | *Real-time reactive task allocation and planning of large heterogeneous multi-robot systems with temporal logic specifications* | Ziyang Chen; Zhen Kan | 2025 | *The International Journal of Robotics Research* | [24](https://api.crossref.org/works/10.1177/02783649241278372) |
| **Modular Printers** | *On-line Planning and Scheduling: An Application to Controlling Modular Printers* | Wheeler Ruml; Minh Binh Do; Rong Zhou; Markus P. J. Fromherz | 2011 | *Journal of Artificial Intelligence Research* | [13](https://api.crossref.org/works/10.1613/jair.3184) |

**DOI:** TP-MCTS [10.24963/ijcai.2025/941](https://doi.org/10.24963/ijcai.2025/941); HOPS [10.1016/j.rcim.2024.102807](https://doi.org/10.1016/j.rcim.2024.102807); OnPlan [10.1007/978-3-319-28934-2_1](https://doi.org/10.1007/978-3-319-28934-2_1); RAE+UPOM [10.1016/j.artint.2021.103523](https://doi.org/10.1016/j.artint.2021.103523); MRTA [10.1109/TRO.2025.3626651](https://doi.org/10.1109/TRO.2025.3626651); PDTS/IPDTS [10.1177/02783649241278372](https://doi.org/10.1177/02783649241278372); Modular Printers [10.1613/jair.3184](https://doi.org/10.1613/jair.3184).

**인용수 조회일: 2026-10-27 (Asia/Seoul).** 일곱 편 모두 Crossref API의 `is-referenced-by-count`를 사용했고, 각 숫자는 해당 DOI의 API 응답으로 연결된다. Crossref에 등록·연결된 인용의 집계이므로 Google Scholar 등의 수치와 다를 수 있다. `0`은 해당 DOI에 대해 Crossref가 반환한 값이며 다른 판본·서비스에서도 인용이 없다는 뜻은 아니다. [집계 방식](https://www.crossref.org/documentation/cited-by/) · [조회 결과와 개별 색인 시각 기록](_metadata/10_citation_counts_20261027.json).

서지는 [IJCAI 공식 기록](https://ijcai.org/proceedings/2025/941), [HOPS 출판사 기록](https://www.sciencedirect.com/science/article/pii/S0736584524000942), [OnPlan 출판사 기록](https://link.springer.com/chapter/10.1007/978-3-319-28934-2_1), [RAE 출판사 기록](https://www.sciencedirect.com/science/article/pii/S0004370221000746)을 기준으로 한다. TP-MCTS의 공식 서지는 **Tal**, PDF 첫 페이지는 **Tali**로 표기한다. OnPlan의 출판연도 2016과 행사 연도 2015를 구분한다. RAE 원고 제목에는 **Online**이 추가되어 있으나 위 표에는 학술지 출판 제목을 썼다.

MRTA·PDTS/IPDTS·Modular Printers의 서지 출처는 각 [MRTA metadata](../../../code/reference/05_MRTA/metadata.json), [PDTS/IPDTS metadata](../../../code/reference/06_PDTS_IPDTS/metadata.json), [Modular Printers metadata](../../../code/reference/07_Modular_Printers/metadata.json)이다. PDTS/IPDTS의 OnlineFirst 공개는 2024년, 최종 권·호 출판은 2025년이다. Modular Printers의 arXiv 등록은 2014년, 저널 출판은 2011년이다. MRTA PDF의 제목은 **Multi-robot**, 최종 서지는 **Multirobot**으로 표기한다.

### 로컬 원문·판본

| Baseline | 원문 | 판본 |
|---|---|---|
| TP-MCTS | [TP_MCTS.pdf](../../../code/01_TP_MCTS/TP_MCTS.pdf) | **15쪽**: 본문·참고문헌 1–9쪽, 부록 10–15쪽. 학회 공식 9쪽 PDF와 구분 |
| HOPS | [HOPS_2024.pdf](../../../code/02_HOPS/HOPS_2024.pdf) | 출판사 조판본 **9쪽**. HOPS는 시스템 약칭 |
| OnPlan | [OnPlan.pdf](../../../code/03_OnPlan/OnPlan.pdf) | 출판사 조판본 **30쪽** |
| RAE+UPOM | [RAE_UPOM.pdf](../../../code/04_RAE_UPOM/RAE_UPOM.pdf) | arXiv:2010.01909v3, 2021-11-15, **68쪽**. 학술지 조판본과 페이지를 혼용하지 않음 |
| MRTA | [MRTA.pdf](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf) | **20쪽** 저자 공개본. 원고의 Multi-robot과 최종 제목 Multirobot 표기를 구분 |
| PDTS/IPDTS | [PDTS_IPDTS.pdf](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf) | **25쪽** 2024 OnlineFirst 판본. 최종 저널 출판연도는 2025 |
| Modular Printers | [Modular_Printers.pdf](https://arxiv.org/pdf/1401.3875) | **54쪽** JAIR 2011 저널 논문. arXiv 등록은 2014이며 2008 학회 단축본과 구분 |

RAE 파일은 기존 문헌 원문을 가리키는 상대 심볼릭 링크다. 잘못 연결되어 있던 대상을 바로잡았다. HOPS·OnPlan 파일은 내용 변경 없이 이름만 단축했고, TP-MCTS는 기존 이름을 유지했다. 아래의 페이지 링크는 모두 위 로컬 PDF의 **PDF 페이지 번호**를 기준으로 한다.

이 리뷰에서 다음 세 가지를 구분한다.

- **원문 사실:** 논문이 정의·구현·실험한 내용. 관련 페이지를 연결한다.
- **리뷰 판단:** 그 내용으로부터 우리가 판단하는 기여의 범위와 비교상의 의미.
- **우리 예시·확장:** 이해를 위한 사고실험과 앞으로 구현할 내용. 원 논문의 실험 결과로 취급하지 않는다.

### 0.1. 문제·입출력·방법론 한눈에 보기

| 논문 | 풀려는 문제 | 입력 | 출력 | 방법 |
|---|---|---|---|---|
| TP-MCTS | 실패 가능한 durative 행동을 겹쳐 수행하면서 deadline 안에 목표 달성 | 상태·목표·마감, start/overall/end 조건·확률 효과·고정 duration | 다음 snap action + dispatch 시각 | MCTS + start/end split + STN + PTRPG + root 시간 구간 backup |
| HOPS | 긴급 주문·고장·집기 결과 변화에 맞춰 작업 배정과 로봇 행동열을 자동 재합성 | 계층별 symbolic domain·주문·현재 상태·사건 유형·outcome 실행 데이터 | 작업-로봇 배정열 또는 개별 로봇의 행동열 | ε-greedy single-outcome compilation + FF + 관측 후 재계획 + MAP 확률 갱신 |
| OnPlan | 큰 이산·연속 상태/행동 공간에서 제한된 계산으로 다음 행동을 선택하고 환경 변화에 적응 | 관측·실행 인터페이스, 생성 모델·reward·현재 strategy·탐색 예산 | 갱신한 strategy 및 다음 행동 | 생성 모델로 episode 평가·strategy 개선; 이산은 MCTS/UCT, 연속은 CEOLP |
| RAE+UPOM | 현재 task/event를 수행할 여러 operational methods 중 좋은 방법·인자를 선택 | 사람이 제공한 methods, 현재 상태·task/event·stack, action sampler·utility | 현재 refinement에 쓸 method instance | RAE의 Agenda·Progress·Retry + UPOM의 UCT method 탐색 + 선택·인자·heuristic 학습 |
| MRTA | 배터리·협력·deadline을 고려한 다중 로봇 작업 배정·schedule과 실행 중 변화 대응 | 로봇 능력·위치·배터리, 작업 duration·마감·분할/인계·협력 요구 | 로봇별 작업 배정·순서·시작 시각과 갱신 schedule | MILP + 휴리스틱 + 지연 전파·동기화 repair + 필요 시 재계획 |
| PDTS/IPDTS | 전역 LTL 임무를 유지하면서 환경 변화·고장·국소 임시 요청을 빠르게 처리 | 로봇 유형·상태·작업 인원 요구, 전역 LTL·국소 co-safe LTL, 관측 변화 | 전역·임시 task를 만족하는 배정과 수행 계획 | Planning Decision Tree + PDTS + IPDTS |
| Modular Printers | 기존 작업이 계속 움직이는 동안 새 인쇄 목표와 장비 고장에 대응하는 시간·자원 계획 | Symbolic action model·duration·자원 점유, 새 목표, 기존 실행 약속, 고장 상태 | 새 목표의 행동열·시간 배치와 in-flight 작업의 수정 계획 | Heuristic state-space planning + partial-order scheduling + temporal reasoning |

| 논문 | 연구 유형 | 평가·검토 대상 | 검증 환경 | 비교 역할 |
|---|---|---|---|---|
| TP-MCTS | 확률적 시간 계획 알고리즘 | 시간 제약하 목표 달성 확률; 성공률·makespan | Stuck Car·Hosting·NASA Rover·Machine Shop·Simple·Conc·Prob Conc·Prob Match Cellar | 시간 제약·동시 실행·dispatch 선택을 다루는 비교 기준 |
| HOPS | 동적 제조 시스템의 계층적 계획 시스템 | 주문 완료·경쟁 점수·실행시간·재계획 횟수 | ARIAC 2022의 kitting·assembly·혼합 12개 trial | 사건·예상 밖 결과마다 현재 상태에서 새 계획을 합성하는 기준 |
| OnPlan | 시뮬레이션 기반 온라인 계획 프레임워크 | 기대 누적 reward; 구조·수집 성능 | 이산 구조 로봇, 연속 공간의 움직이는 대상 수집 | 현재 상태에서 primitive command를 반복 시뮬레이션·탐색하는 기준 |
| RAE+UPOM | 계층적 acting·planning·learning 통합 시스템 | 기대 efficiency 또는 method 성공확률; actor의 task 성공 비율·Retry 비율 | S&R·Explore·Fetch·Nav·Deliver 5개 simulation domain | 사람이 제공한 계속·중단·복구 절차 중 선택하는 기준 |
| MRTA | 시간·자원 제약의 이종 로봇 작업 배정·스케줄링 | 배터리·마감·협력 조건을 만족하는 배정과 실행 중 갱신 | 이종 다중 로봇의 장시간 임무 | 시간·자원 제약을 유지하는 갱신 전략과 전체 재계획의 trade-off |
| PDTS/IPDTS | Temporal logic 명세의 reactive task allocation·planning | 전역 LTL 임무와 국소 임시 요청을 만족하는 배정·계획 | 대규모 이종 다중 로봇 시스템 | 기존 목표와 갑작스러운 요청을 함께 판단하는 탐색 전략 |
| Modular Printers | 시간·자원 제약의 온라인 symbolic planning·scheduling | 실행을 지속하면서 새 작업과 고장에 대응하는 계획·스케줄 생성 | 공유 장비를 가진 모듈형 인쇄 시스템 | 계산시간을 포함한 temporal online planning과 진행 중 상태 예측 |

### 0.2. 시간·외생 사건·중단의 비교 범위

| 논문 | 시간 표현 | 확률적 행동 결과 | 외생 사건 관측·대응 | 미래 사건 처리 | 조건부 중단·재시작 |
|---|---|---|---|---|---|
| TP-MCTS | start/overall/end·고정 duration·STN·deadline·dispatch 구간 | Start/end의 context-dependent stochastic effects | 알려진 시각의 TIL과 새 runtime 사건을 구분해야 함 | 예정 TIL 표현 가능. 일반적인 새 요청 예측은 별도 | 중단 불가를 명시 |
| HOPS | 실험 planner는 classical FF. 같은 temporal 의미는 확인하지 못함 | Single-outcome compilation과 MAP 확률 갱신 | 사건·불일치를 trigger로 재계획 | 사건 token은 미래 전이 예측이 아니라 재계획 trigger | 같은 일반 모델은 원문에서 확인하지 못함 |
| OnPlan | duration discount·반응 시점 인터페이스가 있으나 같은 temporal 제약 모델은 아님 | 생성 모델의 확률적 전이를 이용하는 rollout | simulation에 넣지 않은 교란 뒤 관측·재계획 실험 | 모델 밖 교란도 관측 후 대응 | 같은 일반 모델은 원문에서 확인하지 못함 |
| RAE+UPOM | 본문에서 temporal primitives 미도입을 명시 | Action outcome sampler를 이용하는 UPOM 탐색 | RAE가 event를 받아 대응하고 UPOM이 method 선택을 지원 | 미래 외생 사건은 UPOM rollout에 포함하지 않음 | Retry와 같은 의미가 아니며, 같은 일반 모델은 확인하지 못함 |
| MRTA | Task duration·deadline·충전·협력 동기화 | 같은 symbolic stochastic outcome 평가 모델은 확인하지 못함 | 새 요청·고장·지연을 관측해 수정·재계획 | 실행 중 새 요청·지연·고장을 관측해 갱신 | 작업 분할·인계와 진행률을 버리는 재시작을 구분. 진행 중 작업은 원칙적으로 유지 |
| PDTS/IPDTS | LTL 순서·반복 요구와 진행 상태. 동일한 수치 temporal 모델은 별도 확인 필요 | 같은 모델은 확인하지 못함 | 환경·요구 변화·로봇 고장·국소 임시 task | 환경·요구 변화와 국소 요청을 관측해 대응 | 일반 cleanup·처음부터 재시작 모델을 확인하지 못함 |
| Modular Printers | Duration·자원 점유와 시간 제약으로 관리하는 동시 실행 | 정상 행동 효과는 결정적 | 새 인쇄 목표·장비 고장·종이 걸림 | 새 목표·장비 고장을 관측해 계획·재계획 | 이동 중 경로 변경과 임의 action의 cleanup·전체 재시작은 다름 |

위 표는 **원 논문**을 요약한다. `02_HOPS`·`03_OnPlan`·`04_RAE_UPOM`의 현재 코드는 공통 temporal 환경에 맞춘 변형이며, 원 논문을 그대로 재현한 구현으로 표기하지 않는다. 기능·제약에 대한 원문 근거는 아래 각 논문 리뷰에 있다. 같은 모델을 확인하지 못했다는 판정은 해당 원문 검토 범위의 결과이며 기능 부재의 증명은 아니다. MRTA의 분할·인계와 전체 재시작은 진행률과 비용의 의미가 다르다.

일곱 방법은 실행 중 다음 결정을 계산하거나 계획을 갱신하는 online planning과 관계가 있다. 그러나 입력 언어, 허용하는 실행, 최적화 대상, 반환하는 결정이 다르다. 이름이나 탐색 알고리즘이 다르다는 사실만으로 서로 다른 문제라고 판단하지 않고, 아래에서 실행 의미를 비교한다.

## 1. TP-MCTS — 시간 제약을 가진 확률적 durative action의 온라인 선택·스케줄링

### 1.1. 풀려는 문제와 쓰이는 상황

문제의 중심은 **확률적으로 성공하거나 실패하는 오래 걸리는 행동들을 겹쳐 수행하면서, 마감 안에 목표를 달성할 다음 행동과 실행 시점을 정하는 것**이다. 행동의 순서만 정해서는 충분하지 않다. 이미 진행 중인 행동이 주는 조건을 다른 행동이 사용하는 시점, 정상 종료 시 조건이 사라지는 시점, 실패 후 재시도할 여유가 함께 중요하다.

예를 들어 성냥을 켜 둔 동안 퓨즈를 수리해야 한다. 성냥과 수리 행동의 겹침이 필요하고, 성냥을 너무 일찍 켜도 수리할 때 빛이 남아 있지 않을 수 있다. 음식 준비와 청소를 손님 도착 전 끝내는 문제도 포함한다. 스마트홈·여러 구동기를 가진 로봇·협력 시스템처럼 여러 활동을 함께 진행할 수 있는 환경이 동기다. [PDF 1–3쪽 시작](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=1).

### 1.2. 입력·출력·목적

**입력**은 goal-oriented CoMDP+ 문제다.

\[
\mathcal P=\langle P,A,G,s_0,D\rangle.
\]

`P`는 명제, `s₀`는 초기 상태, `G`는 목표 명제, `D`는 deadline이다. 각 행동은 시작·유지·종료 조건 `P_S, P_O, P_E`, 시작·종료 확률 효과 `E_S, E_E`, **결정적 duration `d`**를 갖는다. 확률 효과는 현재 상태의 context에 따라 outcome 분포가 달라질 수 있다. 구현은 start/end 효과를 다루며, 결과마다 duration이 달라지는 모델이나 일반적인 부분 관측 모델을 구현한 것은 아니다. [§4, PDF 3쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=3).

**출력**은 온라인 결정 한 번당 선택한 snap action과 그 실행 시각 `(a,t)`다. 전체 실행은 현재 상태에서 이 결정을 반복해 형성된다. 미리 모든 확률 분기의 완전한 정책을 반환하는 방식으로 설명하면 부정확하다.

**목적**은 시간 제약 아래 목표 달성 확률을 높이는 것이다. 따라서 TP-MCTS도 이미 goal-oriented다. 한 실행의 성공 여부를 이진으로 판정하는 것과, 탐색이 그 성공확률을 높이려는 것은 양립한다. 성공확률 최대화를 모든 결과에서 성공하는 보장으로 바꾸어 읽지 않는다.

### 1.3. 시간·동시 실행의 의미

행동을 시각 `t`에 시작하면 시작 효과가 적용되고 `t+d`에 종료 효과가 적용된다. 시작 조건은 시작에, 유지 조건은 실행 구간 내부에, 종료 조건은 종료에 성립해야 한다.

논문은 충돌하는 행동 조합을 제한하는 두 종류의 관계를 둔다.

| 관계 | 뜻 | 필요한 처리 |
|---|---|---|
| Mutex | 시작 효과가 상대의 유지 조건을 깨거나, 가능한 효과들이 서로 충돌 | 함께 실행하지 못하게 제한 |
| Soft mutex | 다른 행동의 **종료 효과**가 진행 중인 행동의 유지 조건을 깸 | 그 종료가 보호할 행동의 종료보다 앞서지 못하게 제한 |

이 관계는 단순한 “로봇 하나가 바쁘다” 수준의 자원 점유보다 일반적인 명제 간 시간적 상호작용을 표현한다. 다만 논문의 구현은 context를 무시한 전역적인 mutex 판정을 사용한다. 같은 ground action의 두 실행도 겹치지 않게 한다. [PDF 3–4쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=3).

### 1.4. 방법 ①: start/end 분리와 STN

각 durative action `a`를 `a_start`, `a_end` 두 순간 행동으로 변환한다. `InExecution(a)` 명제를 추가해 실행 중인지 표시하고, mutex·soft mutex를 만족하도록 다른 시작·종료의 precondition에 이 명제를 연결한다.

시간은 STN으로 관리한다. 중요한 제약은 다음과 같다.

\[
 t_{a_{end}}-t_{a_{start}}=d_a,\qquad
 0\le t_e\le D.
\]

여기에 이미 선택한 이벤트와의 순서 제약, 아직 선택하지 않은 예정 종료보다 앞서야 하는 시작 제약을 넣는다. 논문은 엄밀한 실행 의미에서 이벤트들을 ε만큼 분리한다. “명령을 탐색에서 연속으로 선택했다”는 것과 “물리적으로 같은 순간에 실행했다”는 것을 구분해야 한다.

표현상의 이점은 모든 동시 행동 집합을 하나의 거대한 joint action으로 열거하지 않고, 시작·종료 이벤트 순서와 시간 제약으로 겹침을 표현한다는 것이다. 기본 split은 행동 수를 두 배로 늘리지만, 이것이 전체 탐색 복잡도를 선형으로 만든다는 뜻은 아니다. 가능한 이벤트 순서·확률 결과·시간 구간은 여전히 커진다. [§5.1–5.2, PDF 4쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=4).

### 1.5. 방법 ②: 다음 행동의 가치가 실행 시각에 따라 달라진다

일반적인 MCTS의 scalar 값 하나만으로는 “이 행동을 조금 늦게 해야 후속 조건을 지킬 수 있다”는 정보를 충분히 전달하기 어렵다. 논문은 두 변형을 비교한다.

**Earliest**는 leaf 평가값을 scalar로 역전파하고, 선택한 root action을 그 action의 STN이 허용하는 가장 이른 시각에 실행한다. 빠르고 간단하지만, 더 깊은 미래에서 드러난 좋은 실행 시점 정보를 root까지 충분히 전달하지 못한다.

**Root-interval**은 leaf까지의 경로가 root action에 허용하는 실행 구간 `I_ℓ`을 구한다. PTRPG가 반환한 leaf 평가를 `c_ℓ`이라 하면, 개념적으로 leaf가 주는 함수는 다음과 같다.

\[
 f_\ell(t)=c_\ell\,\mathbf 1[t\in I_\ell].
\]

이 함수를 ancestor의 `V(t)`에 더하고 방문 횟수 `N`을 증가시킨다. root에서는 `max_t V_a(t)/N_a`가 큰 행동을 고르고, 그 행동의 최대값 구간에서 가장 이른 시각을 택한다. `V(t)`는 구간별 상수 함수로 저장할 수 있다. 미래 경로가 요구하는 **좋은 root 실행 시각**을 역전파하는 것이 핵심이다. [Algorithm 1, PDF 5쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=5).

**리뷰 판단.** 이는 단순히 MCTS에 현재 시간 변수를 하나 붙인 변경보다 구체적이다. 탐색·backup·dispatch가 시간 구간을 통해 연결된다. 반면 경로별 시간 정보를 압축하는 근사이며, root 구간이 좋다고 이후 모든 관측 분기에서 성공하는 공통 실행 정책이 증명되는 것은 아니다. 구간 조각 수도 leaf 수에 따라 커질 수 있다.

### 1.6. 방법 ③: PTRPG로 시간과 확률을 함께 평가

무작위 rollout은 긴 temporal 행동열에서 거의 모든 시도가 마감을 넘겨 값이 0이 되기 쉽다. PTRPG는 시간적 relaxed planning graph를 확률 샘플링과 결합해 탐색 말단을 평가한다.

1. 현재 상태의 literals와 진행 중 행동의 가능한 종료 제약에서 시작한다.
2. 현재 relaxed literal 집합으로 적용할 수 있는 행동들의 효과를 샘플링해 더한다.
3. 삭제를 완화하므로 서로 모순된 literals가 함께 남을 수 있다. 원래 동시에 만족할 수 없던 context들의 효과도 완화된 계산에 포함될 수 있다.
4. Duration 제약을 반영해 시간을 진행하고, 목표 literals를 모두 포함하게 된 시각 `t_g`를 구한다.
5. `t_g>D`이면 0, 그 외에는 시간 여유를 확률처럼 해석한 heuristic 점수로 변환한다.

본문의 변환은 `D′=D+c`에 대해 다음 형태다.

\[
 p_h=\operatorname{sigmoid}\!\left(a\log\frac{t_g}{D+c-t_g}+b\right),
 \qquad a=-0.5,\ b=c=1.
\]

이 값은 **추정·휴리스틱**이다. Relaxation·샘플링·고정 변환 파라미터가 들어가므로 실제 성공확률의 검증된 상한·하한이나 calibration된 값으로 취급하면 안 된다. 부록은 다른 변환식으로도 결과가 달라짐을 검토한다. [PDF 6쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=6), [부록 D, PDF 12–15쪽 시작](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=12).

### 1.7. 온라인 실행 흐름

아래는 원문의 절차를 설명용으로 요약한 것이다.

```text
CoMDP+ → snap actions + 초기 STN
반복:
    현재 관측 상태·실행 이력의 STN에서 MCTS 탐색
    각 leaf를 PTRPG로 평가하고 scalar 또는 구간 함수로 역전파
    다음 snap action과 dispatch 시각 선택
    실제 효과 관측, 실행 시각을 STN에 고정
    갱신한 현재 상태에서 다음 결정
```

원문의 `Step`은 실제 실행, `MCTS-Step`은 탐색 내부 모의 전이다. 두 함수를 구분한 전체 pseudocode가 부록에 있다. 원문은 실제 outcome에 해당하는 subtree를 재사용할 가능성도 설명하지만, 그것을 현재 공개 실행 루프의 활성 기능과 자동으로 동일시하면 안 된다. [PDF 5쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=5), [부록 A, PDF 10–11쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=10).

### 1.8. 이론적 성질: 무엇이 보장되고 무엇이 남는가

부록 B는 split 모델의 `InExecution`과 precondition을 통해 mutex·soft mutex를 지키는 성질을 설명한다. 그러나 곧바로 **미래 end precondition 실패는 여전히 가능하다**고 논의한다. 지금 두 행동을 시작할 수 있고 시간 제약도 일관되지만, 나중의 종료 조건을 제공할 별도 행동을 더 이상 넣을 수 없는 경로가 있을 수 있다. 충분히 깊은 탐색이면 찾을 수 있으나 유한 탐색이 항상 찾아준다는 보장은 아니다. [PDF 10쪽, Appendix B](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=10).

또한 본문은 root-interval의 압축된 시간 정보 때문에 **TP-MCTS의 점근 최적성을 보장하지 않는다고 명시**한다. 따라서 MCTS·UCT를 사용한다는 사실만으로 최적성 보장을 그대로 가져오면 안 된다. [PDF 5쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=5).

### 1.9. 실험: 비교가 분리해 보여주는 것

| 실험 요소 | 원문 설정 | 확인하려는 효과 |
|---|---|---|
| 비교군 | TP-MCTS earliest/root-interval, MW-RTDP, MW-MCTS | 시간 표현·탐색·dispatch의 차이 |
| MW-MCTS | 기존 MW 표현에 MCTS를 사용하고 PTRPG도 공유 | RTDP와 MCTS의 차이만으로 결과를 설명할 수 있는지 |
| 예산·반복 | 결정당 1초 또는 10초, 각 설정 100회 | 더 많은 계산이 성공률에 주는 영향 |
| 도메인 | Stuck Car, Hosting, NASA Rover, Machine Shop, Simple, Conc, Prob Conc, Prob Match Cellar | 확률적 실패, 규모 증가, required concurrency, 무관 행동의 영향 |
| 지표 | 성공률, 평균 makespan, compilation time | 표현 가능성·실행 성공·전처리 비용을 구분 |

원문은 작은 Simple류에서 동시 행동 집합의 수가 늘어나는 기존 표현의 부담을 보이고, Hosting-2·Prob Match Cellar에서는 시작 효과와 유지 조건을 이용하는 표현의 차이를 보여준다. Earliest는 짧은 예산·단순 시간 제약에서 유리할 수 있고, root-interval은 더 복잡한 temporal dependency에서 의미가 있다. Root-interval이 모든 도메인·예산에서 항상 우월하다는 결과는 아니다. [§6, PDF 6–7쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=6).

원문이 보고한 compilation time은 보통 0.01초 미만, 큰 Machine Shop에서 0.35초이며, MW에서는 일부 큰 인스턴스가 8시간 compilation 제한에 걸린다. 이는 해당 구현·실험의 관측값이다. 부록에는 평균 makespan·대체 heuristic 식 결과가 추가되어 있다. [PDF 7쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=7), [PDF 13–15쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=13).

**재현 시 주의:** 논문은 Conc를 9초 마감으로 설명하지만, 현재 공통 데이터는 공개 실행 스크립트의 15초를 보존했다. 이 차이는 기존 데이터 설명과 benchmark 보고서에 기록되어 있다. 현재의 seed 0·0.1초 실행을 원문의 100회·1/10초 결과로 인용하면 안 된다.

### 1.10. 명시적 한계와 우리 문제에 남는 부분

| 항목 | 원문에서 확인한 사실 | 우리 확장에 주는 의미 |
|---|---|---|
| 중단 | 실행 중인 행동은 멈출 수 없다고 가정 | cleanup 전제조건·시간·효과·자원 반환이 새 모델 요소가 됨 |
| 재실행 | 확률적 실패 뒤 새 실행과, 도중 중단 뒤 재시작은 다름 | 기존 retry 사례로 조건부 abort/restart를 해결했다고 보지 않음 |
| 탐색 중 시간 | 탐색 동안 환경시간 정지 가정 | 결정당 계산시간 측정과 실제 deadline 보장은 별도 |
| 외생 변화 | TIL은 미리 알려진 시각의 literal 변화를 표현·compile 가능 | 실행 중 새로 관측한 긴급 목표·고장을 모두 통합했다는 근거가 되지 않음 |
| 부분 관측·duration | 일반 belief 처리 미지원, 구현 duration은 결정적 | 불확실성 종류를 구분해야 함 |
| 안전·완전성 | mutex 보존과 미래 end condition 실패 가능성을 함께 논의 | 유한 탐색 결과를 모든 제약의 성공 보장으로 표현하지 않음 |

근거: [가정·TIL, PDF 3쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=3), [구현 표현력, PDF 3쪽 상단](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=3), [점근 최적성, PDF 5쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=5), [미래 조건 위반, PDF 10쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=10).

**리뷰 판단.** TP-MCTS의 구체적인 기여는 temporal 표현을 MCTS의 노드·평가·backup·dispatch와 연결한 데 있다. 이를 우리 문제의 비교 후보로 적용한다면 중단이 예약된 종료와 미래 조건, root 실행 구간의 가치, 남은 목표를 어떻게 바꾸는지 확인해야 한다. 이 분석은 TP-MCTS의 적용 범위를 평가하기 위한 것이며, 우리가 같은 탐색 구조를 채택한다는 뜻은 아니다.

## 2. HOPS — 외생 사건과 확률적 행동 결과에 반응하는 계층적 재계획

### 2.1. 풀려는 문제와 쓰이는 상황

제조 시스템에서는 생산 주문이 바뀌거나 긴급 주문이 들어오고, 로봇·센서·그리퍼가 고장 나며, 같은 집기 행동도 서로 다른 결과를 낸다. 가능한 모든 상황을 수작업의 예외 처리로 열거하면 개발 부담이 커진다. HOPS는 **현재 관측 상태에서 작업을 로봇에 배정하고, 배정한 작업을 수행할 행동열을 온라인으로 합성하는 문제**를 다룬다.

논문은 시스템 수준의 주문·자원 변화와 로봇 수준의 확률적 행동 결과를 구분한다. 예를 들어 긴급 주문은 작업 배정을 바꿀 수 있지만, 부품을 중심에서 벗어나 잡은 결과는 해당 로봇의 후속 행동을 바꾸게 한다. 적용 대상은 ARIAC의 kitting·assembly 같은 유연 제조 시스템이다. [§1, PDF 1쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=1), [§3.2, PDF 3쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=3).

### 2.2. 입력·출력·목적

논문은 제조 계획 문제를 다음 구성으로 정의한다.

\[
 P_{FMS}=\langle S,I,\widetilde A,O,E,G,\widetilde\gamma\rangle.
\]

| 입력 | 의미 |
|---|---|
| `S, I` | 작업·부품·로봇·도구의 symbolic 상태와 현재 초기 상태 |
| `Ã` | precondition과 여러 가능한 효과를 가진 행동 |
| `O` | 시스템 상태와 실제 행동 결과를 알려주는 observer |
| `E` | 긴급 주문·고장 등 모델에 정의한 외생 사건 유형 |
| `G` | 주문에서 생성한 배정 목표 또는 개별 로봇의 수행 목표 |
| 확률 학습 정보 | 실행 데이터, likelihood·prior, outcome 확률 추정 |
| 계획 지식 | 계층별 PDDL domain과 현재 상황으로 생성하는 problem 파일 |

**출력**은 상위 수준에서는 처리할 작업과 담당 로봇을 정한 작업열, 하위 수준에서는 그 로봇이 실행할 구체적 행동열이다. 확률적인 전체 상태 공간에 대한 완전한 정책을 반환하는 방식이 아니다. 각 계획은 이후 관측에 따라 교체될 수 있다. [Definition 3.1, PDF 3쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=3), [§4.4, PDF 5쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=5).

**목적**은 변하는 제조 상황에서 작업을 완료하고, 자동 계획을 통해 수작업 예외 처리 부담을 줄이는 것이다. 실험에서는 주문 완료·시간·비용·충돌·부품 낙하 등을 포함한 경쟁 점수를 평가한다. 이를 “모든 가능한 교란 아래 필수 제약을 반드시 만족시키는 해법”으로 해석하면 안 된다.

### 2.3. Hierarchical의 의미: RAE식 method refinement와 다르다

HOPS의 계층은 다음 세 수준이다.

| 수준 | 담당하는 결정 | 대표 변화 |
|---|---|---|
| Level 0: task planning | 주문에서 나온 작업을 어느 로봇에 어떤 순서로 배정할지 | 긴급 주문, 로봇 고장 |
| Level 1: action planning | 배정받은 작업을 어떤 symbolic 행동열로 수행할지 | 그리퍼 문제, 불량 부품, 예상 밖 집기 결과 |
| Level 2: real-time control parameter regulation | 실제 제어의 위치·자세 등 파라미터 조절 | 집기 위치·방향 보정 |

따라서 HOPS에서 hierarchical이라는 말은 **작업 배정·행동 계획·제어의 계층적 분리**를 뜻한다. RAE에서 하나의 task를 사람이 제공한 method 프로그램으로 재귀 전개하는 것과 같은 의미가 아니다. 이 구분은 두 논문이 단지 계층적이라는 이유로 동일한 입력·출력 문제를 푼다고 오해하지 않기 위해 필요하다. [Fig. 1·§4.1, PDF 3–4쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=3).

### 2.4. 방법 ①: 확률 문제를 single-outcome classical 문제로 바꾼다

HOPS는 확률적 전이 전체를 그대로 탐색하는 대신, 각 행동에 대해 결과를 하나만 남긴 deterministic domain을 만든다. Algorithm 1의 선택 방식은 ε-greedy다.

\[
 e^*(a)=
 \begin{cases}
 \arg\max_e\widehat p(e\mid a), & \text{확률 }1-\varepsilon,\\
 \operatorname{UniformChoice}(out(a)), & \text{확률 }\varepsilon.
 \end{cases}
\]

이렇게 얻은 classical problem을 기존 PDDL planner로 푼다. 실제 실험에서는 **Fast-Forward(FF)**를 사용한다. `ε=0`이면 추정상 가장 가능성 높은 결과를 남기고, `ε=1`이면 결과를 무작위로 남긴다. 이 선택은 **모의 planning domain에 남길 outcome을 고르는 것**이지, 실제 로봇 행동의 결과를 제어하는 것이 아니다. [Algorithm 1·§4.2, PDF 4쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=4), [§5.3, PDF 7쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=7).

**리뷰 판단.** 이 방식은 classical planner를 재사용할 수 있고, 결과가 예상대로 나오는 동안 계획을 이어갈 수 있다는 장점이 있다. 반면 덜 가능한 결과와 그 뒤의 복구 기회는 현재 deterministic 계획의 평가에서 빠진다. 각 행동에서 가장 가능성 높은 결과를 남긴다는 사실만으로, 회복 가능성까지 포함한 목표 달성 확률의 최적화가 증명되는 것은 아니다.

이 점은 TP-MCTS와의 계산상 차이다. TP-MCTS는 탐색 경로에서 실제 확률 모델의 결과를 샘플링하며 값을 모으는 반면, HOPS는 결과 하나로 근사한 문제를 풀고 실제 실행이 달라지면 다시 푼다.

### 2.5. 방법 ②: 사건을 예측하지 않고 재계획 trigger로 사용한다

Algorithm 1은 외생 사건과 compilation에서 제외한 행동 결과를 **event token 집합 `ψ`**에 둔다. 논문은 이 token이 계획 문제를 푸는 데 참여하는 것이 아니라 **재계획을 시작하는 trigger**라고 명시한다.

```text
현재 관측 상태로 problem 생성
→ 행동당 outcome 하나를 남겨 domain 생성
→ FF로 계획 생성
→ 실행하면서 실제 상태와 결과 관측
→ 외생 사건 또는 예상에서 벗어난 outcome이 관측됨
→ 필요한 계층에서 현재 상태로 다시 계획
```

여기서 긴급 주문은 단순한 상태 감시로 끝나지 않는다. 실제로 작업 배정이나 로봇의 행동 구성을 새로 탐색한다. 따라서 **실행 중 외생 사건에 대응하는 online symbolic task/action planning의 직접적인 선행 사례**다. 동시에, 미래의 긴급 주문 발생 시각·확률을 rollout으로 예측한 해법이라고 설명해서는 안 된다. [PDF 4쪽, event token 설명](../../../code/02_HOPS/HOPS_2024.pdf#page=4), [PDF 5쪽, 동적 PDDL 생성](../../../code/02_HOPS/HOPS_2024.pdf#page=5).

### 2.6. 방법 ③: 실제 outcome 데이터로 확률을 갱신한다

같은 행동을 실행하면서 얻은 `(action, outcome)` 기록을 모아 MAP 추정을 한다. 일반적인 형태는 다음과 같다.

\[
 \widehat\theta_{MAP}
 =\arg\max_\theta\bigl[\log P(D\mid\theta)+\log P(\theta)\bigr].
\]

추정한 파라미터로 outcome 확률을 갱신하고, 이후 compilation에 사용한다. ARIAC 실험에서 확률적인 행동은 `pick_part` 하나다. 중심을 잡았는지 아닌지가 두 outcome을 구분한다. 논문은 binomial likelihood와 `N(0.5,1)` prior를 사용했다고 적는다. **새로운 symbolic action schema나 알려지지 않은 모든 사건 유형을 학습하는 알고리즘을 제시한 것은 아니다.** [Algorithm 2, PDF 5쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=5), [집기 결과 예·§5.3, PDF 6–7쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=6).

이 학습의 직접적인 효과는 실제로 더 자주 나타나는 결과를 compilation에서 선택해 불필요한 재계획을 줄이는 것이다. 확률 모델이 더 정확해지는 효과와, 재계획 알고리즘 자체가 빨라지는 효과는 구분해야 한다.

### 2.7. 실험과 결과의 해석

| 비교·측정 | 원문 설정 | 뒷받침하는 내용 |
|---|---|---|
| 통합 동작 | ARIAC 2022 결선 12개 trial: kitting 4, assembly 4, 혼합 4 | 서로 다른 주문·부품 배치·교란에서 시스템이 작업을 수행함 |
| 수작업 시스템 비교 | 우승팀 Reaper의 기존 시스템과 점수·주문 실행시간 비교 | 자동 계획의 개발 부담 절감과 온라인 계산시간의 trade-off |
| 확률 학습 | 20개 표본마다 갱신, 총 1,000개 표본 | 중심 집기 outcome 확률의 추정 변화 |
| 학습 효과 | `ka_d` 10회에서 초기·갱신 확률의 재계획 횟수 비교 | 학습 후 예상 밖 결과에 의한 재계획 감소 |
| Offline 비교 | 교란 없는 `ka_d`에서 초기 한 번의 monolithic 계획과 비교 | 계층적 온라인 시스템의 해당 사례에서의 실행시간 차이 |

저자들은 12개 benchmark를 모두 통과했다고 보고한다. 점수는 Reaper에 가깝지만 더 낮고, 온라인 계획에 추가 시간이 들어간다고 설명한다. 따라서 이 논문의 좋은 이유를 “항상 더 빠르고 점수도 더 높다”로 정리하면 원문과 다르다. **복잡한 교란 대응 논리를 매번 수작업으로 열거하는 부담을 줄이면서 작업을 수행했다**는 시스템 측면의 가치가 중요하다. [§5.2–5.4, PDF 6–8쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=6).

Offline 비교는 동적 사건을 처리할 수 없는 비교군 때문에 교란 없는 한 benchmark에서 수행했다. 이를 모든 동적 문제에서의 공정한 전면 우위나 global optimum의 증거로 확대할 수 없다. 각 다음 결정의 planning latency 분포·hard upper bound를 전반적으로 입증한 실험도 아니다. 원문은 사용 데이터가 confidential이라고 밝힌다. [PDF 7–9쪽 시작](../../../code/02_HOPS/HOPS_2024.pdf#page=7).

### 2.8. 한계와 TP-MCTS와의 관계

논문은 상위 계획에서 시간·자원·의존성을 고려한다고 설명한다. 그러나 실제 구현은 FF에 넘기는 classical planning이고, 본문에서 TP-MCTS와 같은 start/overall/end 조건, 임의 dispatch 시각, 실행 중 행동의 종료 STN을 통합한 검색 의미를 확인할 수는 없다. 여러 로봇이 작업한다는 사실과 durative temporal planning의 표현력은 별도다.

또한 고장·긴급 주문에 대응했다고 해서 임의의 행동에 대해 **중단 가능 조건 → cleanup 동안 자원 유지 → 정상 종료 취소 → 전체 duration 재시작**을 정의했다고 볼 수 없다. 해당 일반 모델과 알고리즘적 비용 평가는 이 원문에서 확인하지 못했다.

결론은 미리 정의하지 않은 사건을 처리하는 데 한계가 있음을 명시한다. “정의한 사건이 언제 발생할지 모른다”와 “전혀 정의하지 않은 종류의 사건이 들어온다”는 다른 문제다. 우리도 정의한 긴급 요청을 실행 중 주입한다면, 발생 시점만 모른다는 이유로 HOPS와 차별화할 수 없다. [§6, PDF 8쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=8).

**우리에게 맡길 비교 역할:** 동일한 시간·중단 실행 모델을 제공했을 때, **사건·불일치 후 현재 상태에서 계획을 새로 합성하는 전략**이 기준이다. 원 FF를 temporal planner로 대체하면 그 결과는 HOPS에서 착안한 변형임을 밝혀야 한다. 알고리즘 변경의 장점은 이 기준보다 적은 재탐색 비용, 더 나은 중단 판단, 높은 필수 목표 충족률 등으로 확인해야 한다.

## 3. OnPlan — 생성 모델을 이용하는 온라인 의사결정 프레임워크

### 3.1. 풀려는 문제와 쓰이는 상황

OnPlan은 상태·행동 공간이 크거나 무한하고, 실제 환경이 확률적으로 변하며, 반응까지 허용되는 계산 자원이 제한된 자율 시스템을 다룬다. 정적인 완성 행동열을 한 번 만드는 대신, **현재 관측에서 미래를 모의 실행하고 다음 행동 선택을 계속 개선하는 시스템 구조**를 제시한다.

논문은 구조·인터페이스를 정의하는 프레임워크 연구다. 그 프레임워크를 이산 공간에서는 MCTS/UCT로, 연속 공간에서는 Cross Entropy Open Loop Planning(CEOLP)으로 구체화한다. 따라서 “OnPlan이라는 새 MCTS 알고리즘 하나”로 요약하면 논문의 절반과 기여의 중심을 놓친다. [Abstract·§1, PDF 1–2쪽](../../../code/03_OnPlan/OnPlan.pdf#page=1).

### 3.2. 입력·출력·목적

| 구성 | 역할 |
|---|---|
| 실제 상태 `S_real`, 관측 함수 `observe` | 실제 환경을 agent가 사용할 추상 상태 `S`로 변환 |
| 행동 집합 `A`, 실제 실행 `execute` | agent가 무엇을 실행할 수 있고 실제로 어떻게 작동하는지 |
| `actionRequired` | 언제 현재 strategy에서 행동을 꺼내 실행해야 하는지 |
| Reward `R(s)` | 원하는 상태와 회피할 상태의 가치 |
| Strategy `P_act(A\mid S)` | 상태에 따른 행동 선택 분포 |
| 생성 모델 `P_sim(s′\mid s,a)` | planning 중 모의 다음 상태를 샘플링 |
| `e_max, h_max, γ`, duration `d(a)` | sampling 양·lookahead 깊이·미래 가치 할인 |

**출력**은 프레임워크 수준에서 갱신한 strategy다. Agent는 그 strategy로부터 현재 실행할 행동을 선택한다. UCT 구체화에서는 탐색 통계와 행동 선택을, CEOLP에서는 행동열의 각 위치에 있는 연속 파라미터 분포를 개선한다. 항상 전체 상태에 대한 고정된 완성 정책을 계산하는 것으로 설명하지 않는다.

**목적**은 생성 모델과 reward 아래 기대 미래 누적 reward를 높이는 것이다. 필수 목표를 reward에 담을 수 있지만, 낮은 reward로 나쁜 상태를 표현했다는 사실만으로 hard safety constraint가 보장되는 것은 아니다. [§2.1–2.2, PDF 3–7쪽](../../../code/03_OnPlan/OnPlan.pdf#page=3).

### 3.3. Agent와 Planner를 분리한 실행 구조

논문은 `Agent ∥ Planner`가 병행하는 구조를 명시한다. Agent는 실제 환경을 관측해 planner의 상태를 갱신하고, 행동이 필요하면 현재 strategy에서 고른 행동을 실행한다. Planner는 반복적으로 strategy를 개선한다. 구체적인 센서·액추에이터·반응 시점은 plug point로 남긴다.

```text
Agent:   실제 관측 → 현재 추상 상태 전달 → 행동 필요 시 strategy에서 선택 → 실제 실행
Planner: 현재 상태·reward·strategy → 미래 simulation → strategy 갱신 → 반복
```

따라서 모델을 직접 다시 읽는 것이 online의 의미가 아니다. 관측한 현재 상태와 실행이 다음 계획의 출발점을 바꾸는 것이 핵심이다. 동시에 이 병행 구조를 제시했다는 사실과, 모든 도메인에서 제어·탐색 지연을 포함한 temporal deadline을 증명했다는 사실은 구분한다. [Algorithms 2–3·Fig. 1, PDF 4–6쪽](../../../code/03_OnPlan/OnPlan.pdf#page=4).

### 3.4. 공통 원리: simulation으로 strategy를 개선한다

현재 strategy를 이용해 여러 episode를 생성하고, 각 episode를 누적 reward로 평가한 뒤 strategy를 갱신한다. 원문의 duration-aware 할인은 다음과 같다.

\[
 R_E(\mathrm{nil})=0,\qquad
 R_E((s,a)::e')=R(s)+\gamma^{d(a)}R_E(e').
\]

`d(a)`를 받는다는 점은 중요하다. OnPlan을 “어떤 시간 정보도 전혀 없는 모델”이라고 하면 과장이다. 그러나 위 식은 **duration에 따라 미래 reward를 할인**하는 것이며, 그 자체로 start/overall/end 조건과 겹친 행동들의 실행 시점을 STN으로 제약하는 모델은 아니다.

구체화마다 simulation effort를 가치 있는 영역으로 보내는 방식이 다르다. MCTS는 tree 통계를, CEOLP는 다음에 샘플링할 파라미터 분포를 갱신한다. 두 경우 모두 실제 전이는 `execute`, 계획 전이는 `P_sim`을 사용한다. 모의 상태를 실제 세계의 관측 대신 정답으로 덮어쓰는 구조가 아니다. [Algorithm 4–5·Eq. 1, PDF 7–10쪽](../../../code/03_OnPlan/OnPlan.pdf#page=7).

### 3.5. 구체화 ①: 이산 상태·행동에서 MCTS/UCT

이산 구체화는 상태·행동 선택을 tree로 표현하고, 기존 episode의 평균 reward·방문 횟수를 이용해 다음 simulation을 배분한다. UCT의 의미는 높은 평균 가치와 적게 방문한 선택에 대한 탐색을 절충하는 것이다. 본질적인 선택 기준은 `평균 reward + 방문 횟수에 따른 탐색 bonus`다.

현재 tree의 경계를 넘으면 초기 strategy로 rollout하고, 얻은 누적 reward로 경로의 통계를 갱신한다. 논문은 임의 action selection, ε-greedy, UCT, 평균 갱신이나 다른 backup 등 여러 구체화 가능성도 설명한다. OnPlan의 정의가 하나의 UCT 상수·backup 규칙을 강제하는 것은 아니다. [§3.1–3.3, PDF 11–14쪽](../../../code/03_OnPlan/OnPlan.pdf#page=11).

**TP-MCTS와의 직접 차이:** 여기서 기본 통계는 행동의 기대 reward다. TP-MCTS의 핵심인 root dispatch 구간별 값, start/end split과 temporal feasibility, PTRPG가 OnPlan의 일반 프레임워크에서 자동으로 제공되지는 않는다.

### 3.6. 이산 실험: 확률적 실패·모델 밖 교란·목표 변경

구조가 실제로 어떤 동작을 만드는지 보여주기 위해 수색·구조 도메인을 사용한다. 로봇은 이동, 주변 화재 진압, 희생자 태우기·내리기, 대기를 수행한다. 화재는 주변 화재에 따라 확률적으로 생기거나 꺼진다.

| 항목 | 원문 설정 |
|---|---|
| 환경 | 위치 20개, 연결 확률 30%, 안전 위치 3개, 초기 화재 10개, 희생자 10명 |
| 로봇 | 1대, 탑승 용량 2명 |
| 행동 | 모두 unit duration, run별로 정한 최대 5% 실패 가능성 |
| Lookahead | `h_max=20`, `γ=0.9`, UCT `c=20`, episode마다 tree 갱신 |
| 행동 결정 | 0.2초마다 행동 필요, 총 80번 실행 |
| 평가 | 안전·화재 위치의 희생자 비율, reward 추정과 변동, 95% 신뢰구간 등 |

논문은 세 가지 실험을 구분한다.

1. **기본 자율 행동:** 안전 위치의 희생자에게 reward를 주면 구조 행동을 스스로 합성한다.
2. **모델 밖 사건:** 매 20 step마다 로봇이 데리고 있는 희생자가 현재 위치에 떨어지고, 화재 수를 10개로 만든다. 이 교란은 planner의 simulation에 넣지 않는다. 이후 실제 상태를 관측해 행동을 다시 선택하며 회복하는 결과를 보인다.
3. **실행 중 목표 변경:** step 40 전에는 화재 감소에 reward를 주고, 이후 안전 위치로 옮긴 희생자에 reward를 주도록 `rewardFct`를 바꾼다. 능력·생성 모델을 새로 작성하지 않고 행동 방향을 바꾼다.

이 실험은 **확률적 행동 실패와 실행 중 모델 밖 교란 대응이 같은 online planning 구조 안에 존재한다**는 직접 근거다. “관측 후 다시 생각한다”는 아이디어 자체를 새 기여로 주장하기 어려운 이유이기도 하다. 다만 reward 변경은 새로운 필수 deadline 목표를 기존 목표와 함께 누적 관리하는 문제와 같지 않다. [§3.4, PDF 14–20쪽](../../../code/03_OnPlan/OnPlan.pdf#page=14).

### 3.7. 구체화 ②: 연속 공간에서 CEOLP

연속적인 위치·속도·회전율에서는 모든 행동을 이산 tree child로 열거하기 어렵다. CEOLP는 lookahead의 각 위치에 해당하는 **행동 파라미터 분포의 벡터**를 둔다. 논문의 예는 multivariate Gaussian이다.

1. 분포에서 행동열을 샘플링한다.
2. 생성 모델로 각 행동열의 episode를 만들고 reward로 가중한다.
3. 좋은 episode의 파라미터를 더 많이 뽑도록 분포를 갱신한다.
4. 이를 반복한 뒤 현재 행동을 실행하고 실제 상태에서 다음 결정을 수행한다.

설명에 사용한 Gaussian 평균 갱신은 가중 maximum likelihood의 형태다.

\[
 \mu'=\frac{\sum_iw_ia_i}{\sum_iw_i}.
\]

Covariance도 가중 표본으로 갱신한다. 분포는 점차 좋은 행동열을 만드는 영역에 집중하지만, 일반적인 조건 없이 global convergence를 보장한다고 논문을 확대 해석해서는 안 된다.

여기서 **open-loop**는 simulation 안에서 깊이별 행동 분포를 쓰며 미래 관측 상태마다 별개의 분기 전략을 두지 않는다는 뜻이다. 실제 실행 전체는 관측과 재계획을 반복하므로, 시스템 전체가 open-loop 실행이라는 뜻은 아니다. [§4.1–4.3, PDF 19–23쪽](../../../code/03_OnPlan/OnPlan.pdf#page=19).

### 3.8. 연속 실험과 결과의 범위

움직이는 희생자를 회수하는 공간에서 회전율·이동 속도를 최적화한다. 희생자는 Gaussian random motion을 하지만 planner의 simulation에는 그 이동 모델을 알려주지 않는다. 이것 역시 모델과 실제 환경이 다를 수 있다는 설정이다.

CEOLP와 vanilla Monte Carlo에 **각 300 episode**를 준다. CEOLP는 30 episode씩 10번 분포를 갱신하고, 비교군은 초기 분포에서 300개를 모두 만든 뒤 한 번 선택한다. Planning depth는 50, discount는 0.95이며, 행동 duration은 1초로 설정한다. 결과는 반복 분포 갱신이 episode의 질과 수집 효율을 개선하는 경향을 보이고, 특히 희생자가 적게 남아 좋은 행동이 드문 상황에서 이점이 드러난다. [§4.4·Figs. 13–16, PDF 23–27쪽](../../../code/03_OnPlan/OnPlan.pdf#page=23).

이 비교는 **같은 sampling 양을 더 유용하게 배분하는 효과**를 본다. TP-MCTS·HOPS·RAE와 같은 모델·목표로 직접 비교한 결과는 아니다.

### 3.9. 한계와 우리에게 맡길 비교 역할

| 쟁점 | 원문에서 확인한 내용 | 비교할 때의 경계 |
|---|---|---|
| 외생 사건 예측 | 모델 밖 사건에도 관측 후 대응하는 실험 | 사건 발생 예측이 online 대응의 필수조건은 아님 |
| 생성 모델 학습 | 제시한 구체화는 고정 simulator를 쓰고, 학습은 향후 과제로 제시 | HOPS의 outcome 확률 갱신과 동일시하지 않음 |
| 시간 | 일반 framework는 duration·반응 시점 plug point를 받음 | STN 기반 durative concurrency·deadline 검증을 내장한 해법으로 보지 않음 |
| 중단·재시작 | 일반 행동 인터페이스와 교란 대응을 설명 | 조건부 cleanup·진행 취소·전체 duration 재시작의 일반 알고리즘은 확인하지 못함 |
| 다중 agent | framework는 여러 agent를 허용 | 이산 구조 실험은 로봇 1대이며, 그것만으로 통합 다중 로봇 temporal scheduling을 입증하지 않음 |
| 보장 | 기대 reward와 관측 후 적응을 실험 | 모든 필수 목표·안전 제약의 hard satisfaction 보장이 아님 |

근거: [PDF 4–7쪽](../../../code/03_OnPlan/OnPlan.pdf#page=4), [실험·교란, PDF 15–19쪽](../../../code/03_OnPlan/OnPlan.pdf#page=15), [향후 과제, PDF 28쪽](../../../code/03_OnPlan/OnPlan.pdf#page=28).

**우리에게 맡길 비교 역할:** 같은 시간·중단 simulator에서 **현재 상태를 받아 primitive command를 반복 MCTS로 선택하는 방식**이다. 이 경우 얻는 결과는 OnPlan의 이산 구체화에서 착안한 temporal adaptation이다. 원문의 전체 병행 실행 구조·strategy 유지·CEOLP를 구현했다고 표기하지 않는다. 우리 개선의 가치는 기본 반복 탐색보다 temporal 판단과 sampling 효율이 언제 좋아지는지로 확인할 수 있다.

## 4. RAE+UPOM — operational model을 공유하는 계층적 acting·planning·learning

### 4.1. 풀려는 문제와 쓰이는 상황

일반적인 planning model은 행동의 precondition·effect를 기술한다. 실제 실행 코드는 센서 값을 읽고, 반복·조건 분기를 수행하며, 하위 절차를 호출한다. 이 두 모델을 따로 작성하면 서로 일치시키고 유지하는 비용이 생긴다.

RAE+UPOM의 핵심 문제는 **실행에 사용하는 operational method를 planning에도 사용해, 현재 task/event를 처리할 좋은 수행 방법을 실행 중 선택하는 것**이다. 정해진 절차를 무조건 따라가는 reactive actor에 예측 탐색과 학습을 연결한다. 수색·구조, 탐사, 물품 수집·이동·포장처럼 여러 수행 방법이 있고 실제 결과가 달라지는 상황에 쓰인다. [Abstract·§1, PDF 1–3쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=1).

### 4.2. RAE와 UPOM은 무엇인가

- **RAE, Reactive Acting Engine:** 사용자 task와 관측 event를 받아 methods를 실제로 전개하고 primitive action을 실행하는 actor다.
- **UPOM, UCT Procedure for Operational Models:** 가능한 method instance들을 모의 실행해 utility를 평가하는 online planner다.
- **Learning:** 좋은 method·인자·말단 utility를 예측해 RAE와 UPOM을 돕는다.

RAE는 planning 자체의 다른 이름이나 특정 benchmark 이름이 아니다. UPOM 없이도 고정 선호 순서로 applicable method를 골라 reactive하게 동작할 수 있다. 이 논문은 그 actor를 미래 탐색과 연결한다. [Fig. 1, PDF 8–9쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=8), [§4–5, PDF 13–17쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=13).

### 4.3. 입력·출력·문제의 범위

| 입력 | 내용 |
|---|---|
| 현재 world state `ξ`와 추상 상태 `s` | 센서·실행 플랫폼에서 관측한 상태와 planning용 abstraction |
| Task/event `τ` | 현재 처리할 활동 또는 외생 변화에 대한 대응 요청 |
| Method library `M` | 사람이 제공한 `(task 또는 event, precondition, body)` 프로그램 |
| Refinement stack `σ` | 현재 수행 중인 method와 다음 실행 위치, 이미 실패한 후보 |
| `Sample(s,a)` | primitive action 결과의 생성 모델·확률 sampler |
| Utility·예산 | 효율 또는 성공 관련 utility, rollout 수·깊이·시간 제한 |

Method의 body에는 하위 task, action, assignment, 조건 분기, 반복·재귀 등이 들어간다. Method template에 구체적인 인자 값을 넣은 것이 **method instance**다. Task 인자에 없는 로봇·기계 등의 선택도 instance 선택에 포함될 수 있다.

**출력**은 한 번의 `Select` 호출에서 현재 refinement에 사용할 method instance다. RAE는 이를 전개해 실제 행동을 실행한다. 이 반환값은 근무 전체의 고정된 temporal schedule도, 전체 상태 공간의 완성 정책도 아니다. [§3.2, PDF 9–13쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=9), [Algorithm 5, PDF 20쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=20).

### 4.4. Online hierarchical task refinement도 planning인가

**그렇다.** 현재 상황에서 미래 action 결과와 하위 수행 방법을 탐색해 선택하므로 planning이다. 다만 primitive action model만 받아 자유롭게 행동열을 합성하는 것과 **탐색 공간을 정하는 지식**이 다르다.

예를 들어 `getSupplies(robot)`에 다음 두 method를 사람이 제공했다고 하자.

```text
method A: 기지로 이동 → 물품 보충
method B: 물품을 가진 다른 로봇 선택 → 그 로봇에게 이동 → 물품 전달받기
```

UPOM은 현재 위치·상태·실패 가능성·비용과 이후 할 일을 보며 어느 method와 인자를 쓸지 탐색한다. 각 method가 다시 하위 task를 호출하면 그 아래에서도 선택이 발생한다. 따라서 완성된 두 행동열의 비용만 비교하는 단순 selector보다 풍부하다.

반면 library에 없는 수행 구조를 임의로 새로 합성해 준다고 보면 안 된다. 사람은 **가능한 수행 절차의 공간**을 제공한다. 자유로운 primitive planning과 비교할 때 이 도메인 지식의 양과 질이 중요한 실험 조건이 된다. 위 보급 예는 원문의 Example 1을 설명용으로 요약한 것이다. [PDF 11–13쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=11).

### 4.5. 방법 ①: RAE의 Agenda·Progress·Retry

RAE는 root task/event마다 stack을 하나 만들고 Agenda에 넣는다. Stack frame은 대략 다음 정보를 가진다.

\[
 (\tau,m,i,tried).
\]

`τ`는 task/event, `m`은 선택한 method instance, `i`는 body의 실행 위치, `tried`는 이미 실패한 후보 집합이다.

1. 새 task나 event가 오면 현재 상태에서 method를 선택하고 stack을 추가한다.
2. Agenda의 여러 stack을 순환하면서 각 stack을 한 단계씩 진행한다.
3. Action이 실행 중이면 그 stack은 기다리지만 다른 stack은 진행할 수 있다.
4. 하위 task를 만나면 method를 선택해 새 frame을 push한다.
5. Action이나 refinement가 실패하면 `Retry`로 다른 applicable method를 찾는다.
6. 해당 수준에서 대안이 없으면 상위 frame으로 올라가거나 root 실패를 보고한다.

**Retry는 세계 상태를 과거로 되돌리는 backtracking이 아니다.** 이미 실행한 효과는 실제 세계에 남고, 다시 관측한 현재 상태에서 지금 applicable한 대안을 찾는다. 이것이 실행과 순수한 오프라인 탐색의 중요한 차이다. [Algorithms 1–4, PDF 13–16쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=13).

### 4.6. 방법 ②: stack과 operational program을 모의 실행하는 UPOM

탐색 공간에는 세 종류의 구조가 있다.

| 구조 | 처리 |
|---|---|
| Task의 대안 method | UCT로 어떤 refinement를 탐색할지 선택 |
| Method body의 단계 | 프로그램의 순서·조건·반복에 따라 진행 |
| Primitive action 결과 | `Sample`로 확률적 다음 상태를 샘플링 |

단순한 상태 `s`만으로는 다음에 무엇을 수행할지 결정되지 않는다. 같은 상태에서도 어떤 method의 어느 위치를 수행 중인지, 상위 method에 어떤 후속 단계가 남았는지에 따라 선택의 가치가 달라진다. 따라서 UPOM의 통계는 stack·state·method 문맥에 연결된다.

Task node에서 아직 방문하지 않은 method를 먼저 탐색하고, 이후에는 다음 UCT 형태로 후보를 선택한다.

\[
 Q_{\sigma,s}(m)+C\sqrt{\frac{\log N_{\sigma,s}(\tau)}{N_{\sigma,s}(m)}}.
\]

Action 결과는 선택해서 원하는 결과로 만드는 것이 아니라 sampler에서 얻는다. Leaf에서는 성공·실패 또는 heuristic utility를 반환하고, method 선택의 기대 utility를 갱신한다. 현재 task의 선택은 상위 stack에 남은 후속 단계에도 영향을 줄 수 있어 그 문맥을 함께 본다. [Algorithms 5–6·Fig. 2, PDF 19–23쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=19).

**중요한 경계:** UPOM simulation 자체는 RAE의 일반적인 `Retry` 절차를 실행하지 않는다. 명시적으로 method body에 작성한 반복·복구 절차와, 실제 actor가 실패 후 수행하는 Retry를 구분해야 한다. 이미 실행 중인 상위 method 선택을 항상 처음부터 전면 재평가하는 절차도 아니다. [PDF 17쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=17), [PDF 22쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=22).

### 4.7. Anytime·progressive deepening과 cutoff의 의미

`Select`는 처음에 heuristic으로 현재 최선 후보를 준비하고, 점차 깊이를 늘리며 UPOM을 반복한다. 시간이 끝나거나 actor가 탐색을 중단하면 현재 후보를 반환한다. 후보가 하나뿐이면 그 후보를 바로 반환할 수도 있다. 이것이 online 실행에서 계산량을 제어하는 방식이다.

원문은 **pseudocode와 실제 실험의 깊이 계산이 다름**도 설명한다. Algorithm 6에서는 action과 refinement 모두 깊이를 줄이지만, 실험은 refinement step에서 깊이를 줄이고 cutoff에 도달하면 남은 평가를 heuristic으로 대체하는 혼합 방식을 사용했다. 따라서 “depth=5”라는 숫자만 맞춘 구현은 원문과 같은 lookahead를 수행한다고 보장할 수 없다.

깊이 cutoff는 하위 task뿐 아니라 상위 method에 남은 단계의 평가를 잘라낼 수 있다. 저자들도 이때 값이 실제 최적 utility에서 크게 벗어날 수 있음을 논의한다. Anytime는 필요할 때 후보를 반환한다는 의미이며, 임의의 짧은 시간 안에 성공 가능한 후보를 항상 찾는 보장은 아니다. [PDF 20쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=20), [깊이 전략 논의, PDF 23–24쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=23).

### 4.8. 두 utility: 효율과 성공은 다르다

논문은 실패 outcome의 값을 0으로 놓고 두 utility를 비교한다.

| Utility | 성공한 action의 값 | 연속 단계 결합 | 선호하는 성질 |
|---|---|---|---|
| Efficiency | `1/Cost(s,a,s′)` | `x ⊕ y = xy/(x+y)` | 성공하면서 비용이 작은 수행 |
| Success ratio | `1` | `x ⊕ y = xy` | 실패하지 않고 task를 완수할 가능성 |

Efficiency에서 두 비용 `c₁,c₂`를 결합하면 `1/(c₁+c₂)`가 된다. 기대 efficiency는 일반적으로 **기대 비용의 역수와 같지 않다**. 성공한 짧은 실행을 높이 평가하는 효율 기준과 성공확률을 직접 높이는 기준은 다른 선택을 만들 수 있다. [§5.1, PDF 17–19쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=17).

실험의 success ratio는 run에서 들어온 task 중 성공한 task의 비율이다. 예를 들어 10개 중 9개 성공이면 0.9다. 우리처럼 **필수 의무 10개를 전부 만족해야 한 episode가 성공**인 기준과는 다르다. 원문 지표가 우리 목표와 연결되려면 평가 정의를 다시 맞춰야 한다.

### 4.9. 외생 event와 관측의 처리

Event는 execution platform이 감지한 외생 변화다. RAE는 이를 대응할 task처럼 받아 새 stack을 만들 수 있다. 실험에는 날씨 변화·경로 잔해·비상 상황 등 사건과 무작위 root task 도착이 포함된다.

반면 UPOM은 rollout 중 실제 세계를 관측하거나 미래의 외생 사건을 샘플링하지 않는다. 사건은 실제 acting 층이 처리한다. 따라서 **사건 예측 없이 관측 후 대응하는 online planning의 선행 사례**다. [Event 정의, PDF 10쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=10), [simulation과 actor의 분리, PDF 17쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=17).

상태 표현은 `unknown` 값과 sensing action을 허용한다. 이를 “모든 상태를 항상 안다”로 단순화하면 부정확하다. 그러나 이 표현을 일반적인 belief distribution·Bayesian belief update를 사용하는 POMDP planner와 같다고 볼 수도 없다. Planning은 현재 관측을 추상 상태 하나로 옮겨 시작한다. [PDF 9–11쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=9).

### 4.10. 동시 실행과 시간 모델의 정확한 범위

RAE에는 여러 root stack이 함께 진행되는 **task 간 동시 실행**이 있다. 실험도 이 기능을 사용한다. 자원 상태 변수와 semaphore를 methods에서 관리해 충돌을 피한다.

그러나 이 판본의 RAE는 **단일 method body 안의 concurrent subtasks를 지정하는 기능을 포함하지 않는다**고 명시한다. 동시 실행 전체가 없다고 해도 틀리고, 임의 병렬 method·자동 동기화·temporal scheduling이 내장되어 있다고 해도 틀리다.

원문은 시간 및 temporal primitives를 모델에 도입하지 않았다고 밝힌다. 따라서 비용으로 시간을 셀 수 있다는 점, 실행 상태 `running/done/failed`가 있다는 점, 여러 task가 진행된다는 점만으로 TP-MCTS와 같은 duration·deadline·start/overall/end·dispatch 시각 탐색을 해결했다고 볼 수 없다. [§8.2, PDF 42쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=42), [§8.4, PDF 43쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=43).

### 4.11. 학습: methods를 발명하는 것이 아니라 선택을 돕는다

| 학습 구성 | 학습하는 것 | 사용 위치 |
|---|---|---|
| `Learnπ` | 현재 상태·task에서 좋은 method template | 계획 시간이 없을 때의 선택·초기 후보 |
| `Learnπi` | task 인자만으로 정해지지 않는 method 인자 값 | 로봇·기계·대상 등의 instance 구성 |
| `LearnH` | `(state, task, method)`의 예상 utility 구간 | 깊이 cutoff의 heuristic |

원문은 MLP로 method 분류, 인자 값 분류, utility 구간 분류를 수행한다. `LearnH`의 구간은 **utility 값의 구간**이며, TP-MCTS root-interval의 **실행 시각 구간**과 다르다.

학습 입력에서는 복잡한 refinement stack을 생략해 인코딩을 단순화한다. 인자별 독립 예측도 완화 가정이다. 따라서 학습은 긴 rollout을 줄이는 실용적인 guidance이지, 전체 실행 문맥을 손실 없이 표현하는 최적 policy라는 뜻은 아니다. Methods의 body·새로운 복구 절차 자체를 자동 생성하는 것은 향후 과제로 남는다. [§6, PDF 24–29쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=24), [§8.3, PDF 42쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=42).

### 4.12. 이론적 결과의 조건

저자들은 UPOM을 UCT의 탐색으로 대응시켜 rollout 수가 무한히 늘 때 좋은 method 선택으로 수렴하는 논의를 제시한다. 중요한 전제는 다음과 같다.

- **외생 사건이 없는 static domain**이다.
- 깊이 cutoff가 없고 충분히 탐색한다.
- 증명에서 상태·task·method·action 집합은 유한하고 생성되는 실행열도 유한하다.
- Appendix A는 additive utility의 대응을 먼저 보인 뒤 monotonic한 efficiency·success ratio로의 확장을 논의한다.

따라서 이 결과를 유한 시간·학습 heuristic·실행 중 외생 사건·동시 task 간 간섭이 있는 전체 시스템의 최적성·무실패 보장으로 옮기면 안 된다. 저자들도 외생 사건의 알려진 분포가 있으면 증명을 확장할 가능성을 언급하지만, 해당 증명은 수행하지 않았다고 적는다. [PDF 22–23쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=22), [Appendix A, PDF 53–57쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=53).

### 4.13. 실험과 결과

| 항목 | 원문 내용 |
|---|---|
| 도메인 | S&R, Explore, Fetch, Nav, Deliver의 다섯 simulated domain |
| 상황 | sensing, dead end, 협력, 동시 task, 외생 사건을 도메인별로 포함 |
| 반복 | 도메인당 무작위 문제 50개, 문제당 확률 결과를 고려한 run 50회 |
| 입력 도착 | 한두 root task가 무작위 시점에 도착하고 외생 사건도 발생 |
| 측정 | 실제 actor의 efficiency, 성공 task 비율, task당 Retry 횟수 |
| 비교 | Reactive RAE, 기존 RAEplan, UPOM, 학습 policy, 학습 heuristic을 쓰는 UPOM 등 |

즉 기본 sweep의 합계는 다섯 도메인에서 12,500 run이다. 실험에서는 실행과 계획 상태를 같게 두었고, 실제 로봇에서의 state abstraction 성능을 검증한 것은 아니다. [§7.1–7.2, PDF 29–32쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=29).

주요 결과는 다음과 같다.

- 적은 rollout부터 reactive actor보다 효율·Retry 횟수가 개선되고, 더 많은 rollout에서 성공 비율이 개선되는 경향을 보인다.
- UPOM은 비교 설정에서 RAEplan보다 두 배 이상 빠른 평균 계산시간을 보고한다. 비계층적 planner들과의 직접적인 공정 비교는 하지 않았다고 밝힌다.
- 학습 heuristic과 `d_max=5, n_ro=50`을 쓰는 설정은 `d_max=∞, n_ro=1000`보다 계산시간이 약 88% 적다고 보고한다. **학습뿐 아니라 깊이·rollout 수도 함께 다른 비교**임을 밝혀야 한다.
- Fetch·Deliver의 일부 결과에서는 동시 root task 간 간섭 때문에 planning 양을 늘려도 성능이 단조 증가하지 않는다. 단일 root task 실험을 추가해 이를 분석한다.

근거: [PDF 32–36쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=32), [UPOM 비교, PDF 36–37쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=36), [학습 효과, PDF 39–40쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=39).

**리뷰 판단.** 강점은 planner의 모의 utility만 보지 않고, 외생 사건·실패·Retry를 겪는 실제 actor의 성능을 함께 평가한 점이다. 동시에 목표 task의 일부 성공 비율, 효율, Retry 감소를 근무 전체 필수 제약의 완전 충족과 동일시하면 안 된다.

### 4.14. 한계와 우리에게 맡길 비교 역할

좋은 operational methods와 빠르고 신뢰할 수 있는 sampler가 필요하다. Library에 주어진 방법들이 모두 실패하는 상황에서 UPOM이 존재하지 않는 해결 절차를 만들어 주지는 않는다. 원문은 장기 자원 조합 최적화에는 temporal planning·scheduling 도구가 더 적절할 수 있다고 논의한다. [§8.4–8.5, PDF 43–44쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=43).

또한 실패한 method의 대안 선택, action retry loop, **진행 중 action의 조건부 중단과 전체 duration 재시작**은 서로 다르다. 원문에서 일반적인 abort precondition·cleanup duration·자원 반환·재시작 비용을 통합해 최적화한 모델을 확인한 것은 아니다.

**우리에게 맡길 비교 역할:** 사람이 준 중단·계속·복구 methods 중 어느 것을 선택할지 예측 탐색하는 전략이다. 비교에서는 methods에 제공한 정답 지식의 양, 자원 동기화, 시간 검사, retry loop를 공개해야 한다. 적절한 domain methods 없이 자동으로 만든 빈약한 절차가 실패한 결과를 원 논문 RAE+UPOM의 한계로 제시해서는 안 된다.

<a id="mrta"></a>

## 5. MRTA — 이종 로봇 작업 배정·스케줄링과 온라인 갱신

### 5.1. 풀려는 문제와 쓰이는 상황

배터리·작업 마감·협력 조건을 만족하며 서로 다른 능력의 로봇들에게 작업을 배정하고 실행 시점을 정한다. 장시간 임무 중 새 작업이 도착하거나 로봇에 고장·지연이 생기면 남은 계획을 수정한다.

### 5.2. 입력·출력

**입력:** 로봇의 능력·위치·배터리, 충전 위치, 작업 위치·고정 duration·deadline·협력 요구, 작업의 분할·인계 가능 유형, 실행 중 상태와 새 요청.

**출력:** 로봇별 작업 배정·순서·시작 시각을 포함한 schedule, 지연을 반영해 수정한 계획 또는 재계산한 계획.

### 5.3. 방법론

- MILP로 배정·충전·협력·시간 제약을 함께 정식화한다.
- 큰 문제는 휴리스틱으로 근사 계획을 만든다.
- 지연 시 대기시간과 동기화 시점을 조정하는 plan repair를 시도한다.
- 새 작업, 계획을 무효화하는 고장, 복구 실패 시 남은 작업을 재계획한다.

관련 원문: [문제 정의, PDF 3쪽 시작](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf#page=3) · [온라인 갱신 절은 PDF의 Mission Replanning and Execution 참조](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf).

### 5.4. 한계와 우리 문제에서의 비교 범위

시간·자원 제약과 실행 중 새 요청 대응을 함께 비교할 후보다. Task fragmentation·relay는 완료한 진행률을 버리는 재시작과 다르다. 진행 중 작업은 원칙적으로 중단·재배정하지 않으며, 협력 로봇 수가 부족해진 경우를 예외로 둔다. 일반적인 symbolic start/overall/end 확률 효과, 조건부 cleanup 후 전체 duration 재시작은 별도 연결이 필요하다.

### 5.5. 원본 코드와 현재 상태

저자 공개 저장소: [multirobot-use/mrta_heuristic_planner](https://github.com/multirobot-use/mrta_heuristic_planner). MATLAB 코드와 MILP·휴리스틱·계획 복구 구성을 안내한다. 원본 25개 파일을 [upstream/](../../../code/reference/05_MRTA/upstream/README.md)에 보존했고, commit `c69509e8d2370f55824519dda0a13252e1817415`와 Git blob·SHA-256을 [manifest](../../../code/reference/05_MRTA/upstream_manifest.json)에 기록했다.

[main.py](../../../code/reference/05_MRTA/main.py)에 원본 휴리스틱·지연 repair·선택적 v13 재계획 호출을 연결했다. 공통 `code/data` 아래 MRTA 전용 JSON을 사용하며, symbolic PDDL을 변환한 구현은 아니다. Bridge 단위 테스트 14개와 기존 회귀 테스트 18개를 통과했다. **Docker 실행 권한 요청이 거절되어 원본 알고리즘의 실제 실행은 미검증**이다. [사용법과 검증 범위](../../../code/reference/05_MRTA/README.md)를 참고한다. 원본 코드의 마감 위반 비용과 우리 실행 평가의 hard deadline을 구분한다.

<a id="pdts-ipdts"></a>

## 6. PDTS/IPDTS — 전역 임무와 임시 요청의 reactive planning

### 6.1. 풀려는 문제와 쓰이는 상황

이질적 능력을 가진 다수 로봇이 전역 임무를 수행하면서, 환경·작업 요구 변화, 로봇 고장, 갑작스러운 국소 임시 요청에도 빠르게 대응하도록 작업 배정과 수행 계획을 생성한다.

### 6.2. 입력·출력

**입력:** 로봇 유형·현재 상태, 관심 영역과 task별 능력·인원 요구, 전역 LTL 명세, 실행 중 관측한 변경과 국소 co-safe LTL 요청.

**출력:** 전역 임무와 임시 요청을 만족하도록 구성한 로봇 배정·수행 계획.

### 6.3. 방법론

- Planning Decision Tree(PDT)에 작업 진행과 배정 정보를 저장한다.
- PDTS가 전역 계획을 생성하고 변경 후 재탐색에도 사용된다.
- IPDTS가 전역 임무와 임시 요청의 관계를 다루는 탐색을 지원한다.
- 모든 로봇의 거대한 product automaton 대신 task progression 구조를 활용한다.

관련 원문: [문제 정의, PDF 4–6쪽 시작](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf#page=4) · [PDTS의 근시안적 선택 논의, PDF 15쪽](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf#page=15) · [Reactive 실험, PDF 19–20쪽 시작](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf#page=19).

### 6.4. 한계와 우리 문제에서의 비교 범위

기존 임무와 갑작스러운 요청을 함께 만족시키려는 문제 구성이 가깝다. 다만 LTL의 순서·반복 요구와 수치적인 deadline·durative start/overall/end 조건은 구분해야 한다. 일반적인 확률적 action outcome과 cleanup·처음부터 재시작을 통합했다고 확인한 것은 아니다. 완전성·실행 가능성 논의도 원문 모델의 가정 아래 해석한다.

### 6.5. 원본 코드와 현재 상태

원문은 MATLAB 2019 실험을 기술하지만, 이번 확인에서는 원본 공개 구현 저장소를 특정하지 못했다. 공개 코드가 없다고 단정하는 뜻은 아니다.

**논문 기반 Python 재구현:** [main.py](../../../code/reference/06_PDTS_IPDTS/main.py)에서 PDTS·IPDTS·유형별 Request_Response·단계/비용 가지치기·관측 후 재계획을 실행한다. 명시적 Büchi/NFA와 ATS 입력을 사용하며, 저자 원본 GitHub 코드의 이식으로 표기하지 않는다. MATLAB·Docker 없이 테스트 28개와 기능 시나리오 5개를 실행했다. [알고리즘 대응·실행 범위](../../../code/reference/06_PDTS_IPDTS/README.md), [검증 기록](../../../code/reference/06_PDTS_IPDTS/verification.json)을 참고한다. 범용 LTL 변환·저수준 충돌 회피·원문 실험 수치 재현·수치 deadline 및 primitive 중단 모델은 구현 범위 밖이다.

<a id="modular-printers"></a>

## 7. Modular Printers — 시간·자원 제약의 온라인 계획과 실행 중 재계획

### 7.1. 풀려는 문제와 쓰이는 상황

여러 인쇄 작업이 장비를 공유하며 실행되는 동안 새 작업이 계속 도착한다. 시간·자원 제약을 만족할 행동과 schedule을 충분히 빨리 생성하고, 장비 고장·종이 걸림이 발생하면 이미 움직이는 작업의 계획을 다시 구성해야 한다.

### 7.2. 입력·출력

**입력:** Symbolic precondition·deterministic effect·duration·자원 점유를 가진 장비 행동 모델, 도착한 인쇄 목표, 기존 계획의 시간·자원 약속, 실행 관측과 고장 상태.

**출력:** 새 목표를 달성할 행동열·시간 배치와 실행 중 작업의 수정된 계획.

### 7.3. 방법론

- Heuristic state-space planning과 partial-order scheduling을 결합한다.
- 시간 제약으로 기존 작업의 유연성을 유지하며 새 작업을 계획한다.
- 실행 중 고장에서는 재계획에 걸릴 시간을 고려해 미래 초기 상태를 예측한다.
- 움직이는 종이들을 새 목표로 재계획하고, 보존할 수 있는 작업을 다시 연결한다.

관련 원문: [온라인 환경, PDF 5–7쪽 시작](https://arxiv.org/pdf/1401.3875#page=5) · [행동·자원 표현, PDF 14–15쪽 시작](https://arxiv.org/pdf/1401.3875#page=14) · [In-flight replanning, PDF 37–40쪽 시작](https://arxiv.org/pdf/1401.3875#page=37).

### 7.4. 한계와 우리 문제에서의 비교 범위

실행 중에도 새 symbolic 목표가 도착하고, 탐색 속도가 실제 실행 성능에 영향을 주는 temporal online planning의 직접 비교 후보다. 정상 행동 효과는 결정적이다. 일반적인 확률적 결과의 정책 평가와 조건부 cleanup·전체 duration 재시작은 별도 모델링이 필요하다. 실행 중 종이의 경로 변경을 임의 primitive action의 중단·재시작과 동일시하지 않는다.

### 7.5. 원본 코드와 현재 상태

이번 확인에서는 원본 공개 구현 저장소를 특정하지 못했다. 공개 코드가 없다고 단정하는 뜻은 아니다.

**구현 보류:** 2026-10-27 재확인에서도 해당 논문의 GitHub 원본 구현을 특정하지 못했다. 사용자 요청에 따라 재구현하지 않고 논문·문서만 유지한다. [검색·출처 기록](../../../code/reference/reports/upstream_source_status.json)을 참고한다.

<a id="comparison"></a>

## 8. 일곱 방법을 같은 질문으로 비교

### 8.1. 무엇이 같고 무엇이 다른가

| 논문 | 목표 표현 | 탐색 공간 | 필요한 도메인 지식 | 핵심 근사·구조 |
|---|---|---|---|---|
| TP-MCTS | Goal literals와 temporal deadline | Snap action·outcome·STN 경로 | Primitive action model이 핵심 | PTRPG·압축된 root 시간 가치 |
| HOPS | 주문·작업의 symbolic goals | Single-outcome compiled classical problem | 계층별 symbolic domain과 대응 규칙 | 행동별 outcome 하나로 결정화 |
| OnPlan | Reward function | 이산 tree 또는 연속 action sequence 분포 | 능력·simulator·reward·plug point 구현 | 제한 horizon·sampling·strategy 표현 |
| RAE+UPOM | Task/event와 utility | Method choice·program 단계·action outcome | Operational methods가 필수 | 제한 rollout·깊이·method library·heuristic |
| MRTA | 작업 완료·deadline·배터리·협력 조건 | 로봇별 작업 배정·순서·시각과 schedule 갱신 | 작업·로봇 능력·분할·인계·협력 모델 | 대규모 문제의 휴리스틱 배정과 repair 후 필요 시 재계획 |
| PDTS/IPDTS | 전역 LTL 임무와 국소 co-safe LTL 요청 | PDT의 task progression·로봇 배정·PDTS/IPDTS 전개 | 로봇 유형·작업 요구·LTL 명세 | Task progression을 활용한 탐색; PDTS의 근시안적 선택 논의 참조 |
| Modular Printers | 도착한 인쇄 작업의 symbolic goals와 시간·자원 약속 | Symbolic 상태 공간·행동열·partial-order schedule | 장비 행동의 precondition·effect·duration·자원 모델 | Heuristic state-space search와 계산 후의 실행 상태 예측 |

위 표의 사실 근거는 각 논문의 앞 절에 연결한 원문이다. “같은 모델을 확인하지 못함”은 해당 원문 검토 범위의 판정이며, 해당 분야 전체에 기능이 없다는 부재 증명이 아니다.

### 8.2. 같은 요리 상황에 적용하면

다음은 차이를 설명하기 위한 **우리 사고실험**이다. 일곱 논문을 동일한 요리 benchmark에서 실행해 비교한 결과가 아니다.

상황은 요리와 청소를 근무 마감 전 완료해야 하고, 요리 중 긴급 서비스 요청이 들어온 경우다.

| 방법 | 적용해 볼 결정 | 추가로 필요하거나 주의할 것 |
|---|---|---|
| TP-MCTS | 요리와 청소의 시작·종료를 어떻게 배치할지, 남은 시간에 어떤 행동을 택할지 | 새 요청·abort·cleanup 의미는 원 모델에 추가해야 함 |
| HOPS | 새 요청과 현재 자원 상태에서 작업 배정과 행동열을 다시 만들기 | 원 FF 입력만으로 durative 중단과 dispatch 의미가 자동 생기지 않음 |
| OnPlan | 현재 상태에서 계속·중단·서비스 명령을 모의 실행해 다음 명령 선택 | 그 명령들의 시간·합법성·효과를 생성 모델에 정의해야 함 |
| RAE+UPOM | ‘요리 계속 후 서비스’와 ‘정리 후 중단→서비스→요리 재시작’ methods 중 선택 | Methods·cleanup·시간 검사를 명시하고 제공 지식량을 공개해야 함 |
| MRTA | 현재 작업의 시간·자원 약속을 반영해 긴급 서비스의 배정·순서를 갱신 | 원문의 task 분할·인계를 cleanup 후 처음부터 재시작하는 의미로 바꾸려면 별도 모델이 필요 |
| PDTS/IPDTS | 기존 임무를 유지하며 긴급 서비스를 국소 임시 요청으로 함께 처리 | 수치 deadline·확률적 결과·중단과 재시작을 도메인과 탐색에 연결해야 함 |
| Modular Printers | 계산이 끝날 때의 실행 상태를 예측하고 기존 작업과 긴급 요청의 행동열·시각을 다시 구성 | 정상 효과는 결정적이며 임의 행동의 cleanup·전체 재시작 의미는 별도 정의해야 함 |

사건이 도착한 뒤 “지금 무엇을 할까”를 판단하는 큰 목적은 겹친다. 그러나 어떤 모델을 입력받고 어떤 결정을 허용하는지가 다르므로, 방법 이름만 바꿔 같은 문제의 정답이라고 묶을 수 없다. 반대로 입력 언어가 다르다는 이유만으로 관련 없는 연구라고 제외할 수도 없다.

### 8.3. 우리 연구 질문에 대한 직접적인 결론

**이미 선행한 부분:** 확률적 행동 결과를 시뮬레이션하거나 결정화하면서, 실행 중 관측한 변화에 맞춰 online으로 다음 행동·행동열·method를 고르는 접근은 존재한다. HOPS·OnPlan·RAE의 근거가 구체적이다. 미래 외생 사건을 예측하지 않는다는 가정 자체도 이들 일부와 겹친다.

**시간·자원·진행 중 실행의 비교 범위:** TP-MCTS는 확률적 durative 행동과 dispatch 시각을, MRTA는 배터리·마감·협력 조건을 가진 배정과 갱신을, PDTS/IPDTS는 전역·임시 LTL 요청을, Modular Printers는 동시 실행 중의 symbolic planning·scheduling과 in-flight replanning을 비교할 근거로 제공한다. 각 방법을 동일한 문제 의미와 계산 예산에 적용했을 때의 차이를 검증해야 한다.

**우리가 검증할 부분:** 외생 사건으로 새 필수 의무가 생겼을 때 이미 실행 중인 행동들의 시간적 약속을 어떻게 갱신할지, 조건부 중단·cleanup·전체 재시작이 탐색 값과 실행 가능성에 어떤 영향을 주는지, 그 구조를 이용한 계산 개선이 단순 재계획보다 언제 이익인지다. 해결 방법을 특정 알고리즘으로 정하지 않은 상태에서 다음 세 질문을 실험한다.

1. 같은 시간 제약·사건 관측·계산 예산에서 다음 결정을 충분히 빨리 찾는가?
2. 계속 수행과 중단·재시작의 손실을 구분해 모든 필수 목표·제약을 더 자주 충족하는가?
3. 기존의 계획 재합성·반복 탐색·복구 method 선택·schedule 갱신·reactive task allocation과 비교해 어떤 방법이 언제 유리하거나 불리한지 설명할 수 있는가?

이 일곱 편을 검토한 결과만으로 전체 temporal·외생 사건·조건부 중단·재시작 문제의 최초성을 확정하지 않는다. 동시에 이 요소들을 서로 다른 논문에서 하나씩 찾았다는 사실을 합쳐 “전체 문제가 이미 풀렸다”고 결론 내리지도 않는다.

<a id="implementation-status"></a>

## 9. 현재 코드와 원 논문을 구분하기

| 폴더 | 현재 구현과 원문의 관계 | 리뷰·실험에서 지킬 표현 |
|---|---|---|
| `code/01_TP_MCTS` | 원 TP-MCTS의 compiler·MDP·STN·MCTS·실행 루프에 공통 PDDL 입력 진입점을 연결 | 원본 backend 사용과 입력 변환·실험 설정을 명시 |
| `code/02_HOPS` | FF 대신 공통 temporal 모델의 relaxed-plan guided best-first, Normal prior 대신 Dirichlet MAP 사용 | **HOPS에서 착안한 temporal adaptation** |
| `code/03_OnPlan` | 공통 temporal command의 UCT·chance successor·random rollout, 결정마다 새 tree | **OnPlan 이산 구체화에서 착안한 변형**. 전체 병행 framework·CEOLP 재현 아님 |
| `code/04_RAE_UPOM` | Finite method DSL과 method-choice UCT, 기본 PDDL에는 자동 method 사용 | **RAE+UPOM에서 착안한 변형**. 원문의 전체 언어·다중 root Agenda·학습 재현 아님 |
| `code/05_MRTA` | 저자 원본 25개 파일 보존·commit 고정. MATLAB/Octave 호출과 MRTA JSON·결과 검사 연결 | **Native bridge 구현, 실제 실행 미검증**. Docker 실행 권한 요청 거절. 공통 symbolic PDDL adapter는 아님 |
| `code/06_PDTS_IPDTS` | PDTS·IPDTS를 명시적 자동자·ATS 입력으로 Python 재구현. 테스트 28개·기능 시나리오 5개 실행 | **논문 기반 재구현**. 범용 LTL 변환·원본 실험 수치 재현·PDDL adapter는 아님 |
| `code/07_Modular_Printers` | PDF·README·metadata 확보. 공개 원본 저장소는 이번 확인에서 특정하지 못함 | **원본 GitHub 구현 미확인으로 보류**. 사용자 요청에 따라 재구현하지 않음 |

앞선 [125회 benchmark 보고서](../04_연구노트/20261027_benchmark.md)는 이 **로컬 구현들**의 입력 연결과 실제 경로를 검증한 기록이다. 특히 RAE 자동 method의 25회 실패는 원 논문의 적절한 domain methods를 제공한 실험과 같은 조건이 아니다. 그 수치를 논문 자체의 성능으로 사용하지 않는다. `00_changmin`은 별도로 모듈화한 TP-MCTS이며 별도 논문으로 세지 않는다.

원 논문과 우리 adaptation을 공정하게 비교하려면 동일 입력 bytes뿐 아니라 실행 시간 의미, 관측 범위, 목표 평가, method의 지식량, sampler 비용, 예산에 포함하는 초기화·탐색·실행 비용을 함께 기록해야 한다. 이 중 어떤 차이를 의도적으로 남겼는지도 공개한다.

05의 native MRTA 모델은 기존 PDDL과 달라 `code/compare_baselines.py`와 도메인별 benchmark runner에 연결하지 않았다. 06은 ATS·자동자 입력의 Python 재구현이며 기존 PDDL 비교 runner에는 연결하지 않았다. 07은 원본 GitHub 구현 미확인으로 보류했다. 공개 저장소를 특정하지 못했다는 것은 공개 코드가 없다는 증명이 아니다.

## 10. 원문을 다시 읽을 때 먼저 볼 부분

| 논문 | 문제·입출력 | 핵심 알고리즘 | 검증·한계에서 꼭 확인할 부분 |
|---|---|---|---|
| TP-MCTS | [§4, PDF 3쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=3) | [§5·Algorithm 1·PTRPG, PDF 4–6쪽 시작](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=4) | [실험·가정 해석, PDF 7쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=7), [미래 end precondition 실패·부록 B, PDF 10쪽](../../../code/01_TP_MCTS/TP_MCTS.pdf#page=10) |
| HOPS | [Definition 3.1, PDF 3쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=3) | [Event token·compilation·MAP, PDF 4–5쪽 시작](../../../code/02_HOPS/HOPS_2024.pdf#page=4) | [ARIAC 설정·FF·결과, PDF 6–8쪽 시작](../../../code/02_HOPS/HOPS_2024.pdf#page=6), [미정의 사건의 한계, PDF 8쪽](../../../code/02_HOPS/HOPS_2024.pdf#page=8) |
| OnPlan | [Framework specification, PDF 3–7쪽 시작](../../../code/03_OnPlan/OnPlan.pdf#page=3) | [UCT, PDF 11–14쪽 시작](../../../code/03_OnPlan/OnPlan.pdf#page=11), [CEOLP, PDF 19–23쪽 시작](../../../code/03_OnPlan/OnPlan.pdf#page=19) | [모델 밖 사건·목표 변경, PDF 17–20쪽 시작](../../../code/03_OnPlan/OnPlan.pdf#page=17), [연속 실험, PDF 23–27쪽 시작](../../../code/03_OnPlan/OnPlan.pdf#page=23) |
| RAE+UPOM | [Operational model·문제, PDF 9–13쪽 시작](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=9) | [RAE·UPOM·utility, PDF 13–24쪽 시작](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=13), [학습, PDF 24–29쪽 시작](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=24) | [실험, PDF 29–40쪽 시작](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=29), [동시성·시간·제한, PDF 41–44쪽 시작](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=41), [수렴 증명 조건, PDF 53쪽](../../../code/04_RAE_UPOM/RAE_UPOM.pdf#page=53) |
| MRTA | [문제 정의, PDF 3쪽 시작](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf#page=3) | [MILP·휴리스틱, 원문](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf) | [Mission Replanning and Execution 절의 repair·재계획·진행 중 작업 처리](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf) |
| PDTS/IPDTS | [문제 정의, PDF 4–6쪽 시작](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf#page=4) | [PDTS·IPDTS, 원문](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf) | [근시안적 선택 논의, PDF 15쪽](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf#page=15), [Reactive 실험, PDF 19–20쪽 시작](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf#page=19) |
| Modular Printers | [온라인 문제, PDF 5–7쪽 시작](https://arxiv.org/pdf/1401.3875#page=5) | [행동·자원 표현, PDF 14–15쪽 시작](https://arxiv.org/pdf/1401.3875#page=14) | [In-flight replanning, PDF 37–40쪽 시작](https://arxiv.org/pdf/1401.3875#page=37) |

## 11. 원문 출처와 검증 기록

| 논문 | 원문 출처·판본 확인 | 로컬 자료·기록 |
|---|---|---|
| TP-MCTS | [IJCAI 공식 기록](https://ijcai.org/proceedings/2025/941). 로컬은 부록을 포함한 15쪽 판본 | [TP_MCTS.pdf](../../../code/01_TP_MCTS/TP_MCTS.pdf) |
| HOPS | [출판사 기록](https://www.sciencedirect.com/science/article/pii/S0736584524000942), 9쪽 조판본 | [HOPS_2024.pdf](../../../code/02_HOPS/HOPS_2024.pdf) |
| OnPlan | [출판사 기록](https://link.springer.com/chapter/10.1007/978-3-319-28934-2_1), 30쪽 조판본 | [OnPlan.pdf](../../../code/03_OnPlan/OnPlan.pdf) |
| RAE+UPOM | [arXiv v3](https://arxiv.org/abs/2010.01909v3), 68쪽 원고 | [RAE_UPOM.pdf](../../../code/04_RAE_UPOM/RAE_UPOM.pdf) |
| MRTA | [저자 홈페이지 PDF](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf), 20쪽 공개본 | [출처·SHA-256·검증 metadata](../../../code/reference/05_MRTA/metadata.json) |
| PDTS/IPDTS | [저자 연구실 PDF](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf), 25쪽 OnlineFirst 판본 | [출처·SHA-256·검증 metadata](../../../code/reference/06_PDTS_IPDTS/metadata.json) |
| Modular Printers | [arXiv PDF](https://arxiv.org/pdf/1401.3875), 54쪽 저널 논문 | [출처·SHA-256·검증 metadata](../../../code/reference/07_Modular_Printers/metadata.json) |

모든 페이지 링크는 로컬 PDF의 페이지 번호를 사용한다. MRTA·PDTS/IPDTS·Modular Printers의 metadata에는 PDF header·EOF, PDFKit 열람, 전체 페이지 텍스트 추출, 첫 페이지 제목 확인과 파일 크기·SHA-256·판본·추가 날짜·출처를 기록했다. 이는 원 논문 benchmark 실행이나 알고리즘 재현의 검증은 아니다.
