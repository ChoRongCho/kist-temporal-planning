# 읽기 안내: 시간 모델에서 로봇 실행까지

이 안내의 목적은 기존 연구의 확장안을 미리 정하는 것이 아니라, temporal planning의 문제 설정과 해법을 구분해서 공부하는 것이다. ID별 원문·출처는 [SOURCES.md](SOURCES.md)에 있다. 아래의 적용 질문과 비교는 읽기 방향을 잡기 위한 해석이며, 새로운 연구 공백이 입증됐다는 뜻은 아니다.

**처음 읽으며 연구 사이의 관계가 보이지 않는다면:** [Temporal Planning의 계보와 네 축](../review/03_시간_계획의_계보와_연구_지도.md)에서 Action-based·Timeline-based와 공통 시간 추론 도구를 먼저 구분한다. [클릭형 지도](../../asset/review/html/temporal_research_map.html)에서는 큰 계보, 표현·탐색·불확실성·실행의 비교표, 같은 커피 업무의 세 표현, 읽기 순서를 볼 수 있다. 이후 [로봇 업무의 여섯 질문](../review/04_로봇_업무의_여섯_질문.md)으로 현재 연구 환경에 적용한다.

**2026-10-18 추가:** 정해진 근무시간 안에서 동적 업무·외생 이벤트·stochastic duration을 다루는 현재 목표는 [문제 정의](../review/02_연구_문제와_환경_정의.md)와 [집중 리뷰](09_Bounded_Continual_Robot_Planning/REVIEW.md)를 먼저 본다. 직접 비교 순서는 Q02/Q04 → M03/M05 → Q01/U02 → Q08/Q09/Q10이다. 아래는 기존의 기초 학습 경로로 유지한다.

부분 관측과 stochastic duration을 함께 읽을 때는 [연결 설명](../review/05_부분_관측과_확률적_실행시간.md)을 참고한다. **U02 → U07(2008) ↔ Q01**은 concurrent 행동 선택과 시간 추론, **B01 → B05(2023)**는 belief·관측별 정책과 제약을 연결한다. B05를 일반 concurrent online 실행기나 고정 행동열 생성으로 읽지 않는다.

## 1. 기본 어휘와 formulation

요청한 U07·B06(PUMA)·B05·Q01·B07·B08(Garrett)의 비교는 [논문 6편 리뷰](10_Temporal_and_Belief_Planning/REVIEW.md)에 모았다. PUMA의 탐색 경계와 실제 primitive action 실행, HILP의 horizon과 task deadline, TP-MCTS의 고정 duration과 최적성 가정을 특히 구분한다. B07은 본문 미확보 상태다.

**T03 → T01 4장 → F01·F02 → F04** 순서로 읽는다. T04는 교재 복습에, T06은 timeline·hierarchical 모델을 더 깊게 공부할 때 쓴다.

| 모델·관점 | 주로 표현하는 것 | 별도로 필요한 것 | 출발 자료 |
|---|---|---|---|
| STN | 사건 시점 간 차이 제약 `l ≤ t_j − t_i ≤ u` | 어떤 행동을 넣을지, 인과관계·자원 제약 생성 | F01 |
| PDDL2.1 temporal planning | 행동 지속 시간, 시작·종료 조건/효과, 구간 invariant, numeric fluent | 관측·belief·실행 아키텍처는 기본 언어만으로 완결되지 않음 | F02 |
| PDDL+ | 자율 event/process와 연속 상태 변화 | 관측 및 확률 모델, 해당 fragment를 지원하는 solver | F03 |
| Timeline / chronicle / ANML | 시간 구간의 상태, 조건·효과, 계층적 작업 분해 | 구체적인 검색·제약 풀이·실행 방식 | T01 4장, T06, P05 |
| STNU | 제어하지 못하는 지속 시간의 범위와 실행 전략 | 일반적인 행동 선택 및 숨겨진 세계 상태 | U01, U04, U05 |
| CSTNU / CSTNUR | 관측에 따른 조건 분기, 시간 불확실성, 자원 | 일반 확률 belief에 대한 정책 최적화와는 구별 | U03, U06 |
| POMDP / Dec-POSMDP | 상태 belief, 관측, 확률적 결과, 비동기 macro-action | 실제 시각 deadline·자원·구간 invariant를 어떻게 결합할지 | B01, B03, T08 |
| MRTA / scheduling | 누가 무엇을 언제 할지와 자원 배정 | 행동 집합이 고정인지, 분해·대안 선택까지 포함하는지 명시 | M01–M09 |

표의 모델들은 동일한 수준의 경쟁 후보가 아니다. 예를 들어 temporal planner 내부에서 STN을 시간 제약 풀이에 사용할 수 있다. 목표 명세, 행동 모델, 불확실성 모델, 실행 정책을 나눠 읽어야 조합 가능성과 제약이 보인다. [F01, F02, P05, U03, B03](SOURCES.md)

실제 시각을 다루기 위해 모든 것을 일정한 간격의 tick으로 나눌 필요는 없다. 기준 시점 `t0`를 정하고 “15시 이전에 끝내기”를 `t_finish − t0 ≤ D`로 표현할 수 있다. 여기서 `D`는 기준 시각부터 15시까지 같은 단위로 환산한 시간이다. 절대 시각, 상대 duration, planner의 계산 시간은 각각 구분한다. [F01, T03](SOURCES.md)

## 2. 대표 풀이 방식 비교

POPF(P02)를 먼저 읽고, 관심에 따라 분기한다.

- **휴리스틱 탐색:** SAPA(P01), TFD(P06). 상태에 시간 정보를 어떻게 넣고 동시 실행을 다루는지 확인.
- **Partial-order와 numeric 결합:** POPF(P02), COLIN(P03). 계획의 시간적 유연성과 자원 변화 확인.
- **목적함수:** OPTIC(P04). makespan만 줄이는 문제와 soft deadline·선호·시간 의존 비용을 다루는 문제 비교.
- **제약·계층 모델:** FAPE(P05). 작업 분해와 temporal constraints가 어떻게 함께 표현되는지 확인.
- **다른 탐색 구조:** LPG(P07). stochastic local search는 탐색 알고리즘의 성질이며, 환경이 확률적이라는 뜻은 아니다.
- **최근 encoding:** N01 → N02. 기초를 익힌 뒤 temporal-numeric 및 행동 중간 조건·효과로 확장.

F04의 required concurrency를 함께 읽는다. 행동을 순서대로 찾은 뒤 시간을 붙이는 방식이 어떤 언어·문제에서는 가능하고 어떤 경우에는 표현력을 잃는지 살펴보는 자료다. 모든 응용에서 같은 결론이 나오는 것은 아니다. [F04](SOURCES.md)

## 3. Online이라는 말의 범위

**O01 → U01 → U04 또는 U05 → O02·O03** 순서가 좋다.

| 읽으면서 구별할 기능 | 확인 질문 |
|---|---|
| Dispatching | 이미 정해진 계획에서 다음 사건을 언제 실행하는가? |
| Execution monitoring | 완료·실패·시간 초과·조건 위반을 어떤 관측으로 알아내는가? |
| Rescheduling / repair | 기존 작업·행동을 유지하면서 시간이나 일부 선택을 고치는가? |
| Replanning / continual planning | 새 목표·새 관측 이후 행동 선택 자체를 다시 탐색하는가? |
| Online policy computation | 현재 belief와 남은 시간에 맞춰 정책을 얼마나 계산할 수 있는가? |

O01은 로봇에서 planning, repair, execution을 교차시키는 직접적인 출발점이다. STNU의 dynamic controllability는 관측된 지속 시간에 맞춰 실행하면서 제약을 만족할 수 있는지를 다룬다. 둘 다 online과 관련되지만 해결하는 질문이 같다거나, 매번 전체 행동 계획을 다시 만든다는 뜻은 아니다. [O01, U01, U04](SOURCES.md)

Edge 보드 적용을 읽을 때에는 계산 시간을 환경 시간과 함께 기록한다. 응답시간의 평균뿐 아니라 긴 지연, 메모리, 진행 중인 행동을 취소할 수 있는지, 계산 중 어느 행동을 계속 실행할 수 있는지가 비교 항목이다. 이 컬렉션에 들어 있다는 사실만으로 해당 방법의 edge 실시간성이 검증된 것은 아니다.

## 4. 불확실성과 부분 관측

**T05·B01 → B02 → U02·U03 → B03·B04**로 읽는다. 확률 모델이 낯설면 T08의 MDP, state uncertainty, multiagent 부분을 보충한다.

| 상황 | 필요한 구분 | 연결 자료 |
|---|---|---|
| 세탁 종료까지 35–50분 걸림 | uncontrollable duration의 범위; 실행 중 관측 | U01, U04 |
| 조리 시간에 알려진 확률분포가 있음 | bounded robustness와 probabilistic objective/risk는 다름 | U02, M08 |
| 냉장고를 열어야 재료 상태를 알 수 있음 | 숨겨진 상태, 관측 행동, belief 갱신 | B01, B02 |
| 완료 사건 자체를 관측하지 못함 | 사건 시간의 observability | B04 |
| 각 로봇의 작업 종료 시점이 다름 | 비동기 의사결정과 macro-action | B03 |

**B02(TraCE)는 특히 가깝지만 가정을 먼저 읽는다.** 본문 §3.1의 문제는 알려진 제어 가능한 행동 지속 시간, 물리 행동의 결정적 효과, 지식을 얻는 sensing 등을 가정한다. 가능한 상태들의 집합으로 표현한 belief와 contingent plan tree를 다루므로, 일반 확률 belief를 가진 온라인 멀티로봇 정책과 동일시하면 안 된다. [B02](SOURCES.md)

현재 논의에서 사람에게 물어보는 질의 행동을 빼더라도, 로봇이 냉장고를 열거나 바코드 방향을 확인하는 sensing은 남는다. 읽으면서 `질의 제외`와 `관측 제외`를 구분한다. 확률분포가 필요한지, 가능한 상태들의 집합이면 되는지도 문제의 보장 수준에 따라 검토한다. [B01, B02, B03](SOURCES.md)

## 5. 멀티로봇 할당과 스케줄링

**M01 → M02·M03 → M08 → B03**을 기본 경로로 삼는다. 능력 모델은 M09·M07, 미리 알려지지 않은 작업은 M05, temporal logic과 학습의 결합은 M04·M06으로 넓힌다.

M01의 분류를 읽은 뒤 각 논문에 다음을 적는다.

1. 하나의 task에 로봇 한 대인가, 여러 대의 coalition인가?
2. 각 로봇은 동시에 하나의 task만 수행하는가? 이동·관측·도구 유지 같은 병행은 허용되는가?
3. A와 B의 차이는 실행 가능 task 집합, 작업 속도, 센서, 성공률, 자원 중 무엇인가?
4. 작업·순서가 입력으로 주어지는가? 방법 선택·작업 생성·재료 대체도 계획하는가?
5. 시간 제약은 precedence, 수치 time window, hard deadline, 시간 논리 중 무엇인가?
6. 관측과 belief는 중앙 공유인가, 각 로봇의 지역 정보인가? 통신에 어떤 가정을 두는가?

`heterogeneous`라는 단어만으로 충분하지 않다. 능력의 가용성·수치·불확실성과 coalition에서 능력이 합쳐지는 규칙을 확인해야 한다. M07·M09와 M08을 함께 읽는 이유다. [M01, M07, M08, M09](SOURCES.md)

## 6. 가사 사례를 읽고 비교하기

**R01(2022)**은 두 팔 요리 로봇의 여러 작업을 MIP로 온라인 스케줄링한 직접적인 사례다. 논문이 가정하는 controlled environment, recipe/task 입력, 팔과 도구의 사용, 재계획 trigger를 먼저 확인한다. 이것을 가정 전체의 불완전 지식 문제까지 해결한 결과로 확대 해석하지 않는다. [R01](SOURCES.md)

**R02(2026 preprint)**는 물체 위치가 알려지지 않은 가정 환경에서 동종 로봇 팀의 작업 계획을 다룬다. 중앙 제어, 주어진 지도와 탐색 후보, scLTL 명세가 주요 가정이다. 실물 데모는 물체에 도달하는 과제이므로 조리·정리 조작 전체의 실증과 구분한다. [R02](SOURCES.md)

아래는 논문의 주장과 구분해서 사용할 **비교용 사고 실험**이다.

| 가사 요구 | formulation에서 정할 것 |
|---|---|
| 세탁 중 요리 | 세탁기 점유 구간과 로봇 점유 구간을 분리 |
| 가열 중 불 앞에 있어야 함 | 시작 시 조건인지, 구간 invariant인지; 감시 로봇 교대 허용 여부 |
| 15시 아이 하교 | 외생 사건과 그 시각에 만족해야 하는 조건; 이동 시간 포함 |
| 식재료가 부패함을 발견 | 초기 숨겨진 상태의 관측인지, 실행 중 발생한 변화인지 |
| 다시 사기 / 다른 메뉴 선택 | 행동·작업 구조의 변경인지, 고정 작업의 재스케줄링인지 |
| A는 운반, B는 조리 | capability 제약, 공동 수행 필요성, 공유 자원 |

각 방법으로 작은 동일 사례를 표현한 다음 **표현하지 못하는 요소**, **표현은 되지만 계산이 어려운 요소**, **모델 밖의 로봇 실행 문제**를 따로 기록하면 연구 방향을 좁히는 근거가 된다. 이 단계 전에는 “이 조합은 연구가 없다”거나 “기존 연구로 해결됐다”고 단정하지 않는다.

## 논문별 독서 기록 양식

```text
논문 ID / 읽은 판본:
문제 입력과 출력(plan, schedule, policy, dispatching strategy):
실제 시간 / duration / deadline / 동시성의 의미:
행동 선택, task decomposition, assignment의 범위:
완전 관측 또는 belief 표현 / 관측 정확도:
duration, action outcome, task arrival의 불확실성:
로봇 수 / 동질성 / capability / 통신 가정:
online에서 바꾸는 것 / 이미 실행 중인 행동 처리:
보장(soundness, completeness, optimality, risk)과 그 가정:
계산 시간·메모리 / 실물 실험 범위:
가사 비교 사례에서 표현 가능한 것과 추가 모델이 필요한 것:
실제로 읽은 절 / 아직 확인하지 않은 내용:
```
