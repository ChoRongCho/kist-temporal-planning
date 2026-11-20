# TP-MCTS는 처음 풀 문제를 어떻게 만드는가?

앞의 [A·B 탐색 예제](TP_MCTS_방법론_코드리뷰.md)는 이미 행동, 초기 상태, 목표가 준비되어 있다고 놓고 시작했다. 이번에는 **탐색에 들어가기 전에 그 입력을 어디서 만들고, 초기 제약을 언제 STN에 넣는지** 따라간다.

실제 저장소의 작은 도메인 `prob_conc`를 예제로 사용한다. 도메인 이름은 `Prob_Conc`이고, 소스 파일은 [probabilistic_conc.py](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py)다.

## 1. 먼저 만들고 싶은 문제를 인자로 고른다

이 저장소의 `regular` 실행 경로는 Python 도메인 클래스로 문제를 직접 만든다. 아래 명령은 `code/reference/01_TP_MCTS`에서 의존성이 준비된 환경으로 실행하는 예다.

```bash
python3 unified_planning/run_domain.py \
  --domain prob_conc --domain_type regular \
  --garbage_amount 2 --deadline 12 \
  --selection_type rootInterval --search_time 1 --runs 1
```

이 중 문제 구성과 관련된 입력은 다음과 같다.

| 입력 | 이번 예제에서의 의미 |
|---|---|
| `--domain prob_conc` | `Prob_Conc` 클래스를 선택 |
| `--domain_type regular` | TP-MCTS의 start/end 분할 경로 사용 |
| `--garbage_amount 2` | 목표와 무관한 행동 두 개 추가 |
| `--deadline 12` | 계획 시간 12초 안에 목표 달성 |

`--search_time 1`은 탐색 계산에 쓰는 실제 시간이다. 문제의 12초 마감과는 다른 값이다. `--runs 1`은 이 문제에서 계획 실행을 몇 번 반복할지다.

[parser.py](../01_TP_MCTS/unified_planning/parser.py#L3)가 인자를 읽고, [run_regular()](../01_TP_MCTS/unified_planning/run_domain.py#L57)이 다음 생성자를 부른다.

```python
model = domains[domain](
    kind=domain_type, deadline=deadline,
    object_amount=object_amount, garbage_amount=garbage_amount
)
```

`domains`는 문자열 이름과 클래스를 연결한 [사전](../01_TP_MCTS/unified_planning/run_domain.py#L20)이다. 이번에는 `Prob_Conc(...)`가 실행된다. 이 경로에서는 `asset/benchmarks`의 PDDL 파일을 읽어서 문제를 구성하지 않는다.

## 2. 생성자는 객체 → 상태 변수 → 행동 → 목표 순서로 채운다

[Prob_Conc.__init__()](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py#L7)의 중요한 부분은 다음과 같다.

```python
Domain.__init__(self, 'prob_conc', kind)
self.garbage_amount = garbage_amount
self.user_types()
self.objects()
self.fluents()
self.actions()
self.add_goal(deadline)
```

첫 줄은 [Domain.__init__()](../01_TP_MCTS/unified_planning/domains/domain.py#L5)을 통해 비어 있는 `up.model.Problem('prob_conc')`를 만든다. 나머지 함수가 그 `self.problem`을 채운다.

```text
빈 Problem
  ↓ 객체 종류와 객체 추가
  ↓ 상태 변수와 초기 기본값 추가
  ↓ 가능한 행동과 그 조건·효과 추가
  ↓ 목표와 마감시한 추가
완성된 model.problem
```

생성자가 끝나면 이번 문제의 내용은 다음과 같다.

| 구성 요소 | 생성 결과 |
|---|---|
| 객체 종류 | `Part` |
| 객체 | `a`, `b`, `c`, `d`, `e` |
| 상태 변수 | 각 객체에 대한 `got(...)` |
| 초기값 | `got(a)`부터 `got(e)`까지 모두 False |
| 행동 | `eight`, `four`, `two`, `one`, `garbage0`, `garbage1` |
| 목표 | `got(a)`, `got(b)`, `got(c)`, `got(d)`가 모두 True |
| 마감시한 | 12초 |

`got(e)`를 만드는 행동은 있지만 `got(e)` 자체는 목표가 아니다. 목표와 무관한 선택지가 많아졌을 때 탐색이 어떻게 변하는지 보려고 추가한 것이다.

## 3. 초기 상태는 fluents()의 기본값에서 시작한다

[fluents()](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py#L28)를 보면 두 줄이다.

```python
got = unified_planning.model.Fluent('got', BoolType(), p=self.userTypes['Part'])
self.problem.add_fluent(got, default_initial_value=False)
```

첫 줄은 ‘각 Part를 얻었는가?’라는 Boolean 상태 변수의 형태를 정의한다. 객체가 다섯 개이므로 구체적인 상태 변수는 다섯 개다. 둘째 줄이 그 변수들의 초기 기본값을 False로 설정한다.

```text
got(a)=False
got(b)=False
got(c)=False
got(d)=False
got(e)=False
```

이 도메인은 별도로 `set_initial_state()`를 호출하지 않는다. **초기 상태가 없는 것이 아니라, 모든 초기값을 이 기본값으로 충분히 지정했기 때문이다.**

객체별로 예외를 두고 싶으면 다음 API를 사용한다.

```python
# 예: b는 이미 얻은 상태에서 시작하고 싶다면
self.problem.set_initial_value(got(b), True)
```

이것은 수정 방법을 설명하는 예시이며, 원래 `Prob_Conc`는 이 예외를 넣지 않는다.

[InitialStateMixin.initial_value()](../01_TP_MCTS/unified_planning/model/mixins/initial_state.py#L69)는 **객체별 명시 값이 있으면 그것을 사용하고, 없으면 fluent의 기본값을 사용**한다. [initial_values](../01_TP_MCTS/unified_planning/model/mixins/initial_state.py#L78)가 모든 객체에 대해 이 규칙을 적용하여 구체적인 초기값을 만든다. 기본값도 명시 값도 없다면 초기값이 없다는 오류를 낸다.

따라서 ‘초기 상태가 어디 있지?’를 찾을 때는 `set_initial_state()`라는 함수 이름만 검색하면 안 된다. 먼저 `add_fluent(..., default_initial_value=...)`를 보고, 그 다음 `set_initial_value(...)`로 덮어쓴 부분을 봐야 한다.

## 4. 행동에는 지속시간·조건·효과·결과 확률을 넣는다

이번 도메인의 [actions()](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py#L45)는 여러 행동 생성 함수를 부른다. 이 시점에는 어떤 행동을 실행할지 정하지 않는다. **플래너가 나중에 선택할 행동 목록을 정의**한다.

| 행동 | 지속시간 | 종료 시 효과 |
|---|---:|---|
| `eight` | 8초 | `got(a)=True` |
| `four` | 4초 | 확률 0.7로 `got(b)=True`, 확률 0.3으로 변화 없음 |
| `two` | 2초 | 확률 0.49로 `got(c)=True`, 확률 0.51로 변화 없음 |
| `one` | 1초 | 확률 0.3으로 `got(d)=True`, 확률 0.7로 변화 없음 |
| `garbage0`, `garbage1` | 각각 1초 | `got(e)=True` |

예를 들어 [eight_action()](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py#L58)의 핵심은 다음과 같다.

```python
eight = unified_planning.model.action.DurativeAction('eight')
eight.set_fixed_duration(8)
eight.add_effect(got(a), True)
self.problem.add_action(eight)
```

`add_effect()`는 이 코드의 durative action에서 종료 효과다. 시작 효과가 필요하면 `add_start_effect()`를 사용한다.

확률적 효과는 [four_action()](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py#L68)에서 `add_probabilistic_effect(...)`로 등록한다. 그때 넘기는 함수는 다음 결과들을 정의한다.

```python
{0.7: {got(b): True}, 0.3: {}}
```

빈 사전 `{}`은 그 결과에서 바꿀 값이 없다는 뜻이다. 이 함수를 등록한다고 생성 단계에서 성공/실패를 뽑는 것은 아니다. **문제를 만들 때는 확률 모델을 넣고, 이후 MDP가 행동 효과를 적용할 때 결과를 샘플링한다.**

### 행동의 조건은 초기 상태와 별도로 정의한다

`Prob_Conc`의 이 행동들은 별도 사전조건을 두지 않는다. 더 복잡한 도메인에서는 `add_precondition(...)`으로 START/OVERALL/END 조건을 넣는다.

예를 들어 [NASA Rover의 자원 사용](../01_TP_MCTS/unified_planning/domains/nasa_rover.py#L382)은 다음과 같다.

```python
turn_on_good_hand.add_precondition(StartPreconditionTiming(), free_h(hand), True)
turn_on_good_hand.add_start_effect(free_h(hand), False)
```

초기 상태의 `free_h(h0)=True`는 ‘처음에 h0가 사용 가능하다’는 사실이다. 위의 사전조건은 ‘이 행동은 손이 사용 가능할 때만 시작할 수 있다’는 규칙이다. 시작 효과는 ‘시작하면 그 손을 점유한다’는 변화다. 이 세 가지를 서로 다른 위치에서 정의한다.

## 5. 목표와 마감시한을 Problem에 넣는다

[Prob_Conc.add_goal()](../01_TP_MCTS/unified_planning/domains/probabilistic_conc.py#L32)은 다음과 같이 목표들을 추가한다.

```python
self.problem.add_goal(got(a))
self.problem.add_goal(got(b))
self.problem.add_goal(got(c))
self.problem.add_goal(got(d))
```

이 목표들은 모두 만족해야 한다. 목표를 추가하는 것은 초기값을 True로 바꾸는 작업이 아니다. `got(a)`는 여전히 처음에는 False이고, 나중에 True로 만들어야 하는 것이다.

마감시한은 이어서 등록한다.

```python
deadline_timing = Timing(delay=deadline, timepoint=Timepoint(TimepointKind.START))
self.problem.set_deadline(deadline_timing)
```

이번에는 `deadline=12`다. [Problem.set_deadline()](../01_TP_MCTS/unified_planning/model/problem.py#L308)은 그 값을 `problem._deadline`에 보관한다. **여기서는 아직 STN을 만들지 않는다.**

## 6. 완성된 문제를 탐색이 사용할 입력으로 바꾼다

[run_regular()](../01_TP_MCTS/unified_planning/run_domain.py#L60)은 완성된 문제에 두 가지 변환을 적용한다.

```python
ground_problem = grounder._compile(model.problem).problem
converted_problem = Convert_problem(ground_problem).converted_problem
mdp = MDP(converted_problem, discount_factor=0.95)
```

첫 번째는 **grounding**, 즉 행동의 매개변수에 구체적인 객체를 넣는 작업이다. 예를 들어 `sample(rover, rock)` 같은 행동 형태가 있으면 `sample(r0, x0)`처럼 구체화한다. NASA Rover는 [grounding_map()](../01_TP_MCTS/unified_planning/domains/nasa_rover.py#L115)으로 사용할 객체 조합도 제공한다. 이번 `Prob_Conc`의 행동들은 이미 특정 객체를 사용하므로 행동 수는 그대로 6개다.

두 번째는 앞의 리뷰에서 본 **지속 행동을 시작·종료 이벤트로 분할하는 작업**이다.

```text
eight → start_eight, end_eight
four  → start_four,  end_four
…
garbage1 → start_garbage1, end_garbage1
```

행동 6개가 이벤트 12개로 바뀐다. 동시에 [Convert_problem._add_inExecution_fluent()](../01_TP_MCTS/unified_planning/engines/convert_problem.py#L51)이 실행 여부를 나타내는 상태 변수를 추가한다.

```python
self._converted_problem.add_fluent(self._inExecution, default_initial_value=False)
```

이번에는 행동마다 하나씩 `inExecution(start-eight)` 등의 값 6개가 생기고, 모두 False로 시작한다. 따라서 변환 후 초기값은 다음과 같다.

```text
원래 상태 변수: got(a), …, got(e)                  → 5개, 모두 False
추가 상태 변수: inExecution(start-eight), …         → 6개, 모두 False
합계                                              → 11개
```

아직 아무 행동도 실행 중이지 않다는 초기 상태를 이 변환이 자동으로 만든다.

### MDP의 초기 State에는 참인 명제만 담는다

탐색 루프의 [plan()](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L500)이 초기 상태를 요청한다.

```python
root_state = mdp.initial_state()
```

[MDP.initial_state()](../01_TP_MCTS/unified_planning/engines/mdp.py#L25)의 핵심은 다음과 같다.

```python
predicates = self.problem.initial_values
pos_predicates = set([
    key for key, value in predicates.items() if value.bool_constant_value()
])
return up.engines.State(pos_predicates)
```

이번 문제에서는 11개가 모두 False이므로 `root_state.predicates`는 빈 집합이다. **문제가 비어 있다는 뜻이 아니라, 현재 참인 명제가 없다는 뜻**이다. 행동 목록·목표·초기값 전체는 여전히 `mdp.problem`에 있다.

## 7. 초기 STN에는 무엇이 들어가는가?

같은 [plan()의 첫 두 줄](../01_TP_MCTS/unified_planning/engines/solvers/mcts.py#L502)에서 초기 STN과 초기 State를 각각 만든다.

```python
stn = create_init_stn(mdp)
root_state = mdp.initial_state()
```

[create_init_stn()](../01_TP_MCTS/unified_planning/engines/utils.py#L3)의 핵심은 다음과 같다.

```python
stn = up.plans.stn.STNPlan([])
if mdp.problem.deadline:
    stn.add_deadline(mdp.problem.deadline)
return stn
```

`STNPlan([])`이라고 해도 완전히 빈 그래프는 아니다. [STNPlan 생성자](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L208)가 계획 시작·끝 노드를 만들고, 끝이 시작보다 빠를 수 없다는 제약을 넣는다. 이어 [add_deadline()](../01_TP_MCTS/unified_planning/plans/stn/stn_plan.py#L590)이 마감 상한을 넣는다.

이번 초기 STN의 전체 내용은 다음과 같다. 계획 시작을 시간 0의 기준으로 읽으면 된다.

```text
노드: START PLAN, END PLAN

0 ≤ t_end_plan − t_start_plan ≤ 12

아직 선택한 행동: 없음
실행 중이라 종료를 기다리는 행동: 없음
```

**`eight`의 시작·끝 노드나 ‘두 노드 간 8초’ 제약은 아직 없다.** 지속시간 8은 행동 정의에 보관되어 있다가, 탐색에서 `start_eight`를 후보로 넣을 때 [update_stn()](../01_TP_MCTS/unified_planning/engines/utils.py#L42)을 통해 해당 분기의 STN에 들어간다.

```text
초기 STN
  계획 시작·끝, 마감 12초
    ↓ start_eight를 넣는 분기를 검사
  start_eight와 잠재적인 end_eight 추가
  t_end_eight − t_start_eight = 8 추가
    ↓ 이후 다른 이벤트도 선택
  선택 순서와 이미 정한 실행 시각에 맞는 제약 추가
```

후보를 검사할 때는 STN을 복제한다. 실제 점검에서도 루트의 시작 후보 6개를 구성한 뒤 **원래 초기 STN의 노드는 여전히 계획 시작·끝 두 개**였다. 각 후보에서 추가한 행동 제약은 해당 후보의 복제본에 있다. 다음 과정은 [A·B 예제의 STN 설명](TP_MCTS_방법론_코드리뷰.md)으로 이어진다.

따라서 ‘초기 제약’의 위치는 다음처럼 구분해서 찾으면 된다.

| 찾는 내용 | 정의하는 위치 | 적용하는 시점 |
|---|---|---|
| 처음 참/거짓인 사실 | `fluents()`와 `set_initial_value()` | `mdp.initial_state()`에서 초기 State 구성 |
| 행동 시작·유지·종료 조건 | 각 행동 생성 함수의 `add_precondition()` | 변환 후 명제 조건과 mutex 처리, 탐색 중 후보 검사 |
| 행동 지속시간 | 각 행동의 `set_fixed_duration()` | 해당 행동 후보를 STN에 넣을 때 |
| 문제 마감시한 | 도메인의 `add_goal()` → `set_deadline()` | 초기 STN을 만들 때 |
| 행동 간 시간 순서·실행 시각 | 탐색과 실행 루프의 `update_stn()` | 분기를 확장하거나 선택한 이벤트의 시각을 고정할 때 |

이 실행 경로에서 초기 STN을 만드는 함수는 위 코드처럼 마감시한만 읽는다. 알려진 외생 사건을 추가하려는 경우에도, `Problem`에 값을 등록하는 부분과 탐색·실행에서 그 사건을 처리하는 부분을 함께 확인해야 한다. `Problem`에 `timed_effects` API가 있다는 사실만으로 이 경로가 사건을 실행해 주는 것은 아니다. 자세한 위치는 [함수별 참조](TP_MCTS_함수별_참조.md)에 정리했다.

## 8. NASA Rover는 초기 상태를 어떻게 다르게 만드는가?

`Prob_Conc`는 기본값만으로 시작한다. 반면 [Nasa_Rover 생성자](../01_TP_MCTS/unified_planning/domains/nasa_rover.py#L8)는 `fluents()`와 `actions()` 뒤에 **`set_initial_state()`를 직접 호출**한다.

예를 들어 [set_initial_state()](../01_TP_MCTS/unified_planning/domains/nasa_rover.py#L165)는 다음 사실들을 True로 지정한다.

```python
self.problem.set_initial_value(store_of(store_list[i], rover), True)
self.problem.set_initial_value(on_board(camera_list[rover_inx], rover), True)
self.problem.set_initial_value(free_h(hand), True)
```

`--object_amount 1 --deadline 35`로 실제 생성한 초기 상태는 다음과 같았다.

| 사실 | 처음 값이 정해지는 방식 |
|---|---|
| 저장소 `s0`, `s1`이 rover `r0`에 속함 | `set_initial_value()`로 True |
| 카메라 `c0`이 `r0`에 장착됨 | 명시적으로 True |
| 손 `h0`, `h1`이 `r0`에 속함 | 명시적으로 True |
| 손 둘과 카메라 하나가 사용 가능 | 명시적으로 True |
| 손 `h0`가 정상임 | 명시적으로 True; `h1`은 기본값 False |
| 저장소 `s0`, `s1`이 사용 가능 | `free_s`의 기본값 True |
| 분석·촬영·전송 등 나머지 미달성 사실 | 해당 fluent의 기본값 False |

명시적인 True 지정은 9개다. 여기에 [free_s의 기본값](../01_TP_MCTS/unified_planning/domains/nasa_rover.py#L102)으로 참이 되는 두 개까지 포함하여, 최종 초기 State에는 참인 명제 11개가 들어간다.

이 경우에도 초기 STN은 `0 ≤ t_end_plan − t_start_plan ≤ 35`로 시작한다. **자원의 소유·사용 가능 여부는 초기 State에, 마감시한은 초기 STN에 들어간다.** 둘은 이후 행동의 실행 가능성을 검사할 때 함께 사용된다.

## 9. 우리가 문제를 바꾸거나 새로 만들려면 어디를 고치는가?

기존 문제를 조금 바꿀 때는 다음 위치를 보면 된다.

| 바꾸고 싶은 것 | 수정할 곳 |
|---|---|
| 객체 수·이름·종류 | 해당 도메인의 `user_types()`와 `objects()` |
| 상태 변수와 공통 초기값 | `fluents()`의 `add_fluent()` |
| 일부 객체의 초기값 | `set_initial_value()`; 별도 `set_initial_state()`에 모았다면 생성자에서 호출 |
| 행동의 시간·자원 조건·효과·확률 | `actions()`가 부르는 각 행동 생성 함수 |
| 달성할 목표 | `add_goal()` |
| 마감시한 | 실행 인자 `--deadline`과 이를 등록하는 `set_deadline()` |

작은 새 문제를 만드는 예는 [trace_tp_mcts.py의 build_problem()](trace_tp_mcts.py#L41)에 있다. `Problem`을 만들고, 상태 변수 두 개·행동 두 개·목표·마감을 직접 추가한다. 이 예제는 매개변수 없는 행동들이므로 별도 grounding 없이 변환한다.

기존 실험 명령으로 새 도메인을 선택하고 싶다면 `domains/` 아래에 클래스를 추가하고, `domains/__init__.py`에서 노출한 뒤 [run_domain.py의 domains 사전](../01_TP_MCTS/unified_planning/run_domain.py#L20)에 이름을 등록하면 된다. 생성자는 실행 코드가 넘기는 `kind`, `deadline`, `object_amount`, `garbage_amount`를 받을 수 있어야 한다.

### ‘문제 생성 수’와 ‘같은 문제의 실행 횟수’는 다르다

여기서 확인한 `Prob_Conc`, `Simple`, `Nasa_Rover`는 인자를 받아 정해진 구성 규칙으로 문제를 만든다. `--runs`를 늘려도 매번 새로운 객체 배치나 초기 상태를 무작위 생성하지 않는다. [run_regular()](../01_TP_MCTS/unified_planning/run_domain.py#L57)에서 모델과 MDP를 한 번 만들고, [evaluation_loop()](../01_TP_MCTS/unified_planning/engines/solvers/evaluate.py#L15)가 같은 문제를 반복 실행한다. 각 `plan()` 호출은 초기 State와 STN을 새로 만든다. 행동의 확률적 결과는 실행마다 달라질 수 있다.

크기 인자의 뜻도 도메인마다 다르다.

| 도메인 | 크기를 정하는 인자 |
|---|---|
| `prob_conc` | `garbage_amount`: 불필요한 행동 수; `object_amount`는 사용하지 않음 |
| `nasa_rover` | `object_amount`: rover 수; 다른 객체와 목표 수도 이에 맞춰 증가 |
| `simple` | `garbage_amount`: [객체 수·행동 수·목표 수](../01_TP_MCTS/unified_planning/domains/simple.py#L22)를 정함 |

또한 저장소의 `pickle_domains/*.pkl`은 [run_combination()](../01_TP_MCTS/unified_planning/run_domain.py#L108)이 읽는 비교 방법의 입력 캐시다. 지금 따라간 `regular` 경로는 그 파일을 읽지 않고 Python 생성자로부터 시작한다.

## 10. 초기 입력만 직접 출력해 보기

[inspect_problem.py](inspect_problem.py)는 탐색을 실행하지 않고 **원래 문제 → grounding 결과 → 변환 후 초기 State·STN → 루트 후보**를 출력한다. 기존 `tp-mcts:local` 이미지를 사용하여 프로젝트 루트에서 실행할 수 있다.

```bash
docker run --rm --network none --read-only \
  --mount "type=bind,source=$PWD/code/reference/01_TP_MCTS,target=/app,readonly" \
  --mount "type=bind,source=$PWD/code/reference/review,target=/review,readonly" \
  tp-mcts:local python3 /review/inspect_problem.py \
  --domain prob_conc --garbage_amount 2 --deadline 12
```

마지막 인자를 `--domain nasa_rover --object_amount 1 --deadline 35`로 바꾸면 위 Rover 초기 상태를 확인할 수 있다. 의존성이 설치된 Python 환경에서는 `python3 code/reference/review/inspect_problem.py` 뒤에 같은 인자를 붙이면 된다. 점검 스크립트는 `prob_conc`, `nasa_rover`, `simple`의 `regular` 경로를 지원한다.

실제 실행으로 확인한 값은 다음과 같다.

| 점검 항목 | `prob_conc`, garbage 2, 마감 12 | `nasa_rover`, rover 1, 마감 35 |
|---|---:|---:|
| Grounding 후 행동 수 | 6 | 33 |
| start/end 변환 후 이벤트 수 | 12 | 62 |
| 최초 State의 참인 명제 수 | 0 | 11 |
| 최초 STN 노드 수 | 2 | 2 |
| 최초 STN의 실행 중 행동 수 | 0 | 0 |
| 루트의 논리적 후보 수 → 시간 검사 후 | 6 → 6 | 7 → 7 |

NASA Rover에는 순간 행동도 있어서, 변환 후 수가 33의 두 배는 아니다. 이 결과를 출발점으로 [탐색 본문](TP_MCTS_방법론_코드리뷰.md)을 읽으면, 처음 준비된 입력에 MCTS와 STN이 무엇을 더하는지 이어서 볼 수 있다.
