# Online Temporal Planning 연구 아이디어 정리

> 브레인스토밍 및 Literature Study 준비 노트  
> 작성일: 2026-10-14  
> 상태: 연구 문제 및 방법론 미확정

> **2026-10-15 후속 정리:** [Event-Driven Online Temporal Planning 문제 설정](event_driven_online_temporal_planning_problem_setting.md). 현재 논의의 중심은 유한한 실행 시간 동안 외부 사건·새 요청·시간 제약 변화에 대응하는 온라인 행동 선택이다. 아래는 2026-10-14의 브레인스토밍 기록이며, duration uncertainty와 CP 등을 포함한 초기 검토 내용이다.

## 1. 출발점: 상황에 따라 달라지는 로봇의 실행 방식

동일한 목표를 수행하더라도 로봇이 행동하는 방식은 사용자, 작업 요구, 환경 상태, 긴급성 등에 따라 달라진다. 예를 들어 노인에게 물건을 전달할 때는 상대방의 반응을 고려해 천천히 움직이거나 기다릴 수 있고, 응급상황에서는 안전 제약을 지키는 범위에서 신속하게 수행해야 한다. 요리에서도 레시피 및 재료 상태에 따라 빠르게 젓거나 느리게 저어야 한다.

이 사례들은 속도 조절 문제로만 귀결되지 않는다. 사용자의 선호는 최적화 기준이 될 수도 있고, 요리 속도는 작업의 물리적 성공 조건이 될 수도 있으며, 응급상황은 deadline을 바꿀 수도 있다. 따라서 상황 정보(context)를 어떻게 해석할 것인지와, **주어진 시간적 요구를 실제로 만족시키는 계획을 어떻게 효율적으로 찾을 것인지**는 구분할 필요가 있다.

현재 관심은 후자, 즉 **방법론 중심의 temporal planning 알고리즘**이다. Context-aware reasoning 자체가 핵심 기여일 필요는 없다. 상황과 사용자 요구는 다양한 temporal constraints를 형성하는 응용 시나리오로 활용할 수 있다.

## 2. 동기를 제공하는 시나리오

### 2.1 가사 작업과 변화하는 외부 일정

로봇이 세탁기를 돌리고 장을 보고 요리해야 한다. 초기 계획에서는 세탁이 완료된 다음 장을 보고 요리를 시작하도록 정할 수 있다. 그러나 실행 도중 세탁이 예상보다 늦게 끝나고, 가게 마감 시간이 가까워지며, 손님 도착 시간이 당겨졌다는 정보를 얻을 수 있다.

로봇은 단순히 각 행동을 빠르게 수행하는 것이 아니라, 현재 진행 중인 행동과 외부 프로세스의 상태를 고려해 행동 순서를 변경하거나, 독립적인 행동을 중첩해 수행하거나, 다른 목표 달성 방법을 선택할 필요가 있다.

이 시나리오에는 다음과 같은 서로 다른 시간적 특성이 포함된다.

- **Uncertain duration:** 세탁 완료 시간처럼 정확히 알 수 없는 작업 시간.
- **Dynamic deadline:** 가게 마감 및 손님 도착 예상 시각처럼 실행 중 변경되거나 새로 알려지는 제약.
- **Controllable duration:** 허용된 범위에서 속도나 실행 방식을 조정할 수 있는 행동.
- **Concurrency:** 세탁기가 작동하는 동안 로봇이 다른 작업을 수행하는 등의 동시성.

### 2.2 행동의 중단과 재개

빨래를 개던 중 아이를 등원시켜야 한다면, 빨래 개기를 잠시 멈추고 등원을 마친 뒤 남은 빨래를 이어서 갤 수 있다. 반면 불을 켜고 조리 중이라면 같은 방식으로 자리를 떠날 수 없다. 안전하게 중단할 조건을 충족하거나, 불을 끄는 별도 행동이 필요할 수 있다.

이에 따라 행동은 다음과 같이 모델링될 가능성이 있다.

| 행동 유형 | 설명 | 예시 |
|---|---|---|
| Non-preemptive | 실행 중 임의 중단 불가 | 중단하면 품질이나 안전성이 훼손되는 공정 |
| Preemptive/resumable | 중단한 뒤 잔여 작업을 이어서 실행 가능 | 빨래 개기, 물건 분류 |
| Conditionally preemptive | 특정 상태나 안전 조치 후 중단 가능 | 가열 중인 조리, 위험물을 다루는 작업 |
| Restart-required | 중단 시 일부 또는 전체 작업 재실행 필요 | 연속성이 필요한 가공 단계 |

이 유형들이 모든 행동을 완전히 분류하는 것은 아니다. 실제로는 중단 조건, 재개 비용, 진행률 보존, 재시작 효과 등을 별도로 표현해야 할 수 있다.

### 2.3 로봇 동작 수준의 시간 조절

빠르게 움직이기, 천천히 움직이기, 기다리기 역시 시간적 의사결정이다. 다만 `fast/slow`는 주로 motion parameter 또는 별도 action variant와 관련되고, `wait`는 시간적 실행 전략이나 독립적인 행동으로 표현할 수 있다. 속도가 바뀌면 안전성, 에너지 소비, 작업 품질, 성공 가능성도 함께 변할 수 있다.

현재 시점에는 motion optimization 자체를 핵심 연구 대상으로 정하지 않는다. 필요하다면 각 skill의 제어 가능한 실행 시간 범위 또는 대체 실행 방식으로 추상화할 수 있다.

## 3. 연구 범위: Single-Agent Planning with Concurrent Durative Actions

잠정적으로 **single-agent online temporal planning**을 중심에 둔다. 여기서 single-agent는 하나의 의사결정 주체 또는 중앙 planner를 의미하며, 동시에 하나의 행동만 실행해야 한다는 뜻은 아니다.

하나의 planner가 여러 durative actions의 선택, 시작 시점, 순서, 시간적 중첩을 결정할 수 있다. 세탁기와 로봇이 동시에 작동하는 단일 로봇 환경뿐 아니라, 여러 로봇을 중앙집중적으로 제어하는 환경도 이러한 문제 설정으로 기술할 수 있다.

멀티 로봇 환경은 action concurrency와 자원 충돌, 로봇 간 동기화를 풍부하게 보여줄 수 있지만, 핵심 문제를 반드시 멀티에이전트 planning 또는 고정 작업 집합의 scheduling으로 한정할 필요는 없다.

**Planning과 scheduling의 구분은 로봇의 수보다는 의사결정 대상에 있다.** 수행할 작업이 이미 확정된 경우 순서, 자원 할당, 시작 시점 결정은 scheduling에 가깝다. 반면 어떤 행동을 수행해야 목표 상태에 도달하는지, 행동의 effects가 후속 행동의 applicability를 어떻게 바꾸는지까지 탐색한다면 task planning 성격이 강하다. 실제 temporal planning에서는 두 측면이 중첩된다.

현재 관심 있는 구성 요소는 다음과 같다.

- State-changing durative actions
- Temporal precedence, overlap, deadline 및 resource constraints
- Concurrent action execution
- Uncertain, possibly state-dependent action duration
- Online observation 및 replanning
- 필요할 때의 interruption/resumption

이는 **확정된 필수 기능 목록이 아니라 검토할 문제 공간**이다. 전부 구현하거나 동시에 새로운 기여로 주장할 필요는 없다.

## 4. 실행 시간의 불확실성

실제 로봇의 skill 실행 시간은 고정된 상수가 아닐 수 있다. 현재 상태, 대상 물체, 로봇의 자세, 주변 환경, 선택한 제어 방식 등에 따라 달라진다.

이를 잠정적으로 다음과 같이 표현할 수 있다.

\[
D_a \sim P(D\mid s,a),
\]

여기서 \(s\)는 실행 시점의 상태, \(a\)는 primitive action 또는 skill, \(D_a\)는 해당 행동의 실행 시간이다. 실제 모델에는 연속 상태, 자원 상태, 작업 진행도, 실행 실패 및 다른 동작과의 상호작용을 포함해야 할 수 있다.

행동의 성공 가능성은 실행 시간과 구분할 필요가 있다.

\[
P(\mathrm{success}\mid s,a), \qquad P(D_a\le d\mid s,a).
\]

행동 실패와 재시도가 전체 완료 시간에 영향을 주므로 두 불확실성을 독립이라고 가정해도 되는지 검토해야 한다.

행동이 예상보다 오래 진행되고 있지만 아직 끝나지 않았다는 사실 자체도 새로운 정보다. 따라서 online planning에서 이미 진행 중인 행동의 **잔여 시간 분포**를 어떻게 갱신할지도 문제다.

## 5. 잠정적 최적화 목표와 어려움

가장 직관적인 성능 지표는 마지막 행동의 완료 시각인 makespan이다.

\[
C_{\max}(\pi)=\max_i t_i^{\mathrm{end}}.
\]

예를 들어 기대 완료 시간 최소화를 다음과 같이 고려할 수 있다.

\[
\min_\pi \mathbb{E}[C_{\max}(\pi)].
\]

Deadline이 핵심인 응용에서는 deadline satisfaction rate나 위험 제약도 별도로 고려할 수 있다.

\[
P(C_{\max}(\pi)\le D)\ge 1-\epsilon.
\]

이 표현은 잠정적인 목표일 뿐이며, 어떤 불확실성 모델과 policy class를 채택하는지에 따라 적절한 정식화가 달라진다. 특히 고정된 offline schedule보다 실행 관측에 반응하는 **online policy**가 필요할 수 있다.

가능한 성능 지표에는 plan success, deadline satisfaction, makespan, planning/replanning time, search expansions, interruption/restart cost 등이 있다.

불확실한 action duration에 더해 concurrency와 interruption을 허용하면 다음 의사결정이 중요해진다.

- 어떤 행동을 시작할 것인가?
- 어떤 행동들을 동시에 실행할 것인가?
- 이미 실행 중인 행동을 계속할 것인가, 중단할 것인가?
- 중단했다면 언제, 어떤 비용으로 재개할 것인가?
- 관측된 지연이나 변경된 deadline에 대응해 언제 재계획할 것인가?

## 6. Conformal Prediction의 위치: 후보 방법론

초기에는 실행 데이터로부터 state-action 조건의 실행 시간 interval을 **Conformal Prediction(CP)**으로 추정하는 방안을 생각했다.

\[
\hat I_\alpha(s,a)
=[\underline d_\alpha(s,a),\overline d_\alpha(s,a)].
\]

하지만 이는 아직 선택된 방법론이 아니다. 문제를 정의하기 전에 CP를 먼저 고정하면, 실제 연구 공백보다 사용하려는 기술에 맞춰 문제를 구성할 위험이 있다.

먼저 다음을 조사해야 한다.

- Temporal planning에는 point estimate, interval, probability distribution, scenario set 가운데 어떤 정보가 실제로 필요한가?
- CP가 단순한 duration distribution 추정이나 기존 robust/stochastic 모델보다 제공하는 실질적 이점은 무엇인가?
- 예측 구간이 좁거나 넓은 것이 search, scheduling, dynamic controllability, interruption 결정에 어떤 영향을 미치는가?
- 관측과 재계획을 반복하면서 통계적 보장을 어떻게 해석해야 하는가?

일반적인 conformal prediction의 coverage는 적절한 가정 아래 **marginal** 보장이다. 개별 상태에서의 conditional coverage나 여러 행동으로 구성된 전체 계획의 deadline 보장이 자동으로 따라오지는 않는다. 온라인 갱신과 분포 변화에서도 추가적인 주의가 필요하다.

따라서 **CP는 연구 주제의 중심이 아니라, 필요성이 확인되면 사용할 수 있는 duration uncertainty estimator 후보**로 남긴다.

## 7. Literature Study에서 확인할 연구 계열

아래는 조사할 방향과 출발점이다. 각 논문의 정확한 가정, 결과, 출판 정보를 원문으로 재확인해야 한다.

| 연구 계열 | 살펴볼 문제 | 출발점 |
|---|---|---|
| Temporal planning | Durative actions, 시작·종료 조건, concurrency, action ordering | PDDL2.1 및 temporal state-space planning |
| Temporal uncertainty | Controllable/uncontrollable durations, temporal consistency, dynamic controllability | STN/STNU 계열 |
| Stochastic duration planning | 확률적 실행 시간을 가진 행동과 온라인 의사결정 | Stochastic durative action 관련 MDP/semi-MDP 연구 |
| Online temporal planning | 실행 중 행동, 관측, concurrent actions, 재계획 | *Online Planning in MDPs with Stochastic Durative Actions* (IJCAI 2025) |
| Interruptible planning | Preemption, resumption, 안전한 중단 및 재시작 | *Replanning for Situated Robots* (ICAPS 2019) |
| Context-dependent execution time | 상황별 작업 시간 변화와 duration model 갱신 | *Time-bounded Planning with Uncertain Task Duration Distributions* (RAS 2025, 원문 확인) |
| Resource-constrained scheduling | 동시 실행 및 자원 경합, uncertain processing time, preemption | Project scheduling 및 stochastic scheduling 계열 |
| Learning-based duration models | 경험 데이터 기반 duration prediction과 uncertainty calibration | Probabilistic regression, CP, online calibration |

특히 **IJCAI 2025의 *Online Planning in MDPs with Stochastic Durative Actions***는 single centralized decision maker 및 concurrent durative actions라는 방향과 직접 연결되는 비교 대상으로 논의했다. 이전 대화에서 이 논문의 duration을 deterministic이라고 확인했지만, 정확한 제한 조건 및 확률적 요소는 원문에서 다시 확인하고 관련 후속 연구를 조사할 필요가 있다.

## 8. 선행연구 비교 시 사용할 질문

문헌을 읽으면서 기법 이름보다 **어떤 가정을 두어 어떤 어려움을 제외했는가**에 집중한다.

| 분석 축 | 점검 질문 |
|---|---|
| Action duration | 고정값인가, interval인가, 분포인가? State-dependent인가? |
| Online information | 행동 도중 관측할 수 있는 정보는 무엇인가? 잔여 시간을 갱신하는가? |
| Concurrency | 독립 행동의 병렬 실행을 지원하는가? 충돌·자원 제약은 어떻게 표현하는가? |
| Interruption | 중단, 재개, 재시작, 부분 진행도는 허용하는가? |
| Planning vs scheduling | 행동 자체를 선택하는가, 이미 주어진 작업들의 시점만 결정하는가? |
| Temporal guarantees | Feasibility, controllability, deadline probability 중 무엇을 보장하는가? |
| Search algorithm | 상태 공간과 시간 제약을 어떻게 결합하는가? Temporal reasoning 비용은 얼마나 드는가? |
| Replanning | 전체 재탐색인가, incremental repair인가? |
| Evaluation | Makespan뿐 아니라 deadline 만족, 성공률, 계산 시간, 확장성을 평가하는가? |

## 9. 아직 검증되지 않은 연구 가설 후보

아래는 이미 발견된 research gap이 아니라, literature study와 소규모 실험을 통해 검증할 질문이다.

**가설 A — Duration uncertainty-aware search:** 상태에 따라 변하는 실행 시간의 불확실성을 search에 직접 반영하면, 단순한 point-duration 기반 탐색보다 실행 품질을 높일 수 있는가? 계산 비용을 고려해도 이점이 있는가?

**가설 B — Selective temporal reasoning:** 모든 부분 계획을 정교하게 검사하기보다, deadline이 빠듯하거나 duration uncertainty가 큰 일부 상태에서만 강한 temporal reasoning을 적용하는 편이 효과적인가?

**가설 C — Online incremental repair:** 실행 시간 관측이나 temporal constraint 변경이 있을 때 기존 계획 및 temporal constraint network의 일부만 갱신하는 방식이 전체 재계획보다 유리한가?

**가설 D — Interruption-aware decisions:** 행동의 중단 가능성과 재개 비용을 명시적으로 고려하면 지연이 있는 상황에서 더 나은 실행 정책을 얻을 수 있는가? 기존 preemptive scheduling이나 temporal replanning에서 다룬 범위를 넘어서는가?

이 가운데 어떤 질문이 실제 공백인지 아직 모른다. 여러 요소를 단순 결합하는 것만으로 알고리즘적 기여가 보장되지는 않는다.

## 10. 현재 잠정적 연구 방향

현재 선호하는 연구 성격은 **context-aware application을 동기로 삼되, 핵심 기여는 효율적인 online temporal planning algorithm에 두는 것**이다.

문제 영역을 한 문장으로 표현하면 다음과 같다.

> 실행 시간의 불확실성이 존재하는 state-changing durative actions를 대상으로, 하나의 planner가 행동 선택과 순서, 동시 실행, 필요시 중단·재개를 고려하며 실행 중 변화하는 시간 제약에 적응하는 online temporal planning.

다만 연구 제목, 정식 수학 모델, CP 사용 여부, objective, 신규 탐색 알고리즘은 **미정**이다.

## 11. 다음 단계

우선 temporal planning, temporal uncertainty, stochastic durative actions, temporal replanning, preemptive scheduling 문헌을 폭넓게 살펴본다. 각 논문의 가정과 제약, 해결 방식, 실험 설정을 동일한 분석 기준으로 비교한다.

그다음 기존 방법이 실패하거나 비효율적일 것으로 예상되는 작은 문제 인스턴스를 구성해 실제로 검증한다. 예를 들어 duration 분포 변화, 예상치 못한 지연, deadline 축소, 동시 실행 자원 경합, 중단 가능한 작업과 불가능한 작업이 섞인 경우를 비교할 수 있다.

그 결과에 따라 CP, STNU, MCTS, heuristic search, incremental search, robust/stochastic optimization 등에서 필요한 도구를 선택한다.

**현재의 결론:** 아직 해결책이나 novelty를 선언할 단계가 아니다. 먼저 기존 연구가 어느 범위까지 해결했으며 어떤 가정 때문에 남겨진 문제가 있는지 확인하고, 그 공백을 겨냥한 알고리즘을 설계한다.
