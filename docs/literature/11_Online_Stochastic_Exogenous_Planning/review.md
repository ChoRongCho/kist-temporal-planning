<a id="review-overview"></a>

# 온라인 확률 계획과 외생 이벤트: 13편 문헌 리뷰

[PDF 목록](README.md) · [서지정보](#bibliography) · [한 줄 설명](#paper-one-liners) · [방법론 비교](#method-comparison) · [논문별 상세 리뷰](#paper-reviews) · [읽는 순서·검토 기록](#reading-and-evidence)

작성일: 2026-10-26. 형식 정리: 2026-10-27. 논문별 원문 확인 범위와 실험 재현 여부는 각 리뷰에 표시했다.

<a id="scope"></a>

## 1. 검토 범위와 핵심 판단

이 폴더의 PDF 경로는 15개지만, RAE 2025의 동일 해시 사본과 ExoPredicator의 별도 판본을 합치면 **서로 다른 논문은 13편**이다. O04는 다른 폴더의 원문을 연결한 심볼릭 링크다. 각 리뷰는 저장 원문의 문제 정의·관련 알고리즘·실험·한계를 바탕으로 작성했다. 실험 코드 실행이나 재현은 수행하지 않았다.

**확률적 행동 결과를 다루면서 실행 중 외생 사건에 대응해 온라인으로 task/action을 탐색한 연구는 있다.** HOPS 2024는 현재 상태에서 작업 할당과 symbolic action sequence를 FF로 다시 합성하고, OnPlan은 모델 밖 교란 후 매 step MCTS를 수행한다. RAE 계열은 현재 task/event를 수행할 method를 확률적 rollout으로 고른다. 이들은 서로 다른 모델·탐색·평가 기준을 쓰며, 상세 근거는 이 문서의 논문별 상세 리뷰에 있다.

**이벤트의 미래 발생을 예측하는 것은 그 결합의 필수 조건이 아니다.** HOPS는 관측한 사건을 재탐색 trigger로 쓰고, OnPlan의 별도 교란은 planner의 시뮬레이터에 포함되지 않는다. RAE+UPOM 2021은 미래 외생 변화를 UPOM rollout에 넣지 않고 실행 루프에서 처리한다고 밝힌다.

논문별 관측 조건·시간 모델·출력·평가 지표를 구분해 비교한다.

<a id="bibliography"></a>

## 2. 서지정보와 원문

| ID | 제목 | 저자 | 연도 | 학회·학술지 / 자료 유형 | 원문·확인 수준 |
|---|---|---|---|---|---|
| [E01](#paper-e01) | PROST: Probabilistic Planning Based on UCT | Thomas Keller; Patrick Eyerich | 2012 | ICAPS | [PDF 9쪽](E01_2012_Keller_PROST.pdf) · 본문 검토 |
| [E02](#paper-e02) | OnPlan: A Framework for Simulation-Based Online Planning | Lenz Belzner; Rolf Hennicker; Martin Wirsing | 2016 | FACS | [PDF 30쪽](E02_2016_Belzner_OnPlan.pdf) · 본문 검토 |
| [E03](#paper-e03) | Relational Reinforcement Learning for Planning with Exogenous Effects | David Martínez; Guillem Alenyà; Tony Ribeiro; Katsumi Inoue; Carme Torras | 2017 | Journal of Machine Learning Research | [PDF 44쪽](E03_2017_Martinez_Exogenous_Effects.pdf) · 본문 검토 |
| [E04](#paper-e04) | Probabilistic Planning for Robotics with ROSPlan | Gerard Canal; Michael Cashmore; Senka Krivić; Guillem Alenyà; Daniele Magazzeni; Carme Torras | 2019 | TAROS | [PDF 12쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf) · 본문 검토 |
| [E05](#paper-e05) | Acting and Planning Using Operational Models | Sunandita Patra; Malik Ghallab; Dana Nau; Paolo Traverso | 2019 | AAAI | [PDF 8쪽](E05_2019_Patra_RAEplan.pdf) · 본문 검토 |
| [E06](#paper-e06) | Integrating Acting, Planning, and Learning in Hierarchical Operational Models | Sunandita Patra; James Mason; Amit Kumar; Malik Ghallab; Paolo Traverso; Dana Nau | 2020 | ICAPS | [PDF 10쪽](E06_2020_Patra_UPOM.pdf) · 본문 검토 |
| [O04](#paper-o04) | Deliberative Acting, Planning and Learning with Hierarchical Operational Models | Sunandita Patra; James Mason; Malik Ghallab; Dana Nau; Paolo Traverso | 2021 | Artificial Intelligence | [PDF 68쪽](O04_2021_Patra_RAE_UPOM.pdf) · 본문 검토 |
| [E08](#paper-e08) | Towards Plug’n Play Task-Level Autonomy for Robotics Using POMDPs and Generative Models | Or Wertheim; Dan R. Suissa; Ronen I. Brafman | 2022 | AREA / EPTCS | [PDF 14쪽](E08_2022_Wertheim_AOS.pdf) · 본문 검토 |
| [E07](#paper-e07) | Enhancing Operational Deliberation in a Refinement Acting Engine with Continuous Planning | Jérémy Turi; Arthur Bit-Monnot; Félix Ingrand | 2023 | ICAPS IntEx 워크숍 | [PDF 9쪽](E07_2023_Turi_OMPAS.pdf) · 본문 검토 |
| [E11](#paper-e11) | Hierarchical online automated planning for a flexible manufacturing system | Xiaoting Dong; Guangxi Wan; Peng Zeng; Chunhe Song; Shijie Cui; Yiyang Liu | 2024 | Robotics and Computer-Integrated Manufacturing | [PDF 9쪽](E11_2024_Dong_Flexible_Manufacturing.pdf) · 본문 검토 |
| [E09](#paper-e09) | Acting and Planning with Hierarchical Operational Models on a Mobile Robot: A Study with RAE+UPOM | Oscar Lima; Marc Vinci; Sunandita Patra; Sebastian Stock; Joachim Hertzberg; Martin Atzmüller; Malik Ghallab; Dana Nau; Paolo Traverso | 2025 | ECMR | [PDF 6쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf) · 본문 검토 |
| [E12](#paper-e12) | FLAP: Fireworks algorithm based probabilistic planning | Dongning Rao; Shanzhen Yi; Zhihua Jiang | 2025 | Applied Soft Computing | [PDF 19쪽](E12_2025_Rao_FLAP.pdf) · 본문 검토 |
| [E10](#paper-e10) | ExoPredicator: Learning Abstract Models of Dynamic Worlds for Robot Planning | Yichao Liang; Dat Nguyen; Cambridge Yang; Tianyang Li; Joshua B. Tenenbaum; Carl Edward Rasmussen; Adrian Weller; Zenna Tavares; Tom Silver; Kevin Ellis | 2026 | ICLR | [PDF 41쪽](E10_2026_Liang_ExoPredicator.pdf) · 본문 검토 |

DOI·공식 출처와 판본 링크는 각 논문 상세 리뷰의 머리말에 두었다. [전체 서지와 판본](../SOURCES.md), [PDF 목록](README.md)도 함께 확인할 수 있다. 저널·학회 이름만 표에 적고 권·호·인쇄 쪽수는 생략했다.

<a id="paper-one-liners"></a>

### 2.1. 논문별 한 줄 설명

문제·어려움 → 접근 → 확인한 효과 → 읽을 통찰의 순서로 정리했다. 끝의 통찰은 원문 근거에 따른 이 리뷰의 해석이며, 실험 우위가 미확인인 경우 제안한 구조와 확인 범위를 설명한다.

1. [E01](#paper-e01) — PROST 논문은 확률적 환경에서 다음 행동을 온라인으로 고르지만 제한시간 안에 충분히 탐색하기 어렵다는 문제를, UCT의 값 초기화·가지치기·깊이 조절로 완화해 IPPC 실험의 보상을 개선했으며, 탐색 깊이와 표본 수의 균형이 유한 계산 예산의 성능을 좌우한다는 통찰을 준다.

2. [E02](#paper-e02) — OnPlan 논문은 실행 중 예측하지 못한 교란과 목표 변경 때문에 기존 선택이 무효해지는 문제를, 관측 뒤 제한시간 시뮬레이션 탐색을 반복해 교란 후 수행 성능을 회복했으며, 외생 사건을 미리 예측하지 않아도 현재 상태에서 다시 판단하는 구조로 대응할 수 있다는 통찰을 준다.

3. [E03](#paper-e03) — Martínez 등의 논문은 행동과 무관한 변화를 행동 효과에 섞어 학습하면 모델이 중복되고 일반화가 어려워지는 문제를, 관계형 행동·외생 효과의 분리 학습과 PROST 계획으로 완화해 실험 보상을 개선했으며, 사건 대응의 성능은 탐색기뿐 아니라 변화의 원인을 나누는 모델 구조에도 달려 있다는 통찰을 준다.

4. [E04](#paper-e04) — Probabilistic ROSPlan 논문은 확률적 계획 모델과 실제 로봇의 관측·실행을 연결하기 어렵다는 문제를, RDDL 지식베이스·PROST·온라인 dispatcher의 통합으로 다뤄 사무실 로봇의 계획·실행을 시연했으며, 실제 관측과 실행 보고를 다음 계획에 되돌리는 연결이 로봇 계획 시스템의 핵심이라는 통찰을 준다.

5. [E05](#paper-e05) — RAEplan 논문은 상황에 맞지 않는 반응형 method 선택이 실패와 재시도를 늘리는 문제를, operational methods와 확률적 command 결과의 Monte Carlo 평가로 완화해 비교 실험의 효율·재시도를 개선했으며, 실행 절차 안에서도 대안의 미래 결과를 탐색하는 것이 유용한 planning이 된다는 통찰을 준다.

6. [E06](#paper-e06) — UPOM 2020 논문은 method와 행동 결과를 폭넓게 탐색하는 RAEplan의 계산 부담을, UCT와 학습한 method 선택·말단 평가의 결합으로 줄여 실험의 효율·성공률을 개선했으며, 같은 실행 모델에서도 어느 대안에 계산을 집중하는지가 의사결정 품질을 바꾼다는 통찰을 준다.

7. [O04](#paper-o04) — RAE+UPOM 2021 논문은 동적 환경에서 반응형 절차 선택만으로 효율적인 작업 수행이 어려운 문제를, RAE의 사건 대응과 UPOM의 확률적 method 탐색을 결합해 해당 도메인의 효율·성공률을 개선했으며, 미래 외생 사건을 예측하지 않아도 실행기의 반응과 행동 결과에 대한 예측 탐색을 함께 활용할 수 있다는 통찰을 준다.

8. [E08](#paper-e08) — AOS 논문은 부분관측 로봇의 skill·센서 모델을 실제 코드와 확률 planner에 연결하기 번거로운 문제를, 생성 모델의 코드 자동 생성과 POMCP 연동으로 다뤄 예제와 로봇 작업의 실행을 시연했으며, 상태 추상화·관측·실행 인터페이스를 맞추는 작업이 planner 활용성을 결정한다는 통찰을 준다.

9. [E07](#paper-e07) — OMPAS 논문은 반응형 refinement만으로 병렬 작업의 시간·공유 자원을 조정하기 어려운 문제를, operational 프로그램의 chronicle 변환과 Aries 계획으로 다루는 구조를 제시했으나 당시 실험의 성능 우위는 충분히 입증하지 못했으며, 실행 절차에서 계획 제약을 추출하는 연결과 지속적인 온라인 갱신의 검증이 각각 필요하다는 통찰을 준다.

10. [E11](#paper-e11) — HOPS 논문은 외생 사건과 불확실한 로봇 결과 때문에 제조 계획이 어긋나는 문제를, 결과 compilation·FF 재계획·실행 결과의 확률 학습으로 다뤄 ARIAC 시나리오를 처리하고 학습 후 재계획 횟수를 줄였으며, 사건 예측 없이도 관측 후 모델 갱신과 계획 재합성으로 대응할 수 있다는 통찰을 준다.

11. [E09](#paper-e09) — RAE 실제 로봇 2025 논문은 시뮬레이션의 method 선택만으로 실제 지각·이동·조작 실패에 대응하기 어려운 문제를, 실행 인터페이스와 부분 효용·재시도 처리를 보완해 물체 수집과 실패 대응을 시연했으며, 실행 결과를 감지하는 능력과 현실에 맞는 평가 모델이 복구 품질을 좌우한다는 통찰을 준다.

12. [E12](#paper-e12) — FLAP 논문은 제한시간의 확률적 탐색에서 여러 planner의 계산을 활용하는 문제를, fireworks 탐색과 look-ahead MCTS의 정보 공유로 다뤄 해당 실험 프로토콜의 보상을 개선했으며, 병렬 계산의 가치는 탐색 정보를 어떻게 공유·선택하는지에 달리고 결과는 실행 프로토콜과 함께 해석해야 한다는 통찰을 준다.

13. [E10](#paper-e10) — ExoPredicator 논문은 행동 사이에도 진행되는 외생 과정의 조건·시간 지연을 추상 계획 모델로 얻기 어려운 문제를, predicate·causal process 학습과 A* 계획으로 다뤄 새로운 객체 수·목표에 대한 작업 수행을 보였으며, 외생 변화를 조건과 시간 구조를 가진 학습 대상으로 표현하면 계획에 활용할 수 있다는 통찰을 준다.

<a id="method-comparison"></a>

## 3. 방법론 비교

### 3.1. 문제·입력·출력과 중심 기여

표의 논문 링크를 누르면 이 문서의 해당 상세 리뷰로 이동한다. 각 리뷰에 문제·입력·출력·방법, 사건 처리, 실험이 보여주는 것, 한계와 확인 범위를 정리했다.

| 논문별 리뷰 | 풀려는 문제 | 주요 입력 지식 | 한 번의 주요 출력 | 중심 기여 |
|---|---|---|---|---|
| [E01 · PROST, 2012](#paper-e01) | 유한 horizon의 기대 reward가 높은 온라인 행동 선택 | RDDL 확률 전이·reward·현재 상태 | 다음 행동 | UCT의 초기화·가지치기·깊이·reward lock 처리 |
| [E02 · OnPlan, 2016](#paper-e02) | 변화한 상태·목표에서 제한시간 시뮬레이션 계획 | 행동·생성 모델·reward·관측 | 갱신된 선택 전략과 다음 행동 | 온라인 계획 프레임워크와 이산/연속 planner 인스턴스 |
| [E03 · 외생 효과 학습, 2017](#paper-e03) | 행동 효과와 외생 효과를 분리 학습해 작업 수행 | 관계형 전이 데이터·reward·교사 시연 가능 | 학습 모델과 다음 행동 | 확률적 관계형 모델 학습; 탐색기는 PROST |
| [E04 · Probabilistic ROSPlan, 2019](#paper-e04) | 확률 planner와 실제 ROS 실행·센싱 연결 | RDDL·센서/상태 대응·행동 인터페이스 | 다음 행동과 갱신 상태 | Knowledge base·dispatcher 통합; 탐색기는 PROST |
| [E05 · RAEplan, 2019](#paper-e05) | 현재 task의 효율적인 수행 방법 선택 | Operational methods·stack·command sampler | Method instance | Methods와 결과의 Monte Carlo 탐색 |
| [E06 · UPOM, 2020](#paper-e06) | RAE의 method 탐색을 anytime·학습으로 개선 | Methods·stack·sampler·학습 policy/heuristic | Method instance | UCT 기반 선택과 학습 결합 |
| [O04 · RAE+UPOM, 2021](#paper-o04) | 동적 환경의 operational model 기반 계획·실행 | 상태·task/event·methods·sampler·utility | Method instance와 이어지는 실행 | 계열의 종합 모델·알고리즘·학습·이론 |
| [E08 · AOS, 2022](#paper-e08) | 부분 관측·확률적 skill·센서하의 task 수행 | GSDL·abstraction mapping·초기 belief·외생 모델 | 다음 skill | 생성 모델·실행 코드 연결 자동화와 POMCP 통합 |
| [E07 · OMPAS, 2023](#paper-e07) | 병렬 task의 시간·공유 자원 선택 조정 | SOMPAS·실행 이력·시간·자원 | Method·인자·자원 순서 조언 | Operational 프로그램에서 temporal chronicles 추출 |
| [E11 · HOPS, 2024](#paper-e11) | 동적 제조 환경의 작업 할당과 symbolic 행동 합성 | 현재 상태·행동 결과·event·goal·prior | 로봇별 task와 action sequence | Single-outcome compilation·FF 재탐색·MAP 학습 |
| [E09 · RAE 실제 로봇, 2025](#paper-e09) | 실패·관측 불확실성하의 물체 수집 | Methods·command simulator·물체 utility | Method·인자·command | 실제 로봇 통합과 retry/utility 수정 |
| [E12 · FLAP, 2025](#paper-e12) | 추가 병렬 자원으로 확률적 계획 reward 개선 | RDDL·planner clients·rddlsim·탐색 설정 | 선택한 행동·trace·대표 다음 상태 | Fireworks와 look-ahead MCTS의 탐색 정보 공유 |
| [E10 · ExoPredicator, 2026](#paper-e10) | 시간적 외생 과정의 추상 모델 학습과 목표 일반화 | 기본 skill·소수 시연·trajectory·목표 | 학습 모델과 A* action sequence | Predicate·확률적 지연 causal process 학습 |

#### Hierarchical task refinement도 planning인가?

그렇다. Online은 실행 중 언제 판단하는지, hierarchical은 어떤 작업 구조를 이용하는지에 관한 속성이다. RAE의 method 선택도 미래 결과를 탐색·평가하므로 planning에 포함된다.

RAE는 “전달하기”를 수행할 대안적 절차인 methods를 주고, 현재 어떤 method와 인자를 선택할지 찾는다. HOPS의 하위 FF는 목표와 symbolic actions를 주고 그 목표에 도달할 행동열을 합성한다. 이 차이는 입력 지식·탐색 공간·출력의 차이다. 어떤 기능이 더 쉬운지, 한쪽이 다른 쪽 전체를 포함하는지는 각 모델의 시간·상태·실행 의미를 대조해야 한다. 이 설명의 예시는 개념 비교이며 특정 논문의 동일 실험을 재구성한 것은 아니다.

### 3.2. 관측·외생 변화와 온라인 결정

**행동 결과의 확률성**, **행동과 별개로 일어나는 상태 변화**, **새 task 도착**은 구분한다. 어떤 논문이 task 도착을 받는다고 물리 환경 변화까지 검증한 것은 아니다. 아래의 분류는 이 리뷰를 위한 비교 기준이며 표준 taxonomy를 인용한 것이 아니다.

| 논문 | 미래 외생 변화를 모델에서 예측하는가? | 실행 중 대응의 근거 | 읽을 때의 주의점 |
|---|---|---|---|
| PROST | RDDL 전이에 포함 | 실제 successor에서 다음 UCT 탐색 | 모델 밖 교란 회복 실험과 구분 |
| OnPlan | 기본 모델과 별개인 교란은 예측하지 않음 | 피해자 낙하·화재 증가 후 매 step 재탐색 | 교란 실험은 단위시간 행동·reward 평가 |
| 외생 효과 학습 | 학습한 외생 연산자로 예측 | 식기 도착·더미 회수와 온라인 학습/PROST | 모델 학습 기여와 planner 기여를 구분 |
| Probabilistic ROSPlan | RDDL 확률 모델 사용 | 센싱·실행 보고를 다음 planner round에 반영 | 로봇 실험은 주로 사람 존재·프린터 점유 불확실성 |
| RAEplan·UPOM·RAE+UPOM | 2021은 rollout에서 외생 변화 제외를 명시 | Actor의 event·상태 처리와 online method 탐색 | 세 논문은 같은 계열이며 proof와 dynamic 실험의 가정이 다름 |
| AOS | Environment file에 외생 전이 모델 | POMCP·belief 갱신; 예제에 외생 변화와 action 실패 | 모델 결합과 개별 로봇 실험을 구분 |
| OMPAS | 확률적 외생 예측 planner로 확인되지 않음 | 제안 구조는 state/task update를 반영 | 2023 실험은 Plan-Exec, continuous 갱신 미완성 |
| HOPS | 외생 token은 미래 탐색 대상이 아님 | Event·예상 밖 결과를 관측하면 FF 재탐색 | Event 종류는 사전 정의; 발생 시점만 모르는 것과 새 종류를 구분 |
| RAE 실제 로봇 | 별도 외생 예측 실험 확인 안 됨 | Navigation·perception·arm 실패에 반응 | 독립적 환경 교란 실험까지 확대하지 않음 |
| FLAP | RDDL 확률 전이에 포함 | 단계별 planner 통신·탐색 구조 | 대표 successor로 server를 갱신하므로 실제 관측 기반 실행과 전제 대조 필요 |
| ExoPredicator | 학습한 process·delay 모델로 예측 | 계획·상호작용·모델 학습 loop | Online learning을 매 결정 online replanning으로 간주하지 않음 |

HOPS·OnPlan·RAE+UPOM은 예측하지 않은 사건에 반응하는 온라인 planning의 근거로 중요하다. Martínez·PROST·AOS는 외생 모델을 가진 planner가 무엇을 예측할 수 있는지 비교하는 자료다. 정보 조건이 다르므로 하나의 실험에서 비교한다면 planner가 아는 모델과 실제 사건 실현값의 공개 시점을 맞춰야 한다.

### 3.3. 같은 연구 계열과 재사용 관계

```text
PROST 2012 ── planner 재사용 ── Martínez 2017 / ROSPlan 2019

RAEplan 2019 ── UPOM 2020 ── AIJ 종합판 2021 ── 실제 로봇 2025
      └─ 같은 RAE 출발점의 별도 확장: OMPAS의 시간·자원·병렬 refinement

AOS: 생성 모델·실행 코드 연결 + POMCP
HOPS: 확률적 결과 compilation + FF + 실행 관측 후 재탐색
OnPlan: 온라인 시뮬레이션 계획 프레임워크
FLAP: 여러 planner의 정보 공유와 look-ahead 탐색
ExoPredicator: 시간적 causal world model 학습 + A*
```

이 그림은 개념·사용 관계를 요약한다. 13편이 독립적인 planner 13개이거나 똑같은 문제를 서로 다른 방법으로 푼 13편이라는 뜻은 아니다. RAE의 여러 판본도 단순 사본은 아니지만, 같은 계열의 후속 기여를 별도의 완전히 새로운 문제 해결로 세지 않는다.

### 3.4. 시간·동시 실행 모델의 범위

| 구분 | 원문에서 확인한 것 | 같은 기능이라고 확대할 수 없는 것 |
|---|---|---|
| 이산 step와 temporal 시간 | PROST·OnPlan 이산 실험·AOS 등의 step/horizon | 임의 start/end time·deadline·over-all invariant의 탐색 |
| 병행 task와 durative concurrency | RAE 여러 root task의 stack 병행, OMPAS의 async·resource 모델 | 모든 행동 조합의 시간적 충돌을 planner가 동일 의미로 처리한다는 결론 |
| RAE 시간 모델 | 2021은 시간 모델을 다루지 않는다고 명시 | 2025 비용 counter를 일반 temporal planner로 간주 |
| OMPAS 시간 모델 | Chronicles·공유 자원·병렬 subtask 모델링 | 확률적 외생 교란하의 continuous 계획 실험 완료 |
| HOPS 제조 실행 | 여러 로봇 task 할당, FF symbolic action sequence | 일반적인 durative action의 시간 배치 탐색과 같은 모델이라는 판정 |
| ExoPredicator 시간 모델 | Process의 확률적 지연·시작/유지 조건 | Process 시간 모델과 일반 action scheduling의 동일성 |

일반 기능이 **명시적으로 제외된 경우**와, 이번 원문에서 **동일한 구현 근거를 확인하지 못한 경우**를 구분한다. 뒤의 경우는 부재의 증명이 아니다. 또한 여러 논문에서 기능을 하나씩 가져와 합친 뒤 “어떤 한 연구가 모두 해결했다”고 쓰지 않는다.

### 3.5. 실험 결과를 해석하는 기준

**성공 기준.** PROST·OnPlan·FLAP의 reward, RAE의 method utility·task 성공률, HOPS의 주문 완료·점수, ExoPredicator의 task solve rate는 서로 다른 지표다. 각 논문의 개선 결과는 해당 지표와 실험 조건 안에서 해석한다.

**계산 예산.** OnPlan의 행동당 0.2초, FLAP의 step당 0.5초, UPOM 2020의 호출당 최대 5분, RAE 2025의 선택당 약 1초는 각 논문의 설정·관측값이다. 어떤 것은 timeout이고 어떤 것은 측정 결과다. 다른 하드웨어·통신·문제 크기까지 포함한 공통 응답시간 보장으로 나열하면 안 된다. ExoPredicator의 학습 iteration 시간과 planning time도 분리한다.

**이론과 실험.** RAE+UPOM 2021의 수렴 증명은 static domain과 표본 수 극한을 가정한다. HOPS의 12개 시나리오 처리와 OnPlan의 교란 후 회복은 유한 실험의 결과다. 이론과 실험이 사용하는 가정을 구분한다.

**실제 로봇과 사람의 도움.** Martínez의 교사 시연·식기 회수 대행, ROSPlan의 일부 감지 시뮬레이션, RAE 2025의 operator 복구는 결과 해석에 포함한다. 단지 “실제 로봇 실험”이라는 말로 동일한 자율성 수준을 가정하지 않는다.

<a id="paper-reviews"></a>

## 4. 논문별 상세 리뷰

전체 비교에 이어 13편의 상세 리뷰를 같은 항목 순서로 수록한다.

<a id="paper-e01"></a>

### E01 · PROST: Probabilistic Planning Based on UCT

[전체 비교](#review-overview) · [로컬 PDF, 9쪽](E01_2012_Keller_PROST.pdf) · [서지·공식 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/13518)

**서지정보:** Thomas Keller; Patrick Eyerich (2012). *ICAPS*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** PROST 논문은 확률적 환경에서 다음 행동을 온라인으로 고르지만 제한시간 안에 충분히 탐색하기 어렵다는 문제를, UCT의 값 초기화·가지치기·깊이 조절로 완화해 IPPC 실험의 보상을 개선했으며, 탐색 깊이와 표본 수의 균형이 유한 계산 예산의 성능을 좌우한다는 통찰을 준다.

PROST는 주어진 확률적 세계 모델로 다음 행동을 온라인 탐색하는 기본 비교 대상이다. 외생 효과도 전이 모델에 포함한다. 이 논문에서 확인되는 기여는 단순히 MCTS를 사용했다는 점보다, 제한된 계산량에서 UCT를 쓸 수 있도록 행동 가지치기·값 초기화·탐색 깊이·reward lock 처리를 결합하고 검증한 데 있다.

#### 풀려는 문제와 사용 상황

완전 관측 factored MDP에서 유한 horizon의 기대 누적 reward가 높은 행동을 고른다. 실제 결과를 받은 뒤 다시 계획하므로 전체 상태에 대한 정책을 실행 전에 완성할 필요가 없다. IPPC의 SysAdmin·Elevators·Traffic처럼 행동과 확률적인 환경 변화가 함께 상태를 바꾸는 상황이다. Elevators의 승객 도착 등은 planner가 선택하는 행동과 구분되는 환경 변화다. 문제·실행 반복은 [PDF 1쪽](E01_2012_Keller_PROST.pdf#page=1), [PDF 2쪽](E01_2012_Keller_PROST.pdf#page=2), 도메인 예시는 [PDF 3쪽](E01_2012_Keller_PROST.pdf#page=3), [PDF 4쪽](E01_2012_Keller_PROST.pdf#page=4).

#### 입력과 출력

**입력**

RDDL로 주어진 상태 변수·행동·전이·reward, 현재 상태, 남은 horizon, 탐색시간 예산이다. 세계 모델을 학습하는 연구는 아니다.

**출력**

현재 상태에서 실행할 다음 행동이다. 내부적으로 현재 의사결정에 필요한 부분 정책을 만들고, 실행 결과로 상태를 갱신한 뒤 다음 탐색을 시작한다. 평가 기준은 기대 reward다. [PDF 2쪽](E01_2012_Keller_PROST.pdf#page=2).

#### 방법과 기여

UCT가 행동 선택과 확률적 successor 샘플링을 반복한다. 동등하거나 지배되는 행동을 줄이고, 유한 예산에서 너무 먼 미래를 탐색하느라 현재 결정을 못 하는 문제에 깊이 제한을 적용한다. 초기 Q 추정으로 초기에 유용한 방향을 주고, 더 이상 행동 선택이 reward를 바꾸지 않는 reward lock을 감지한다. 깊이를 줄이면 먼 미래의 가치가 왜곡될 수 있으므로 reward lock 처리가 중요하다. [PDF 3쪽](E01_2012_Keller_PROST.pdf#page=3), [PDF 4쪽](E01_2012_Keller_PROST.pdf#page=4), [PDF 5쪽](E01_2012_Keller_PROST.pdf#page=5), [PDF 6쪽](E01_2012_Keller_PROST.pdf#page=6).

여기서 단기 탐색이 깊은 탐색보다 나을 수 있다는 결과는 모델이 짧은 horizon만 필요하다는 뜻이 아니다. 제한된 예산에서 표본을 더 모을 수 있는 이득과 미래를 자르는 편향의 교환이다.

#### 관측·시간과 온라인 결정

외생 변화는 RDDL 생성 모델의 확률적 전이에 들어간다. 따라서 미래 외생 효과를 시뮬레이션할 수 있고, 실제 successor는 관측한 뒤 반영한다. **모델 밖 교란을 임의로 주입했을 때 복구하는 실험과는 구분**해야 한다. 확률적 행동 결과와 외생 상태 변화가 같은 factored 전이 모델에 들어간 온라인 탐색 사례로 읽는 것이 정확하다.

#### 실험과 검증 범위

IPPC 2011의 8개 도메인, 도메인당 10개 instance와 30개 trial을 사용한다. 초기화·가지치기·깊이 제한·reward lock의 조합을 비교한다. [PDF 7쪽](E01_2012_Keller_PROST.pdf#page=7), [PDF 8쪽](E01_2012_Keller_PROST.pdf#page=8). 초기화가 특히 큰 성능 차이를 만들며 깊이 제한은 도메인에 따라 도움이 되거나 손해가 된다. 따라서 모든 기법을 항상 켜면 된다는 결과가 아니라 구성 요소별 효과를 보여주는 평가다.

#### 한계와 확인 범위

완전관측 factored MDP와 의사결정 step 수로 정의한 유한 horizon을 사용한다. 같은 step의 action 조합은 연속시간의 durative scheduling과 구분된다. Martínez와 ROSPlan은 PROST를 재사용하므로 각 논문의 모델 학습·실행 통합 기여를 탐색 알고리즘의 기여와 구분한다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E01_2012_Keller_PROST.pdf#page=1) · [PDF 2쪽](E01_2012_Keller_PROST.pdf#page=2) · [PDF 3쪽](E01_2012_Keller_PROST.pdf#page=3) · [PDF 4쪽](E01_2012_Keller_PROST.pdf#page=4) · [PDF 5쪽](E01_2012_Keller_PROST.pdf#page=5) · [PDF 6쪽](E01_2012_Keller_PROST.pdf#page=6) · [PDF 7쪽](E01_2012_Keller_PROST.pdf#page=7) · [PDF 8쪽](E01_2012_Keller_PROST.pdf#page=8).

<a id="paper-e02"></a>

### E02 · OnPlan: A Framework for Simulation-Based Online Planning

[전체 비교](#review-overview) · [로컬 PDF, 30쪽](E02_2016_Belzner_OnPlan.pdf) · [서지·공식 출처](https://link.springer.com/chapter/10.1007/978-3-319-28934-2_1)

**서지정보:** Lenz Belzner; Rolf Hennicker; Martin Wirsing (2016). *FACS*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** OnPlan 논문은 실행 중 예측하지 못한 교란과 목표 변경 때문에 기존 선택이 무효해지는 문제를, 관측 뒤 제한시간 시뮬레이션 탐색을 반복해 교란 후 수행 성능을 회복했으며, 외생 사건을 미리 예측하지 않아도 현재 상태에서 다시 판단하는 구조로 대응할 수 있다는 통찰을 준다.

#### 풀려는 문제와 사용 상황

환경 상태를 관측하면서 제한된 계산량으로 다음 행동을 결정하고, 예측하지 못한 교란이나 목표 변경에도 행동 선택을 갱신한다. OnPlan은 특정 로봇용 planner 하나보다 온라인 시뮬레이션 기반 계획의 공통 구조를 제시하는 프레임워크다. 이산 rescue 도메인의 MCTS와 연속 공간의 Cross Entropy Open Loop Planning을 각각 다룬다. 이 리뷰는 외생 교란 비교에 해당하는 이산 실험을 중심으로 읽는다. [PDF 6쪽](E02_2016_Belzner_OnPlan.pdf#page=6), [PDF 14쪽](E02_2016_Belzner_OnPlan.pdf#page=14).

#### 입력과 출력

**입력**

관측 상태, 가능한 행동, 전이 시뮬레이터, reward 함수, horizon, 계획·실행 호출 인터페이스와 탐색 예산이다. 어떤 task를 어떤 하위 task로 수행하는지에 관한 계층적 methods는 필수 입력이 아니다.

**출력**

갱신한 선택 전략과 현재 실행할 행동이다. 프레임워크 수준의 strategy와 매번 실행되는 한 행동을 구분해야 한다. Rescue 실험의 평가는 피해자를 안전한 장소로 옮기는 정도와 reward다. 모든 필수 목표를 시간 내 완수하는 이진 성공 조건과 같지 않다.

#### 방법과 기여

관측과 시뮬레이션 기반 strategy 개선을 반복하고, 행동이 필요해지면 현재 선택을 실행한다. MCTS 인스턴스는 미래 전이를 rollout하고 UCT로 후보를 선택한다. 다른 시뮬레이션 기반 planner를 같은 온라인 구조에 연결할 수 있다는 점이 중심이다. [PDF 6쪽](E02_2016_Belzner_OnPlan.pdf#page=6), [PDF 9쪽](E02_2016_Belzner_OnPlan.pdf#page=9), [PDF 14쪽](E02_2016_Belzner_OnPlan.pdf#page=14).

#### 관측·시간과 온라인 결정

Rescue 환경의 이동·소화·피해자 집기·내려놓기는 단위시간 행동이고 확률적으로 실패한다. 이와 별도로 20 step마다 운반 중인 피해자를 떨어뜨리고 화재 수를 늘리는 교란을 주입한다. **그 교란은 계획 시뮬레이터가 예측하는 전이가 아니다.** 관측된 새 상태에서 다음 탐색을 진행한다. 행동 모델의 확률성과 모델 밖 교란을 구분했다는 점이 핵심이다. [PDF 15쪽](E02_2016_Belzner_OnPlan.pdf#page=15), [PDF 17쪽](E02_2016_Belzner_OnPlan.pdf#page=17), [PDF 18쪽](E02_2016_Belzner_OnPlan.pdf#page=18), [PDF 19쪽](E02_2016_Belzner_OnPlan.pdf#page=19).

#### 실험과 검증 범위

매 행동에 0.2초의 탐색시간을 사용하고 깊이 20의 설정을 평가한다. 기본 구조·구호 성능, 예상하지 못한 교란 이후의 회복, 실행 도중 reward 목표의 변경을 각각 확인한다. 목표 변경 실험은 낮은 화재 수를 선호하다가 피해자의 안전한 운반을 선호하도록 reward를 바꾼다. [PDF 15쪽](E02_2016_Belzner_OnPlan.pdf#page=15), [PDF 18쪽](E02_2016_Belzner_OnPlan.pdf#page=18).

이는 사건의 미래 실현값을 몰라도 현재 상태에서 반복 탐색해 회복할 수 있음을 보여준다. 피해자가 안전한 비율의 회복은, 모든 교란 시나리오에서 전체 임무가 성공한다는 보장으로 읽을 수 없다.

#### 한계와 확인 범위

교란 대응 실험은 단위시간 행동을 사용하는 rescue 도메인이다. 일반 프레임워크와 연속 공간 planner의 표현력, 이 이산 실험이 검증한 범위를 구분한다. 행동당 0.2초는 실험 설정이며 모든 문제 크기에 대한 응답시간 보장은 아니다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 6쪽](E02_2016_Belzner_OnPlan.pdf#page=6) · [PDF 9쪽](E02_2016_Belzner_OnPlan.pdf#page=9) · [PDF 14쪽](E02_2016_Belzner_OnPlan.pdf#page=14) · [PDF 15쪽](E02_2016_Belzner_OnPlan.pdf#page=15) · [PDF 17쪽](E02_2016_Belzner_OnPlan.pdf#page=17) · [PDF 18쪽](E02_2016_Belzner_OnPlan.pdf#page=18) · [PDF 19쪽](E02_2016_Belzner_OnPlan.pdf#page=19).

<a id="paper-e03"></a>

### E03 · Relational Reinforcement Learning for Planning with Exogenous Effects

[전체 비교](#review-overview) · [로컬 PDF, 44쪽](E03_2017_Martinez_Exogenous_Effects.pdf) · [서지·공식 출처](https://www.jmlr.org/papers/v18/16-326.html)

**서지정보:** David Martínez; Guillem Alenyà; Tony Ribeiro; Katsumi Inoue; Carme Torras (2017). *Journal of Machine Learning Research*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** Martínez 등의 논문은 행동과 무관한 변화를 행동 효과에 섞어 학습하면 모델이 중복되고 일반화가 어려워지는 문제를, 관계형 행동·외생 효과의 분리 학습과 PROST 계획으로 완화해 실험 보상을 개선했으며, 사건 대응의 성능은 탐색기뿐 아니라 변화의 원인을 나누는 모델 구조에도 달려 있다는 통찰을 준다.

이 논문은 외생 변화를 단순 잡음으로 취급하지 않고 **행동 효과와 분리해 학습하는 모델**의 가치를 보여준다. 그 모델로 온라인 행동 선택도 하지만, 핵심 기여를 새로운 온라인 탐색 알고리즘이라고 쓰면 부정확하다. 탐색기는 PROST를 사용한다.

#### 풀려는 문제와 사용 상황

같은 행동 후 서로 다른 상태가 관측될 때, 어느 변화가 행동의 불확실한 결과이고 어느 변화가 외부 과정 때문인지 함께 설명할 관계형 전이 모델을 학습한다. 새 식기가 도착하고 다른 주체가 식기 더미를 회수하는 동안 로봇이 테이블을 정리하는 사례가 중심이다. [PDF 2쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=2), [PDF 31쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=31).

#### 입력과 출력

**입력**

관측한 state-action-state 전이, 관계형 객체·술어·행동 표현, 알려진 reward와 학습·탐색 설정이다. V-MIN에서는 학습이 충분하지 않은 상황에 교사의 시연을 요청할 수 있다.

**출력**

일반화된 확률적 action/exogenous 연산자와 현재 수행할 다음 행동이다. 모델 학습의 출력과 planner의 출력이 별개임을 구분해야 한다. 상태·모델이 갱신되면 다음 행동도 바뀐다.

#### 방법과 기여

Probabilistic LFIT와 모델 선택으로 관측 전이를 설명하는 규칙·확률을 찾는다. 효과를 action과 exogenous로 분리해 관계형 모델을 구성한다. V-MIN의 Algorithm 4는 모델 갱신 → 계획 → 실제 행동 또는 교사 요청 → 관측 → 데이터 추가를 반복한다. PROST가 현재 모델로 행동을 고른다. [PDF 22쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=22).

이 분리가 필요한 이유는 행동과 무관하게 생긴 사건까지 각 행동의 효과에 붙이면 연산자가 불필요하게 늘고 데이터의 일반화가 어려워지기 때문이다. 외생 과정의 독립 구조를 학습하면 다른 행동을 고를 때도 그 예측을 재사용할 수 있다.

#### 관측·시간과 온라인 결정

새 식기 도착과 준비한 더미의 회수는 로봇이 명령한 행동의 결과와 구분된다. 학습된 모델은 이들이 일어날 확률을 예측하며, 실제 발생은 상태 관측으로 반영한다. 따라서 발생 후에만 대응하는 HOPS·OnPlan과는 planner에 제공하는 지식이 다르다. [PDF 31쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=31), [PDF 34쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=34).

#### 실험과 검증 범위

테이블 정리 실험은 점차 어려운 배치에서 학습·교사 요청을 평가한다. 별도 비교는 외생 효과를 분리한 모델과 분리하지 않은 모델을 사용한다. 보고된 reward는 각각 −119와 −136이며, 미래 사건을 미리 알고 만든 참고 행동열은 −99다. 이 참고 행동열은 온라인 planner와 정보 조건이 다르다고 논문도 설명한다. [PDF 34쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=34), [PDF 35쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=35).

외생 효과를 분리하지 않은 모델의 action 연산자는 20개, 분리한 모델은 action 8개와 exogenous 11개다. 이 수치와 reward는 해당 비교의 결과이며 일반적인 성능 차이의 보장은 아니다. 실험 전 skill 성공률을 높여 학습을 단순화했고, 식기 더미 회수는 사람이 대신 수행했다. 교사의 시연 도움도 결과 해석에 포함해야 한다.

#### 한계와 확인 범위

객체·literal·외생 효과가 늘면 필요한 데이터와 학습 계산량도 증가한다. 실험에는 교사의 시연과 사람의 식기 회수 도움이 포함되며, skill 성공률을 높인 조건에서 학습을 평가했다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 2쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=2) · [PDF 22쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=22) · [PDF 31쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=31) · [PDF 34쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=34) · [PDF 35쪽](E03_2017_Martinez_Exogenous_Effects.pdf#page=35).

<a id="paper-e04"></a>

### E04 · Probabilistic Planning for Robotics with ROSPlan

[전체 비교](#review-overview) · [로컬 PDF, 12쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf) · [서지·공식 출처](https://upcommons.upc.edu/entities/publication/8713fe6f-85c3-4524-a6b2-fa71a68c9bee)

**서지정보:** Gerard Canal; Michael Cashmore; Senka Krivić; Guillem Alenyà; Daniele Magazzeni; Carme Torras (2019). *TAROS*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** Probabilistic ROSPlan 논문은 확률적 계획 모델과 실제 로봇의 관측·실행을 연결하기 어렵다는 문제를, RDDL 지식베이스·PROST·온라인 dispatcher의 통합으로 다뤄 사무실 로봇의 계획·실행을 시연했으며, 실제 관측과 실행 보고를 다음 계획에 되돌리는 연결이 로봇 계획 시스템의 핵심이라는 통찰을 준다.

기여는 온라인 확률 planner를 실제 ROS의 상태 관측·행동 실행과 연결한 구현에 있다. **외생 상태를 관측해 다음 결정에 반영하는 경로**를 확인하는 데 유용하지만, PROST와 별개의 탐색 알고리즘으로 세거나 실험에서 모든 종류의 확률적 행동 실패를 검증했다고 쓰면 안 된다.

#### 풀려는 문제와 사용 상황

ROSPlan이 확률적 전이를 쓰는 planner와 통신하고, 실제 로봇의 관측·실행 결과에 따라 다음 행동을 받도록 확장한다. 사무실에서 로봇이 출력물을 가져오며 프린터 점유와 도움을 줄 사람의 출현이 불확실한 상황이다. [PDF 4쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=4), [PDF 8쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=8).

#### 입력과 출력

**입력**

RDDL domain, 현재 symbolic 상태, reward·horizon·discount, 센서 정보와 fluent의 대응, 실제 실행 가능한 행동 인터페이스다.

**출력**

각 round에서 실행할 다음 행동과 관측을 반영한 knowledge base다. 실험에서는 PROST가 행동을 선택한다. 전체 임무의 행동 일정이나 모든 상황을 포함하는 정책을 한 번에 반환하는 구조가 아니다.

#### 방법과 기여

RDDL에 맞는 knowledge base·문제 생성기·online dispatcher를 추가한다. Dispatcher가 현재 상태를 planner로 보내고, 반환된 행동을 실제 로봇에 실행시킨 뒤 새 상태를 반영한다. Action 관련 효과와 행동에 속하지 않는 exogenous 효과를 구분해 관리한다. [PDF 4쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=4), [PDF 5쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=5), [PDF 6쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=6).

이 구조의 의미는 planner의 예측 state와 실제 state 사이의 연결을 제공한다는 것이다. 계획 모델에서 확률적으로 성공했다고 샘플링한 결과를 실제 로봇 상태로 바로 간주하는 대신 센서와 실행 보고를 통해 갱신하는 구현을 본다.

#### 관측·시간과 온라인 결정

프린터가 점유되어 있는지, 도움을 줄 사람이 있는지가 확률적으로 바뀐다. RDDL 모델은 이 불확실성을 표현하고 매 round 관측 상태를 받아 다음 선택을 갱신한다. 일반 인터페이스가 확률적 action 효과를 지원한다는 사실과, 실험이 별도의 robot action failure와 외생 변화를 함께 분리 검증했다는 주장은 다르다.

#### 실험과 검증 범위

실제 사무실 로봇에서 확률적 계획과 실행 통신을 연결했다. 해당 실험의 확률 fluent는 사람 존재와 프린터 점유이며, 사람 존재·용지 적재 감지의 일부는 시뮬레이션했다. [PDF 8쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=8), [PDF 9쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=9). 따라서 현실의 불확실성을 전부 센싱한 실험으로 읽기보다 온라인 planner 연결의 실행 가능성을 확인한 사례로 읽는다.

#### 한계와 확인 범위

시스템 통합과 로봇 실행을 확인한 연구이며 새 탐색 알고리즘의 성능 우위를 입증한 연구로 읽지 않는다. 사람 존재·용지 감지의 일부는 시뮬레이션했다. 저장본은 저자 원고 12쪽이므로 출판사 판의 인쇄 쪽수와 구분한다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 4쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=4) · [PDF 5쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=5) · [PDF 6쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=6) · [PDF 8쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=8) · [PDF 9쪽](E04_2019_Canal_Probabilistic_ROSPlan.pdf#page=9).

<a id="paper-e05"></a>

### E05 · Acting and Planning Using Operational Models

[전체 비교](#review-overview) · [로컬 PDF, 8쪽](E05_2019_Patra_RAEplan.pdf) · [서지·공식 출처](https://ojs.aaai.org/index.php/AAAI/article/view/4764)

**서지정보:** Sunandita Patra; Malik Ghallab; Dana Nau; Paolo Traverso (2019). *AAAI*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** RAEplan 논문은 상황에 맞지 않는 반응형 method 선택이 실패와 재시도를 늘리는 문제를, operational methods와 확률적 command 결과의 Monte Carlo 평가로 완화해 비교 실험의 효율·재시도를 개선했으며, 실행 절차 안에서도 대안의 미래 결과를 탐색하는 것이 유용한 planning이 된다는 통찰을 준다.

RAEplan은 사람이 준 operational methods를 실제로 시뮬레이션하며 현재 task의 방법을 온라인 선택하는 선행 연구다. **계층적 refinement도 탐색 기반 planning이며**, 고정 규칙을 그대로 실행하는 것과 다르다. 이후 UPOM과의 차이는 문제를 전혀 새로 만든 것보다 탐색·계산 방식의 변화에서 읽어야 한다.

#### 풀려는 문제와 사용 상황

비결정적 command 결과와 실행 중 변화가 있는 환경에서 현재 task/event를 어떤 방법으로 수행할지 결정한다. 행동 모델과 실행 코드의 표현 차이를 줄이기 위해 planning과 acting이 같은 operational methods를 쓴다. 수집·탐사·문 열기·산업 환경을 평가한다. [PDF 1쪽](E05_2019_Patra_RAEplan.pdf#page=1), [PDF 2쪽](E05_2019_Patra_RAEplan.pdf#page=2), [PDF 5쪽](E05_2019_Patra_RAEplan.pdf#page=5).

#### 입력과 출력

**입력**

현재 상태, task/event, 실행 중 refinement stack, 적용 조건과 분기·반복을 포함한 methods, command 결과 샘플러와 비용, method 수 b·결과 샘플 수 k다. Methods와 action simulator를 사람이 제공한다.

**출력**

현재 task에 적용할 method instance다. RAE가 그 본문을 진행하며 하위 task에 대해 다시 선택하고 primitive command를 실행한다. 실패하면 현재 상태에서 다른 방법을 찾는다. 목표 상태와 primitive action만으로 아무 행동열이나 합성하는 입력 형식과는 다르다.

#### 방법과 기여

RAEplan은 가능한 methods와 확률적 command 결과를 Monte Carlo로 평가한다. 실패의 비용을 다루기 위해 reciprocal cost 기반 efficiency를 사용하고 기대 효율이 좋은 method를 고른다. b는 methods를 얼마나 살펴볼지, k는 command 결과를 얼마나 샘플링할지 결정한다. b·k가 커지면 탐색 비용이 빠르게 늘어난다. [PDF 4쪽](E05_2019_Patra_RAEplan.pdf#page=4), [PDF 5쪽](E05_2019_Patra_RAEplan.pdf#page=5), [PDF 6쪽](E05_2019_Patra_RAEplan.pdf#page=6).

2019 구현은 RAE가 planner의 반환을 기다린다. Online이라는 용어를 실시간 병렬 반응과 동일시하면 안 된다. 다음 method를 실행 도중 고른다는 의미는 확인되지만 2020의 UCT 기반 anytime 구조와 같은 알고리즘은 아니다. [PDF 2쪽](E05_2019_Patra_RAEplan.pdf#page=2).

#### 관측·시간과 온라인 결정

수집 중 긴급 사건과 산업 환경의 설비 손상 등 동적인 상황에서 RAE의 상태·event 처리와 method 선택을 결합한다. 외생 사건이 온다는 사실과 rollout이 그 사건을 미래에 생성·예측한다는 사실을 분리해서 읽는다. RAE 계열의 이 구분은 2021 종합판에서 더 명시된다.

#### 실험과 검증 범위

b·k 설정과 순수 reactive RAE를 비교하여 efficiency와 retry가 어떻게 달라지는지 평가한다. k=0은 planning 없이 reactive하게 수행하는 설정이다. 계산을 더 써서 미리 대안을 평가하면 실패 후 retry를 줄일 수 있지만, methods가 적은 도메인의 결과를 큰 행동 공간의 성능으로 확대할 수 없다. [PDF 6쪽](E05_2019_Patra_RAEplan.pdf#page=6), [PDF 7쪽](E05_2019_Patra_RAEplan.pdf#page=7).

#### 한계와 확인 범위

대안은 제공한 operational methods에 의해 제한되며 절차 지식과 command sampler가 필요하다. Retry는 변경된 현재 상태에서 대안을 고르는 것이고 이미 발생한 효과를 되돌리는 상태 backtracking은 아니다. Method 수와 결과 표본 수가 늘면 탐색 비용도 증가한다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E05_2019_Patra_RAEplan.pdf#page=1) · [PDF 2쪽](E05_2019_Patra_RAEplan.pdf#page=2) · [PDF 4쪽](E05_2019_Patra_RAEplan.pdf#page=4) · [PDF 5쪽](E05_2019_Patra_RAEplan.pdf#page=5) · [PDF 6쪽](E05_2019_Patra_RAEplan.pdf#page=6) · [PDF 7쪽](E05_2019_Patra_RAEplan.pdf#page=7).

<a id="paper-e06"></a>

### E06 · Integrating Acting, Planning, and Learning in Hierarchical Operational Models

[전체 비교](#review-overview) · [로컬 PDF, 10쪽](E06_2020_Patra_UPOM.pdf) · [서지·공식 출처](https://ojs.aaai.org/index.php/ICAPS/article/view/6743)

**서지정보:** Sunandita Patra; James Mason; Amit Kumar; Malik Ghallab; Paolo Traverso; Dana Nau (2020). *ICAPS*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** UPOM 2020 논문은 method와 행동 결과를 폭넓게 탐색하는 RAEplan의 계산 부담을, UCT와 학습한 method 선택·말단 평가의 결합으로 줄여 실험의 효율·성공률을 개선했으며, 같은 실행 모델에서도 어느 대안에 계산을 집중하는지가 의사결정 품질을 바꾼다는 통찰을 준다.

2019 RAEplan의 탐색 부담을 줄이기 위해 UCT 계열 method 선택과 학습을 결합한 연구다. Anytime 설계가 중요한 기여지만, **실험은 호출당 최대 5분을 허용**했다. 짧은 주기의 online temporal planning 요구를 충족했다고 판단하려면 자체 계산 예산에서 다시 비교해야 한다.

#### 풀려는 문제와 사용 상황

동적 실행 환경의 현재 task와 refinement context에서 유용한 method를 빠르게 찾고, 학습한 method 선택기·평가 함수로 반복 탐색을 돕는다. RAEplan과 같은 operational model 기반 planning 계열이다. [PDF 1쪽](E06_2020_Patra_UPOM.pdf#page=1), [PDF 4쪽](E06_2020_Patra_UPOM.pdf#page=4).

#### 입력과 출력

**입력**

현재 상태·task·refinement stack, operational methods, 확률적 command sampler, utility, rollout·깊이 설정, 선택적으로 학습된 method policy·heuristic이다.

**출력**

현재 적용할 method instance다. 탐색이 중단되면 현재 가장 좋은 선택을 반환하는 anytime 선택기를 제공한다. 여기서 중단되는 것은 **계산 절차**이며 물리 행동의 조건부 중단과 다르다.

#### 방법과 기여

UPOM은 method 대안을 UCT로 선택하고 command 결과를 샘플링하여 utility를 백업한다. Learnπ는 task·상태로 method를 추천하고 LearnH는 깊이 제한 말단의 평가를 돕는다. 일반 선택 알고리즘은 progressive deepening을 기술하지만, **이 논문의 실험은 고정 rollout·깊이 설정을 사용하고 progressive deepening을 사용하지 않았다고 명시**한다. 제안 알고리즘과 실제 평가 설정을 구분해야 한다. [PDF 4쪽](E06_2020_Patra_UPOM.pdf#page=4), [PDF 5쪽](E06_2020_Patra_UPOM.pdf#page=5), [PDF 6쪽](E06_2020_Patra_UPOM.pdf#page=6).

#### 관측·시간과 온라인 결정

실행 도메인에는 탐사 중 동물 등장·긴급 사건 등의 변화가 있다. RAE가 현재 task/event를 진행하는 중 UPOM으로 method를 선택한다. 이는 사건 대응을 포함한 online refinement planning이다. 미래 사건의 알려진 확률 모델을 rollout에 넣는 PROST 방식과 같다고 가정하지 않는다.

#### 실험과 검증 범위

네 개 시뮬레이션 도메인에서 reactive RAE·RAEplan·UPOM·학습을 결합한 방식을 efficiency·성공률 등으로 비교한다. 호출당 최대 5분, 최대 1,000 rollouts를 사용한다. 학습으로 online 계산량을 줄이는 실험과, 모델을 실행 중 계속 학습하는 기능을 구분해야 한다. **Incremental online learning은 설명하지만 당시 구현하지 않았다고 밝힌다.** [PDF 7쪽](E06_2020_Patra_UPOM.pdf#page=7), [PDF 8쪽](E06_2020_Patra_UPOM.pdf#page=8), [PDF 9쪽](E06_2020_Patra_UPOM.pdf#page=9).

UPOM의 개선은 같은 actor와 methods를 둔 비교에서 평가하므로 탐색 방식의 기여를 파악하기 좋다.

#### 한계와 확인 범위

정적 domain과 무한 표본에 대한 수렴 논의를 동적 실행의 유한 계산 예산과 구분한다. 실험은 호출당 최대 5분을 허용했고 progressive deepening을 사용하지 않았으며, incremental online learning은 당시 구현되지 않았다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E06_2020_Patra_UPOM.pdf#page=1) · [PDF 4쪽](E06_2020_Patra_UPOM.pdf#page=4) · [PDF 5쪽](E06_2020_Patra_UPOM.pdf#page=5) · [PDF 6쪽](E06_2020_Patra_UPOM.pdf#page=6) · [PDF 7쪽](E06_2020_Patra_UPOM.pdf#page=7) · [PDF 8쪽](E06_2020_Patra_UPOM.pdf#page=8) · [PDF 9쪽](E06_2020_Patra_UPOM.pdf#page=9).

<a id="paper-o04"></a>

### O04 · Deliberative Acting, Planning and Learning with Hierarchical Operational Models

[전체 비교](#review-overview) · [로컬 PDF, 68쪽](O04_2021_Patra_RAE_UPOM.pdf) · [서지·공식 출처](https://arxiv.org/abs/2010.01909v3)

**서지정보:** Sunandita Patra; James Mason; Malik Ghallab; Dana Nau; Paolo Traverso (2021). *Artificial Intelligence*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** RAE+UPOM 2021 논문은 동적 환경에서 반응형 절차 선택만으로 효율적인 작업 수행이 어려운 문제를, RAE의 사건 대응과 UPOM의 확률적 method 탐색을 결합해 해당 도메인의 효율·성공률을 개선했으며, 미래 외생 사건을 예측하지 않아도 실행기의 반응과 행동 결과에 대한 예측 탐색을 함께 활용할 수 있다는 통찰을 준다.

이 폴더의 RAE 계열을 이해하는 중심 문헌이다. **확률적 command 결과·온라인 method 탐색·실행 중 외생 이벤트 대응을 결합**했다는 근거가 있다. 동시에 명시적 시간 모델의 제외, event 처리 위치, concurrency의 구현 범위, 수렴 증명의 가정을 분명히 밝힌다. 이 구분 없이 전부 같은 temporal 문제라고 해도, 단순 actor라 planning이 아니라고 해도 틀린 비교가 된다.

#### 풀려는 문제와 사용 상황

동적이고 행동 결과가 비결정적인 환경에서 현재 task/event를 수행할 method와 매개변수를 online으로 선택한다. Rich operational methods를 planning과 acting에 공유한다. 수색·구조·탐사·전달 등의 도메인에서 task 도착과 환경 사건을 처리한다. [PDF 9쪽](O04_2021_Patra_RAE_UPOM.pdf#page=9), [PDF 29쪽](O04_2021_Patra_RAE_UPOM.pdf#page=29).

#### 입력과 출력

**입력**

관측한 현재 상태와 추상 상태, task/event, refinement stack, 적용 조건과 프로그램 본문을 가진 methods, 확률적 command sampler, utility, 탐색 예산과 학습된 선택·평가 함수다. Methods는 사전에 제공된다.

**출력**

한 번의 Select에서 현재 적용할 method instance다. Actor가 이를 하위 task와 실제 command로 전개한다. 현재 task의 수행 방법을 고르는 출력이다. [PDF 16쪽](O04_2021_Patra_RAE_UPOM.pdf#page=16), [PDF 20쪽](O04_2021_Patra_RAE_UPOM.pdf#page=20).

#### 방법과 기여

RAE가 여러 refinement stack을 관리하며 상태·event·command 결과에 따라 진행한다. UPOM은 methods의 시뮬레이션 실행과 command 샘플링을 UCT 탐색에 결합한다. Efficiency와 success 관련 utility, 학습된 method 선택기·말단 평가를 다룬다. Retry는 현재 상태에서 대안을 선택한다. Rollout 결과를 실제 실행과 혼동하거나 실패 전 상태로 rollback한다고 해석하면 안 된다. [PDF 14쪽](O04_2021_Patra_RAE_UPOM.pdf#page=14), [PDF 17쪽](O04_2021_Patra_RAE_UPOM.pdf#page=17), [PDF 20쪽](O04_2021_Patra_RAE_UPOM.pdf#page=20).

2019·2020과 같은 연구 계열의 종합·확장이다. 같은 주제의 논문 수와 독립적인 새로운 actor/planner 수를 구분해야 한다.

#### 관측·시간과 온라인 결정

**UPOM은 rollout 중 실제 세계의 변화를 관측하지 않고 그 변화의 미래 발생을 시뮬레이션에 넣지도 않는다.** Event는 동시에 살아 있는 RAE 실행 루프에서 처리한다. 따라서 외생 이벤트를 미래 예측에 포함하지 않아도 실행 중 온라인 method planning과 결합한 사례다. [PDF 17쪽](O04_2021_Patra_RAE_UPOM.pdf#page=17).

이는 사건 대응이 전혀 없다는 뜻이 아니다. 다만 미래 사건에 대비한 기대값 최적화와 사건을 관측한 후 현재 context에서 다음 method를 고르는 역할이 다르다.

##### 시간·동시 실행 모델의 범위

저자는 시간 모델을 다루지 않는다고 명시한다. [PDF 5쪽](O04_2021_Patra_RAE_UPOM.pdf#page=5). 여러 root task의 refinement stack을 병행 진행하는 기능은 실제로 있으며, 이를 concurrency가 전혀 없다고 쓰면 부정확하다. 다만 구현에 내장된 일반 충돌·동기화 관리가 없어 methods가 자원 상태 등으로 처리해야 한다. Method 내부 병렬 활동까지 같은 수준으로 구현했다는 결론도 분리해야 한다. [PDF 42쪽](O04_2021_Patra_RAE_UPOM.pdf#page=42).

#### 실험과 검증 범위

Random task 도착과 날씨·잔해·긴급 사건 등을 넣은 실행 실험을 평가한다. 성공률·효율 개선은 해당 methods와 도메인의 근거다. [PDF 29쪽](O04_2021_Patra_RAE_UPOM.pdf#page=29), [PDF 30쪽](O04_2021_Patra_RAE_UPOM.pdf#page=30), [PDF 31쪽](O04_2021_Patra_RAE_UPOM.pdf#page=31).

수렴 증명은 **외생 사건이 없는 static domain, 깊이 cut-off 없음, rollout 수의 극한**을 가정한다. Dynamic 실험과 같은 조건에서의 이론적 성공 보장으로 인용하면 안 된다. [PDF 53쪽](O04_2021_Patra_RAE_UPOM.pdf#page=53).

#### 한계와 확인 범위

명시적 시간 모델은 제외한다. 외생 사건은 실행 RAE에서 처리하며 UPOM rollout에서 미래 사건을 예측하지 않는다. 수렴 증명은 외생 사건이 없는 정적 domain과 표본 수 극한을 가정한다. 저장본은 arXiv v3 저자 원고 68쪽이며 학술지 조판본과 페이지를 구분한다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 5쪽](O04_2021_Patra_RAE_UPOM.pdf#page=5) · [PDF 9쪽](O04_2021_Patra_RAE_UPOM.pdf#page=9) · [PDF 14쪽](O04_2021_Patra_RAE_UPOM.pdf#page=14) · [PDF 16쪽](O04_2021_Patra_RAE_UPOM.pdf#page=16) · [PDF 17쪽](O04_2021_Patra_RAE_UPOM.pdf#page=17) · [PDF 20쪽](O04_2021_Patra_RAE_UPOM.pdf#page=20) · [PDF 29쪽](O04_2021_Patra_RAE_UPOM.pdf#page=29) · [PDF 30쪽](O04_2021_Patra_RAE_UPOM.pdf#page=30) · [PDF 31쪽](O04_2021_Patra_RAE_UPOM.pdf#page=31) · [PDF 42쪽](O04_2021_Patra_RAE_UPOM.pdf#page=42) · [PDF 53쪽](O04_2021_Patra_RAE_UPOM.pdf#page=53).

<a id="paper-e08"></a>

### E08 · Towards Plug’n Play Task-Level Autonomy for Robotics Using POMDPs and Generative Models

[전체 비교](#review-overview) · [로컬 PDF, 14쪽](E08_2022_Wertheim_AOS.pdf) · [서지·공식 출처](https://arxiv.org/abs/2207.09713)

**서지정보:** Or Wertheim; Dan R. Suissa; Ronen I. Brafman (2022). *AREA / EPTCS*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** AOS 논문은 부분관측 로봇의 skill·센서 모델을 실제 코드와 확률 planner에 연결하기 번거로운 문제를, 생성 모델의 코드 자동 생성과 POMCP 연동으로 다뤄 예제와 로봇 작업의 실행을 시연했으며, 상태 추상화·관측·실행 인터페이스를 맞추는 작업이 planner 활용성을 결정한다는 통찰을 준다.

AOS 공개 선행판은 **확률적 skill 결과·online POMCP·외생 전이 모델을 같은 구조에서 지원**한다. Native belief·sensor uncertainty까지 고려한다는 점이 RAE의 현재 상태 기반 refinement와 다른 중요한 모델 선택이다. 다만 이산 step의 전이 구조이며 2024 RA-L 최종판을 대신 읽었다고 해서는 안 된다.

#### 풀려는 문제와 사용 상황

Navigation·perception·manipulation skill을 가진 로봇이 상태를 완전히 알지 못하고 행동·센서가 불확실할 때, 목표를 수행할 skill을 선택한다. 각 skill 코드를 매번 거대한 예외 처리 script로 연결하는 부담을 줄이려는 시스템 연구다. [PDF 1쪽](E08_2022_Wertheim_AOS.pdf#page=1), [PDF 3쪽](E08_2022_Wertheim_AOS.pdf#page=3).

#### 입력과 출력

**입력**

Skill 결과와 관측의 생성 모델을 기술한 GSDL, 추상 모델과 실제 코드의 변수를 연결하는 abstraction mapping, 초기 belief·외생 변화·reward를 기술한 Environment file이다. 문서화된 저수준 skill 구현도 필요하다.

**출력**

현재 belief에서 실행할 다음 skill이다. 실제 관측과 실행 보고로 belief를 갱신한다. Methods의 선택만으로 한정되지 않지만, 가능한 skill과 모델의 범위는 사용자가 정의한다.

#### 방법과 기여

문서화한 skill 모델에서 sampling 코드를 자동 생성해 online POMDP solver POMCP에 연결한다. Abstraction mapping으로 실제 코드의 값과 planner가 쓰는 추상 변수를 연결한다. 기여는 POMCP 자체의 새로운 탐색 규칙보다, 생성 모델 문서화와 코드 연결의 자동화에 있다. [PDF 5쪽](E08_2022_Wertheim_AOS.pdf#page=5), [PDF 6쪽](E08_2022_Wertheim_AOS.pdf#page=6), [PDF 7쪽](E08_2022_Wertheim_AOS.pdf#page=7).

#### 관측·시간과 온라인 결정

전이를 **현재 상태 → 외생 효과 적용 후 상태 → action 적용 후 상태**로 구분한다. Environment file이 외생 영향과 확률을 담고 GSDL은 그 이후 skill 결과를 생성한다. 예제에는 사람이 5% 확률로 로봇을 옮기는 사건과 navigation 실패가 함께 있다. 외생 효과를 미래 모델에 포함한 POMDP 의사결정 구조다. [PDF 6쪽](E08_2022_Wertheim_AOS.pdf#page=6), [PDF 7쪽](E08_2022_Wertheim_AOS.pdf#page=7).

#### 실험과 검증 범위

Tic-tac-toe는 사람의 수를 외생 전이로 모델링한다. Armadillo의 별도 실험은 확률적 pick과 부분 관측·noisy sensing을 평가한다. [PDF 11쪽](E08_2022_Wertheim_AOS.pdf#page=11), [PDF 12쪽](E08_2022_Wertheim_AOS.pdf#page=12). 이들을 서로 합쳐 하나의 동일한 통합 실험으로 쓰지 않는다. 세 조건의 결합은 시스템 모델과 예제에서 확인하고, 각 로봇 실험의 실제 검증 범위는 별도로 구분한다.

#### 한계와 확인 범위

2022 판본은 duration을 무시하는 discrete-step 모델이다. [PDF 6쪽](E08_2022_Wertheim_AOS.pdf#page=6). Tic-tac-toe의 외생 전이 예제와 로봇의 pick·센서 불확실성 실험은 별도 설정이다.

후속판은 *Plug’n Play Task-Level Autonomy for Robotics Using POMDPs and Probabilistic Programs*, IEEE RA-L, 2024, [DOI](https://doi.org/10.1109/LRA.2023.3334682)다. 이 리뷰는 제목이 다른 2022 AREA/EPTCS 공개 원문을 검토했다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E08_2022_Wertheim_AOS.pdf#page=1) · [PDF 3쪽](E08_2022_Wertheim_AOS.pdf#page=3) · [PDF 5쪽](E08_2022_Wertheim_AOS.pdf#page=5) · [PDF 6쪽](E08_2022_Wertheim_AOS.pdf#page=6) · [PDF 7쪽](E08_2022_Wertheim_AOS.pdf#page=7) · [PDF 11쪽](E08_2022_Wertheim_AOS.pdf#page=11) · [PDF 12쪽](E08_2022_Wertheim_AOS.pdf#page=12).

<a id="paper-e07"></a>

### E07 · Enhancing Operational Deliberation in a Refinement Acting Engine with Continuous Planning

[전체 비교](#review-overview) · [로컬 PDF, 9쪽](E07_2023_Turi_OMPAS.pdf) · [서지·공식 출처](https://icaps23.icaps-conference.org/program/workshops/intex/)

**서지정보:** Jérémy Turi; Arthur Bit-Monnot; Félix Ingrand (2023). *ICAPS IntEx 워크숍*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** OMPAS 논문은 반응형 refinement만으로 병렬 작업의 시간·공유 자원을 조정하기 어려운 문제를, operational 프로그램의 chronicle 변환과 Aries 계획으로 다루는 구조를 제시했으나 당시 실험의 성능 우위는 충분히 입증하지 못했으며, 실행 절차에서 계획 제약을 추출하는 연결과 지속적인 온라인 갱신의 검증이 각각 필요하다는 통찰을 준다.

#### 풀려는 문제와 사용 상황

여러 로봇·기계가 공유 자원을 쓰며 동시에 task를 수행할 때, 각 method의 국소적인 reactive 선택만으로 생기는 비효율을 줄인다. 현재 진행 중인 전체 task의 실행을 시간 계획으로 조정하려는 문제다. 공장 물류의 운반·가공과 같은 상황이다. [PDF 1쪽](E07_2023_Turi_OMPAS.pdf#page=1), [PDF 3쪽](E07_2023_Turi_OMPAS.pdf#page=3).

#### 입력과 출력

**입력**

SOMPAS로 기술한 operational methods, 현재 task와 실행 이력, 상태·시간 정보, 로봇·기계의 자원 용량과 사용 조건이다.

**출력**

각 task에 사용할 method, 미정 인자의 값, 공유 자원에 접근할 순서에 관한 조언이다. 내부 planner는 현재 진행 task의 시간 계획을 합성한다. 목적은 실행 가능한 선택을 찾고 전체 makespan을 개선하는 것이다.

#### 방법과 기여

SOMPAS의 프로그램을 flow graph로 분석하고, timed conditions·effects·subtasks를 가진 chronicles로 변환한다. Aries planner가 그 모델을 탐색한다. Acting Manager가 실제로 수행한 선택·시각과 미래 계획의 선택을 같은 구조에 연결한다. Async·await·resource acquire/release도 번역 대상에 포함한다. [PDF 3쪽](E07_2023_Turi_OMPAS.pdf#page=3), [PDF 5쪽](E07_2023_Turi_OMPAS.pdf#page=5), [PDF 6쪽](E07_2023_Turi_OMPAS.pdf#page=6), [PDF 7쪽](E07_2023_Turi_OMPAS.pdf#page=7).

RAE+UPOM의 확률적 rollout과 달리, **operational 언어에서 추출한 시간·자원 계획 모델을 다른 planner로 푼다**는 연결이 중요하다. Actor가 stochastic command outcomes를 받을 수 있다는 문장만으로 planner가 그 결과 분포를 탐색한다고 결론 낼 수 없다. [PDF 2쪽](E07_2023_Turi_OMPAS.pdf#page=2).

#### 관측·시간과 온라인 결정

제안 구조는 새 task·상태·인자·시각의 갱신을 planner에 보내고 계속 유효한 계획을 찾도록 설계한다. 그러나 구조 설명과 당시 실험 구현을 구분해야 한다.

**§6의 구현은 Plan-Exec 방식**이다. 하나의 high-level task를 받아 planner가 전체 실행 경로를 먼저 만들 때까지 기다리고, 이후 그 계획으로 실행을 안내한다. 선택이 더 이상 적용되지 않으면 reactive 알고리즘을 사용한다. 실행 이력으로 planner를 계속 갱신하는 데에는 추가 구현이 필요하다고 밝힌다. [PDF 7쪽](E07_2023_Turi_OMPAS.pdf#page=7), [PDF 8쪽](E07_2023_Turi_OMPAS.pdf#page=8).

#### 실험과 검증 범위

Gobot Sim에서 작은 package 처리 문제를 reactive 전략들과 비교한다. 저자들은 planner 사용의 성능 우위를 충분히 보여주지 못했으며, robot/machine failure와 무작위 새 package 도착이 없는 단순한 simulator가 한계라고 설명한다. 행동시간도 1초 단위로 단순화했다. 작은 instance에서 최초 계획은 수 ms, 최적 계획은 수 초라는 결과가 있지만 continuous 재탐색의 실시간 성능을 검증한 결과는 아니다. [PDF 8쪽](E07_2023_Turi_OMPAS.pdf#page=8).

#### 한계와 확인 범위

2023 논문은 continuous 갱신 구현이 미완성임을 밝힌다. 실험은 고장과 무작위 새 package 도착이 없는 단순한 simulator를 사용했고 planner의 성능 우위를 충분히 보이지 못했다. 이후 공개 소프트웨어의 기능과 이 판본의 검증 범위를 구분한다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E07_2023_Turi_OMPAS.pdf#page=1) · [PDF 2쪽](E07_2023_Turi_OMPAS.pdf#page=2) · [PDF 3쪽](E07_2023_Turi_OMPAS.pdf#page=3) · [PDF 5쪽](E07_2023_Turi_OMPAS.pdf#page=5) · [PDF 6쪽](E07_2023_Turi_OMPAS.pdf#page=6) · [PDF 7쪽](E07_2023_Turi_OMPAS.pdf#page=7) · [PDF 8쪽](E07_2023_Turi_OMPAS.pdf#page=8).

<a id="paper-e11"></a>

### E11 · Hierarchical online automated planning for a flexible manufacturing system

[전체 비교](#review-overview) · [로컬 PDF, 9쪽](E11_2024_Dong_Flexible_Manufacturing.pdf) · [서지·공식 출처](https://www.sciencedirect.com/science/article/pii/S0736584524000942)

**서지정보:** Xiaoting Dong; Guangxi Wan; Peng Zeng; Chunhe Song; Shijie Cui; Yiyang Liu (2024). *Robotics and Computer-Integrated Manufacturing*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** HOPS 논문은 외생 사건과 불확실한 로봇 결과 때문에 제조 계획이 어긋나는 문제를, 결과 compilation·FF 재계획·실행 결과의 확률 학습으로 다뤄 ARIAC 시나리오를 처리하고 학습 후 재계획 횟수를 줄였으며, 사건 예측 없이도 관측 후 모델 갱신과 계획 재합성으로 대응할 수 있다는 통찰을 준다.

HOPS는 확률적 행동 결과·온라인 symbolic task/action planning·외생 사건 대응을 같은 시스템에서 결합한다. 이벤트는 미래 예측 대상이 아니라 관측 후 replanning trigger로 사용한다.

#### 풀려는 문제와 사용 상황

제조 주문·로봇 가용성·부품·도구 상태가 실행 중 변하고 로봇 행동 결과도 불확실할 때, 현재 상태에서 작업 할당과 수행 행동열을 다시 합성한다. 상위 task planning은 어느 로봇에 무엇을 맡길지, 하위 action planning은 move·pick·place 같은 symbolic action을 어떤 순서로 실행할지 결정한다. 여기서 action planning을 모션 궤적 제어만 하는 것으로 읽으면 안 된다. [PDF 3쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=3), [PDF 4쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=4).

#### 입력과 출력

**입력**

상태·현재 상태·비결정적 행동·observer·외생 event·목표·전이로 정의한 FMS 문제다. 상태는 task·material·robot·tool을 포함한다. 현재 상태는 완전 관측이며 이벤트 종류는 미리 알고 발생은 무작위라고 가정한다. 행동 결과 prior·관측 데이터와 compilation의 ε를 사용한다. [PDF 2쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=2), [PDF 3쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=3), [PDF 5쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=5).

**출력**

상위는 task 순서와 담당 로봇, 하위는 각 task의 symbolic action sequence다. 사람이 사전에 제공한 대안 methods 중 하나만 선택하는 접근으로 한정되지 않는다. 새 사건이나 예상하지 않은 결과가 관측되면 현재 상태에서 새로운 문제를 만들고 계획한다.

#### 방법과 기여

확률적 행동의 결과 중 하나만 남기는 single-outcome compilation으로 classical planning 문제를 만든다. ε-greedy는 가장 가능성 높은 결과를 선택하거나 무작위 결과를 선택한다. 실험에서 사용하는 classical planner는 **Fast-Forward(FF)**다. 실행 데이터를 모아 MAP 추정으로 결과 확률을 갱신한다. [PDF 4쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=4), [PDF 5쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=5), [PDF 7쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=7).

이것은 전체 stochastic policy를 직접 탐색하는 방법과 계산 방식이 다르다. 가장 가능성 높은 개별 결과를 채택한다고 전체 계획의 성공확률이 전역 최적이거나 모든 사건에서 성공한다는 보장이 생기지는 않는다. 확률적 모델을 이용하는 근사 online planning으로 읽는다.

#### 관측·시간과 온라인 결정

Algorithm 1은 외생 사건과 compilation에서 제외된 행동 결과를 event tokens로 둔다. 본문은 token 자체가 planning problem 해결에 참여하지 않고 **재탐색을 시작하는 trigger**라고 명시한다. 긴급 주문·robot breakdown은 task 할당을, gripper·part 문제 등은 하위 행동 계획을 바꾸게 한다. [PDF 4쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=4).

현재 실행과 관측에 따라 symbolic 계획을 다시 탐색하므로 사용자가 묻는 online task planning에 해당한다. 별도의 고정 복구 script가 있다는 사실만을 근거로 그 범주에 넣은 것이 아니다. 다만 이벤트 분류·감지 규칙 자체는 도메인 지식으로 제공한다.

##### 시간·동시 실행 모델의 범위

2026-10-28 원문 재확인. **논문에 제시된 계획 모델은 classical 상태 전이와 행동 순서 계획이며, duration·시작/유지/종료 조건을 명시한 durative temporal planning 모델은 제시하지 않는다.** 이 판정은 FF라는 이름뿐 아니라 문제 정식화·compilation·출력·PDDL 예제를 함께 대조한 결과다.

| 확인 대상 | 원문에서 제시한 내용 | 시간 모델에 대한 판정 |
|---|---|---|
| §3.2 Definition 3.1, PDF 3쪽 | 행동을 precondition과 확률적 effects로 정의 | Duration과 구간별 start/overall/end 조건을 가진 행동 정의가 아님 |
| §4.2 Algorithm 1, PDF 4쪽 | 선택한 outcome으로 classical planning 문제 생성; event token은 재계획 trigger | 시간 구간·행동 중첩 제약을 추가하는 compilation은 제시하지 않음 |
| §4.1·§4.4, PDF 4–5쪽 | 시간 제약을 설명에서 언급하지만 결과는 로봇이 배정된 task sequence와 로봇별 action sequence | 저자들이 부르는 coarse-grained schedule은 작업 배정·순서이며 수치 시작·종료 시각을 찾는 스케줄 정의가 아님 |
| §5.3, PDF 6–7쪽 | 상위 task action은 배정을 나타내는 가상 연산; 예제는 `:action kitting`의 precondition/effect; planner는 Fast-Forward | 제시한 구현은 classical action sequence 생성 |

따라서 외생 사건 후 계획을 재합성하는 기능과, 행동 지속시간·중첩·유지 조건·deadline을 후보 계획의 제약으로 검사하는 temporal scheduling을 구분한다. 여러 로봇이 물리적으로 동시에 움직일 수 있는 시스템이라는 사실은 별개다. Fig. 6–7의 실행·시스템 시간도 개별 탐색 호출의 지연과 구분한다. [PDF 3쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=3), [4쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=4), [5쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=5), [7쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=7).

#### 실험과 검증 범위

ARIAC 2022 결선의 12개 시나리오를 사용한다. 긴급 주문·로봇 고장·faulty gripper·sensor·부품·human obstacle 등이 포함된다. 같은 시스템의 `pick_part`는 centered/non-centered 두 확률적 결과를 갖는다. **실험의 비결정적 행동은 pick_part 하나**라고 한정한다. [PDF 6쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=6), [PDF 7쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=7).

20개 표본마다 확률을 갱신하고 총 1,000개를 수집한다. HOPS는 benchmark를 통과하며 수동으로 많은 경우를 처리한 Reaper 시스템에 가까운 점수를 보고하지만 추가 계획시간 때문에 더 오래 걸린다. 확률 학습 후 replanning 수가 감소한다. Offline 비교는 동적 사건이 없는 ka_d에 한정한다. [PDF 7쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=7), [PDF 8쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=8).

이 실험은 자동 planning으로 수작업의 예외 시나리오 작성을 줄일 수 있음을 뒷받침한다. 12개 시나리오의 결과는 해당 실험 조건에서 해석한다.

#### 한계와 확인 범위

실험에서 비결정적으로 모델링한 행동은 pick_part 하나이며 사건 종류는 사전에 정의된다. 결과 확률 학습 뒤 재계획 횟수가 줄었지만 추가 계획시간으로 실행이 길어지는 비용도 있었다. Offline 비교는 동적 사건이 없는 시나리오에 한정된다. [PDF 8쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=8).

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 2쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=2) · [PDF 3쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=3) · [PDF 4쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=4) · [PDF 5쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=5) · [PDF 6쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=6) · [PDF 7쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=7) · [PDF 8쪽](E11_2024_Dong_Flexible_Manufacturing.pdf#page=8).

<a id="paper-e09"></a>

### E09 · Acting and Planning with Hierarchical Operational Models on a Mobile Robot: A Study with RAE+UPOM

[전체 비교](#review-overview) · [로컬 PDF, 6쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf) · [서지·공식 출처](https://arxiv.org/abs/2507.11345)

**서지정보:** Oscar Lima; Marc Vinci; Sunandita Patra; Sebastian Stock; Joachim Hertzberg; Martin Atzmüller; Malik Ghallab; Dana Nau; Paolo Traverso (2025). *ECMR*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** RAE 실제 로봇 2025 논문은 시뮬레이션의 method 선택만으로 실제 지각·이동·조작 실패에 대응하기 어려운 문제를, 실행 인터페이스와 부분 효용·재시도 처리를 보완해 물체 수집과 실패 대응을 시연했으며, 실행 결과를 감지하는 능력과 현실에 맞는 평가 모델이 복구 품질을 좌우한다는 통찰을 준다.

2021 RAE+UPOM을 실제 mobile manipulator에 적용하고 perception·navigation·arm 실패 사례를 분석한 후속 연구다. **실제 로봇의 실패 대응에 대한 근거는 있지만, 별도 외생 상태 교란 실험까지 보여준 것으로 확대하지 않는다.** 작은 통제된 실험에서 드러난 모델·시뮬레이터와 실제 실행의 간극이 읽을 가치가 크다.

#### 풀려는 문제와 사용 상황

알려진 종류의 물체들이 여러 테이블의 미지 위치에 있을 때 탐색·인식·운반한다. 제한된 시간 비용 안에서 가치 높은 물체를 수집할 방법을 고른다. 모든 물체·제약의 충족이 성공인 goal-oriented 문제보다 **수집 utility 최대화**에 가깝다. [PDF 1쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=1), [PDF 2쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=2).

#### 입력과 출력

**입력**

현재 상태·task, Python operational methods, command별 simulator·추정 비용·성공확률, 물체 reward, 이산 시간 비용 counter의 한도다. 초기 object pose는 unknown이며 관측으로 갱신한다. Methods와 가벼운 simulator는 사람이 만든다.

**출력**

현재 task를 수행할 method와 인자, 이어서 실제 실행할 command다. 어떤 테이블·물체·viewpoint를 먼저 택할지 같은 결정이 online 선택에 포함된다.

#### 방법과 기여

RAE는 실행 queue로 command를 보내고 결과·상태 queue를 받는다. UPOM은 실제 command와 쌍을 이루는 시뮬레이션 루틴으로 rollout한다. 실패 시 utility를 무조건 0으로 하지 않고 이미 수집한 효용을 남기며, 같은 method도 지정 횟수까지 재시도할 retry count를 추가한다. [PDF 4쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=4), [PDF 5쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=5).

새 기여를 별개의 MCTS 알고리즘으로 세기보다 **physical integration과 필요한 모델·평가의 수정**으로 읽는 것이 맞다. 동일한 operational methods를 공유해도 각 저수준 command의 결과를 예측할 simulator와 성공 감지는 추가로 준비해야 한다.

#### 관측·시간과 온라인 결정

Task/subtask를 refine할 때 method 인자를 UCT 계열 탐색으로 정하고 실제 command 결과에 따라 이어 간다. 확률적 결과와 online method 선택의 결합은 명시적이다. 반면 시험의 실패는 navigation·perception·arm 동작 문제이며, 사람이 물체를 옮기거나 새 긴급 task를 주입하는 별도 외생 교란 실험은 확인되지 않았다. [PDF 4쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=4), [PDF 5쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=5), [PDF 6쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=6).

#### 실험과 검증 범위

Table II는 6개 trial을 보고한다. 선택당 100 rollouts와 약 1초 계획시간을 제시한다. Box를 여러 물체 운반에 활용하거나 navigation 실패 후 다른 테이블을 고르는 사례가 있다. 약 1초는 이 실험에서의 값이며 모든 instance의 보장된 상한은 아니다. [PDF 5쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=5).

Cable entanglement로 emergency stop이 발생한 trial은 operator가 복구했다. Perception이 물체를 전혀 발견하지 못하면 actor가 그 존재를 몰라 수집하지 못하며 당시 모델에서 처리되지 않는다고 밝힌다. [PDF 5쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=5), [PDF 6쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=6). 따라서 성공 사례만으로 완전 자율 복구나 전체 목표 충족을 주장할 수 없다.

#### 한계와 확인 범위

Time limit은 이산 비용 counter다. 시연은 6개 trial이며 cable entanglement 뒤 operator 복구가 포함된다. 물체를 전혀 감지하지 못하면 actor가 그 존재를 몰라 수집하지 못하는 한계가 있다. [동일 해시의 arXiv v1 사본](E09_2025_Lima_RAE_Mobile_Robot_arXiv_v1.pdf)은 별도 판본으로 집계하지 않는다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=1) · [PDF 2쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=2) · [PDF 4쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=4) · [PDF 5쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=5) · [PDF 6쪽](E09_2025_Lima_RAE_Mobile_Robot.pdf#page=6).

<a id="paper-e12"></a>

### E12 · FLAP: Fireworks algorithm based probabilistic planning

[전체 비교](#review-overview) · [로컬 PDF, 19쪽](E12_2025_Rao_FLAP.pdf) · [서지·공식 출처](https://www.sciencedirect.com/science/article/abs/pii/S156849462500119X)

**서지정보:** Dongning Rao; Shanzhen Yi; Zhihua Jiang (2025). *Applied Soft Computing*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** FLAP 논문은 제한시간의 확률적 탐색에서 여러 planner의 계산을 활용하는 문제를, fireworks 탐색과 look-ahead MCTS의 정보 공유로 다뤄 해당 실험 프로토콜의 보상을 개선했으며, 병렬 계산의 가치는 탐색 정보를 어떻게 공유·선택하는지에 달리고 결과는 실행 프로토콜과 함께 해석해야 한다는 통찰을 준다.

FLAP은 RDDL 확률적 계획의 병렬 탐색·정보 공유에 관한 최근 연구다. 외생 효과가 있는 모델과 단계별 제한시간 실험을 다루지만, **논문이 기술한 대표 다음 상태의 선택·server 갱신을 실제 환경의 관측 후 행동 선택과 같은 전제로 취급하지 않는다.** 이 전제 때문에 HOPS·OnPlan과 같은 직접 online 실행 근거로 묶지 않았다.

#### 풀려는 문제와 사용 상황

동시 action set과 확률적 효과로 상태·행동 공간이 커지는 RDDL 문제에서 추가 계산 자원을 활용해 유한 horizon의 평균 누적 reward를 높인다. 입력은 일반 symbolic 세계 모델이며 실험은 IPPC benchmark다. Mandatory goal을 모두 만족하는 이진 성공이 주된 평가 목적은 아니다. [PDF 1쪽](E12_2025_Rao_FLAP.pdf#page=1), [PDF 2쪽](E12_2025_Rao_FLAP.pdf#page=2).

#### 입력과 출력

**입력**

RDDL 상태·확률 전이·reward·horizon, 여러 planner client, rddlsim server, fireworks와 look-ahead 설정이다. 실험 client는 SOGBOFA 또는 random policy다.

**출력**

Client가 제안한 action set을 바탕으로 선택한 행동과 trace, 그리고 server/planner에 동기화할 대표 다음 상태다. 행동만 반환하고 실제 환경의 결과를 받는 인터페이스로만 요약하면 본문의 한 부분을 빠뜨리게 된다. [PDF 6쪽](E12_2025_Rao_FLAP.pdf#page=6).

#### 방법과 기여

FIrework sTudio(FIT)가 여러 planner의 제안을 모으고 successor를 반복 샘플링한다. Trace를 fireworks/sparks로 표현하고 FWTree를 확장한다. 누적 reward와 sampled graph의 미래 평가를 fitness로 결합하며, look-ahead anytime MCTS 계열 절차로 상태를 평가한다. First-back-then-forward가 탐색 trace의 대안 분기를 확장한다. [PDF 6쪽](E12_2025_Rao_FLAP.pdf#page=6), [PDF 8쪽](E12_2025_Rao_FLAP.pdf#page=8), [PDF 9쪽](E12_2025_Rao_FLAP.pdf#page=9).

새 기여는 확률적 전이 자체보다 여러 planner가 탐색 정보를 공유하는 구성과 탐색 절차다. 여기의 parallel computing과 RDDL의 concurrent action set, 실제 로봇들의 durative concurrent execution은 서로 다른 수준의 병렬성이다.

#### 관측·시간과 온라인 결정

§3은 상태 fluent가 concurrent actions와 exogenous events에 의해 확률적으로 바뀐다고 정의한다. Elevators에는 확률적인 승객 도착이 있다. [PDF 4쪽](E12_2025_Rao_FLAP.pdf#page=4), [PDF 10쪽](E12_2025_Rao_FLAP.pdf#page=10). 따라서 외생 변화와 무관한 deterministic search 연구는 아니다.

반면 §4.1의 9단계 구조는 여러 successor에서 **best-median 상태를 골라 update state 요청으로 IPPC server를 그 상태로 진행시키고 planner에도 배포**한다. §5.3도 대표 상태의 동기화를 다시 설명한다. 이것은 원문에서 확인한 사실이다. [PDF 6쪽](E12_2025_Rao_FLAP.pdf#page=6), [PDF 9쪽](E12_2025_Rao_FLAP.pdf#page=9).

**실행 protocol.** 실제 환경에서는 행동 결과와 외생 사건의 실현값을 환경이 정한다. 대표 successor로 server를 갱신하는 절차를 포함한 실험 결과는 해당 실행 protocol을 전제로 해석한다.

#### 실험과 검증 범위

8개 IPPC 도메인, instance당 75 rounds, step당 0.5초를 사용한다. 4대 PC와 10개 client의 구성, FLAP·simple-max·single planner를 비교한다. 도메인과 client에 따라 개선 정도가 달라진다. [PDF 10쪽](E12_2025_Rao_FLAP.pdf#page=10), [PDF 11쪽](E12_2025_Rao_FLAP.pdf#page=11).

평가 표는 여러 planner·탐색 구성의 reward 비교 근거다. 대표 상태 선택과 server protocol이 다른 실행 조건까지 성능이 그대로 유지된다고 해석할 수 없다. 또한 0.5초는 실험 설정이며 통신·전체 시스템 지연까지 포함한 일반적 상한이라고 확인한 값이 아니다.

#### 한계와 확인 범위

대표 successor로 server를 갱신하는 실험 protocol을 실제 환경이 정한 관측 결과에서 행동을 선택하는 실행과 구분한다. Restart·backtracking은 저장 trace와 시뮬레이션 상태에 대한 탐색 연산이다. Horizon은 step 수다. 저장본은 2025 학술지판 19쪽이며 2024 SSRN 선행판과 구분한다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E12_2025_Rao_FLAP.pdf#page=1) · [PDF 2쪽](E12_2025_Rao_FLAP.pdf#page=2) · [PDF 4쪽](E12_2025_Rao_FLAP.pdf#page=4) · [PDF 6쪽](E12_2025_Rao_FLAP.pdf#page=6) · [PDF 8쪽](E12_2025_Rao_FLAP.pdf#page=8) · [PDF 9쪽](E12_2025_Rao_FLAP.pdf#page=9) · [PDF 10쪽](E12_2025_Rao_FLAP.pdf#page=10) · [PDF 11쪽](E12_2025_Rao_FLAP.pdf#page=11).

<a id="paper-e10"></a>

### E10 · ExoPredicator: Learning Abstract Models of Dynamic Worlds for Robot Planning

[전체 비교](#review-overview) · [로컬 PDF, 41쪽](E10_2026_Liang_ExoPredicator.pdf) · [서지·공식 출처](https://arxiv.org/abs/2509.26255v3)

**서지정보:** Yichao Liang; Dat Nguyen; Cambridge Yang; Tianyang Li; Joshua B. Tenenbaum; Carl Edward Rasmussen; Adrian Weller; Zenna Tavares; Tom Silver; Kevin Ellis (2026). *ICLR*.

리뷰일: 2026-10-26. 페이지는 저장 PDF 기준이다. 모델·알고리즘·실험의 관련 절을 확인했으며 실험 코드는 재실행하지 않았다.

#### 핵심 판단

**한 줄 설명:** ExoPredicator 논문은 행동 사이에도 진행되는 외생 과정의 조건·시간 지연을 추상 계획 모델로 얻기 어려운 문제를, predicate·causal process 학습과 A* 계획으로 다뤄 새로운 객체 수·목표에 대한 작업 수행을 보였으며, 외생 변화를 조건과 시간 구조를 가진 학습 대상으로 표현하면 계획에 활용할 수 있다는 통찰을 준다.

ExoPredicator는 행동과 동시에 진행되는 외생 과정의 시간적 모델을 학습한다. Online learning과 실행 중 매 결정의 제한시간 재탐색을 구분한다.

[사용자 제공 ICLR 2026 학회판](E10_2026_Liang_ExoPredicator_ICLR.pdf)도 41쪽이다. 아래 페이지는 기존 arXiv v3와 동일하다. 두 판본의 추출 텍스트 차이는 arXiv 표지 표시와 부록 참조 표현에서 확인했다.

#### 풀려는 문제와 사용 상황

세계가 agent의 즉각적 행동으로만 바뀌지 않을 때, 지각 state와 frame-by-frame 시간 변화를 그대로 전부 탐색하지 않고 필요한 추상 모델을 학습해 새로운 목표에 일반화한다. 물을 끓이는 동안 다른 조작을 하거나 팬이 공을 움직이는 환경처럼 background dynamics가 있다. [PDF 1쪽](E10_2026_Liang_ExoPredicator.pdf#page=1), [PDF 2쪽](E10_2026_Liang_ExoPredicator.pdf#page=2).

#### 입력과 출력

**입력**

일부 기본 predicate·motor skill·endogenous action 모델, 1–2개의 초기 demonstration과 후속 trajectory, 객체·시각 관측, 새로운 task의 초기 상태·목표다. 외생 구조와 predicate·지연 파라미터를 학습한다.

**출력**

Predicate와 endogenous/exogenous causal process로 이루어진 abstract world model, 그 모델로 탐색한 ground action sequence다. World model 학습 결과와 planning 결과를 구분한다.

#### 방법과 기여

과정은 시작 조건·유지 조건·효과·확률적 지연·강도로 기술된다. LLM이 predicate·과정 조건의 후보를 제안하고 Bayesian model selection·variational inference가 구조와 파라미터를 학습한다. Planner는 big-step transition으로 중요한 추상 변화를 계산하고, 변형 FF heuristic을 쓰는 A*로 action sequence를 찾는다. 필요하면 NoOp로 기다릴 수 있다. [PDF 3쪽](E10_2026_Liang_ExoPredicator.pdf#page=3), [PDF 4쪽](E10_2026_Liang_ExoPredicator.pdf#page=4), [PDF 5쪽](E10_2026_Liang_ExoPredicator.pdf#page=5), [PDF 6쪽](E10_2026_Liang_ExoPredicator.pdf#page=6), [PDF 14쪽](E10_2026_Liang_ExoPredicator.pdf#page=14).

핵심은 “LLM이 계획을 대신 써준다”보다 **배경 과정과 시간 경과까지 추상 모델의 학습 대상으로 삼는다**는 것이다. 전이 모델을 모두 손으로 주는 planner와 모델 제공 조건이 다르다.

#### 관측·시간과 온라인 결정

이 논문의 exogenous는 로봇이 계속 구동하지 않아도 자율 진행되는 과정이다. 로봇이 수도를 열어 시작한 물 채우기도 포함된다고 각주에서 명시한다. 모델에 없던 교란이나 완전히 독립적인 외부 사건만을 뜻하지 않는다. [PDF 3쪽](E10_2026_Liang_ExoPredicator.pdf#page=3).

학습된 모델로 미래 과정과 지연을 예측한다. Online learning loop는 계획·상호작용·모델 학습의 반복이다. **본문에서 확인한 A* action sequence와 이 loop만으로 실행 중 관측마다 receding-horizon search를 한다고 결론 내리지 않았다.** 저수준 skill의 closed-loop 제어가 있다는 것도 상위 task planner의 online 재탐색과 별개다. [PDF 5쪽](E10_2026_Liang_ExoPredicator.pdf#page=5), [PDF 7쪽](E10_2026_Liang_ExoPredicator.pdf#page=7).

#### 실험과 검증 범위

Coffee·Grow·Boil·Domino·Fan의 5개 시뮬레이션 환경에서 새로운 객체 수·목표에 대한 성공률과 모델 학습 요소의 효과를 비교한다. 다양한 외생 과정의 추상 모델을 소량 데이터로 학습한 뒤 planning에 사용할 수 있다는 근거다. [PDF 7쪽](E10_2026_Liang_ExoPredicator.pdf#page=7), [PDF 8쪽](E10_2026_Liang_ExoPredicator.pdf#page=8).

부록 표의 Ours planning time은 도메인별 약 0.85–58.24초로 차이가 크다. 이 값은 환경 간 planning time 비교이며 매 online 결정의 지연 상한이 아니다. Online 학습 iteration의 30–360초도 planning 호출 시간과 분리해야 한다. [PDF 41쪽](E10_2026_Liang_ExoPredicator.pdf#page=41).

#### 한계와 확인 범위

기여의 중심은 시간적 causal process의 추상 모델 학습과 이를 이용한 A* 계획이다. Online model learning과 매 행동마다의 제한시간 재계획은 구분한다. 모델 학습 iteration 시간과 planning time도 별개이며 도메인별 planning time 편차가 크다.

#### 원문 확인 위치

저장 PDF 기준 원문 확인 위치: [PDF 1쪽](E10_2026_Liang_ExoPredicator.pdf#page=1) · [PDF 2쪽](E10_2026_Liang_ExoPredicator.pdf#page=2) · [PDF 3쪽](E10_2026_Liang_ExoPredicator.pdf#page=3) · [PDF 4쪽](E10_2026_Liang_ExoPredicator.pdf#page=4) · [PDF 5쪽](E10_2026_Liang_ExoPredicator.pdf#page=5) · [PDF 6쪽](E10_2026_Liang_ExoPredicator.pdf#page=6) · [PDF 7쪽](E10_2026_Liang_ExoPredicator.pdf#page=7) · [PDF 8쪽](E10_2026_Liang_ExoPredicator.pdf#page=8) · [PDF 14쪽](E10_2026_Liang_ExoPredicator.pdf#page=14) · [PDF 41쪽](E10_2026_Liang_ExoPredicator.pdf#page=41).

<a id="reading-and-evidence"></a>

## 5. 읽는 순서와 검토 기록

### 5.1. 질문별 읽는 순서

| 먼저 확인하려는 질문 | 읽는 순서 | 이유 |
|---|---|---|
| 실제 online symbolic planning이 외생 사건에 대응했나? | [HOPS](#paper-e11) → [OnPlan](#paper-e02) → [RAE+UPOM](#paper-o04) | 새 계획 합성·매 step 행동 탐색·method 탐색의 차이 확인 |
| 사건 예측이 필요한가? | [OnPlan](#paper-e02) → [HOPS](#paper-e11) → [PROST](#paper-e01) | 예측 없이 대응하는 사례와 알려진 모델로 예측하는 사례 비교 |
| RAE 계열에서 무엇이 달라졌나? | [RAEplan](#paper-e05) → [UPOM](#paper-e06) → [AIJ 2021](#paper-o04) → [실제 로봇](#paper-e09) | 탐색 방식·학습·종합 모델·physical integration 구분 |
| 시간·병렬 task와 외생 process를 어떻게 모델링하나? | [OMPAS](#paper-e07) → [ExoPredicator](#paper-e10) | 시간·자원 번역과 background dynamics 학습의 차이 확인 |
| 확률 모델을 실행 코드와 어떻게 연결하나? | [ROSPlan](#paper-e04) → [AOS](#paper-e08) → [RAE 로봇](#paper-e09) | 상태·센서·belief·command simulator의 역할 비교 |
| 외생 모델을 학습하면 무엇이 달라지나? | [Martínez](#paper-e03) → [ExoPredicator](#paper-e10) | 관계형 효과 분리와 시간 지연·과정 학습 비교 |
| 제한시간 탐색과 병렬 계산을 어떻게 개선하나? | [PROST](#paper-e01) → [UPOM](#paper-e06) → [FLAP](#paper-e12) | 초기화·UCT·정보 공유를 보되 실행 protocol의 차이 확인 |

### 5.2. 원문·판본과 검토 기록

논문별 상세 리뷰의 페이지 링크는 같은 폴더 PDF를 가리킨다. E09의 arXiv v1 사본은 기존 E09와 해시가 같고 E10은 arXiv v3와 ICLR 판을 함께 보관한다. O04는 arXiv v3 저자 원고 68쪽이다. ROSPlan은 저자 원고 12쪽, OnPlan은 FACS 2015 개정 논문집의 2016 출판본이다. AOS는 2024 후속판이 아닌 2022 공개 선행판이다.

[초기 7편 수집·해시·페이지 확인](../_metadata/stochastic_exogenous_review_2026-10-26.json) · [최근 6편과 사용자 제공 PDF 확인](../_metadata/recent_stochastic_exogenous_review_2026-10-26.json). 검증 기록의 존재는 실험 재현이나 논문의 주장 전체에 대한 독립 검증을 의미하지 않는다.
