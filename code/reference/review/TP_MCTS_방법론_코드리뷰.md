# TP-MCTS 코드를 작은 예제로 따라가기

이 코드에서 알고 싶은 것은 하나다. **‘다음에 어떤 행동을 언제 시작할지’를 어떻게 계산하는가?** 행동 두 개짜리 문제를 실제 코드에 넣고, 상태와 시간이 바뀌는 과정을 따라가 보자.

행동·목표·초기 상태를 어디서 만들고, 최초 STN에는 어떤 제약을 넣는지부터 보려면 [문제 생성과 초기화](TP_MCTS_문제생성과초기화.md)를 먼저 읽는다. 이 본문은 그 입력이 준비된 다음부터 이어진다.

| 행동 | 걸리는 시간 | 시작할 때 | 끝날 때 |
|---|---:|---|---|
| A | 10초 | A가 실행 중이 됨 | `done_a=True` |
| B | 4초 | B가 실행 중이 됨 | `done_b=True` |

목표는 **20초 안에 `done_a`와 `done_b`를 모두 참으로 만드는 것**이다. 두 행동은 서로 방해하지 않는다. 처음에는 둘 다 시작하지 않았고 두 목표도 거짓이다.

이 예제는 [trace_tp_mcts.py](trace_tp_mcts.py)에 들어 있다. 설명의 앞부분에서는 시간 계산에 집중할 수 있도록 결과를 결정적으로 두었다. 확률적 결과가 들어가는 위치는 뒤에서 따로 연결한다. 논문의 root-interval 버전인 `selection_type='rootInterval'`을 따라간다.

## 1. 먼저 A와 B를 각각 시작·종료로 나눈다

문제 입력에는 ‘A를 실행하면 10초 뒤 끝난다’는 행동 하나가 있다. 그런데 탐색이 A를 하나의 완료된 덩어리로 처리하면, A가 진행되는 중간에 B를 넣기 어렵다.

그래서 [Convert_problem](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L68)이 다음처럼 바꾼다.

```text
A → start_a, end_a
B → start_b, end_b
```

A에 대한 실제 코드에서 핵심만 읽으면 다음과 같다.

```python
start_action.add_effect(self._inExecution(object_start), True)
start_action.add_precondition(self._inExecution(object_start), False)

end_action.add_effect(self._inExecution(object_start), False)
end_action.add_precondition(self._inExecution(object_start), True)
```

`inExecution`은 ‘지금 실행 중인가?’라는 표시다. 네 줄은 각각 다음 뜻이다.

1. A를 시작하면 ‘A 실행 중’을 참으로 만든다.
2. A가 이미 실행 중이면 같은 A를 또 시작하지 못한다.
3. A를 끝내면 ‘A 실행 중’을 거짓으로 만든다.
4. A가 실행 중이어야 A의 종료를 처리할 수 있다.

여기에 원래의 종료 효과 `done_a=True`도 `end_a`에 붙는다. **탐색이 고르는 단위는 이제 A 전체가 아니라 `start_a`나 `end_a` 같은 이벤트다.**

## 2. ‘무엇이 참인가’와 ‘몇 초인가’는 따로 저장한다

A를 시각 0에 시작했다고 해보자. 코드에 필요한 정보는 두 종류다.

```text
State: A가 실행 중이다. done_a와 done_b는 아직 거짓이다.
STN:   A 시작=0, A 종료=A 시작+10.
```

실제 [State](../01_TP_MCTS/unified_planning/engines/state.py#L7)의 `predicates`에는 참인 명제만 들어간다. 이때 출력은 다음과 같다.

```text
{inExecution(start-a)}
```

시간은 `State`에 들어 있지 않다. **A가 10초에 끝난다는 정보는 STN에 있다.**

이 구분 덕분에 탐색 중에는 ‘A와 B가 실행 중’이라는 논리 상태를 유지하면서도, B의 시작을 1초로 할지 6초로 할지는 아직 범위로 남겨둘 수 있다.

## 3. 이제 ‘다음에 할 수 있는 이벤트’를 만든다

현재는 A만 실행 중이다. 먼저 [MDP.legal_actions()](../01_TP_MCTS/unified_planning/engines/mdp.py#L44)가 명제 상태를 검사한다.

```text
start_a: A가 이미 실행 중이므로 제외
end_a:   A가 실행 중이므로 후보
start_b: B는 아직 시작하지 않았으므로 후보
end_b:   B를 시작하지 않았으므로 제외
```

실제 추적 결과도 다음과 같다.

```text
legal_actions = [end_a, start_b]
```

여기서 `end_a`가 후보라는 말은 ‘A를 지금 마음대로 끝낼 수 있다’는 뜻이 아니다. **다음으로 A의 종료를 처리하는 경로도 탐색하겠다**는 뜻이다. A의 종료 시각 자체는 STN이 10으로 제한한다.

이후 [C_SNode._add_children()](../01_TP_MCTS/unified_planning/engines/node.py#L174)이 각 후보에 시간 조건을 붙인다.

```python
child = C_ANode(action, stn.clone(), self,
                previous_chosen_action_node, isInterval=self.isInterval)
if child.is_consistent():
    self.children[action] = child
```

`stn.clone()`이 중요하다. `end_a`를 선택해 보는 시간표와 `start_b`를 선택해 보는 시간표는 서로 다른 복사본에 만들어진다. **후보 하나를 시험했다고 현재 확정된 실행 이력이 바뀌지 않는다.**

이 단계에서는 아직 어느 후보가 더 좋은지 고르지 않는다. 우선 각 후보가 시간적으로 가능한지를 검사한다.

## 4. B를 시작하는 후보의 STN에는 무엇이 추가될까?

`start_b` 후보를 만드는 [update_stn()](../01_TP_MCTS/unified_planning/engines/utils.py#L42)은 B의 시작과 종료를 연결한다.

```text
B 종료 = B 시작 + 4
```

그리고 A의 종료가 아직 처리되지 않았으므로, 지금 선택한 B의 시작은 A의 종료보다 앞에 놓인다. 현재 구현은 경계가 같은 경우도 허용한다.

```text
0 ≤ B 시작 ≤ A 종료=10
```

그래서 실제 계산 결과는 다음과 같다.

```text
start_b의 가능한 시각 = [0, 10]
```

아직 B가 **정확히 몇 초에 시작하는지는 결정하지 않았다.** ‘다음으로 B를 시작하는 경로’를 만들고 그 경로가 허용하는 구간을 계산했을 뿐이다.

## 5. 미래를 더 탐색하면 B의 시작 구간이 좁아진다

이제 MCTS가 `start_b` 뒤에 어떤 종료가 먼저 오는지도 살펴본다고 하자.

**경로 1: A가 먼저 끝나고, B가 나중에 끝난다.**

```text
start_a@0 → start_b → end_a@10 → end_b
```

B는 4초짜리이므로, B가 10초 이후에 끝나려면 시작이 최소 6초여야 한다.

$$
B_{start}+4\geq10\quad\Rightarrow\quad B_{start}\geq6
$$

원래 구간 `[0,10]`과 합치면 **`[6,10]`**이다.

**경로 2: B가 먼저 끝나고, A가 나중에 끝난다.**

```text
start_a@0 → start_b → end_b → end_a@10
```

이번에는 B가 10초 이전에 끝나야 하므로 다음과 같다.

$$
B_{start}+4\leq10\quad\Rightarrow\quad B_{start}\leq6
$$

따라서 **`[0,6]`**이다. 두 값은 추적 스크립트에서 원본 STN 코드로 계산해 확인했다.

| 어디까지 탐색했는가 | B 시작 구간 |
|---|---|
| B 시작만 추가 | `[0,10]` |
| 미래에 `end_a → end_b`까지 추가 | `[6,10]` |
| 미래에 `end_b → end_a`까지 추가 | `[0,6]` |

이것이 **미래의 행동 순서를 보고, 지금 선택할 행동의 시작 가능 시간을 알아낸다**는 말의 구체적인 의미다.

코드에서는 [selection_root_interval()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L423)이 이번 탐색의 첫 행동 이벤트를 `root_STNnode`에 보관한다. 깊은 노드에서도 같은 이벤트를 넘겨받아 다음을 계산한다.

```python
lower, upper = anode.stn.get_legal_interval(root_STNnode)
```

이 예제의 첫 탐색 행동은 `start_b`다. 그러므로 말단의 STN에 ‘B를 언제 시작할 수 있는가’를 물으면, **그 말단까지 추가된 미래 제약이 반영된 구간**을 얻는다.

## 6. 아예 불가능한 순서는 탐색 후보에서 빠진다

같은 예제에서 이번에는 B의 시작을 1초로 고정해 검사해 보자.

```text
A: 0초에 시작 → 10초에 종료
B: 1초에 시작 →  5초에 종료
```

현재 명제 상태는 ‘A와 B 모두 실행 중’이다. 명제만 보면 다음으로 `end_a`를 고를 수도 있고 `end_b`를 고를 수도 있다.

그런데 `end_a`를 먼저 고르면, 아직 처리하지 않은 B의 종료보다 A의 종료가 앞서야 한다. **10초가 5초보다 앞서야 하므로 불가능하다.**

```mermaid
flowchart LR
    S["A와 B 모두 실행 중"] --> A["다음으로 end_a?"]
    S --> B["다음으로 end_b?"]
    A --> X["10 ≤ 5가 필요함 → 모순 → 후보 제외"]
    B --> Y["5 ≤ 10 → 가능 → 후보 유지"]
```

실제 코드의 출력은 다음과 같다.

```text
MDP가 만든 논리 후보:        [end_a, end_b]
STN 검사 후 남은 탐색 후보: [end_b]
```

여기서 MCTS가 `end_a`를 골라 여러 번 시뮬레이션한 뒤 점수가 나빠서 포기한 것이 아니다. **후보를 만들 때 STN 검사로 미리 제거**한다. 이 일을 하는 것이 앞에서 본 `child.is_consistent()`다.

이때 제거되는 것은 이 상태·시간 조건에서의 `end_a` 후보다. A라는 행동 전체를 모든 탐색에서 금지하는 것은 아니다.

## 7. 남은 후보 중 MCTS가 하나를 골라 다음 상태를 만든다

이제 후보가 시간적으로 가능하다는 것은 확인했다. 다음은 후보들의 전망을 비교할 차례다. 예를 들어 A를 끝낸 뒤 B를 시작하면 끝까지 14초가 걸리고, B를 A와 겹치게 시작하면 더 일찍 목표를 달성할 수 있다. 이 결정적 예제에서는 둘 다 마감 20초 안에 성공할 수 있다. 실제 확률적 문제에서는 남은 여유가 실패 후 재시도 기회와 연결되며, PTRPG는 이 시간 차이를 평가값에 반영한다.

[selection_root_interval()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L419)은 다음을 수행한다.

```python
action = self.uct(snode, explore_constant)
terminal, next_state, reward = self.mdp.step(snode.state, action)
anode = snode.children[action]
```

첫 줄은 지금까지의 평가와 탐색 횟수를 이용해 후보 하나를 고른다. 둘째 줄은 그 이벤트를 **가상으로 적용했을 때의 결과 상태**를 만든다. 셋째 줄은 그 후보에 해당하는 행동 노드를 가져온다.

`start_b`를 골랐다면 다음과 같이 바뀐다.

```text
전: {A 실행 중}
후: {A 실행 중, B 실행 중}
```

[MDP.step()](../01_TP_MCTS/unified_planning/engines/mdp.py#L76)의 시작은 다음과 같다.

```python
new_preds = set(state.predicates)
new_preds = self.update_predicate(state, new_preds, action)
next_state = State(new_preds)
```

`new_preds`는 복사본이다. **탐색 중 `step()`을 여러 번 호출해도 바깥 실행 루프의 현재 상태를 덮어쓰지 않는다.** STN의 복사본과 마찬가지로 여러 미래를 시험하기 위한 상태 복사본이다.

### 확률적 결과는 여기서 들어간다

앞의 A·B 예제는 결과가 고정되어 있지만 실제 도메인에서는 종료 효과가 실패할 수 있다. [apply_probabilistic_effects()](../01_TP_MCTS/unified_planning/engines/mdp.py#L141)는 다음처럼 결과를 하나 뽑는다.

```python
prob_outcomes = pe.probability_function(state, None)
index = np.random.choice(len(prob_outcomes), p=list(prob_outcomes.keys()))
```

예를 들어 B의 종료에 성공 0.7, 실패 0.3이 있다면 `end_b`를 탐색할 때 다음 중 하나의 상태로 간다.

```text
end_b
  ├─ 성공: B 실행 중 표시 제거, done_b=True
  └─ 실패: B 실행 중 표시 제거, done_b는 여전히 False
```

행동 노드의 자식들은 이 서로 다른 결과 상태들이다. 이미 탐색했던 결과 상태이면 기존 자식으로 더 내려가고, 처음 본 결과이면 새 자식을 만든다.

## 8. 새로운 말단에 도착하면 PTRPG가 전망을 평가한다

새 상태에서 목표를 아직 달성하지 못했다면, 남은 모든 미래를 끝까지 펼칠 수는 없다. 그래서 **‘여기서부터 목표까지 얼마나 빨리 갈 수 있을까?’를 단순한 문제로 바꾸어 추정**한다.

이 저장소에서는 이름이 `PTRPG`가 아니라 [TRPG](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L8)다. 하지만 내부에 확률 효과 샘플링과 성공 가능성 점수 변환이 들어 있어서, 논문의 PTRPG에 해당한다.

휴리스틱은 현재 경로의 STN에서 시간 정보를 먼저 받는다.

```python
current_time = snode.parent.stn.get_current_end_time()
lower_bounds = snode.parent.stn.get_lower_bound_potential_end_action()
h = TRPG(self.mdp, snode.state, current_time)
return h.get_heuristic(lower_bounds)
```

여기서 `lower_bounds`는 진행 중인 행동이 **아무리 빨라도 언제 끝나는지**다. A가 10초에 끝나는데 그 종료 효과를 2초에 미리 쓰는 식의 추정을 막는 데 사용한다.

### 완화한다는 것은 무엇을 생략한다는 뜻일까?

실제 상태에서는 어떤 명제를 참으로 만들면 그 부정은 더 이상 성립하지 않는다. 휴리스틱에서는 유리한 사실들을 누적하면서 도달 가능성을 빠르게 계산한다.

[효과 추가 코드](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L113)는 다음과 같다.

```python
negative_eps.update(action.del_effects)
positive_eps.update(action.add_effects)
```

긍정 사실을 추가하면서 기존 부정 사실을 지우지 않고, 부정 사실을 추가하면서 기존 긍정 사실을 지우지도 않는다. 실제로는 동시에 유지할 수 없는 조건들도 완화 계산에서는 양쪽 다 사용할 수 있다. 그래서 원래 문제보다 쉽게 목표를 달성하는 계산이 된다.

다만 행동 지속시간은 반영한다. [start를 사용했을 때](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L53) 대응 end가 사용 가능한 시각을 `t + duration`으로 제한한다.

A·B 예제의 초기 상태를 평가하면 다음처럼 이해할 수 있다.

```text
0초:  A와 B를 시작할 수 있음
4초:  B의 종료 효과 done_b를 얻음
10초: A의 종료 효과 done_a를 얻음
      → 두 목표를 모두 얻은 예상 시각 t_g=10
```

실제 추적에서도 이 경우의 평가값은 `0.7403243579133316`이었다. [logistic_evaluate()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L90)가 `t_g=10`, 마감 20을 입력받아 만든 값이다. 이 코드에는 ‘완화된 도달시간을 점수로 바꾸는 식’이 들어 있다.

**이 값이 0.74라고 실제 성공률이 정확히 74%라는 뜻은 아니다.** 위 예제의 행동 결과는 결정적이다. 이 숫자는 목표까지의 예상 시간과 마감 여유를 이용해 후보를 비교하려는 휴리스틱 점수다.

확률적 도메인에서는 완화 그래프에 효과를 추가할 때도 결과를 샘플링한다. 원래 탐색의 상태 전이와 별도로, 말단의 전망을 빠르게 추정하기 위한 샘플링이다.

## 9. 점수를 올릴 때 ‘이 점수가 유효한 시작 구간’도 같이 올린다

앞에서 B의 시작 범위가 미래 순서에 따라 `[6,10]` 또는 `[0,6]`으로 달라졌다는 것을 계산했다.

이제 `[6,10]` 경로의 휴리스틱 점수를 `p`라고 하자. 이 경로가 알려주는 것은 단순히 ‘B를 시작하는 선택은 p점’이 아니다.

> B를 6~10초에 시작한다면, 지금 살펴본 미래를 실행할 수 있고 그 전망은 p점이다.

따라서 루트의 B 후보에 **6~10초 구간에 대해서만** 이 점수를 더해야 한다.

[재귀 함수의 끝](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L444)이 바로 이 일을 한다.

```python
anode.update(reward, lower, upper)
snode.update(reward, lower, upper)
return reward, lower, upper
```

아래의 말단에서 `(점수, 6, 10)`을 반환하면 위의 조상들도 그 구간에 점수를 더한다. 다른 미래에서 `(다른 점수, 0, 6)`이 올라오면 그 범위에 더한다. 한 번의 `search()`에서 이런 탐색을 반복하므로, **B를 언제 시작하느냐에 따라 다른 누적 평가가 생긴다.**

이 점수를 저장하는 것이 [LinkedList](../01_TP_MCTS/unified_planning/engines/linked_list.py#L119)다. 각 구간의 누적값을 저장하며, 겹치는 구간은 나누어서 더한다. 예를 들어 자료구조에 `[3,5]`의 점수 0.8과 `[4,6]`의 점수 0.6을 넣으면 겹치는 `[4,5]`에는 1.4가 쌓인다. 이 숫자는 구간 합산을 확인하기 위해 넣은 설명용 입력이다.

**PTRPG는 점수를 만들고, STN은 그 점수가 적용될 시간 범위를 만들며, 역전파는 둘을 함께 전달한다.**

이 저장소의 재귀 반환에서는 할인율 0.95도 적용한다. `value` 필드의 정규화와 UCT 입력 등 세부 수치 처리는 [함수별 참조의 13절](TP_MCTS_함수별_참조.md)에 정리했다. 우선 여기서는 값이 만들어지고 이동하는 흐름을 구분하면 된다.

## 10. 탐색을 끝내면 행동 하나와 시각 하나를 확정한다

지금까지는 여러 미래를 시험했다. 하지만 실행 결정으로는 하나를 선택해야 한다.

[search()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L93)는 주어진 계산 시간 동안 앞의 과정을 반복한 후, [best_action()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L73)으로 가장 높은 평가를 가진 행동을 반환한다. 이 반환값은 행동 객체 하나다.

그러면 시각은 어디서 얻을까? [plan()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L530)이 선택한 행동 노드를 가져가고, [check_fix_time()](../01_TP_MCTS/unified_planning/engines/utils.py#L101)에서 다음을 수행한다.

```python
fix_time = action_node.max_interval()[0]
stn.fix_action_time(action, fix_time)
```

첫 줄은 저장된 최고 평가 구간의 시작점을 가져온다. 가령 구간이 `[6,10]`이라면 `fix_time=6`이다. 둘째 줄은 다음 등식을 실행 이력 쪽 STN에 넣는다.

```text
B 시작 = 6
```

이제 B의 시각은 ‘6~10초 중 가능’에서 ‘6초에 시작’으로 바뀌었다. **탐색할 때는 구간으로 남겨 두고, 선택한 이벤트를 실행 이력에 반영할 때 하나의 시각을 고정한다.**

실제 루프에서는 논리 상태와 시각을 나누어 처리한다. root-interval일 때의 핵심 흐름은 다음과 같다.

```python
action = mcts.search(search_time, selection_type)
terminal, root_state, reward = mcts.mdp.step(root_state, action)
action_node = mcts.root_node.children[action]
previous_action_node = update_stn(
    stn, action, previous_action_node,
    type='SetTime', action_node=action_node
)
```

탐색 중의 `mdp.step()`은 복사한 미래를 평가하기 위한 것이었다. 여기의 `mdp.step()`은 **이번에 선택한 결과를 바깥 루프의 `root_state`로 받아들이는 부분**이다. 그리고 `update_stn()`이 그 이벤트의 시각을 확정된 STN에 기록한다.

이 저장소는 실험용 시뮬레이터이므로 B를 6초에 시작한다고 해서 호스트 시계로 6초를 기다리지 않는다. 상태를 전이하고 STN에 6을 기록한다. 실제 장치에 미래 실행 명령을 보내거나, 외부 이벤트를 받으며 대기하는 코드는 이 루프에 없다.

## 11. 시작 이벤트를 반영했으면, 종료를 기다리지 않고 다음 결정을 내린다

선택한 것이 `start_b`라면 바깥 상태는 ‘B 실행 중’으로 바뀐다. 다음 반복에서 MCTS는 **B가 실행 중인 상태**를 루트로 받아 다음 이벤트를 고른다.

`end_b`를 선택한 경우에만 B의 종료 효과를 반영한다. 따라서 다음 순서가 가능하다.

```text
start_b → start_a → end_b → end_a
```

추적 스크립트로 실제 계획 루프를 돌렸을 때 얻은 한 실행은 다음과 같다.

| 선택한 이벤트 | STN에 기록된 시각 | 이벤트 처리 후의 상태 |
|---|---:|---|
| `start_b` | 0 | B 실행 중 |
| `start_a` | 0 | A와 B 실행 중 |
| `end_b` | 4 | A 실행 중, `done_b=True` |
| `end_a` | 10 | `done_a=True`, `done_b=True` → 목표 달성 |

```text
계획 시간  0       4             10
A          |====================|
B          |=======|
```

**코드는 시작·종료 이벤트를 하나씩 선택하지만, 실제로 표현하는 두 행동의 실행 구간은 겹친다.** 여기서 두 start가 0으로 기록된 것은 현재 코드가 이벤트 사이의 시간 하한을 0으로 넣기 때문이다. 논문의 엄격한 epsilon 분리와 이 구현의 차이는 참조 문서에 따로 정리했다.

다음 탐색으로 이어지는 것은 현재 명제 상태와 확정된 STN이다. 이 실행 루프의 `reuse=False` 설정에서는 이전 탐색 트리의 방문 횟수와 가치 전체를 그대로 이어 쓰지는 않는다.

## 12. 이제 다시 소스를 열면 이 순서로 읽는다

처음부터 모든 클래스와 도메인 파일을 읽을 필요는 없다. 방금 계산한 예제의 어느 단계인지 생각하면서 아래 다섯 곳을 읽으면 된다.

| 소스 | 읽으면서 확인할 것 |
|---|---|
| [plan()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L500) | 여러 미래 중 하나를 실행 이력으로 확정하고 반복하는 바깥 루프 |
| [C_SNode._add_children()](../01_TP_MCTS/unified_planning/engines/node.py#L163) | `[end_a, end_b]`가 왜 `[end_b]`로 줄어드는가 |
| [selection_root_interval()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L400) | 미래 결과를 샘플링하고, 말단 점수와 루트의 시각 구간을 같이 반환하는 과정 |
| [TRPG.get_heuristic()](../01_TP_MCTS/unified_planning/engines/heuristics/trpg.py#L19) | `t_g=10`을 어떻게 얻고, 왜 약 0.74로 변환하는가 |
| [check_fix_time()](../01_TP_MCTS/unified_planning/engines/utils.py#L91) | 최고 구간의 하한이 어떻게 실제 선택 시각이 되는가 |

처음 두 파일의 역할이 혼동되면, **`plan()`은 선택한 결과를 현재 실행 이력으로 받아들이는 곳**, **`selection_root_interval()`은 그 선택을 위해 여러 가상 미래를 시험하는 곳**이라는 구분으로 돌아오면 된다. 두 곳 모두 같은 `MDP.step()`을 쓰지만, 만들어진 상태를 사용하는 목적이 다르다.

### 더 확인할 자료

- [함수별 참조](TP_MCTS_함수별_참조.md): 전체 호출 관계, 세부 수식, 시간·가치의 수치 처리, 외생 이벤트 관련 API와 실행 경로.
- [추적 스크립트](trace_tp_mcts.py): 위의 STN 구간 변화와 pruning, PTRPG 평가, 실제 계획 루프를 원본 클래스로 재현한다.
- [실행 방법](README.md#추적-실행): Docker에서 예제와 기존 관련 테스트를 실행하는 명령.

이 문서의 숫자 예제는 2026-10-22에 확인한 원본 코드와 기존 추적 결과를 기준으로 한다. 기준 저장소 커밋은 `c3a0e77`이며, 원본 `code/reference/01_TP_MCTS`는 변경하지 않았다.
