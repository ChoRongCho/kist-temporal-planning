# Event-Driven Online Temporal Planning: 문제 설정 정리

> 정리일: 2026-10-15  
> 상태: 이후 토의를 위한 잠정적 problem setting. Objective, 세부 가정, 알고리즘과 novelty는 미정.

[기존 브레인스토밍](online_temporal_planning_research_notes.md) · [관련 연구 지도](online_temporal_planning_literature/README.md) · [논문 PDF 확보 현황](online_temporal_planning_literature/DOWNLOADS.md)

사용자가 제시한 문제 정의와 첨부된 시나리오 분석을 함께 정리했다. 요양원 사례와 시간표는 문제를 설명하기 위한 가상 설정이다. 실제 시설의 업무 관찰 결과나 검증된 연구 공백을 주장하는 문서는 아니다.

## 1. 처음 문제의식

RoboCasa에서 수행하던 SLM planning 과제를 실제 서비스 작업으로 확장하면서, 행동을 시작한 시점과 필요한 결과가 나타나는 시점을 구분해야 한다는 문제에서 출발했다.

예를 들어 커피를 서빙하려면 커피 메이커를 켜는 행동 이후에도 추출 과정이 진행되고, 추출 완료가 확인된 다음에 서빙해야 한다. 추출 중에는 로봇이 다른 일을 할 수 있지만, 감시나 자원 점유 조건에 따라 가능한 행동이 달라진다.

여기에 새로운 요청, 통로 차단, 일정 변경이 발생하면 기존 행동들의 시간 관계와 달성해야 할 작업까지 달라질 수 있다. 따라서 현재 관심은 **행동과 외부 과정이 진행되는 동안, 변화한 상태와 시간 제약을 반영해 다음 행동을 지속적으로 선택하는 planning**이다.

Numeric constraints와 temporal constraints는 함께 필요할 수 있다. 현재는 이 가운데 시간적 의사결정과 온라인 적응을 연구의 중심에 둔다.

## 2. 잠정적 문제 정의

로봇은 유한한 실행 구간 \([0,T_{\mathrm{end}}]\) 동안 동적인 환경에서 여러 작업을 수행한다. 환경에는 사전에 알려진 외부 사건과 실행 중 새롭게 관측되는 사건이 존재한다.

행동은 symbolic preconditions와 effects를 가진 durative actions로 표현한다. 행동 사이의 temporal dependencies와 자원 제약을 고려하며, 허용되는 행동과 외부 과정은 시간적으로 중첩될 수 있다.

Planner는 현재 상태, 완료된 실행의 이력, 진행 중인 행동, 남은 작업과 시간 제약을 고려하여 **무엇을 할지와 언제 시작할지**를 결정한다. 사건이나 실행 결과가 관측되면 관련 정보를 갱신하고, 필요한 범위에서 이후 결정을 수정한다.

목표는 남은 실행 시간 동안 작업 성과를 높이면서 필수적인 시간·안전 제약을 만족하는 것이다. 예상하지 못한 사건으로 요구들이 함께 충족될 수 없게 되는 경우의 처리 방식도 정해야 한다.

영문 작업 정의:

> We consider finite-horizon online temporal planning in dynamic environments with known and unforeseen exogenous events. A centralized decision-maker selects and schedules durative actions with symbolic preconditions and effects, allowing concurrency subject to temporal and resource constraints. As events and execution outcomes are observed, it updates the planning instance and revises future decisions while accounting for completed and ongoing actions. The objective is to optimize task performance over the remaining horizon subject to designated hard constraints, with the treatment of infeasible requests left to be specified.

**Event-Driven Online Temporal Planning in Dynamic Environments**는 현재 방향을 지칭하는 작업명이다. 새로운 문제 계열이나 알고리즘을 확립했다는 의미는 아니다.

## 3. 문제를 구성하는 요소

| 구성 요소 | 현재 의미 | 요양원 시나리오 예시 |
|---|---|---|
| Planning horizon | 실제 실행이 이루어지는 유한한 시간 구간 | 오전 9시부터 오후 6시까지의 서비스 |
| Decision-maker | 하나의 중앙 planner가 행동을 결정 | 서비스 로봇의 작업 계획기 |
| Known events | 발생 시각과 상태 변화가 사전에 알려진 외부 사건 | 정해진 시각의 식당 개방 |
| Uncertain events | 사건 유형·가능한 결과 등은 모델에 있지만 실제 시각이나 결과는 미지 | 완료 시각이 불확실한 추출 과정 |
| Unanticipated events | 초기 instance에 구체적으로 주어지지 않았다가 실행 중 알려지는 사건 | 새 전달 요청, 갑작스러운 통로 차단 |
| Durative actions | 시작·진행·종료에 의미가 있는 상태 변경 행동 | 이동, 운반, 물품 정리 |
| External processes | 로봇이 다른 행동을 해도 진행되는 과정 | 자동 커피 추출, 조리 장치 작동 |
| Concurrency | 자원과 조건이 허용하는 실행의 시간적 중첩 | 추출 중 테이블 정리 |
| Temporal constraints | Deadline, time window, precedence, overlap 등의 요구 | 정해진 시각까지 서빙, 추출 완료 후 서빙 |
| State/resource invariants | 행동 진행 중 유지해야 하는 상태·자원 조건 | 감시가 필요한 구간의 로봇 위치, 팔의 점유 |
| Online decision-making | 관측과 남은 시간을 반영해 이후 행동을 결정 | 요청 도착 후 작업 선택·시작 시점 변경 |

Single-agent라는 범위는 하나의 의사결정 주체를 뜻한다. 로봇과 자동 장치가 동시에 작동할 수 있다. 여러 로봇을 포함하는지는 열어두며, 분산된 여러 planner의 협력은 현재 필수 범위로 두지 않는다.

## 4. 사건의 종류와 계획에 주는 변화

| 사건·관측 | 바뀔 수 있는 정보 | Planner가 검토할 결정 |
|---|---|---|
| 예정된 외부 사건 발생 | 사용 가능한 장소·장치의 상태 | 해당 시각 전후의 행동 가능성 |
| 행동·외부 과정의 완료 | Goal 관련 상태, 후속 행동의 precondition, 자원 가용성 | 후속 행동 시작, 대기 종료 |
| 예상보다 긴 실행 | 남은 시간, 이후 행동의 temporal slack | 계획 유지, 시각 조정, 대안 선택 |
| 새 요청 도착 | 작업·goal의 집합, 우선순위와 기한 | 수락·연기·거절 여부, 행동 삽입 |
| 통로·장치 상태 변화 | Action feasibility, 이동·작업 시간, 자원 가용성 | 다른 경로·행동·작업 선택 |
| 일정·요구의 변경 | Deadline, time window, temporal dependency | 기존 시간 배치 유지 가능성, 행동 재계획 |
| 높은 우선순위의 호출 | 작업 가치와 시간 요구 | 현재 행동 지속 또는 허용된 방식의 중단 |

외부 상태가 바뀌는 것과 요구 조건이 바뀌는 것은 구분한다. 예를 들어 식당 문이 열리는 것은 상태 변화이고, 식사를 10시 30분까지 전달해야 한다는 것은 작업의 시간 요구다. 같은 일정이 두 종류의 정보를 함께 제공할 수 있다.

또한 **어떤 정보가 언제 알려졌는가**와 **그 정보가 무엇을 바꾸는가**는 별도의 분류 축이다. 새로운 요청은 실행 중 알려지지만, 기존 도메인에 정의된 배송 작업의 새 instance일 수 있다. 새로운 predicate나 action schema까지 도입하는 open-world 문제를 필수로 가정하지 않는다.

## 5. 실행 중 유지할 정보와 의사결정 시점

| 유지할 정보 | 필요한 이유 |
|---|---|
| 현재 시각과 남은 horizon | 이후 수행 가능한 작업과 시간 여유 판단 |
| 현재 symbolic state와 자원 상태 | 행동의 적용 가능성과 동시 실행 가능성 판단 |
| 완료된 행동·관측된 사건의 이력 | 이미 발생한 효과와 사용한 시간을 다음 계획에 반영 |
| 진행 중 행동과 외부 과정 | 시작 시각, 점유 자원, invariant, 아직 발생하지 않은 종료 효과 반영 |
| 남은 goal·요청·시간 제약 | 이후 행동 선택과 기한 내 실행 가능성 판단 |
| 현재 계획 또는 실행 전략 | 유지·시각 조정·행동 변경의 대상 |

“진행 중 행동을 보존한다”는 것은 이미 시작한 실행을 무시하거나 초기 상태로 되돌리지 않는다는 의미다. 중단이 허용된 행동은 명시적인 중단 조건과 효과에 따라 변경할 수 있다.

의사결정 계기는 외부 사건의 관측, 행동·외부 과정의 완료, 예정된 시간 경계의 도래 등을 포함할 수 있다. **Event-driven이라고 해서 관측된 모든 사건마다 전체 계획을 새로 탐색해야 하는 것은 아니다.** 정확한 호출 조건과 주기적 monitoring의 병행 여부는 미정이다.

## 6. 기다림과 task→execution 연결

커피 추출이 진행되는 동안의 기다림은 다음 세 결정을 포함한다.

1. 무엇이 확인되면 대기를 끝낼 것인가? 예: 추출 완료 관측.
2. 대기 중 어떤 다른 행동을 수행할 수 있는가? 예: 로봇을 점유하지 않는 자동 추출과 테이블 정리의 중첩.
3. 완료가 늦어지거나 새 요구가 들어오면 무엇을 바꿀 것인가?

Task planner가 실행 계층에 전달할 정보의 후보는 행동의 실행 조건, 시작 가능 구간, 완료 조건, 선후 관계, 점유 자원, 진행 중 유지 조건이다. 실행 계층은 시작·진행·완료·실패 및 관측된 변화를 돌려준다.

어떤 정보를 symbolic task model에 남기고 어떤 정보를 motion controller가 처리할지는 아직 정하지 않았다. Motion optimization, VLA 또는 특정 로봇 제어기를 핵심 방법론으로 고정하지 않는다.

## 7. 작은 사례: 조리 중 새 전달 요청

가상 설정:

- 10시부터 자동 조리 과정이 진행되고, 최초 예상 완료 시각은 10시 15분이다.
- 조리 완료 후 식사를 서빙하며, 서빙 종료 기한은 10시 30분이다.
- 10시 8분에 새로운 물품 전달 요청이 도착한다.
- 새 전달 작업과 조리 과정은 서로 다른 자원을 쓸 수 있지만, 로봇의 감시 의무 여부는 별도로 확인해야 한다.

기본적으로 유지할 시간 관계는 다음과 같다.

\[
t_{\mathrm{Serve}}^{\mathrm{start}} \ge t_{\mathrm{Cook}}^{\mathrm{end}},
\qquad
t_{\mathrm{Serve}}^{\mathrm{end}} \le 10{:}30.
\]

| 조건 | 검토할 사항 |
|---|---|
| 자동 조리 중 로봇이 자유로움 | 전달 작업의 이동·복귀까지 포함해 서빙 기한에 맞는지 |
| 특정 구간에 감시가 필요함 | 전달·이동이 감시 구간 또는 위치 조건과 충돌하는지 |
| 실제 조리 완료가 늦어짐 | 기존 slack으로 흡수 가능한지, 다른 작업 배치를 바꿔야 하는지 |
| 서빙 기한이 앞당겨짐 | 새 요구 아래 기존 결정이 여전히 실행 가능한지 |
| 요청들을 함께 만족시킬 수 없음 | 선택 작업의 연기·거절 또는 허용된 대안이 있는지 |

전달에 7분이 걸린다는 정보만으로 수락 가능성을 결정할 수는 없다. 이동·복귀 범위, 서빙에 필요한 시간, 감시·자원 제약도 정해져야 한다. 이 사례의 목적은 수락 여부를 미리 결론내는 것이 아니라, 그 결론에 필요한 모델 정보를 식별하는 것이다.

## 8. 사건 이후 대응의 구분

| 대응 | 변경하는 것 | 가능한 경우 |
|---|---|---|
| 계획 유지 | 이후 행동·시각을 그대로 유지 | 관측된 변화가 기존 여유 범위 안에 있음 |
| 시간 재조정 | 행동 집합과 정해진 선후 관계를 유지하며 시각 조정 | 기존 행동들로 제약을 계속 만족할 수 있음 |
| 행동 재계획 | 행동 선택, 선후 관계, 실행 방식 또는 허용된 중단 결정 변경 | 시각 조정만으로 달성이 어려움 |
| 요구 처리·실행 불가능성 판단 | 선택 요청의 연기·거절, 남은 목표의 처리 | 현재 요구들을 동시에 만족시킬 수 없음 |

이 구분은 이후 비교를 위한 개념적 정리다. 단계별로 반드시 이 순서대로 검사하는 알고리즘을 채택한 것은 아니다. 기존 계획, search tree, temporal network 가운데 무엇을 얼마나 재사용할지도 정하지 않았다.

## 9. Objective와 제약 처리: 아직 선택하지 않음

| 목표 설정 후보 | 의미 | 이후 정할 사항 |
|---|---|---|
| Goal-oriented | 제한 시간 안에 지정된 필수 목표 달성 | 모든 목표 필수인지, 새 요청이 어떻게 편입되는지 |
| Reward-maximizing | 남은 시간 동안 수행할 작업의 가치 최적화 | 작업 가치, 우선순위, 거절·지연 비용 |
| Makespan 관련 목적 | 선택된 작업들을 마치는 시간 최적화 | 고정 작업 집합인지, 새 요청 도착과 어떻게 결합하는지 |

요청이 계속 들어오고 모두 처리할 수 없는 시나리오에서는 **finite-horizon reward-maximizing planning with temporal constraints**가 자연스러운 후보다. 현재 확정한 objective는 아니다.

Risk-sensitive objective와 hard/chance constraint의 선택은 위 목표와 함께 정할 별도 축이다. 안전·시간 요구를 hard constraint로 둘지, 확률적 만족 조건을 둘지, 지연 비용을 허용할지 구분해야 한다. “Survival” 대신 task performance, mission success, goal achievement, cumulative reward, temporal constraint satisfaction 중 목적에 맞는 표현을 사용한다.

예상 밖 사건이 발생하면 원래 요구가 실행 불가능해질 수 있다. 어떤 사건·요청을 허용하며 필수 요구를 언제 수락하는지 정하지 않은 상태에서 모든 사건에 대한 성공을 보장한다고 표현하지 않는다.

## 10. 현재 중심과 확장 후보

| 현재 중심에 둘 요소 | 이후 필요성을 검토할 요소 |
|---|---|
| 유한한 horizon과 남은 시간 | Stochastic/state-dependent duration |
| Symbolic preconditions/effects를 가진 durative actions | 미완료 관측을 통한 잔여 시간 분포 갱신 |
| 알려진 사건과 실행 중 들어오는 새 사건·요구 | 중단·재개·재시작의 상세 모델 |
| Temporal dependencies, concurrency, 자원 제약 | 제어 가능한 duration과 motion parameter 선택 |
| 완료·진행 중 실행을 반영한 이후 행동 선택 | 모델 학습·CP 등 uncertainty estimator |

범위를 좁히는 첫 비교로 **deterministic duration에서도 dynamic events가 기존 방법에 어떤 어려움을 만드는지** 볼 수 있다. 이후 duration uncertainty를 추가해 차이를 확인하는 순서를 후보로 남긴다. 실험 설계나 구현을 확정한 것은 아니다.

고정된 전체 계획 하나를 처음부터 생성해야 한다고 가정하지 않는다. 매 결정 시점에 남은 horizon을 고려해 실행을 이어가는 정책·재계획 방식 모두 비교 대상이다.

## 11. 이후 토의할 쟁점

1. 첫 사례의 사건은 새 goal 삽입, deadline 변경, action feasibility 변경 중 무엇으로 제한할 것인가?
2. 새 사건은 기존 도메인의 새 instance까지만 허용할 것인가? 사건 유형과 관측 가능 범위는 무엇인가?
3. 필수 작업과 선택 요청을 어떻게 구분하며, 언제 수락·연기·거절할 수 있는가?
4. Goal achievement와 reward 가운데 무엇을 주목적으로 두며 어떤 제약을 hard로 둘 것인가?
5. 진행 중 행동·외부 과정에서 무엇을 관측하며, 중단은 첫 문제에 필요한가?
6. 계획 유지·시간 재조정·행동 재계획을 구분하는 데 어떤 정보와 계산이 필요한가?
7. 기존 방법이 실제로 어려워하는 작은 instance는 무엇인가? 품질 저하와 계산 지연 중 무엇이 문제인가?
8. Planner와 motion/execution 계층 사이에 어떤 시간 조건과 feedback이 오가야 하는가?

현재 연구 질문:

> 실행 중 사건으로 목표·시간 제약·행동 가능성이 바뀔 때, 완료된 실행과 진행 중인 행동을 반영하면서 남은 horizon의 행동 선택과 실행 시점을 어떻게 효율적으로 결정할 것인가?

그 안에서 **기존 계획의 어느 부분을 유지하고 어느 부분을 다시 탐색해야 하는가**를 구체적으로 살펴볼 수 있다. 아직 검증된 research gap이나 새로운 알고리즘의 필요성을 선언하지 않는다.

## 12. 문헌 조사와 연결

기존 [관련 연구 지도](online_temporal_planning_literature/README.md)에서 진행 중 행동(P01), 온라인 행동·시점 탐색(P02), 시변 환경 관측(P03), 계산 중 흐르는 시간(P06–P09), 관측 후 시간 재조정(P14–P15)을 공통 기준으로 비교한다. 상세 가정과 확인 범위는 각 논문 카드에 기록되어 있다.

2026-10-15에는 [Temporal replanning·repair 추가 조사](online_temporal_planning_literature/REPLANNING_AND_REPAIR.md)에 14편을 더 정리하고 PDF를 확보했다. 첨부 답변의 ICAPS 2013 InCELL 논문도 P34로 확인했다. 실행과 수리를 병행하는 IRPF(P38), 사건·지연을 처리하는 HiPOP(P37), T-RO 2025 장기 임무 연구(P43), Janeway 2026 실행기(P41)를 우선 비교할 수 있다. 각 자료의 실제 지원 범위와 검토 범위는 해당 문서에 적었다.

첨부 답변의 [Planning with Temporal Uncertainty, Resources and Non-Linear Control Parameters — ICAPS 2018](https://ojs.aaai.org/index.php/ICAPS/article/view/13891)은 이번 추가 조사에서 검토하지 않은 후속 확인 대상으로 유지한다.

이후 토의에서는 문제의 범위를 먼저 조정하고, 그 범위에서 기존 방법의 가정과 실제 동작을 확인한다. CP, MCTS, STNU, heuristic search, incremental repair 등의 도구 선택은 그다음에 결정한다.
