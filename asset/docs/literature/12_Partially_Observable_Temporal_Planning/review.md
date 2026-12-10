<a id="review-overview"></a>

# 부분관측 환경의 시간 계획과 belief: 6편 문헌 리뷰

[PDF 목록](README.md) · [서지정보](#bibliography) · [한 줄 설명](#paper-one-liners) · [방법론 비교](#method-comparison) · [논문별 상세 리뷰](#paper-reviews) · [읽는 순서·검토 기록](#reading-and-evidence)

작성일: 2026-10-27. 형식 정리: 2026-10-27. 논문별 원문 확인 범위와 실험 재현 여부는 각 리뷰에 표시했다.

<a id="scope"></a>

## 1. 검토 범위와 핵심 판단

이 문헌 모음은 **현재 상태나 사건 발생을 완전히 알 수 없을 때, 관측에 따라 행동과 실행 시점을 어떻게 결정하는가**를 다룬다. 미래 도착 시각이 아직 정해지지 않은 것과, 이미 발생한 사건을 로봇이 모르는 것은 구분한다.

TraCE는 집합 belief와 관측 결과별 시간 계획을 결합하고, HILP는 확률적 belief·duration·비용·위험 제약을 정책 계산에 결합한다. POSTNU는 관측 제한 아래 시간 제약의 보장을, Dec-POSMDP는 local belief와 비동기 macro-action을, Garrett은 관측 뒤 온라인 task-and-motion 재계획을 다룬다.

검토 범위는 서로 다른 논문 여섯 편과 Dec-POSMDP 2015 보충 원고다. AIJ·AAAI의 공통 핵심과 별도 기여를 구분하고, IJRR 2017은 전체 원문 미확보로 확인 범위를 제한했다.

<a id="bibliography"></a>

## 2. 서지정보와 원문

| ID | 제목 | 저자 | 연도 | 학회·학술지 / 자료 유형 | 원문·확인 수준 |
|---|---|---|---|---|---|
| [PT01](#pt01) | Temporal Planning with Incomplete Knowledge and Perceptual Information | Yaniel Carreno; Yvan Petillot; Ronald P. A. Petrick | 2022 | AREA / EPTCS | [PDF 17쪽](Temporal_Planning_with_Incomplete_Knowledge_and_Perceptual_Information.pdf) · 본문 검토 |
| [PT02](#pt02) | Approximability and efficient algorithms for constrained fixed-horizon POMDPs with durative actions | Majid Khonji | 2023 | Artificial Intelligence | [PDF 24쪽](Approximability_and_Efficient_Algorithms_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf) · 본문 검토 |
| [PT03](#pt03) | Dynamic Controllability of Partially Observable Temporal Plans | Arthur Bit-Monnot; Paul H. Morris | 2020 | NASA Technical Memorandum | [PDF 34쪽](Dynamic_Controllability_of_Partially_Observable_Temporal_Plans.pdf) · 본문 검토 |
| [PT04](#pt04) | Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions | Majid Khonji; Duoaa Khalifa | 2023 | AAAI | [PDF 10쪽](Heuristic_Search_in_Dual_Space_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf) · 본문 검토 |
| [PT05](#pt05) | Decentralized control of multi-robot partially observable Markov decision processes using belief space macro-actions | Shayegan Omidshafiei; Ali–Akbar Agha–Mohammadi; Christopher Amato; Shih–Yuan Liu; Jonathan P. How; John Vian | 2017 | The International Journal of Robotics Research | PDF 미확보 · 출판사 본문 발췌·저자 설명 |
| [PT06](#pt06) | Online Replanning in Belief Space for Partially Observable Task and Motion Problems | Caelan Reed Garrett; Chris Paxton; Tomás Lozano-Pérez; Leslie Pack Kaelbling; Dieter Fox | 2020 | ICRA | [PDF 8쪽](Online_Replanning_in_Belief_Space_for_Partially_Observable_Task_and_Motion_Problems.pdf) · 본문 검토 |

DOI·공식 원문은 PT01 [10.4204/EPTCS.362.6](https://doi.org/10.4204/EPTCS.362.6), PT02 [10.1016/j.artint.2023.103968](https://doi.org/10.1016/j.artint.2023.103968), PT03 [NASA NTRS 20200003134](https://ntrs.nasa.gov/citations/20200003134)다. PT03은 이 모음에서 확인한 판본이 NASA 기술보고서이므로 학회·학술지 논문으로 표시하지 않았다.

추가 DOI는 PT04 [10.1609/aaai.v37i12.26743](https://doi.org/10.1609/aaai.v37i12.26743), PT05 [10.1177/0278364917692864](https://doi.org/10.1177/0278364917692864), PT06 [10.1109/ICRA40945.2020.9196681](https://doi.org/10.1109/ICRA40945.2020.9196681)이다.

앞서 제안한 네 편은 **PT01·PT04·PT05·PT06**이다. 기존 세 편 중 TraCE와 겹치므로 합치면 서로 다른 논문 여섯 편이 된다. PT05의 2017년 저널판은 기존 2015년 선행 원고와 구분한다. 아래 PT05에서 저널 본문 발췌와 2015년 보충 원고의 확인 범위를 명시했다.

PT02의 AIJ 본문은 사용자 제공 PDF로 확보했다. 두 출판물을 대조하니 **AIJ와 AAAI 모두 ILP·HILP·belief smoothing을 다룬다**. 서로 다른 출판물이 같은 핵심 알고리즘을 공유한다. AIJ가 명시한 preliminary version은 AAAI 2023이 아닌 **Khonji·Jasour·Williams의 IJCAI 2019 논문**이다. 확인 근거와 두 판본의 비교는 PT02 절에 기록했다.

<a id="paper-one-liners"></a>

### 2.1. 논문별 한 줄 설명

문제·어려움 → 접근 → 확인한 효과 → 읽을 통찰의 순서로 정리했다. 끝의 통찰은 원문 근거에 따른 이 리뷰의 해석이며, 실험 우위가 미확인인 경우 제안한 구조와 확인 범위를 설명한다.

1. [PT01](#pt01) — TraCE 논문은 현재 사실을 모르면 관측 결과마다 필요한 행동과 일정이 달라지는 문제를, 집합 belief의 sensing 분기와 OPTIC의 시간 계획을 결합해 밸브 실험의 임무 수행시간을 줄였으며, 관측의 가치는 얻은 정보가 이후 행동·자원·일정을 어떻게 바꾸는지와 함께 평가해야 한다는 통찰을 준다.

2. [PT02](#pt02) — Khonji의 AIJ 2023 논문은 부분관측·행동 지속시간·위험 제약이 정책 계산을 어렵게 하는 문제를, ILP·HILP와 복잡도·FPTAS 분석으로 다뤄 탐색 절감과 이론적 근사 기준을 제시했으며, 근사 알고리즘의 계산 보장은 전개한 history tree의 크기를 기준으로 해석해야 한다는 통찰을 준다.

3. [PT03](#pt03) — POSTNU 논문은 일부 외생 사건 시각을 관측할 수 없어 시간 제약의 보장 여부를 판단하기 어려운 문제를, 숨은 시각의 제약 변환과 일반화한 reduction으로 다뤄 sound·complete 판정 방법을 제시했으며, 같은 관측을 주는 상황에서 실행 결정이 일관되어야 한다는 조건이 시간적 보장의 핵심이라는 통찰을 준다.

4. [PT04](#pt04) — Khonji·Khalifa의 AAAI 2023 논문은 durative POMDP의 관측 이력을 모두 전개하면 정책 계산이 커지는 문제를, belief·duration 평가와 partial ILP 기반 HILP로 완화해 비교 실험의 전개 node와 계산시간을 줄였으며, 유망한 정책의 frontier를 효용·위험 bound로 골라 확장하는 것이 계산 절감의 핵심이라는 통찰을 준다.

5. [PT05](#pt05) — Dec-POSMDP 논문은 부분관측 다중 로봇의 작업 길이가 달라 동기화된 결정이 비효율적인 문제를, belief 기반 closed-loop macro-action과 semi-Markov 모델로 다뤄 비동기 분산 정책을 계산하는 틀을 제시했으며, 긴 작업을 추상화할 때 관측 feedback·성공확률·완료시간을 함께 상위 계획에 연결해야 한다는 통찰을 준다.

6. [PT06](#pt06) — Garrett 등의 논문은 관측 뒤 조작 계획을 매번 새로 만들면 계산을 낭비하고 기존 진행을 되돌릴 수 있는 문제를, belief 갱신·미실행 skeleton 재사용·stream 평가 지연으로 완화해 실험의 계획 효율을 높였으며, 계획 구조의 재사용이 계산 절감과 작업 진행 유지에 함께 기여할 수 있다는 통찰을 준다.

<a id="method-comparison"></a>

## 3. 방법론 비교

### 3.1. 문제·입력·출력과 중심 기여

| 논문별 리뷰 | 풀려는 문제 | 주요 입력 지식 | 한 번의 주요 출력 | 중심 기여 |
|---|---|---|---|---|
| [PT01 · TraCE, 2022](#pt01) | 불완전 지식에서 시간·수치 제약을 만족하는 작업 수행 | Unknown literal·물리/관측 행동·목표·시간 모델 | 관측 결과별 temporal plan tree | OPTIC 기반 temporal branch와 sensing 분기 결합 |
| [PT02 · AIJ HILP, 2023](#pt02) | 부분관측·duration·비용·위험 제약의 정책 계산 | POMDP·초기 belief·duration·horizon·제약 | 관측 이력별 행동 정책 | ILP·HILP, 복수 제약 정식화·복잡도·FPTAS 분석 |
| [PT03 · POSTNU, 2020](#pt03) | 일부 숨은 사건 시각 아래 시간 제약 보장 가능성 | Timepoint·contingent duration bound·관측 구분·requirement | Dynamic controllability 판정 | Hidden timepoint 제약 변환과 일반화한 reduction |
| [PT04 · AAAI HILP, 2023](#pt04) | Durative constrained POMDP 정책 탐색 | POMDP·belief·duration·비용/위험 한도 | 관측 이력별 행동 정책 | Partial ILP가 안내하는 history tree 확장 |
| [PT05 · Dec-POSMDP, 2017](#pt05) | 부분관측 다중 로봇의 비동기 협력 | Local observation·belief·macro-action·시간/전이/보상 모델 | 로봇별 macro-action 정책 | Closed-loop belief macro와 분산 상위 정책 연결; 전체 원문 미확보 |
| [PT06 · Garrett, 2020](#pt06) | 가려진 물체를 관측하고 조작하는 온라인 계획 | Hybrid belief·행동·관측·PDDLStream·goal belief | 현재 계획과 첫 실행 행동 | Determinization·미실행 구조 재사용·관측 후 재계획 |

### 3.2. 정보·시간 모델과 방법의 범위

| 논문 | 부분관측·belief | 시간·동시 실행 | 풀려는 문제와 출력 |
|---|---|---|---|
| PT01 TraCE | 숨은 명제, 가능한 세계 상태의 집합 | 알려진 제어 가능 duration, 시작·유지·종료 조건, TIL·수치 제약 | 관측 결과마다 행동·일정을 분기하는 temporal plan |
| PT02 AIJ 2023 | 확률적 posterior·safe belief·duration 평가용 smoothed belief | 고정·상태 의존·확률적 duration, history별 duration 제약과 복수 비용·위험 제약 | ILP·HILP 정책, 별도 FPTAS 이론 분석 |
| PT03 POSTNU | 일부 사건 시각이 숨겨짐; 관측상 구분되지 않는 시간 시나리오 | Contingent duration 구간과 timepoint 간 제약 | 모든 허용 시간 시나리오에서 제약을 보장할 실행 전략의 존재 판정 |
| PT04 HILP, AAAI 2023 | 확률적 posterior·safe belief·분기 평가용 smoothed belief | 행동별 duration과 누적 horizon; 일반 concurrent PDDL 스케줄링과 다름 | 관측 이력별 행동 선택을 담은 제약 정책 |
| PT05 Dec-POSMDP, IJRR 2017 | 로봇별 local belief, closed-loop macro-action | 가변 완료시간의 macro-action, 로봇 간 비동기 수행 | 협력 보상을 위한 분산 macro-action 정책 |
| PT06 Garrett, ICRA 2020 | 물체 pose의 particle belief, 나머지 일부 변수의 point estimate | 순차 행동 후 재계획; 일반 deadline·동시 durative 모델은 아님 | 현재 belief에서 수행할 관측·조작 계획과 그 첫 행동 |

| 논문 | 방법 | 계획·실행 연결과 비교 시 경계 |
|---|---|---|
| TraCE | OPTIC temporal branch 생성 + sensing 분기 확장 | 조건부 계획 사전 생성, 실행 실험에는 재계획도 포함 |
| AIJ 2023 | ILP·HILP·FPTAS | AAAI와 핵심 HILP를 공유; 일반 concurrent PDDL·매 결정 온라인 실행의 실증으로 해석하지 않음 |
| POSTNU | 숨은 시각 제약 변환 + labeled graph reduction | 관측 이력에 따른 동적 실행; 수행할 symbolic action 자체의 탐색과 다름 |
| HILP | History AND/OR tree + partial ILP가 안내하는 확장 | 정책 사전 계산과 실행 중 재탐색을 구분 |
| Dec-POSMDP | Belief-space controller와 macro model, MMCS·G-DICE 등 정책 탐색 | 실행 중 feedback·비동기 선택과 실행 중 새 정책 탐색을 구분 |
| Garrett | PDDLStream·self-loop determinization·미실행 계획 구조 재사용 | 한 행동 실행 → 관측·belief 갱신 → 온라인 재계획 |

### 3.3. 탐색 대상과 실행 결정

서지 항목은 여섯 편이고, 아래에서는 **다섯 연구 계열**로 비교한다. AIJ·AAAI의 HILP는 같은 계열로 묶는다. Dec-POSMDP의 2015 원고는 2017 저널판을 이해하기 위한 보충 자료다. 계열 수를 독립 구현·독립 알고리즘의 총수로 해석하지 않는다.

| 방법 계열 | 무엇을 탐색·계산하나? | 정보·시간을 계산에 넣는 위치 | 실행 시 무엇을 결정하나? |
|---|---|---|---|
| **TraCE** | 관측 결과별 temporal plan branch와 이를 연결한 contingent tree | 가능한 세계 집합의 sensing 분기, OPTIC의 상태 탐색·STN·LP 시간 추론 | 관측 결과에 대응하는 후속 행동과 일정. 계획 밖 실패에는 실행 프레임워크의 재계획도 사용 |
| **Durative POMDP / HILP** | Action-observation history tree에서 선택할 정책. Partial ILP의 해가 확장할 frontier를 안내 | Posterior·safe belief로 history 확률·효용·위험을 계산하고, smoothing으로 duration을 평가 | 현재 관측 이력에 대응하는 다음 행동. 매번 새 정책을 탐색하는 실행 루프는 별도 설계 필요 |
| **POSTNU** | 주어진 시간 네트워크의 dynamic controllability를 제약 전파·변환으로 판정 | 관측상 구분되지 않는 시간 시나리오와 hidden timepoint의 가능 시각 | 관측 이력만 이용하는 실행 시각 선택. 수행할 작업 자체의 합성은 다른 계층의 역할 |
| **Dec-POSMDP** | 하위 belief-space controller와 상위 분산 macro-action 정책. 저널 발췌에는 MMCS·G-DICE 포함 | 하위의 관측 feedback과 macro별 성공·보상·완료시간 모델을 상위 계산에 연결 | 로봇별로 서로 다른 시각에 다음 macro를 선택하고, macro 내부에서는 feedback 제어 |
| **Garrett / SS-Replan** | 현재 hybrid belief에서 비용 민감한 결정적 task-and-motion plan | Particle belief·관측 가능성·실패 복구 비용을 PDDLStream의 행동·stream·cost에 반영 | 첫 행동 실행 → 관측·belief 갱신 → 미실행 구조를 우선 재사용하며 새 계획 계산 |

세부 원문 근거는 [TraCE](#pt01), [AIJ HILP](#pt02), [POSTNU](#pt03), [AAAI HILP](#pt04), [Dec-POSMDP](#pt05), [Garrett](#pt06)에 있다. Dec-POSMDP 2017은 본문 전체 미확보 상태이므로 알고리즘 세부와 성능 보장은 확인 범위를 넘겨 서술하지 않는다.

### 3.4. 계산 비용과 절감 방식

| 방법 계열 | 계산이 커지는 원인 | 원문이 사용하는 계산 절감 방식 |
|---|---|---|
| TraCE | 관측 결과 조합과 각 분기의 temporal planning | OPTIC을 하위 solver로 재사용하고 관측 분기를 구성 |
| HILP | History 길이·행동·관측 분기로 커지는 tree와 ILP | 효용·위험 heuristic을 둔 partial ILP, 선택된 frontier 확장 |
| POSTNU | 관측되는/숨은 사건의 연결과 시간 제약 상호작용 | Hidden group 제약 변환과 일반화한 labeled graph reduction |
| Dec-POSMDP | 연속 상태·관측과 여러 로봇의 비동기 조합 | Closed-loop macro 추상화와 상위 정책 표현·탐색 |
| Garrett | 행동열, 물체 선택과 연속 pose·grasp·motion 계산 | 미실행 skeleton·상수 재사용, 일부 비싼 stream 평가 지연 |

이는 비용을 비교할 항목이지, 이 문헌들의 계산시간을 같은 benchmark에서 측정한 결과가 아니다. **Anytime 정책 탐색, 사전 정책 조회, 로봇의 feedback 제어는 서로 다른 계산**이므로 다음 행동을 정하는 데 쓴 시간을 같은 정의로 측정해야 한다.

<a id="paper-reviews"></a>

## 4. 논문별 상세 리뷰

전체 비교에 이어 여섯 편의 상세 리뷰를 같은 항목 순서로 수록한다.

<a id="pt01"></a>

<a id="paper-pt01"></a>

### PT01 · Temporal Planning with Incomplete Knowledge and Perceptual Information

[전체 비교](#review-overview) · [로컬 PDF, 17쪽](Temporal_Planning_with_Incomplete_Knowledge_and_Perceptual_Information.pdf) · [arXiv](https://arxiv.org/abs/2207.09709)

**서지정보:** Yaniel Carreno; Yvan Petillot; Ronald P. A. Petrick (2022). *AREA / EPTCS*.

리뷰일: 2026-10-27. 페이지는 저장 PDF 기준이다. 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** TraCE 논문은 현재 사실을 모르면 관측 결과마다 필요한 행동과 일정이 달라지는 문제를, 집합 belief의 sensing 분기와 OPTIC의 시간 계획을 결합해 밸브 실험의 임무 수행시간을 줄였으며, 관측의 가치는 얻은 정보가 이후 행동·자원·일정을 어떻게 바꾸는지와 함께 평가해야 한다는 통찰을 준다.

불완전 지식과 sensing 결과에 따른 행동·일정 분기를 함께 계산하는 temporal contingent planner다. 집합 belief와 시간 제약을 결합한다.

#### 풀려는 문제와 사용 상황

일부 명제의 참·거짓을 모르는 상태에서, 지속시간을 가진 물리 행동과 관측 행동을 선택해 목표를 달성하는 문제다. 관측 결과마다 이후 행동이 달라질 수 있고, 각 분기에서 시간·자원 제약을 만족해야 한다. 예를 들어 밸브를 확인한 뒤, 열려 있으면 잠그고 이미 닫혀 있으면 다른 작업으로 진행한다.

이는 **부분관측을 포함한 temporal task planning**이다. 이미 정해진 행동들의 시간만 조정하는 문제에 머물지 않는다.

#### 입력과 출력

**입력**

- Boolean·numeric fluent로 기술한 세계, 초기 불완전 지식, 목표.
- 지속시간과 시작·유지·종료 조건·효과를 가진 물리 행동 및 sensing action.
- `:unknown-literals`, `:knowledge-updates`, 관측 행동별 가능한 결과.
- 알려진 시각에 발생하는 timed initial literal(TIL)과 시간·수치 제약.

**출력**

관측 결과에 따라 분기하는 **time-knowledge-aware transition tree**다. 분기에는 수행할 행동과 실행 시간이 포함된다. 모든 경우에 같은 일정을 실행하는 단일 행동열과 다르다.

#### 방법과 기여

논문 §4, Algorithms 1–3은 다음 과정을 제시한다.

1. OPTIC을 이용해 한 temporal plan과 그 상태·시간 이력을 얻는다.
2. 그 계획의 sensing node와 아직 처리하지 않은 관측 결과를 수집한다.
3. 다른 관측 결과를 반영한 초기 상태와 분기 시작 시각으로 temporal planning을 다시 호출한다.
4. 생성한 분기를 연결하고, 남은 관측 결과를 확장한다.

따라서 TraCE는 **OPTIC의 temporal planning을 하위 계산으로 사용하는 contingent planner**다. 시간 처리는 STN·LP 기반 스케줄링과 연결된다. 논문은 내부 OPTIC 탐색을 새로운 MCTS로 바꾸는 방법을 제안하지 않는다.

#### 관측·시간과 온라인 결정

논문 §3, Definition 3–5에서 belief는 확률분포가 아닌 가능한 세계 상태들의 집합으로 정의된다.

\[
B=\{s_1,\ldots,s_k\}.
\]

명제 \(p\)를 확인하면 결과에 따라 다음 집합으로 나뉜다.

\[
B^+=\{s\in B\mid s\models p\},\qquad
B^-=\{s\in B\mid s\models\neg p\}.
\]

두 결과에 확률을 붙여 기대값을 계산하는 방식은 아니다. 또한 이 정의가 구현에서 항상 모든 세계 상태를 명시적으로 열거한다는 뜻은 아니다. 구현은 PDDL의 unknown literal·knowledge update 표현과 계획 분기 생성으로 연결된다.

#### 실험과 검증 범위

§3.1, Definition 6에 따르면 물리 행동은 결정론적이고, 물리·관측 행동의 지속시간은 알려져 있으며 제어 가능하다. 불확실성은 단조롭게 감소한다. 즉, 한 번 알아낸 속성이 다시 unknown이 되는 상황은 이 정식화의 가정 밖이다. TIL도 알려진 시각의 사건이다.

§5–6은 PO-PRP와의 비교, 시간·수치 제약이 있는 로봇 도메인, BlueROV2의 밸브 조작 실행을 평가한다. 큰 관측 분기에서는 계획 시간 증가와 timeout이 나타난다. 로봇 실험은 OPTIC과 비교하고, 밸브 상태·위치 관련 강제 실패를 포함한다.

**‘오프라인 조건부 계획 생성’이라는 설명을 ‘실행 중 재계획을 전혀 하지 않는다’로 읽으면 안 된다.** §5 Experiment 3은 두 planner를 연결한 실행 프레임워크가 mission 중 재계획을 지원한다고 명시한다. 핵심 알고리즘이 분기를 미리 구성하는 것과, 실험 시스템이 실행 실패 후 재계획할 수 있다는 것은 함께 성립한다.

#### 한계와 확인 범위

물리 행동은 결정론적이고 지속시간은 알려져 있으며 제어 가능하다. 불확실성은 단조롭게 감소하며 알려진 사실이 다시 unknown이 되는 상황은 가정 밖이다. 관측 분기가 많아지면 계획 생성시간이 증가하고 timeout이 발생한다.

#### 원문 확인 위치

| 로컬 PDF 쪽 | 내용 |
|---|---|
| 3–5 | 시간 계획, 집합 belief, sensing 분기, 결정론·지속시간·단조 지식 가정 |
| 6–10 | 계획 트리, Algorithms 1–3, OPTIC·STN·LP 연결 |
| 10–12 | 실험 설정, 실행 프레임워크의 재계획, 결과와 한계 |

<a id="pt02"></a>

<a id="paper-pt02"></a>

### PT02 · Approximability and efficient algorithms for constrained fixed-horizon POMDPs with durative actions

[전체 비교](#review-overview) · [로컬 출판사 PDF, 24쪽](Approximability_and_Efficient_Algorithms_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf) · [DOI](https://doi.org/10.1016/j.artint.2023.103968)

**서지정보:** Majid Khonji (2023). *Artificial Intelligence*.

리뷰일: 2026-10-27. 페이지는 저장 PDF 기준이다. 실험 코드는 재실행하지 않았다.

**확인 수준:** 2026-10-27 사용자 제공 PDF의 표지·모델·belief 계산·알고리즘·이론·실험 관련 절을 확인했다. 이전 HTTP 403 수집 실패는 과거 기록이며, 현재는 원문 확보 상태다.

#### 핵심 판단

**한 줄 설명:** Khonji의 AIJ 2023 논문은 부분관측·행동 지속시간·위험 제약이 정책 계산을 어렵게 하는 문제를, ILP·HILP와 복잡도·FPTAS 분석으로 다뤄 탐색 절감과 이론적 근사 기준을 제시했으며, 근사 알고리즘의 계산 보장은 전개한 history tree의 크기를 기준으로 해석해야 한다는 통찰을 준다.

확률적 belief·duration·비용·위험 제약을 정책 계산에 결합한다. AAAI 2023과 핵심 HILP를 공유하고, 추가 이론 분석을 포함한다.

#### 풀려는 문제와 사용 상황

부분관측 환경에서 행동에 걸리는 시간을 모델링하면서, 기대 효용을 최적화하고 기대 비용 또는 실패 위험의 제한을 만족하는 정책을 계산한다. Durative POMDP와 constrained/chance-constrained 확장을 통합하고, 계산 방법과 복잡도·근사 가능성을 분석한다.

#### 입력과 출력

**입력**

- 유한 상태·행동·관측 집합, 전이 확률 \(T\), 관측 확률 \(O\), 효용 \(U\), 초기 확률분포 \(b_0\), horizon \(h\).
- 고정 action별, 상태 의존, 확률적 duration 모델과 history별 duration 판정 함수 \(\tau(q)\)·threshold \(\varsigma\).
- 기대 비용 함수·상한 또는 위험 상태 집합·허용 위험도. §2.3·§3.2는 복수 기대 비용·위험 제약도 정식화한다.

**출력**

관측 이력 \(q\)에서 행동을 고르는 정책이다. 기본 ILP는 history별 행동 선택을 binary variable로 표현한다. §3.1.1에는 기대 비용 제약 문제에서 LP relaxation으로 stochastic policy를 구성하는 설명도 있다. 이를 모든 chance-constrained 설정에서의 동일한 보장으로 확대하지 않는다.

#### 방법과 기여

- **ILP:** history별 행동 선택, 관측 후 정책의 연결, 비용·위험 제약을 정식화한다. `Preprocess`·`Expand`가 belief와 효용·위험·duration 계수를 계산한다.
- **HILP:** PDF 12–14쪽 §4·Algorithm 3. Partial ILP에 frontier의 효용 upper bound·위험 lower bound를 넣고, 그 해가 선택한 frontier를 확장한다. **HILP는 AAAI에만 있는 명칭이 아니라 AIJ에도 그대로 있다.**
- **이론:** §5는 짧은 horizon에서도 결정론적 정책의 제약 문제가 NP-hard임을 보이고, reward rounding·동적 계획법 기반 FPTAS를 제시한다.

Theorem 5.6의 실행시간은 \(O(n^3/\epsilon)\)이며 \(n\)은 전개한 AND/OR graph의 node 수다. 이 graph가 원래 POMDP의 history 길이에 따라 커질 수 있다는 점을 제외하고 ‘원래 모든 POMDP를 다항시간에 해결’한다고 말하면 안 된다. 복수 제약 정식화가 있다는 사실만으로 단일 위험 예산의 FPTAS 정리를 임의의 복수 제약 전체에 적용하지도 않는다.

##### AAAI 2023과 실제로 확인한 관계

| 비교 | AIJ 2023 | AAAI 2023 |
|---|---|---|
| 저자 | Majid Khonji 단독 | Majid Khonji, Duoaa Khalifa |
| 제공 PDF | 출판사판 24쪽 | AAAI판 10쪽 |
| 공통 핵심 | Durative constrained POMDP, ILP·HILP, posterior·safe belief·smoothing | 같은 핵심 구성 확인 |
| 추가로 확인한 내용 | §5의 NP-hardness·FPTAS, §2.3·§3.2의 복수 제약 정식화 | 본문 중심은 모델·ILP·HILP·실험; 같은 FPTAS 절은 없음 |
| 원문이 명시한 선행판 | PDF 1쪽 각주가 참고문헌 [1]을 preliminary version으로 지목 | AIJ가 AAAI를 선행판으로 지목한 근거는 확인되지 않음 |

AIJ 참고문헌 [1]은 **Majid Khonji, Ashkan Jasour, Brian Williams, “Approximability of Constant-horizon Constrained POMDP,” IJCAI 2019**다. AIJ의 1쪽 각주와 23쪽 참고문헌으로 확인했다. 그러므로 공통 HILP가 있다는 사실과 ‘AIJ는 AAAI 2023의 확장판’이라는 출판 관계 주장은 구분한다.

AAAI 본 파일과 `_Linked_Copy.pdf` 링크 사본은 SHA-256이 같다. 새 논문이나 새 판본으로 추가 집계하지 않는다. 파일명 변경 전후 대응은 `metadata.json`에 기록했다.

#### 관측·시간과 온라인 결정

PDF 8–9쪽 Eq. (18)–(19)는 전이로 prior를 예측한 뒤 관측 likelihood로 posterior를 갱신한다. PDF 9–10쪽 Eq. (20) 이후는 위험 상태를 거치지 않은 경우를 조건으로 하는 safe belief와 execution risk를 다룬다.

PDF 11쪽 §3.1.3은 가정한 action-observation history 전체에 조건화한 smoothed belief \(P(s_i\mid q)\)로 과거 단계의 상태별 duration을 평가한다. 이는 **계획 중 가능한 분기의 평가**이며 실제 실행에서 미래 관측을 미리 안다는 뜻은 아니다. 이 구성은 AAAI에서도 확인되는 핵심이다.

§2.2는 다음 네 duration constraint를 구분한다.

1. 고정 duration의 누적시간에 따른 horizon 종료.
2. 상태 의존 duration의 조건부 기대 누적시간에 따른 종료.
3. duration parameter의 확률적 변동을 반영한 percentile-risk 기준.
4. 상태 의존 누적시간의 chance constraint.

특히 PDF 5쪽 fixed-duration·expected-duration 정의는 policy leaf의 누적시간이 \(h\) **이상**이 되도록 한다. 이를 ‘모든 작업을 각 deadline 이전에 끝내는 문제’로 바꾸어 요약하지 않는다. §2.3의 복수 제약과 각 관측 history에서의 duration 제약도 별도로 고려한다.

또한 §2.2의 chance-duration 식은 누적시간이 \(h\)보다 작을 확률을 쓰는 반면, PDF 11쪽 §3.1.4의 augmented-state 설명은 \(g>h\)를 위험 상태로 둔다. 따라서 실제 구현에서는 이 두 부등식의 의미와 방향을 그대로 같다고 가정하지 말고 대조해야 한다. 이 리뷰에서는 해당 차이를 임의로 정정하거나 하나의 deadline 의미로 통합하지 않았다.

#### 실험과 검증 범위

§6은 Python 3·Gurobi를 사용해 ILP·HILP를 평가한다. RAO* 비교와 durative 실험의 설정을 구분하며, grid 크기뿐 아니라 horizon·관측·행동 분기가 계산량을 결정한다.

**FPTAS는 HILP의 실험 성능과 구분해야 한다.** PDF 17쪽은 초기 FPTAS 구현의 실행시간 성능이 좋지 않아 실험 결과에서 제외했다고 밝힌다. 따라서 FPTAS의 이론적 근사 보장을 실제 온라인 실행속도 우위의 증거로 인용하지 않는다.

정책은 관측 이력에서 다음 행동 하나를 선택하는 형태다. 진행 중인 여러 행동의 start/end/overall condition을 관리하는 일반 PDDL concurrency 모델이나, 새 외생 요청 때마다 제한 시간 안에 계획을 다시 계산하는 실행 시스템을 여기서 실증했다고 확인한 것은 아니다. 이 기능들은 별도 상태·행동·관측 모델로 표현할 수 있는지 검토해야 한다.

#### 한계와 확인 범위

FPTAS의 다항시간 기준은 전개한 AND/OR graph의 node 수이며 원래 POMDP의 history 길이에 따라 그 graph가 커질 수 있다. FPTAS의 초기 구현은 실행시간 성능 문제로 실험에서 제외됐다. Duration의 정의별 종료 조건과 복수 제약 정식화의 적용 범위도 구분해야 한다.

#### 원문 확인 위치

| 로컬 PDF 쪽 | 내용 |
|---|---|
| 1, 23 | 제목·단독 저자·학술지·DOI, preliminary version과 참고문헌 [1] |
| 3–6 | POMDP·정책·duration·horizon·복수 제약 |
| 8–12 | Preprocess·Expand, posterior·safe belief·smoothing·시간 상태 확장 |
| 12–14 | HILP와 partial ILP |
| 14–17 | NP-hardness, FPTAS·실행시간 기준·실험 미포함 설명 |
| 18–21 | ILP·HILP 실험과 결론 |

<a id="pt03"></a>

<a id="paper-pt03"></a>

### PT03 · Dynamic Controllability of Partially Observable Temporal Plans

[전체 비교](#review-overview) · [로컬 PDF, 34쪽](Dynamic_Controllability_of_Partially_Observable_Temporal_Plans.pdf) · [NASA 공식 서지](https://ntrs.nasa.gov/citations/20200003134) · [공식 PDF](https://ntrs.nasa.gov/api/citations/20200003134/downloads/20200003134.pdf)

**서지정보:** Arthur Bit-Monnot; Paul H. Morris (2020). *NASA Technical Memorandum*.

리뷰일: 2026-10-27. 페이지는 저장 PDF 기준이다. 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** POSTNU 논문은 일부 외생 사건 시각을 관측할 수 없어 시간 제약의 보장 여부를 판단하기 어려운 문제를, 숨은 시각의 제약 변환과 일반화한 reduction으로 다뤄 sound·complete 판정 방법을 제시했으며, 같은 관측을 주는 상황에서 실행 결정이 일관되어야 한다는 조건이 시간적 보장의 핵심이라는 통찰을 준다.

관측할 수 없는 일부 사건 시각이 있어도 시간 제약을 만족하는 실행 전략의 존재를 판단한다. 행동 합성과 시간 네트워크의 실행 가능성 판정을 구분해 읽는다.

#### 풀려는 문제와 사용 상황

외생 사건의 발생 시각을 완전히 알 수 없을 때, **실제로 얻은 관측만 이용하면서 모든 허용된 시간 시나리오에서 주어진 시간 제약을 만족할 실행 전략이 존재하는가**를 판단한다. 형식은 Partially Observable Simple Temporal Network with Uncertainty, POSTNU이다.

#### 입력과 출력

**입력**

- 에이전트가 실행 시각을 정하는 executable timepoint.
- 자연이 구간 안에서 발생 시각을 결정하는 contingent timepoint와 duration bound.
- 관측 가능한 contingent endpoint와 관측 불가능한 hidden endpoint의 구분.
- 사건·실행 시점 사이의 하한·상한 requirement constraint.

개별 contingent link의 duration은 주어진 구간 안에서 독립적으로 변할 수 있다. 숨은 사건을 거쳐 연결되는 합성 구간은 공통 link를 공유하면 상관관계가 생길 수 있어, 독립인 일반 STNU link로 무조건 치환할 수 없다.

**출력**

Dynamic controllability 여부다. ‘예’는 관측 이력에만 의존하는 실행 전략으로 모든 허용된 duration 조합에서 requirement를 만족할 수 있다는 의미다. 이 논문은 그 판정을 위한 sound·complete 방법과 실행 가능한 시간 네트워크를 뒷받침하는 제약 처리를 제시한다. 일반 PDDL의 precondition/effect에서 새 작업·행동열을 만드는 출력으로 해석하지 않는다.

#### 방법과 기여

§3은 접근을 두 부분으로 설명한다.

1. 관측된 endpoint가 hidden timepoint의 가능한 시각을 어떻게 제한하는지 계산하고, 각 macro-projection 안의 숨은 시간 변동을 strong controllability 문제로 처리한다.
2. 그 결과를 관측에 의존하는 label과 일반화된 reduction rule로 표현해 STNU와 유사한 dynamic controllability 분석에 연결한다.

예를 들어 \(X\rightarrow E\rightarrow Y\)에서 \(E\)가 hidden이고 \(Y\)만 관측된다면, \(Y\)의 시각을 알게 되어도 \(XE\)와 \(EY\) 각각의 실제 duration을 바로 아는 것은 아니다. 다만 합과 구간 bound로 \(E\)의 가능한 발생 시각을 좁힐 수 있다.

#### 관측·시간과 온라인 결정

확률적 세계 상태 belief \(b(s)\)를 Bayesian filtering하는 방식은 아니다. 각 contingent duration을 고르면 하나의 **micro-projection**이 정해지고, 같은 관측을 주는 경우들을 **macro-projection**으로 묶어 고려한다. 전략은 관측상 구분할 수 없는 상황에서 서로 다른 실행 결정을 내려서는 안 된다.

따라서 상태 확률분포가 없더라도, ‘현재 관측과 일치하는 여러 시간적 가능성’을 다루는 명확한 부분관측 문제다. 이를 단순히 ‘belief가 없으니 PO와 무관함’으로 배제하면 잘못이다.

#### 실험과 검증 범위

이 리뷰에서 확인한 핵심은 POSTNU의 정의와 sound·complete 판정 방법의 이론 분석이다. 원문 위치는 아래 표에 정리했다. 이 문서에서는 실행시간 실험이나 재현 결과를 추가하지 않았다.

#### 한계와 확인 범위

입력은 이미 주어진 시간 네트워크이고 보장 대상은 그 네트워크의 requirement다. 관측 이력만으로 실행 시각을 결정할 수 있는지 판정하며 일반 symbolic action의 생성·선택을 수행하는 planner와 역할이 다르다.

#### 원문 확인 위치

| 로컬 PDF 쪽 | 내용 |
|---|---|
| 5–6 | STN·STNU·POSTNU, 관측 가능한/불가능한 사건 |
| 7–9 | projection, 관측 이력, viable·dynamic strategy 정의 |
| 9–10 | hidden group과 접근의 두 부분 |
| 29–32 | reduction의 완전성 분석과 결론 |

<a id="pt04"></a>

<a id="paper-pt04"></a>

### PT04 · Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions

[전체 비교](#review-overview) · [로컬 PDF, 10쪽](Heuristic_Search_in_Dual_Space_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf) · [공식 논문·DOI](https://ojs.aaai.org/index.php/AAAI/article/view/26743)

**서지정보:** Majid Khonji; Duoaa Khalifa (2023). *AAAI*.

리뷰일: 2026-10-27. 페이지는 저장 PDF 기준이다. 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** Khonji·Khalifa의 AAAI 2023 논문은 durative POMDP의 관측 이력을 모두 전개하면 정책 계산이 커지는 문제를, belief·duration 평가와 partial ILP 기반 HILP로 완화해 비교 실험의 전개 node와 계산시간을 줄였으며, 유망한 정책의 frontier를 효용·위험 bound로 골라 확장하는 것이 계산 절감의 핵심이라는 통찰을 준다.

History별 belief와 duration을 계산하고 partial ILP로 정책 탐색을 안내하는 HILP 논문이다. AIJ와 같은 핵심 방법 계열로 비교한다.

#### 풀려는 문제와 사용 상황

실제 상태를 완전히 관측하지 못하고 행동마다 시간이 다르게 걸리는 환경에서, 기대 효용을 최대화하면서 비용 또는 실패 위험의 제한을 만족하는 정책을 찾는다. 표준 POMDP의 단계 수만으로 horizon을 세는 대신 행동 duration을 반영하고, C-POMDP의 기대 비용과 CC-POMDP의 위험 한도를 구분한다.

#### 입력과 출력

**입력**

- 유한 상태·행동·관측 집합과 전이 확률 \(T\), 관측 확률 \(O\), 초기 belief \(b_0\), 효용.
- 상태·행동에 따른 duration 모델, 계획 horizon \(h\), 모델별 시간 관련 위험 parameter.
- 비용 함수와 기대 비용 한도, 또는 위험 상태 집합과 execution-risk 한도.
- 탐색·ILP 계산 설정. 복수 제약으로의 확장 설명과 논문의 단일 제약 전개를 구분한다.

**출력**

관측 이력 \(q\)마다 다음 행동을 정하는 정책 \(\pi(q)\)다. 기본 ILP는 행동 선택을 binary variable로 표현한다. 이때 **deterministic policy는 관측 이력별 선택이 하나라는 뜻**이며, 상태 전이나 관측 결과까지 결정론적이라는 뜻은 아니다.

#### 방법과 기여

1. Action-observation history를 AND/OR tree로 전개한다.
2. 각 history의 도달 확률, 효용·비용·위험 계수, duration 관련 값을 belief로 계산한다.
3. 행동 선택과 분기 간 정책 일관성, 비용·위험 제한을 ILP로 표현한다.
4. HILP는 전체 tree를 먼저 만들기보다, 낙관적인 효용과 위험 관련 bound를 둔 partial ILP를 푼다.
5. 그 해가 필요로 하는 frontier를 확장해 정책을 개선한다.

구현·실험에는 Python과 Gurobi를 사용한다. 큰 상태 수뿐 아니라 horizon과 관측 분기 수가 history tree 및 ILP 크기를 결정한다.

#### 관측·시간과 온라인 결정

PDF 5쪽 Eq. (9)–(10)은 전이로 prior를 예측하고 관측 likelihood로 posterior를 갱신한다. 표준 표기로는 다음과 같다.

\[
b'(s')=
\frac{O(o\mid s',a)\sum_s T(s'\mid s,a)b(s)}
{\sum_{\hat s}O(o\mid\hat s,a)\sum_s T(\hat s\mid s,a)b(s)}.
\]

위험 제약에서는 위험 상태를 거치지 않은 경우를 조건으로 하는 **safe belief**도 사용한다. 일반 posterior와 safe belief를 같은 값으로 취급하지 않는다.

PDF 6쪽은 가정한 action-observation branch 전체에 조건화한 **smoothed belief**로 과거 단계의 숨은 상태와 그 상태에 따른 duration을 평가한다. 탐색 중 가능한 분기를 평가하는 계산이다. 실제 실행에서 미래 관측을 미리 안다는 뜻은 아니다.

Duration은 고정 action별 duration, 분포를 둔 duration과 percentile-risk 기준, 상태 의존 누적시간의 chance constraint 등으로 나누어 정의한다. 각 경우의 \(\tau\)와 종료 조건을 하나의 단순 평균시간 합으로 통일하면 안 된다.

#### 실험과 검증 범위

PDF 3쪽 fixed-duration 설명은 정책 leaf의 누적 시간이 horizon \(h\) **이상**이 되도록 하는 정의를 제시한다. 이를 ‘모든 목표를 \(h\) 이전에 완료한다’로 요약하면 반대 의미가 된다. 다른 duration 변형의 식도 각각 확인해야 한다.

실험은 grid 문제에서 HILP와 전체 ILP를 비교하고, RAO* 비교는 unit-duration 설정으로 구분한다. 이 결과를 일반 concurrent PDDL의 deadline 만족 실험으로 바꾸어 해석하지 않는다. 원문의 정책 계산과 실행 중 매 결정 시간 제한을 둔 online replanning은 같은 절차가 아니다.

#### 한계와 확인 범위

관측 이력별 정책의 사전 계산을 다루며 매 결정마다 새 정책을 탐색하는 실행 루프를 실증한 것은 아니다. 누적 horizon의 종료 정의는 개별 작업의 deadline과 구분한다. 기대 비용 제한과 execution-risk 제한도 서로 다른 만족 기준이다.

#### 원문 확인 위치

| 로컬 PDF 쪽 | 내용 |
|---|---|
| 2–4 | POMDP·제약·duration·horizon 정의 |
| 4–6 | ILP, posterior·safe belief·smoothed belief |
| 7 | HILP, partial ILP를 이용한 확장 |
| 7–9 | 실험과 비교 설정 |

<a id="pt05"></a>

<a id="paper-pt05"></a>

### PT05 · Decentralized control of multi-robot partially observable Markov decision processes using belief space macro-actions

[전체 비교](#review-overview) · [저널·공식 본문 경로](https://journals.sagepub.com/doi/full/10.1177/0278364917692864) · [저자 연구실 설명](https://acl.mit.edu/projects/decentralized-control-multi-robot-pomdp-macro-actions)

**서지정보:** Shayegan Omidshafiei; Ali–Akbar Agha–Mohammadi; Christopher Amato; Shih–Yuan Liu; Jonathan P. How; John Vian (2017). *The International Journal of Robotics Research*.

리뷰일: 2026-10-27. 페이지는 저장 PDF 기준이다. 실험 코드는 재실행하지 않았다.

**검토 상태:** 2017년 PDF는 미확보다. 출판사 직접 PDF 요청은 HTTP 403, 본문 열기는 timeout이었다. 아래 저널 요약은 출판사 검색 인덱스에 제공된 본문 발췌와 저자 설명으로 확인했다. 정리의 세부 가정·전체 알고리즘·실험표를 완독한 리뷰로 취급하지 않는다. 저자 연구실의 축약 서지와 저자 수가 달라, 저자는 출판사에 표시된 여섯 명을 사용했다.

#### 핵심 판단

**한 줄 설명:** Dec-POSMDP 논문은 부분관측 다중 로봇의 작업 길이가 달라 동기화된 결정이 비효율적인 문제를, belief 기반 closed-loop macro-action과 semi-Markov 모델로 다뤄 비동기 분산 정책을 계산하는 틀을 제시했으며, 긴 작업을 추상화할 때 관측 feedback·성공확률·완료시간을 함께 상위 계획에 연결해야 한다는 통찰을 준다.

로봇별 local belief와 closed-loop macro-action으로 비동기 협력을 다룬다. 2017년 전체 본문 미확보 범위를 유지하고 2015년 선행 원고를 별도 보충 자료로 사용한다.

#### 풀려는 문제와 사용 상황

각 로봇이 제한된 local observation만 받는 환경에서, 서로 다른 시각에 끝나는 작업을 수행하며 협력하는 문제다. 모든 로봇의 primitive action을 매 단계 동기화하는 대신 **Dec-POSMDP**와 closed-loop macro-action을 사용한다.

#### 입력과 출력

**입력**

로봇별 상태·관측·제어 모델, 초기 정보, 작업 macro-action, 완료시간·전이·보상 모델과 팀의 공통 보상이다. 중앙의 실제 상태를 모든 로봇이 안다는 전제가 아니다.

**출력**

각 로봇의 local history에 따라 다음 task macro-action을 선택하는 분산 정책이다. 저널 본문 발췌의 controller는 macro-action을 node, 관측을 edge로 표현한다. 전체 팀의 고정 동기 일정과 다르다.

#### 방법과 기여

하위 macro-action은 관측을 받으며 belief에 따라 제어하는 **closed-loop policy**다. 저널 발췌는 Gaussian belief의 평균·공분산 표현, Kalman filter와 controller를 설명한다. 상위 계층은 macro의 확률적 완료와 소요시간을 반영해 비동기 선택을 다룬다. §6–7에는 MMCS와 G-DICE 정책 탐색이 포함된다. 실행 중 feedback이나 정책 전이가 있다는 사실을 매번 새 정책을 탐색한다는 뜻으로 읽지 않는다.

##### 보충: 2015년 선행 원고의 본문으로 확인한 구조

[PDF](Decentralized_Control_of_Partially_Observable_Markov_Decision_Processes_using_Belief_Space_Macro-actions.pdf) · [arXiv 1502.06030](https://arxiv.org/abs/1502.06030)

이 파일은 **Shayegan Omidshafiei, Ali-akbar Agha-mohammadi, Christopher Amato, Jonathan P. How의 2015년 원고, 10쪽**이다. 제목에는 저널판의 `Multi-Robot`이 없고 저자도 네 명이다. 2017년 저널 PDF를 확보한 것으로 표시하지 않는다.

선행 원고 PDF 3–4쪽은 다음 계층을 직접 설명한다.

- 로봇별 belief \(b^{(i)}=P(x^{(i)}\mid H^{(i)})\)가 local action-observation history를 압축한다.
- Bayesian filter와 belief 기반 제어기가 낮은 수준의 local macro-action을 구성한다.
- 여러 local controller를 연결해 이동·집기·전달 같은 task macro-action을 만든다.
- 상위 planner가 사용할 성공 확률·완료시간·누적 보상을 낮은 수준에서 계산한다.

논문의 Gaussian 예에서는 belief를 평균과 공분산으로 나타내고, local controller가 belief를 목표 milestone 근방으로 유도한다. Macro-action은 고정된 open-loop action list가 아니다. 다만 로봇별 belief의 모음을 항상 정확한 전체 팀 joint posterior와 같다고 가정해서도 안 된다. 각 계층의 정보·독립성 가정을 확인해야 한다.

이 선행판은 계층의 의미를 이해하기 위한 본문 근거이다. 2017년 G-DICE의 상세 알고리즘이나 확장 실험의 증거로 대신 쓰지 않는다.

#### 관측·시간과 온라인 결정

각 로봇은 local observation과 belief로 macro-action을 수행하고 완료 시 다음 macro를 선택한다. 아래 선행 원고 보충 절에서 Bayesian filter와 local controller의 구조를 구분한다.

#### 실험과 검증 범위

2017년 논문의 실험표·수치·전체 알고리즘은 원문 미확보로 검토를 완료하지 못했다. 저널 발췌와 저자 설명의 확인 범위, 2015년 보충 원고의 본문 근거를 구분한다.

#### 한계와 확인 범위

2017년 전체 PDF를 확보하지 못해 상세 알고리즘·실험표·성능 수치의 검토를 완료하지 못했다. 2015년 네 저자 선행 원고는 별도 보충 자료이며 2017년 여섯 저자 저널판의 결과를 대신하지 않는다.

#### 원문 확인 위치

2017년 근거는 위 공식 본문 경로의 검색 인덱스 발췌와 저자 설명이다. 2015년 보충 원고의 belief·controller 구조는 저장 PDF 3–4쪽을 확인했다. 두 판본을 같은 PDF로 취급하지 않는다.

<a id="pt06"></a>

<a id="paper-pt06"></a>

### PT06 · Online Replanning in Belief Space for Partially Observable Task and Motion Problems

[전체 비교](#review-overview) · [로컬 PDF, 8쪽](Online_Replanning_in_Belief_Space_for_Partially_Observable_Task_and_Motion_Problems.pdf) · [arXiv v2](https://arxiv.org/abs/1911.04577v2) · [저자 공개 구현](https://github.com/caelan/SS-Replan)

**서지정보:** Caelan Reed Garrett; Chris Paxton; Tomás Lozano-Pérez; Leslie Pack Kaelbling; Dieter Fox (2020). *ICRA*.

리뷰일: 2026-10-27. 페이지는 저장 PDF 기준이다. 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** Garrett 등의 논문은 관측 뒤 조작 계획을 매번 새로 만들면 계산을 낭비하고 기존 진행을 되돌릴 수 있는 문제를, belief 갱신·미실행 skeleton 재사용·stream 평가 지연으로 완화해 실험의 계획 효율을 높였으며, 계획 구조의 재사용이 계산 절감과 작업 진행 유지에 함께 기여할 수 있다는 통찰을 준다.

현재 hybrid belief에서 관측·조작을 계획하고, 한 행동 실행 뒤 관측과 재계획을 반복한다. 미실행 구조 재사용이 온라인 계산을 줄이는 주요 구성이다.

#### 풀려는 문제와 사용 상황

서랍이나 다른 물체에 가려진 물건을 찾고 조작하는 다단계 로봇 작업이다. 관측을 얻기 위해 서랍을 열거나 물체를 옮겨야 할 수 있다. 로봇은 새 관측으로 belief를 갱신하고, 실제 도달한 상태에서 다음 계획을 다시 계산한다.

정식화는 hybrid belief-state stochastic shortest-path problem이다. 현재 belief에서 goal belief 집합에 도달하는 비용을 줄이는 것이 목적이다. 일반적인 시간 제약 scheduling을 문제 정의로 사용하지 않는다.

#### 입력과 출력

**입력**

- 로봇 configuration, 서랍·문 joint, 물체 부착 frame과 pose에 관한 초기 belief.
- 이동·집기·놓기·문 조작·관측 행동과 전이·관측 모델.
- 목표 belief 집합, 비용과 계산 제한.
- PDDLStream의 연속값 sampler·역기구학·충돌·가시성·motion 관련 절차.

**출력**

현재 belief에서의 관측·조작 계획을 계산하고 **첫 행동 하나를 실행**한다. 이후 관측으로 belief를 갱신하고 다시 계획한다. 전체 관측 분기를 미리 전개한 고정 정책 트리를 반환하는 구조와 다르다.

#### 방법과 기여

1. 현재 belief의 stochastic problem을 self-loop determinization으로 비용 민감한 결정적 planning 문제로 근사한다.
2. PDDLStream으로 관측 행동과 연속 조작 parameter를 함께 계획한다.
3. 이전 계획의 미실행 tail이 있으면 action skeleton과 유효한 상수를 재사용하도록 먼저 제한한다.
4. 새 관측에 의존하는 pose·configuration·trajectory는 다시 계산한다. 제한된 탐색이 풀리지 않으면 구조 제한을 풀고 재시도한다.
5. 첫 행동을 실행하고 관측·belief update 후 반복한다.

Self-loop determinization은 실패·복구 비용과 성공 확률을 행동 비용에 반영한다. 이는 모든 실패가 실제 세계에서 즉시 원상복구된다는 주장이 아니라, 원문이 둔 근사와 비용·확률 bound에 따른 계획 모델이다. 계산이 비싼 일부 stream은 당장 필요한 시점까지 평가를 미루기도 한다.

#### 관측·시간과 온라인 결정

PDF 2쪽 §III은 변수별 posterior의 곱으로 근사하는 factored belief를 사용한다. 물체 pose는 weighted particle로 유지한다. 비교적 정확히 추정되는 로봇 configuration과 문·서랍 joint는 point estimate로 둔다. 따라서 모든 변수를 하나의 Gaussian이나 하나의 확정 상태로 표현하는 방식이 아니다.

물체가 안 보였다는 관측도 업데이트에 영향을 준다. 물체 pose·가림 관계와 RGB-D 검출 모델이 관측 가능성과 비용에 연결된다. PDDLStream의 `update-belief`는 가정한 관측을 받아 posterior를 계산하는 절차다. 관측 자체가 확률적이라는 것과 관측이 주어졌을 때의 update 함수가 결정적이라는 것을 구분한다.

#### 실험과 검증 범위

PDF 6쪽 이후는 4개 시뮬레이션 도메인의 무작위 문제와 실제 주방 로봇 시연을 다룬다. 미실행 계획 구조 재사용과 deferred stream의 영향을 비교한다. 논문은 초기 arXiv가 2019년이지만 여기서는 ICRA 2020·arXiv v2를 기준으로 한다.

원문의 목표 달성 논의는 dead end·행동 성공 가능성·진행 유지 등의 전제와 함께 읽어야 한다. 이를 유한 deadline 내 무조건 성공 보장으로 확대하지 않는다. 미실행 계획 tail의 재사용은 이미 실행 중인 행동을 멈췄다가 이어서 실행하는 기능과 다르다.

#### 한계와 확인 범위

Belief를 변수별 독립 posterior의 곱으로 근사하고 일부 상태는 point estimate로 둔다. Self-loop determinization은 원래 stochastic problem의 근사다. 진행 유지와 목표 달성 논의는 행동 성공 가능성·dead-end 등에 관한 전제와 함께 읽어야 한다.

#### 원문 확인 위치

| 로컬 PDF 쪽 | 내용 |
|---|---|
| 2 | Belief SSPP, 상태 변수·particle belief·point estimate |
| 3–4 | PDDLStream, 관측과 posterior, determinization |
| 5–6 | Algorithms 1–2, 미실행 tail 재사용·fallback·deferred stream |
| 6–8 | 실험·시연·부록 |

<a id="reading-and-evidence"></a>

## 5. 읽는 순서와 검토 기록

### 5.1. 질문별 읽는 순서

| 먼저 확인하려는 질문 | 읽을 논문 |
|---|---|
| 관측 결과에 따라 행동과 일정을 어떻게 분기하나? | [TraCE](#pt01) |
| 확률적 belief와 duration·위험을 어떻게 함께 계산하나? | [AIJ](#pt02) · [AAAI HILP](#pt04) |
| 숨은 사건 시각 아래에서 시간 제약을 보장할 수 있나? | [POSTNU](#pt03) |
| 여러 로봇의 local belief와 비동기를 어떻게 연결하나? | [Dec-POSMDP](#pt05), 2017 원문 미확보 범위 확인 |
| 관측 뒤 어떻게 재계획하며 기존 구조를 재사용하나? | [Garrett](#pt06) |

### 5.2. 원문·판본과 검토 기록

[PDF·판본 목록](README.md) · [파일명·쪽수·SHA-256과 검토 범위](metadata.json). PDF는 논문 제목 기반 이름을 사용하고, 기존 파일의 상대 링크와 사용자 제공 파일을 구분했다.

요청 논문 여섯 편 중 다섯 편의 PDF를 확보했다. IJRR 2017은 전체 PDF 미확보다. Dec-POSMDP 2015 원고는 별도 선행판이고, AAAI의 `_Linked_Copy.pdf`는 본 파일과 해시가 같아 별도 논문·판본으로 집계하지 않는다. AIJ와 AAAI가 같은 핵심 HILP를 공유한다는 점과 AIJ의 preliminary version이 IJCAI 2019라는 점은 본문으로 대조했다.

형식 정리는 원문 검토 수준이나 실험 재현 여부를 변경하지 않는다.
