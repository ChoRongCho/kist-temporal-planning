# TP-MCTS 함수별 참조

이 문서는 함수 위치와 자료구조를 다시 찾아보기 위한 참조 자료다. 처음 읽을 때는 [작은 예제로 코드를 따라가는 본문](TP_MCTS_방법론_코드리뷰.md)을 먼저 읽는다.

검토일: 2026-10-22. 기준 저장소 커밋: `c3a0e77`. 대상은 `code/reference/01_TP_MCTS`의 로컬 소스다. 논문의 §5 알고리즘이 실제 함수와 자료구조로 어떻게 연결되는지를 설명한다. 아래의 `selection`, `step`, `time`은 각각 탐색 중 선택, 상태 전이, STN의 계획 시간을 구분해서 읽어야 한다.

## 1. 먼저 볼 전체 호출 흐름

TP-MCTS 실행 경로는 `regular`이며, 논문의 root-interval 버전은 `selection_type='rootInterval'`이다. 기본 인자 `avg`는 스칼라 평가와 가장 이른 시점 선택을 사용하는 경로다.

```text
run_domain.py: run_regular()
  ├─ domains[domain](...)                  도메인·목표·마감시한 구성
  ├─ Grounder._compile()                  행동 파라미터를 구체 객체로 치환
  ├─ Convert_problem(...)                 durative → start/end 분할, mutex 조건 추가
  ├─ MDP(converted_problem, 0.95)         논리 상태 전이와 확률 결과 샘플러
  └─ evaluation_loop(..., mcts.plan, ...)
       └─ plan()
            ├─ create_init_stn(mdp)
            └─ 각 실행 결정마다 반복
                 ├─ C_MCTS(...현재 상태, 현재 STN...)
                 ├─ search(search_time, selection_type)
                 │    └─ selection_root_interval(root) 반복
                 │         ├─ UCT로 이벤트 선택
                 │         ├─ mdp.step(): 확률적 다음 상태 샘플링
                 │         ├─ 새 상태의 후보 생성 + STN pruning
                 │         ├─ heuristic() → TRPG.get_heuristic()
                 │         └─ (평가, root 시작시각 구간) 역전파
                 ├─ mdp.step(root_state, 선택 이벤트)
                 └─ update_stn(..., type='SetTime')
                      └─ 최고 평가 구간의 시작점으로 실행 시각 고정
```

실제 진입점은 [run_regular()](../01_TP_MCTS/unified_planning/run_domain.py#L48), 반복 실행기는 [evaluation_loop()](../01_TP_MCTS/unified_planning/engines/solvers/evaluate.py#L5), 온라인 계획 루프는 [plan()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L500)다. 인자 기본값은 [parser.py](../01_TP_MCTS/unified_planning/parser.py#L3)에 있다.

```bash
# code/reference/01_TP_MCTS에서, 의존성이 준비된 환경 기준
python3 unified_planning/run_domain.py \
  --domain nasa_rover --domain_type regular --deadline 35 \
  --selection_type rootInterval --search_time 1 --search_depth 30 --runs 1
```

`search_time`은 의사결정 한 번의 실제 계산 시간 예산이다. `deadline`은 STN의 계획 시간에 적용되는 목표 달성 마감시한이다. `search_depth`는 시작·종료 이벤트를 선택하는 탐색 깊이다. 세 값은 서로 다른 제한이다.

## 2. 논문의 개념과 파일 대응

| 논문에서의 개념 | 구현 | 확인할 내용 |
|---|---|---|
| CoMDP+ 도메인 | `domains/*.py`, `model/action.py` | 고정 지속시간, START/OVERALL/END 조건, 시작/종료 효과 |
| 오프라인 start/end 컴파일 | `engines/convert_problem.py` | `inExecution`, 대응 start/end 객체, mutex 사전조건 |
| fMDP 상태와 전이 | `engines/state.py`, `engines/mdp.py` | 명제 집합, 효과 적용, 결과 샘플링, 목표 검사 |
| TP-MCTS | `engines/solvers/mcts.py`: `C_MCTS` | `MCTS` 클래스는 STN 없는 비교 경로이고, 주 경로는 `C_MCTS` |
| 상태/행동 노드 | `engines/node.py`: `C_SNode`, `C_ANode` | 상태 아래 행동 후보, 행동 아래 샘플링된 결과 상태들 |
| 경로별 STN | `engines/utils.py`, `plans/stn/stn_plan.py` | 후보마다 clone, 제약 추가, 시간 범위 질의 |
| STN 일관성 검사 | `plans/stn/delta_stn.py` | 증분 Bellman–Ford 갱신, 일관성 상태 보관 |
| PTRPG | `engines/heuristics/trpg.py`: `TRPG` | 이름은 TRPG지만 확률 효과 샘플링과 logistic 평가가 포함됨 |
| root-interval 역전파 | `selection_root_interval()`, `Node.update()` | `(reward, lower, upper)`를 재귀적으로 위로 전달 |
| 구간별 누적 가치 | `engines/linked_list.py` | 구간의 분할·합산, 최고 누적값 및 구간 저장 |
| Schedule | `utils.check_fix_time()` | `max_interval()[0]`을 실행 시점으로 선택 |

## 3. 논리 상태와 시간을 따로 저장한다

[State](../01_TP_MCTS/unified_planning/engines/state.py#L7)는 참인 명제들의 집합 `predicates`를 저장한다. TP-MCTS의 `State`에는 `current_time`이나 남은 실행시간 큐가 없다. 실행 중인 행동은 컴파일 때 추가한 `inExecution(...)` 명제로 나타낸다.

시간은 해당 경로의 `STNPlan`에 있다. 따라서 개념적으로 탐색 상황은 다음 정보의 조합이다.

```text
논리 상태: 무엇이 참인가? 어떤 행동이 실행 중인가?
STN: 어떤 이벤트들이 어떤 순서와 시각 범위로 배치되어 있는가?
```

이 둘의 실제 배치는 [C_SNode](../01_TP_MCTS/unified_planning/engines/node.py#L117)와 [C_ANode](../01_TP_MCTS/unified_planning/engines/node.py#L239)에서 확인할 수 있다. `C_SNode`는 `state`, `depth`, 후보 행동들을 보관한다. 각 `C_ANode`가 후보 행동을 추가한 뒤의 `stn`과 그 이벤트에 대응하는 `STNNode`를 보관한다. 말단 상태의 시간 정보는 주로 `snode.parent.stn`으로 접근한다.

```text
C_SNode(state=s)
  └─ C_ANode(action=a, stn=이 경로에 a까지 추가한 시간 제약)
       ├─ C_SNode(state=s₁)   ← a의 확률적 결과 1
       └─ C_SNode(state=s₂)   ← a의 확률적 결과 2
```

같은 행동 노드 아래에서는 결과 상태를 키로 자식을 찾는다. 트리의 다른 경로들까지 같은 명제 상태라는 이유로 전역 병합하는 구조는 아니다. 경로별 시간 제약을 구분해서 읽어야 한다.

## 4. durative action은 어떻게 start/end로 바뀌는가

[Convert_problem.__init__()](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L11)은 원래 문제를 복제하고 `inExecution`을 추가한 다음 행동을 분할하고 mutex 조건을 만든다.

[분할 코드](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L68)는 한 행동 `a`에 대해 다음 객체를 만든다.

| 항목 | `start_a` | `end_a` |
|---|---|---|
| 조건 | START, 시작 효과가 제공하지 않는 OVERALL, `not inExecution(a)` | END, `inExecution(a)` |
| 효과 | 원래 시작 효과, `inExecution(a)=True` | 원래 종료 효과, `inExecution(a)=False` |
| 확률적 효과 | 이 변환 경로에서 별도 시작 확률 효과를 복사하는 호출은 없음 | `action.probabilistic_effects`를 복사 |
| 연결 정보 | 원래 duration, `end_action` 참조 | `start_action` 참조 |

원문 모델은 시작·종료 효과의 확률성을 기술하지만, 이 변환 함수에서 읽을 수 있는 확률 효과 복사 위치는 `end_action._set_probabilistic_effects(...)`다. 논문 모델과 현재 저장소의 데이터 전달 경로를 구분해야 한다.

실행 중 조건의 보호는 STN만의 역할이 아니다. [_mutex_actions()](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L136)가 원래 OVERALL 조건과 잠재적 효과의 충돌을 검사하고, 충돌하는 start 또는 end의 사전조건에 `not inExecution(...)`을 추가한다. mutex/soft-mutex 검사는 [_check_mutex()](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L189), [_check_soft_mutex()](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L221), 사전조건 부착은 [여기](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L306)에 있다.

따라서 이후의 `MDP.legal_actions()`에서 명제 사전조건을 검사하는 것만으로도, 컴파일된 동시 실행 제한 일부가 적용된다.

## 5. MDP.step()은 논리 상태 전이이며 시간을 진행시키지 않는다

[MDP.legal_actions()](../01_TP_MCTS/unified_planning/engines/mdp.py#L44)는 다음을 검사한다.

1. 긍정 사전조건이 현재 명제 집합에 포함되는가.
2. 부정 사전조건이 현재 명제 집합과 겹치지 않는가.
3. `check_action_relevant()`가 해당 시작 행동을 유효한 변화가 있는 후보로 보는가.

`NoOpAction`은 이 TP-MCTS 경로의 후보에서 제외한다.

[MDP.step()](../01_TP_MCTS/unified_planning/engines/mdp.py#L76)은 실제로 다음 순서를 수행한다.

```python
new_preds = set(state.predicates)
new_preds = self.update_predicate(state, new_preds, action)
next_state = State(new_preds)
terminal = self.is_terminal(next_state)
reward = 1 if terminal else 0
return terminal, next_state, reward
```

[확률 결과 샘플링](../01_TP_MCTS/unified_planning/engines/mdp.py#L132)은 각 `probability_function(state, None)`을 호출하고 `numpy.random.choice(..., p=...)`로 결과를 하나 골라 add/delete 명제 집합을 얻는다. 이 전이 함수가 탐색 중 가상 전이와 바깥 계획 루프의 결과 전이에 모두 사용된다.

목표 검사는 [is_terminal()](../01_TP_MCTS/unified_planning/engines/mdp.py#L34)의 `goals.issubset(state.predicates)`다. 진행 중 행동이 모두 끝났는지는 추가로 요구하지 않는다. 이는 논문의 목표 달성 가정과 이어진다.

## 6. STN pruning은 후보 행동을 만드는 곳에 있다

[C_MCTS.create_Snode_root_interval()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L296)은 논리적으로 가능한 행동을 구해 `C_SNode`에 넘긴다. 실제 시간 검사는 [C_SNode._add_children()](../01_TP_MCTS/unified_planning/engines/node.py#L163)에서 일어난다.

```python
for action in self.possible_actions:
    child = C_ANode(action, stn.clone(), self, previous_chosen_action_node,
                    isInterval=self.isInterval)
    if child.is_consistent():
        self.children[action] = child
    else:
        not_consistent.append(action)

for a in not_consistent:
    self.possible_actions.remove(a)
```

각 후보마다 기존 STN을 복제하고 해당 이벤트의 제약을 추가한다. 검사에 통과하지 못한 행동은 현재 상태 노드의 후보와 자식에서 제외된다. 이 구현에서는 **후보 `C_ANode`를 일단 구성한 뒤, 일관성 검사로 실제 탐색 자식에 넣을지 결정**한다.

논리적 적용 가능성 검사는 `MDP`, 시간적으로 가능한 순서와 배치인지는 `STN`이 담당한다. 둘을 모두 통과해야 UCT의 선택 후보가 된다.

## 7. STN에 실제로 넣는 제약

[C_ANode._add_constraints()](../01_TP_MCTS/unified_planning/engines/node.py#L292)가 직전 이벤트를 구해서 [update_stn()](../01_TP_MCTS/unified_planning/engines/utils.py#L18)을 부른다. 여기서 직전 이벤트는 탐색 중이면 부모 상태 노드 위의 행동 이벤트, 새 탐색의 루트이면 바깥 실행 루프에서 넘긴 `previous_chosen_action_node`다.

| 경우 | 코드에서 하는 일 | 시간적 의미 |
|---|---|---|
| 첫 이벤트 | `stn.add_action(event)` | 계획 시작 이후, 계획 종료 이전에 배치 |
| 후속 이벤트 | `add_constrains_to_previous_chosen_action(...)` | 직전에 선택한 이벤트 이후에 배치 |
| start 선택 | start와 대응 end를 생성하고 `add_potential_end_action(...)` | 종료 − 시작 = duration, 종료를 미선택 종료 집합에 등록 |
| end 선택 | 등록된 end를 찾아 `add_end_action_constrains(...)` | 실제 전개 순서에 end를 넣고 미선택 집합에서 제거 |
| 미선택 종료들이 있음 | 새로 선택한 이벤트를 각 potential end 이전으로 제한 | 끝나야 할 이벤트를 건너뛰어 미래로 진행하지 못하게 함 |
| 실행 결정 확정 | `check_fix_time(..., type='SetTime')` | 선택한 이벤트의 절대 시각을 고정 |

`_potential_end_actions`는 **이미 시작했지만 아직 탐색 경로에서 종료를 선택하지 않은 행동들**이다. 논문의 종료 예정 이벤트와 대응한다. 이것은 상태 쪽의 `inExecution`과 함께 읽어야 한다. 하나는 시간 네트워크, 다른 하나는 논리 상태의 표현이다.

[add_potential_end_action()](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L601)은 종료 시각을 시작 시각과 연결하지만, 그 종료가 반드시 `endPlan` 이전이라는 제약은 아직 넣지 않는다. 이후 [end를 선택할 때](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L528) 그 제약을 넣는다. 그래서 목표가 시작 효과로 달성되면 아직 실행 중인 행동이 있어도 종료할 수 있다.

이 점은 기존 [test_longer_than_deadline()](../01_TP_MCTS/unified_planning/tests/test_stn.py#L159)에 그대로 나타난다. 마감 6, 지속시간 7인 행동의 **start만 추가한 STN은 가능**하지만 **end까지 목표 이전에 선택하면 불가능**하다. 긴 행동의 start를 넣자마자 무조건 pruning한다고 이해하면 실제 코드와 달라진다.

### ‘STN을 매번 계산한다’의 구체적인 의미

[STNPlan.clone()](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L279)은 내부 DeltaSTN과 potential end 사전을 복제한다. [DeltaSimpleTemporalNetwork.add()](../01_TP_MCTS/unified_planning/plans/stn/delta_stn.py#L108)가 새 차이 제약을 넣을 때 [_inc_check()](../01_TP_MCTS/unified_planning/plans/stn/delta_stn.py#L155)를 실행하여 기존 거리 정보를 증분 갱신한다.

`STNPlan.is_consistent()`가 호출될 때마다 모든 제약을 처음부터 푸는 것은 아니다. 내부 [check_stn()](../01_TP_MCTS/unified_planning/plans/stn/delta_stn.py#L130)은 제약 추가 시 갱신된 `_is_sat`을 반환한다. 반면 [get_legal_interval()](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L459)은 하한을 저장된 거리에서 얻고, 상한은 [calculate_shortest_path()](../01_TP_MCTS/unified_planning/plans/stn/delta_stn.py#L251)의 NetworkX Bellman–Ford로 구한다.

즉, 정적인 lookup table이 아니라 **경로마다 증분 갱신하는 제약 그래프와 거리 정보**이며, 구간 상한 질의에는 별도의 최단 경로 계산도 있다.

## 8. MCTS 한 번의 가상 탐색을 따라가기

[Base_MCTS.search()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L93)는 실제 시계 `time.time()`으로 계산 예산을 확인하면서 선택 함수를 반복 호출한다.

```text
selection_type == avg          → C_MCTS.selection()
selection_type == rootInterval → C_MCTS.selection_root_interval()
그 외 선택 값                 → C_MCTS.selection_max()
```

`selection_root_interval_max()`도 파일에 있지만, 위의 `search()` 분기에서 호출되는 root-interval 경로는 `selection_root_interval()`이다. 파일에 있는 함수와 실제 진입 경로를 구분할 필요가 있다.

[selection_root_interval()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L400)의 흐름은 다음과 같다.

1. 후보가 없으면 평가 0을 반환한다. 깊이 제한을 넘으면 현재 상태의 휴리스틱을 반환한다.
2. `uct()`로 시간 검사를 이미 통과한 행동 노드 하나를 선택한다.
3. `mdp.step(snode.state, action)`으로 결과 상태를 샘플링한다.
4. 이번 탐색에서 첫 번째로 선택한 행동의 이벤트 객체를 `root_STNnode`에 보관한다. 재귀가 깊어져도 이 객체를 계속 전달한다.
5. 이미 본 결과 상태이면 그 자식으로 재귀한다.
6. 새 결과이면 `C_SNode`를 만들고 후보들의 STN을 구성·검사한 뒤, `heuristic(next_snode)`로 말단을 평가한다.
7. 현재 말단 경로의 STN에서 **이번 탐색의 첫 행동**에 대한 `(lower, upper)`를 구한다.
8. `(reward, lower, upper)`를 반환하며 각 조상 상태/행동 노드를 갱신한다.

7번에서 구하는 것은 말단 행동 자체의 시작 범위가 아니다. `get_legal_interval(root_STNnode)`이므로 **미래까지 전개했을 때도 가능한 루트 행동의 시작 범위**다. 미래 제약이 현재 행동의 시점 평가에 반영되는 핵심 연결이다.

평가와 역전파는 별도 최상위 `BACKPROP()` 함수 대신 재귀 반환 과정에 들어 있다. 코드를 읽을 때 `selection_root_interval()` 한 함수 안에서 선택, 상태 확장, 평가, 역전파를 모두 찾아야 한다.

## 9. 코드의 TRPG가 논문의 PTRPG다

[C_MCTS.heuristic()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L485)은 다음 정보를 넘긴다.

```python
current_time = snode.parent.stn.get_current_end_time()
lower_bounds = snode.parent.stn.get_lower_bound_potential_end_action()
h = TRPG(self.mdp, snode.state, current_time)
return h.get_heuristic(lower_bounds)
```

`current_time`은 이 경로에서 현재까지 선택한 이벤트들이 허용하는 가장 이른 계획 종료 시각이다. 아직 처리하지 않은 종료 이벤트의 가장 이른 시점도 `lower_bounds`로 전달된다. 휴리스틱이 기존 진행 중 행동의 종료 효과를 너무 일찍 사용하는 것을 제한하는 연결이다.

### 완화된 명제 집합

[TRPG.__init__()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L10)은 `positive`와 `negative` 집합을 만든다. 처음에는 현재 참인 명제와 나머지 명제로 나뉜다. 이후 효과를 추가할 때는 다음과 같다.

```python
negative_eps.update(action.del_effects)
positive_eps.update(action.add_effects)
```

긍정 효과가 생겼다고 기존 부정 집합에서 지우거나, 부정 효과가 생겼다고 긍정 집합에서 지우지 않는다. 따라서 완화 과정에서는 같은 명제가 긍정/부정 양쪽에 누적될 수 있다. 실제 상태 전이의 `new_preds -= del_predicates`와 다른 계산이다. 이 완화가 휴리스틱의 낙관적인 도달 추정을 가능하게 한다.

### 시간과 확률 효과의 전개

[get_heuristic()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L19)은 다음 과정을 반복한다.

1. [init_actions()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L118)로 종료 이벤트의 `earliest`를 만든다. 미시작 행동의 end는 무한대, 실행 중 행동의 end는 STN에서 받은 하한을 사용한다.
2. 긍정/부정 사전조건을 만족하고 종료 시각 제한을 통과한 행동들의 효과를 누적한다.
3. start를 적용하면 대응 end의 가장 이른 시각을 `t + duration`으로 갱신한다.
4. [add_probabilistic_effects()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L107)는 실제 MDP의 확률 효과 샘플러를 호출한다. 한 번 사용한 확률 행동은 `legal_probabilistic_actions`에도 보관하여 반복 샘플링한다. end 효과의 재시도에는 지속시간 간격을 둔다.
5. 새 리터럴이 생기면 같은 `t`에서 다시 전개한다. 변화가 없으면 실행 가능한 다음 종료 시각의 최솟값으로 `t`를 옮긴다.
6. 목표 리터럴을 모두 얻거나 마감시한을 넘으면 종료한다.

이 구현의 시간 진행은 모든 초를 순회하는 고정 timestep 루프가 아니다. 사실 집합이 변하는 동안 같은 시간에서 전개하고, 이후 `earliest`의 다음 시점으로 이동한다. 휴리스틱 내부에서도 전체 STN을 매 단계 복제해 검사하지는 않는다. 전달받은 시간 하한을 사용하는 완화 계산이다.

### 도달시간에서 평가값으로 변환

마지막에 호출되는 [logistic_evaluate()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L90)는 다음을 구현한다.

$$
D'=D+1,\qquad z_1=\ln\frac{t_g}{D'-t_g},\qquad
p=\frac{1}{1+\exp(-(-0.5z_1+1))}
$$

`t_g > deadline`이면 0, `t_g == 0`이면 1을 반환한다. `prob_evaluate()`와 `add_evaluate()`라는 다른 변환도 파일에 있지만, 현재 `get_heuristic()`의 끝에서 사용하는 것은 `logistic_evaluate()`다.

여기서 `p`는 휴리스틱 평가다. 본문에 쓰는 ‘성공 가능성’과 연결되지만, 모든 실제 결과 경로의 확률을 정확히 합산한 값은 아니다. STN 일관성 검사를 대신하지도 않는다.

## 10. root-interval 역전파의 자료구조

각 interval 노드는 [Node.__init__(isInterval=True)](../01_TP_MCTS/unified_planning/engines/node.py#L12)에서 `LinkedList`를 갖는다. [Node.update()](../01_TP_MCTS/unified_planning/engines/node.py#L49)는 방문 횟수를 증가시키고 구간이 주어지면 `self._linkList.update(lower, upper, reward)`를 호출한다.

[LinkedList.update()](../01_TP_MCTS/unified_planning/engines/linked_list.py#L119)는 겹치는 부분을 잘라서 그 부분의 값을 합산한다. 예를 들어 두 번의 말단 평가가 다음과 같다고 하자. 아래 값은 자료구조를 설명하기 위한 예시 입력이다.

```text
첫 평가: [3, 5]에 0.8
둘째 평가: [4, 6]에 0.6

누적 결과:
[3, 3.999] → 0.8
[4, 5]     → 1.4
[5.001, 6] → 0.6
```

코드의 `epsilon=0.001` 때문에 구간 분할의 경계가 위처럼 표시된다. 이 값은 전체 계획을 0.001초씩 시뮬레이션하는 timestep을 뜻하지 않는다.

`LinkedList.max_value`는 최대 **누적값**, `max_interval`은 저장된 최고 구간이다. interval 모드의 [Node.value](../01_TP_MCTS/unified_planning/engines/node.py#L35)는 `max_value / count`다. 예시에서는 방문 횟수 2, `max_interval=(4,5)`, `Node.value=0.7`이 된다.

[selection_root_interval()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L429)은 재귀에서 받은 `reward`에 할인율을 적용한 뒤 같은 `(lower, upper)`로 상태·행동 노드를 갱신한다. 구간 밖은 따로 같은 보상을 추가하지 않는다. 방문 횟수에는 반영되므로 전체 방문 횟수로 나눌 때 그 차이가 평가에 나타난다.

## 11. 행동과 시작 시각은 어디에서 선택되는가

논문의 의사결정 결과는 개념적으로 `(action, time)`이다. 현재 코드에서는 두 값의 선택이 함수 경계상 나뉘어 있다.

1. [Base_MCTS.best_action()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L73)은 방문한 루트 행동 노드 중 `value`가 가장 큰 **행동 객체**를 반환한다.
2. `search()`의 반환값도 행동 객체다. `(action, time)` 튜플을 반환하지 않는다.
3. [plan()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L530)은 선택한 행동의 노드를 꺼내 `update_stn(..., type='SetTime', action_node=...)`에 전달한다.
4. [check_fix_time()](../01_TP_MCTS/unified_planning/engines/utils.py#L91)은 root-interval이면 `action_node.max_interval()[0]`을 선택하고, 그 외에는 STN의 가장 이른 시각을 선택한다.
5. [fix_action_time()](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L573)이 계획 시작과 이벤트 사이에 같은 하한·상한을 넣어 절대 시각을 고정한다.

```text
논문: Search → Schedule → Step(a,t)

이 저장소의 plan():
  action = mcts.search(...)
  terminal, root_state, reward = mdp.step(root_state, action)
  action_node = mcts.root_node.children[action]
  previous_action_node = update_stn(
      stn, action, previous_action_node,
      type='SetTime', action_node=action_node
  )
```

이 저장소에서는 `MDP.step()`에 `t` 인자가 없고 상태 전이 후 STN에 시각을 기록한다. 시간과 논리 상태를 분리한 실험용 시뮬레이션의 흐름이다. 실제 장치에 `(행동, 미래 시각)` 명령을 보내는 디스패처나, 선택 시각까지 실제 시간을 기다리는 `sleep()`은 이 `plan()` 경로에 없다.

따라서 대화에서 말한 ‘15초까지 기다린다’는 것은 논문의 실행 의미를 설명한 표현이다. 이 코드를 실행하면 **호스트 시계로 15초를 기다리는 대신 계획 시간 15를 STN에 기록하고 다음 상태로 전개**한다. 호스트 시계가 쓰이는 주된 곳은 MCTS의 계산 예산이다.

## 12. 동시 실행, 순서, 예약 변경을 코드에서 읽는 법

한 실행 결정이 한 durative action 전체를 완료하는 것은 아니다. 선택한 것이 `start_a`이면 `inExecution(a)`를 켠 뒤 다음 결정을 내릴 수 있다.

```text
start_a → start_b → end_b → end_a

상태 변화:
{} → {inExecution(a)}
   → {inExecution(a), inExecution(b)}
   → {inExecution(a), done_b}
   → {done_a, done_b}
```

실제 시간 구간은 STN이 결정하므로 start/end 이벤트를 하나씩 처리해도 행동의 실행 구간은 겹친다. `start_b`를 선택하기 위해 `end_a`를 먼저 처리할 필요가 없다.

[add_constrains_to_previous_chosen_action()](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L487)은 이전 선택 이후에 새 이벤트를 배치한다. 따라서 `a1@3 → a2@5 → a3@7`은 이 순서의 이벤트 경로로 표현한다. `a1@3 → a3@7`을 이미 확정한 다음 그 앞에 `a2@5`를 삽입하는 실행 루프는 없다. 이 제약은 최종 시간표를 만들 때 탐색하는 이벤트 순서를 시간순으로 정한다.

실제 결정을 내리기 전의 한 번의 MCTS 탐색은 여러 미래 이벤트까지 전개한다. ‘실행은 하나씩 결정한다’는 것이 ‘미래 행동을 보지 않고 결정한다’는 뜻은 아니다.

`plan()`에는 실제 매 초마다 새 결정을 내리는 루프가 없으며, 선택 시각 전에 들어오는 외부 메시지를 받아 기존 선택을 취소하는 콜백도 없다. 이 구조의 확장을 생각할 때는 논리 전이 함수, 미래 이벤트 샘플러, 실행/관측 루프를 구분할 필요가 있다.

## 13. 논문의 수식을 코드 필드로 읽을 때 구분할 값

이 절은 논문의 기호를 실제 변수와 대응시키기 위한 기록이다. 원본 코드는 변경하지 않았다.

### 13.1 누적값, 평균값, UCT 입력

논문은 누적 가치 `V`와 방문 횟수 `N`을 설명한다. 코드의 `Node.value`가 항상 그 누적 `V`인 것은 아니다.

- interval 모드: `Node.value = LinkedList.max_value / count`.
- scalar 모드: `Node.update()`가 먼저 `count`를 늘리고 `(기존 value * count + reward) / (count + 1)`로 갱신한다.
- [UCT](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L53)의 exploitation 항은 두 모드 모두 `anode.value / anode.count`다.
- 최종 `best_action()`은 `anode.value` 자체를 비교한다.

실제 클래스에 값을 넣은 결과는 다음과 같다.

| 입력 | 저장된 값 | UCT의 exploitation 항 |
|---|---:|---:|
| interval: `[3,5] += 0.8`, `[4,6] += 0.6` | 최고 누적값 1.4, `count=2`, `value=0.7` | `0.7/2=0.35` |
| scalar: reward 1, 1로 두 번 update | `count=2`, `value=2/3` | `(2/3)/2=1/3` |

따라서 코드의 `value`를 논문의 누적 `V`로 바로 치환하여 UCT 식을 읽으면 다른 계산을 하게 된다. 추적 스크립트가 저장 필드와 UCT 입력을 따로 출력하는 이유다.

### 13.2 할인율은 물리 시간이 아니라 탐색 단계에 적용된다

[run_regular()](../01_TP_MCTS/unified_planning/run_domain.py#L81)은 MDP의 `discount_factor`를 0.95로 만든다. `selection_root_interval()`은 재귀 반환마다 한 번 이 값을 곱한다. 10초짜리 행동이라고 해서 `0.95**10`을 곱하는 방식이 아니다. 시작/종료 이벤트를 몇 단계 지나 평가가 올라오는지가 수치에 반영된다.

따라서 원문에서 설명하는 목표 달성 확률과 현재 구현에서 할인되어 누적되는 `reward`를 수치상 완전히 같은 값으로 취급하지 않는다.

### 13.3 시간의 엄격한 부등식과 수치 표현

원문은 epsilon separation과 엄격한 이벤트 순서를 설명한다. 현재 [STN 제약 추가](../01_TP_MCTS/unified_planning/engines/utils.py#L45)에는 이전 이벤트와 새 이벤트 사이에 `lower_bound=0`을 넣는다. potential end와의 순서에도 [하한 0](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L524)을 사용한다. 따라서 코드의 작은 예제에서는 서로 다른 start가 같은 계획 시각 0으로 기록될 수 있다.

`LinkedList.epsilon=0.001`은 구간 분할에 사용된다. 이 값을 모든 STN 이벤트의 시작 시각 분리 제약이라고 해석해서는 안 된다.

또한 STN 내부는 `Fraction`을 쓰지만 [시각·구간 반환 함수](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L447)는 `.numerator`를 꺼내 사용한다. `fix_action_time()`에는 소수 부분이 0.002보다 작은 값을 정수부로 맞추는 처리도 있다. 아래 실행 추적은 정수 지속시간과 정수 구간 경계에 대한 결과이며, 이를 임의의 유리수 시각에 대한 검증으로 확장하지 않는다.

### 13.4 최고 구간 선택과 트리 재사용

[update_max_value()](../01_TP_MCTS/unified_planning/engines/linked_list.py#L177)는 기존 최대값보다 **엄격히 큰** 값이 생길 때 저장된 구간을 교체한다. `check_fix_time()`은 그렇게 저장된 구간의 하한을 사용한다. 원문의 ‘최고 평가를 얻는 가장 이른 시점’과 연결해서 읽되, 코드에서 같은 값의 구간이 생겼을 때의 보관 순서는 이 갱신 조건에 따라 결정된다.

[plan()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L505)의 `reuse=False`가 기본 실행값이다. 따라서 다음 결정에서는 현재 명제 상태와 확정된 STN을 이어받지만 **이전 탐색 트리의 방문 횟수와 가치 전체는 기본적으로 재사용하지 않는다.** 재사용 관련 분기가 존재하는 것과 그 분기가 현재 켜져 있는 것은 별개다.

## 14. 외생 제약·부분 관측에 대응하는 코드의 현재 위치

### 마감시한

도메인의 `problem.set_deadline(...)`에서 시작하여 `create_init_stn()`과 `STNPlan.add_deadline()`으로 이어진다. 이 경로는 계획 루프와 연결되어 있다.

### TIL 또는 예정된 외생 이벤트

모델 계층에는 [Problem.add_timed_effect()](../01_TP_MCTS/unified_planning/model/problem.py#L375)와 `timed_effects` 저장소가 있다. 그러나 이 리뷰에서 따라간 `run_regular → Convert_problem → MDP.step → plan` 경로에는 **`timed_effects`를 필수 시작/종료 행동으로 컴파일하고 예정 시점에 자동 적용하는 연결이 나타나지 않는다.** `MDP.step()`은 선택한 행동의 효과를 적용하며, 별도의 시간 이벤트 큐를 읽지 않는다.

논문 각주 2의 ‘TIL을 시각 0의 행동으로 컴파일할 수 있다’는 모델 설명과, 이 저장소에 그 컴파일·자동 실행 경로가 구현되어 있다는 주장은 구분한다. 모델 API가 있다는 것만으로 실험 루프가 예정된 외부 사건을 처리한다고 단정할 수 없다.

### 부분 관측과 실행 도중의 새 이벤트

현재 `State`는 단일 명제 상태이며, 확률 결과를 샘플링한 뒤 그 결과 상태를 직접 다음 루트로 사용한다. belief, observation model, 관측에 따른 belief update는 이 경로에 없다. `plan()`에도 외부 이벤트 수신이나 미실행 결정의 취소·재예약 처리가 없다.

향후 확장 위치를 코드상으로 짚으면, 상태 표현은 `State/MDP`, 탐색 노드와 결과 분기는 `C_SNode/C_ANode`, 시간 조건은 `update_stn/STNPlan`, 새 관측에 따른 다음 의사결정 시작은 `plan()`이다. 이 항목은 구현 위치를 연결하기 위한 설명이며, 새 알고리즘을 구현한 것은 아니다.

## 15. 기존 비교 알고리즘 경로와 구분하기

`--domain_type combination`은 [run_combination()](../01_TP_MCTS/unified_planning/run_domain.py#L108)으로 들어가며, `Convert_problem_combination`, `combinationMDP`, `MCTS` 또는 `RTDP`를 사용한다. TP-MCTS의 `C_MCTS`를 읽다가 이 경로의 시간 큐를 섞어 해석하지 않아야 한다.

[CombinationState](../01_TP_MCTS/unified_planning/engines/state.py#L41)에는 `current_time`과 active action queue가 있다. [combinationMDP.step()](../01_TP_MCTS/unified_planning/engines/mdp.py#L177)은 가장 가까운 종료까지 `delta`만큼 시간을 옮기고 남은 행동 시간을 갱신한다. [_add_no_op_action()](../01_TP_MCTS/unified_planning/engines/convert_problem_combination.py#L258)이 만드는 `noop`도 이 비교 경로에 있다.

반면 TP-MCTS의 `MDP.legal_actions()`는 `NoOpAction`을 제외한다. 따라서 저장소에서 `noop`을 발견했다고 TP-MCTS가 매 timestep `WAIT` 행동을 선택하는 구조라고 해석하면 경로가 섞인다.

## 16. 작은 실행으로 확인한 연결

[trace_tp_mcts.py](trace_tp_mcts.py)는 이 저장소의 원본 클래스를 직접 사용한다. 테스트용 문제는 A의 지속시간 10, B의 지속시간 4, 두 종료 효과를 목표로 삼고 마감시한은 20이다. 추적 과정에서 A의 시작을 0으로 고정한다.

### 16.1 미래의 종료 순서가 앞선 시작 구간을 바꾼다

| 전개한 경로 | `start_B`의 허용 구간 | 이유 |
|---|---|---|
| `start_A@0 → start_B` | `[0,10]` | A의 미선택 종료를 건너뛰어 B를 시작할 수 없음 |
| 위 경로 뒤에 `end_A → end_B` | `[6,10]` | A는 10에 종료. B의 종료가 그 이후이므로 B 시작은 최소 6 |
| 위 경로 뒤에 `end_B → end_A` | `[0,6]` | B 종료가 10 이전이므로 B 시작은 최대 6 |

이것이 말단 STN을 보고 루트 시작 구간을 구한다는 설명의 실제 계산이다. 현재 구현의 비엄격 부등식에 따른 구간이므로 경계 6과 10이 포함된다.

### 16.2 논리 후보가 STN에서 제거된다

A가 0에, B가 1에 시작했다면 각 종료는 10과 5다. 두 행동이 실행 중이므로 논리 후보에는 `end_a`, `end_b`가 모두 있다. 하지만 `end_a`를 다음으로 고르면 10에 끝나는 A가 아직 처리하지 않은 B의 종료 5보다 먼저여야 하므로 모순이다.

```text
MDP의 논리 후보:      [end_a, end_b]
C_SNode의 시간 후보: [end_b]
```

추적 스크립트는 `C_SNode`를 실제로 생성하여 이 후보 제거를 확인한다.

### 16.3 실제 계획 루프의 한 실행

같은 작은 문제를 `plan(..., selection_type='rootInterval')`에 넘긴 실행에서는 다음 전개를 얻었다.

```text
start_b → 계획 시간 0
start_a → 계획 시간 0
end_b   → 계획 시간 4
end_a   → 계획 시간 10
결과: success=1, makespan=10
```

시작 이벤트를 순차 선택해도 두 durative action의 실행은 겹친다. 이 예제의 동일한 시작 시각은 앞서 확인한 코드의 하한 0 제약과 연결된다. 난수 시드는 고정했지만 탐색은 wall-clock 예산으로 반복하므로 재실행 시 방문 횟수와 구체적인 선택 경로가 항상 동일하다고 가정하지 않는다.

### 16.4 검증 범위와 결과

2026-10-22에 기존 Docker 이미지 `tp-mcts:local`에서 원본 소스와 리뷰 스크립트를 읽기 전용으로 연결하고 네트워크를 끈 상태로 실행했다. 사용 이미지 ID는 `sha256:29577c4e609d4d85877f82888572006e21891f58a560d6faef7b5b775f91145f`다.

- 행동 2개가 `start_a`, `end_a`, `start_b`, `end_b`로 변환되는 것을 확인.
- `State`에 `current_time` 없이 `inExecution`이 반영되는 것을 확인.
- 서로 다른 미래 종료 순서에 따른 시작 구간 계산과 후보 pruning을 assertion으로 확인.
- 실제 `Node/LinkedList`의 구간 합산, 최고 구간과 UCT 입력값을 확인.
- 이 문제의 PTRPG 평가값 `0.7403243579133316`을 확인. 이는 목표 도달시간 10에 대한 logistic 평가와 같았다.
- 실제 root-interval 계획 루프가 목표를 달성하고 makespan 10을 반환하는 것을 확인.
- 기존 `test_stn`, `test_linkedList`의 **19개 테스트 통과**. 전체 테스트 스위트나 논문의 모든 벤치마크를 실행한 결과는 아니다.

재현 명령은 [README](README.md#추적-실행)에 있다. 원본 TP-MCTS 소스는 변경하지 않았다.
