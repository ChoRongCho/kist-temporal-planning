# 확률적 시간 계획과 부분 관측 논문 6편 리뷰

이 여섯 논문은 **행동이 얼마나 오래 걸리는가, 세계를 얼마나 아는가, 관측 뒤 무엇을 다시 결정하는가**라는 서로 다른 질문을 다룬다. 우리 문제에는 U07의 진행 중 행동과 경과시간, Q01의 시간 제약을 포함한 온라인 탐색, B06·B08의 관측 기반 재계획, B05의 제약 정책 탐색을 대조하는 것이 유용하다.

확인일은 2026-10-20이다. U07·B06·B05·Q01·B08은 확보한 PDF의 모델·알고리즘·실험 관련 절을 중심으로 검토했다. **B07은 서지와 출판사 초록만 검토했다.** 아래의 ‘우리 연구에서 검토할 점’과 실험 구성은 원 논문의 결과와 구분한 연구 제안이다. 구현 및 실험 재현 결과는 포함하지 않는다. [PDF와 판본](README.md) · [확보 기록](../_metadata/temporal_belief_review_2026-10-20.json).

## 1 기능별 비교

**O**는 논문에서 다루는 기능, **X**는 해당 모델·해법에서 다루지 않는 기능, **?**는 본문 미확보로 판단을 보류한 항목이다. 위첨자 번호가 붙은 항목의 범위는 표 아래에 설명했다. 원문 검토는 2026-10-20, 비교표 정리는 2026-10-21 기준이다.

| 논문 | Partial observability | Online | Durative action | Stochastic duration | Stochastic effects | Concurrency | Deadline·time window | External event | 행동 중지·재개 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Mausam & Weld 2008 | X | O¹ | O | O | O | O | X | X | X |
| PUMA 2010 | O | O | O² | X | O | X | X | X | X |
| Khonji & Khalifa 2023 | O | X | O | O | O | X | X³ | X | X |
| TP-MCTS 2025 | X | O | O | X | O | O | O | O⁴ | X |
| Bertoli et al. 2006 | O | ? | ? | ? | ? | ? | ? | ? | ? |
| Garrett et al. 2020 | O | O | X | X | O | X | X | X | X |

### 비교 항목의 의미

- **Partial observability:** 실제 상태의 일부를 직접 알 수 없어 belief 또는 가능한 상태 집합을 유지한다.
- **Online:** 실행 중 얻은 상태·관측에 따라 다음 행동을 탐색하거나 재계획한다. 사전에 계산한 정책을 조회하는 것과 구분한다.
- **Durative action:** 행동 또는 macro-action의 시간적 길이를 명시적으로 모델링한다. 로봇의 물리적 동작에 시간이 걸린다는 사실만으로 O를 붙이지 않는다.
- **Stochastic duration / effects:** 실행시간의 확률성과 행동 결과의 확률성을 각각 표시한다.
- **Concurrency:** 여러 행동이 실행 구간을 겹쳐 진행할 수 있다.
- **Deadline·time window:** 목표·행동·사건의 완료 제한시각 또는 실행 가능 시간대를 명시적으로 다룬다.
- **External event:** planner가 선택한 행동과 별개인 외부 사건의 발생시각을 명시적으로 다룬다. 일반적인 확률적 상태 전이와 구분한다.
- **행동 중지·재개:** 이미 시작한 행동을 완료 전에 멈추고, 보존된 진행 상태에서 이어서 실행한다. 완료 후 재계획이나 행동열의 다음 행동을 바꾸는 것과 구분한다.

### 표의 세부 근거

1. **Mausam–Weld의 Online O:** §6.2.1의 Online ΔDURexp는 예상과 다른 종료·지연을 관측하면 duration 추정과 정책을 갱신한다. 논문의 모든 해법이 online인 것은 아니며, 비교 실험에서는 offline 버전을 사용했다. [PDF 33–34쪽](01_2008_Mausam_Weld_Stochastic_Durative.pdf#page=33).
2. **PUMA의 Durative action O:** 여러 primitive action을 묶은 유한 길이 macro-action이다. 독립적인 실행시간 분포나 PDDL2.1식 start/end/overall 제약을 갖는 행동 모델은 아니다. 실제 실행은 첫 primitive action 뒤 관측·재계획을 반복한다. [PDF 2–3쪽](02_2010_He_PUMA.pdf#page=2).
3. **HILP의 Deadline·time window X:** duration과 고정 horizon, history별 시간 제약은 다룬다. 표의 열은 개별 행동·목표의 deadline과 time window를 뜻한다. §2의 horizon 종료 조건은 본문 4절에서 별도로 설명했다. [PDF 3–4쪽](03_2023_Khonji_Durative_POMDP.pdf#page=3).
4. **TP-MCTS의 External event O:** 시각이 미리 주어진 TIL을 지원한다. 실행 중 처음 알려지는 외부 사건이나 새로운 목표 유입과는 별도다. [PDF 3쪽 각주 2](04_2025_Berman_TP_MCTS.pdf#page=3).

PUMA의 Tracking 실험에는 움직이는 외부 대상이 있지만, 그 변화는 이산 상태 전이에 포함된다. 표의 External event는 별도 발생시각을 다루는 사건 모델을 기준으로 표시했다. PUMA의 macro 변경과 Garrett의 미실행 plan tail 변경은 진행 중인 primitive action의 중지·재개에 해당하지 않는다. Bertoli의 Partial observability O는 [출판사 초록](https://www.sciencedirect.com/science/article/pii/S0004370206000075)에서 확인했다.

### 모델과 해결 방식

| 논문 | 정보와 불확실성 | 시간과 행동 | 주된 출력과 해결 방식 |
|---|---|---|---|
| U07 Mausam와 Weld 2008 | Full observability, 확률적 결과·duration | 제한된 TGP-style concurrent actions, 이산 시간 | 확장 상태의 정책, RTDP 계열과 근사 |
| B06 PUMA 2010 | 확률적 belief와 관측 | Primitive action을 묶은 open-loop sequence | 현재 행동 선택, macro-action belief search와 refinement |
| B05 Khonji와 Khalifa 2023 | Partial observability, 확률적 전이·duration 및 제약 | History에 누적되는 duration과 horizon | 관측 이력에 따른 deterministic policy, HILP |
| Q01 TP-MCTS 2025 | Full observability, stochastic effects | 고정 duration, start/end/overall, concurrent execution | 다음 사건과 실행 시점, MCTS와 STN |
| B07 Bertoli 등 2006 | 가능한 상태 집합, 비결정적 전이 | 초록의 중심은 strong conditional planning | 모든 가능한 실행의 성공을 요구하는 조건부 계획, BDD와 AND/OR 탐색 |
| B08 Garrett 등 2020 | 물체 pose의 hybrid belief, noisy observation | 조작·지각·기하 제약, 순차 실행 후 재계획 | 현재 belief에서의 task/motion plan, determinization과 구조 재사용 |

같은 단어라도 의미가 다르다. PUMA의 긴 행동열은 PDDL2.1의 구간 invariant를 가진 durative action과 다르다. HILP의 deterministic policy는 **행동 결과가 결정적**이라는 뜻이 아니라, **각 관측 이력에서 하나의 행동을 고른다**는 뜻이다. BDD의 symbolic 표현과 TP-MCTS의 factored state, Garrett의 PDDLStream도 서로 다른 계산 구조다.

## 2 Mausam와 Weld 2008

**Planning with Durative Actions in Stochastic Domains**, Mausam, Daniel S. Weld. JAIR 31, 33–82. [공식 서지](https://jair.org/index.php/jair/article/view/10527) · [PDF](01_2008_Mausam_Weld_Stochastic_Durative.pdf).

### 문제와 해결 방식

순차적 MDP에 동시 행동 집합을 도입하고, 상태를 물리 상태와 진행 중 행동·경과시간의 쌍으로 확장한다. §5.1.2의 기본 형태는 다음과 같다.

\[
s=\langle X,Y\rangle,\qquad Y=\{(a,\delta_a)\}.
\]

\(\delta_a\)는 이미 지난 시간이다. 미래의 실제 종료 시점을 미리 알고 있는 변수로 해석하면 안 된다. §6은 조건부 잔여 duration과 완료 조합에 따라 다음 상태의 확률을 계산한다. 주요 목표는 기대 완료시간 최소화다.

RTDP의 Bellman backup에서 행동 조합을 pruning하거나 sampling하고, heuristic·hybridization으로 탐색을 줄인다. 평균 duration으로 근사한 뒤 재계획하는 방법과 multimodal duration 근사도 비교한다. 모든 근사 방법에 동일한 최적성·종료 보장이 적용되는 것은 아니다.

### 읽을 때의 핵심 경계

§4는 **일반 PDDL2.1에서 시작 시점을 pivot으로만 제한하면 불완전할 수 있음**을 직접 보인다. 반면 후속 알고리즘은 TGP-style action과 이산 시간의 가정에서 전개된다. 논문에 stochastic duration이 있다는 사실만으로 임의의 start/end/overall interaction까지 처리한다고 읽으면 안 된다. 또한 §4의 Conjecture 8을 증명된 정리로 인용하지 않는다.

### 우리 연구에서 검토할 점

진행 중인 행동의 ‘미완료’와 경과시간을 유지하는 기준 모델로 적합하다. 예를 들어 세탁이 예상보다 오래 걸렸다면 시작 시점의 평균값을 계속 사용하는 정책과 잔여시간을 갱신하는 정책을 비교할 수 있다. 다만 이 상태에 belief를 추가할 때에는 숨겨진 진행 상태와 duration의 상관관계도 다시 정의해야 한다. 우리 IPC의 required concurrency 문제 전체를 이 논문의 직접 입력으로 간주할 수는 없다.

**원문 위치:** §4, PDF 17–19쪽; §5.1.2, 22–24쪽; §6, 30쪽 이후. 논문의 Rover·MachineShop은 확률적 실험 변형이며 현재 확보한 IPC PDDL과 동일한 파일이라는 뜻은 아니다.

## 3 He 등 2010 PUMA

**PUMA: Planning Under Uncertainty with Macro-Actions**, Ruijie He, Emma Brunskill, Nicholas Roy. AAAI 24(1), 1089–1095. [공식 서지](https://ojs.aaai.org/index.php/AAAI/article/view/7749) · [PDF](02_2010_He_PUMA.pdf).

### 문제와 해결 방식

긴 horizon에서 primitive action과 관측을 매 단계 모두 분기하면 탐색이 커진다. PUMA는 belief에서 시작 상태를 sampling하고, 보상·정보 획득을 고려해 subgoal을 선택한다. Goal-oriented MDP로 후보 행동열을 생성한 뒤, 관측 trajectory를 sampling하여 macro-action을 평가한다. 계산 여유가 생기면 macro를 짧게 나눠 관측별 후속 선택을 더 세밀하게 만든다.

### 탐색과 실제 실행을 구분해야 한다

첨부 요약의 ‘macro가 끝날 때 관측에 따라 분기’는 **탐색 트리 안의 표현**으로 읽어야 한다. 본문 *Forward Search Using Macro-Actions*는 선택된 macro의 **첫 primitive action만 실행하고, 관측 후 belief를 갱신하여 다시 계획**한다고 설명한다. 따라서 모든 macro를 관측 없이 끝까지 실행하는 시스템으로 설명하면 부정확하다.

Theorem 1의 수렴 주장은 primitive 길이 1까지의 refinement와 관측 분기 커버리지 가정을 사용한다. 작은 표본과 유한 계산시간에서 언제나 같은 보장을 얻는다는 뜻은 아니다. 실험에서도 긴 lookahead의 이점과 계산비용이 함께 나타나며 모든 문제에서 우월하지 않다.

### 우리 연구에서 검토할 점

‘전체 정책을 계산할 것인가, 고정 행동열을 찾을 것인가’라는 양자택일 대신, **행동열로 탐색을 압축하고 실행은 관측에 반응**하는 중간 구조를 제시한다. 우리 문제에서도 유용한 후보지만, concurrency를 허용하려면 단순 action list를 넘어 시작·종료 사건과 점유 자원을 묶는 macro의 의미론이 필요하다. 긴 macro가 짧은 정보 획득 행동의 가치를 숨기는지도 비교해야 한다.

**원문 위치:** macro 생성 Algorithm 1과 실행 설명, PDF 3쪽; refinement와 Theorem 1, 4쪽; 실험과 계산시간의 trade-off, 5–6쪽. 실험은 ISRS·Tracking·Noisy Tiger이며 IPC temporal 문제의 성능표가 아니다.

## 4 Khonji와 Khalifa 2023

**Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions**, Majid Khonji, Duoaa Khalifa. AAAI 37(12), 14927–14936. [공식 서지](https://ojs.aaai.org/index.php/AAAI/article/view/26743) · [PDF](03_2023_Khonji_Durative_POMDP.pdf).

### 문제와 해결 방식

관측 이력 \(q\)마다 선택할 행동을 binary variable \(x_q\)로 나타내며, 관측 뒤에는 하나의 후속 행동을 선택하도록 ILP를 만든다. 기대 비용 제약과 위험 상태에 도달할 확률의 제약을 구분한다. HILP는 전체 history tree를 먼저 만들기보다 낙관적 utility bound와 risk lower bound를 둔 partial ILP를 풀고, 그 해에 필요한 frontier를 확장한다. 과거 상태별 duration을 평가하기 위해 현재 belief뿐 아니라 history로 보정한 smoothed belief도 사용한다.

### Horizon과 deadline은 같은 제약이 아니다

§2의 fixed-duration 설명은 정책 leaf까지의 누적시간이 **적어도 \(h\)**가 되도록 전개한다. 확률 모델의 \(\tau(q)\)도 history의 누적시간과 horizon의 관계를 정의한다. 이를 ‘모든 task의 종료시각이 \(h\) 이하’인 제약으로 바꾸어 설명하면 의미가 달라진다. 모델별 식을 구분해야 하며, 모든 duration 모델을 단순한 독립 확률변수 합으로 읽지도 않는다.

### 우리 연구에서 검토할 점

시간·위험을 reward penalty 하나로 대체하지 않고 제약으로 유지하는 관점이 유용하다. 반면 우리의 여러 행동 중첩과 over-all condition을 이 ILP에 넣는 일은 별도 모델링이다. 온라인 재계획에서도 남은 risk budget을 어떻게 이어 갈지 정의해야 한다. 원문의 실험은 grid 문제와 비교적 짧은 horizon을 사용하므로, 큰 상태 수 실험만으로 깊은 temporal search의 확장성을 판단하지 않는다.

**원문 위치:** §2, PDF 2–4쪽; ILP·smoothing, 4–6쪽; §4 Algorithm 3, 7쪽; §5, 7–9쪽. Gurobi 기반 HILP와 전체 ILP를 비교하고, RAO* 비교는 unit-duration 설정으로 분리한다.

## 5 Berman 등 2025 TP-MCTS

**Online Planning in MDPs with Stochastic Durative Actions**, Tal/Tali Berman, Ronen I. Brafman, Erez Karpas. IJCAI 2025, 8465–8473. [공식 서지](https://www.ijcai.org/proceedings/2025/941) · [PDF](04_2025_Berman_TP_MCTS.pdf).

### 문제와 해결 방식

CoMDP+의 행동은 start/end/overall condition과 stochastic effects를 갖지만 **duration은 고정값**이다. 행동을 start/end의 snap action으로 나누고, 진행 중 표시와 mutex를 추가한다. 탐색 노드는 symbolic state와 STN을 유지한다. STN은 duration·deadline·사건 순서 제약을 확인하고, MCTS는 다음 사건과 시점을 선택한다.

PTRPG는 rollout을 대신해 시간 안의 목표 달성 확률을 추정한다. Root-interval 방식은 단일 scalar 대신 시작시점별 값 \(V(t)\)를 역전파해 유리한 구간을 선택한다. 종료 시점에만 새 행동을 넣는 제약을 벗어난다는 점이 중요하다.

### 보장과 실행 가정

§5는 실행 중 행동의 중단 불가, 탐색 중 환경시간 정지 가정, 행동 시작의 epsilon separation을 명시한다. TIL을 통해 예정된 외생 시각을 표현할 수 있지만, 그것이 미리 모르는 새 요청에 대한 동적 goal 생성과 같지는 않다. §5.2는 **asymptotic optimality가 보장되지 않는다**고 설명한다. STN consistency와 목표 성공확률 최적성도 구분한다.

### 우리 연구에서 검토할 점

현재 [TP-MCTS 코드](../../../../code/reference/01_TP_MCTS/README.md)와 가장 직접적으로 연결된다. Stochastic duration을 추가할 때에는 STN의 등식 duration을 단순한 임의 구간으로 바꾸는 것만으로 충분하지 않다. 실제 완료의 관측, 지연 이후 가능한 후속 행동, 미래 결과별 공통 결정의 일관성을 함께 바꿔야 한다. 계산시간을 실제 시간에 포함하는 실험도 별도로 필요하다.

**원문 위치:** §4–5, PDF 3–5쪽; PTRPG와 실험, 6–8쪽. 저자의 ‘지원 가능 확장’과 실제 구현 기능을 구분한다.

## 6 Bertoli 등 2006

**Strong planning under partial observability**, Piergiorgio Bertoli, Alessandro Cimatti, Marco Roveri, Paolo Traverso. Artificial Intelligence 170(4–5), 337–384. [출판사](https://www.sciencedirect.com/science/article/pii/S0004370206000075) · [기관 서지](https://iris.unitn.it/handle/11572/258694).

### 초록에서 확인되는 범위

초기 상태와 action effects가 비결정적이고 관측이 제한된 환경에서, 가능한 실행 모두가 성공하도록 conditional plan을 찾는다. Belief-space AND/OR search와 symbolic BDD 표현을 결합하며, 초록은 알고리즘의 종료·정확성·완전성을 주장한다. 이는 기대 보상이나 평균 성공률을 높이는 목적과 다른 보장이다.

본문을 확보하지 못했으므로 세부 상태 전이 정의, 선택 함수, 정리의 정확한 전제와 실험 수치는 검토하지 않았다. 다른 strong-cyclic 논문이나 후속 교재의 설명을 이 논문의 본문 결과로 대체하지 않는다.

### 우리 연구에서 검토할 점

우리의 ‘실패하지 않아야 한다’가 모든 가능한 경우를 의미하는지, 실패확률 상한을 의미하는지 구분할 출발점이다. 가령 무한한 지연 가능성이 있는 duration 모델과 유한 deadline을 함께 두면, 어떤 정책에도 모든 경우의 성공을 요구할 수 없을 수 있다. 이는 우리 모델의 검토 질문이며 이 논문이 증명한 temporal 결과가 아니다.

**현재 상태:** PDF 미확보. 본문 리뷰를 완료한 항목과 동등하게 취급하지 않는다. 접근 실패와 서지 확인은 [수집 기록](../_metadata/temporal_belief_review_2026-10-20.json)에 남겼다.

## 7 Garrett 등 2020

**Online Replanning in Belief Space for Partially Observable Task and Motion Problems**, Caelan Reed Garrett, Chris Paxton, Tomás Lozano-Pérez, Leslie Pack Kaelbling, Dieter Fox. ICRA 2020. [MIT 원고](https://dspace.mit.edu/entities/publication/185f37a7-34f9-46c1-a5f6-c684c04cb034) · [PDF](06_2020_Garrett_Belief_Replanning.pdf).

### 문제와 해결 방식

물체 위치의 particle belief와 로봇·서랍 상태를 결합하고, 관측과 연속 조작을 PDDLStream에서 계획한다. 단순히 가장 그럴듯한 관측을 고르는 방식 대신 **self-loop determinization**으로 성공확률과 복구비용을 결정적 action cost에 반영한다. 행동 하나를 실행하고 관측한 뒤 belief를 갱신한다.

새 계획에서는 미실행 tail의 action skeleton과 유지 가능한 상수를 먼저 재사용하고, pose·configuration·trajectory는 다시 구한다. 제한된 재계획이 timeout 내에 풀리지 않으면 구조 제약을 푼다. 이후에만 필요한 비싼 stream 계산을 미루는 방법도 사용한다.

### 무엇을 가져올 수 있는가

서랍을 열거나 가린 물체를 옮기는 행동은 조작과 정보 획득을 동시에 연결한다. 가상 실험과 실제 주방 조작 사례가 있으나, 이는 일반 stochastic-duration scheduling의 실증은 아니다. Replanning이 진행을 유지한다는 주장도 문제와 성공 가능성의 전제를 벗어나 무조건적인 deadline·무실패 보장으로 확대하지 않는다.

### 우리 연구에서 검토할 점

새 관측을 받을 때마다 기존 행동열을 완전히 버리기보다, 유효한 구조와 시간 제약을 재사용하는 비교군을 생각할 수 있다. 그러나 진행 중인 concurrent action은 여기서의 ‘미실행 tail’과 다르다. 이미 시작한 행동의 종료·자원 점유·안전 조건은 고정된 실행 이력으로 따로 유지해야 한다.

**원문 위치:** §III–V, PDF 2–4쪽; §VI Algorithm 1–2, 5–6쪽; §VII–VIII 및 시연 설명, 6–8쪽. 공개 원고는 8쪽이며 학회 인쇄 페이지 수와 구분한다.

## 8 첨부 요약에 반영할 보완

| 첨부 글의 요지 | 보완해 사용할 표현 |
|---|---|
| Mausam와 Weld가 stochastic duration과 concurrency를 지원 | 맞지만 알고리즘의 TGP-style·이산 시간 가정과 일반 PDDL2.1의 표현력을 구분 |
| PUMA는 macro가 종료될 때 관측별 분기 | 탐색 안의 macro 경계 분기와 실제 첫 primitive action 후 관측·재계획을 구분 |
| Khonji와 Khalifa는 durative constrained POMDP를 해결 | 맞지만 horizon을 모든 업무의 완료 deadline으로 동일시하지 않음 |
| TP-MCTS는 MCTS와 temporal reasoning을 결합 | 고정 duration, stochastic effects이며 asymptotic optimality 보장은 없음 |
| Bertoli는 BDD 기반 belief-space search | 초록과 일치. PDF 미확보여서 세부 정리·실험은 검토 보류 |
| Garrett은 belief update 후 온라인 재계획 | Self-loop determinization, tail skeleton 재사용, fallback까지 포함해 읽기 |

## 9 우리 벤치마크에 연결하는 실험안

다음은 구현 전의 비교 설계다. [IPC temporal 벤치마크](../../../benchmarks/temporal/01_벤치마크_안내.md)의 원본은 보존하고, 추가한 확률·관측 모델의 파일과 seed를 따로 기록한다. 여섯 방법이 같은 PDDL을 그대로 입력받는다고 가정하지 않는다.

| 단계 | 실험 조건 | 비교할 질문 |
|---|---|---|
| 1 | 알려진 고정 duration, 완전 관측 | Required concurrency와 시간 제약을 올바르게 처리하는가 |
| 2 | 완전 관측, stochastic duration | 평균 duration 재계획보다 경과시간·미완료 관측을 반영하는가 |
| 3 | 고정 또는 확률적 duration, 숨겨진 facts와 sensing | 정보 획득 가치와 관측 후 재계획이 성공률을 높이는가 |
| 4 | 새로운 요청·deadline 변경, 실행 이력 유지 | 전체 재계획과 유효한 구조·시간 제약 재사용의 비용이 어떻게 다른가 |

먼저 `ipc-2014/04_match-cellar`와 `09_machine-shop`으로 중첩의 의미를, `02_floor-tile`로 행동·자원 관계를 확인한다. Required concurrency에서 실패하는 언어 제한과 탐색시간 부족을 같은 실패 원인으로 묶지 않는다. 단계 2부터는 IPC 원본 결과와 새 확률 모델의 결과를 구분한다.

지표는 목표·deadline 만족률, 실패 유형, 실제 makespan, 의사결정 시간의 분포, 탐색 노드·메모리로 둔다. 확률 제약을 주장할 때에는 개별 재계획의 risk 기준과 전체 실행의 누적 실패율을 구분한다. Strong 보장, chance constraint, empirical success rate, STN consistency를 한 종류의 ‘안전성’으로 합쳐 보고하지 않는다.

당장 읽을 우선순위는 **U07 ↔ Q01 → B06 ↔ B08 → B05**다. B07의 본문을 확보하면 strong 보장의 정확한 조건과 우리 목표의 관계를 추가 검토한다. 연구의 신규성은 이 비교만으로 확정하지 않는다.
