# 04_RAE_UPOM — Operational methods와 UCT refinement

논문 원문: [RAE_UPOM.pdf](RAE_UPOM.pdf) · [7편 통합 리뷰](../../../asset/docs/03_review/10_온라인_계획_baseline_7편_통합_리뷰.md).

[논문 리뷰](../../../asset/docs/02_literature/11_Online_Stochastic_Exogenous_Planning/review.md#paper-o04) · [전체 실행 안내](../../README.md) · [알고리즘](rae_upom/planner.py)

현재 task를 methods로 구체화하는 RAE actor와, 가상 method 실행·확률적 command 결과의 UCT 평가를 하는 UPOM식 선택기를 구현한 baseline 변형이다. Primitive command를 UCT 후보로 직접 나열하는 OnPlan과 탐색 공간이 다르다.

## Operational method 입력

Scenario의 `methods`에 다음 형식의 절차를 제공한다.

```json
{
  "name": "handle_urgent",
  "task": "mission",
  "when": ["urgent", "!served"],
  "body": [
    {"task": "release_chef"},
    {"start": "serve"},
    {"wait_for": "serve"},
    {"check": ["served"]}
  ]
}
```

지원 instruction은 `task`, `start`, `interrupt`, `wait`, `wait_for`, `check`다. `when`은 method 적용 조건이다. `wait_for`는 해당 action이 끝날 때까지 다른 결정 시점마다 기다리고, `check` 실패나 불법 command는 다른 method를 retry하도록 현재 task context를 다시 선택한다. 이미 발생한 효과를 과거 상태로 되돌리지 않는다. 새 event를 관측하면 현재 상태에서 root task를 다시 refine한다.

UPOM식 simulator는 `(상태, 남은 operational program)`별 method 방문수와 utility를 UCB로 갱신하고, command 결과는 공통 확률 모델로 샘플링한다. `interrupt_restart`에는 계속 실행하는 method와 칼을 내려놓고 정리·중단하는 method를 함께 제공한다. `continue_better`에서도 같은 두 대안을 평가한다.

명시적 method가 없는 PDDL task에는 goal producer와 start 전제조건을 기반으로 한 간단한 합성 method를 제공한다. 이는 원 논문이 가정한 사람이 작성한 procedures와 다른 fallback이므로 결과에서 구분해야 한다. 같은 시간 모델이라도 method가 제공하는 추가 도메인 지식이 있으므로 primitive planner와의 비교에 그 정보를 공개한다.

## 실행과 범위

```bash
python3 code/reference/04_RAE_UPOM/main.py --search-time 1 --iterations 1000 --depth 60
python3 code/reference/04_RAE_UPOM/main.py \
  --scenario code/data/baselines/continue_better.json
```

기본 출력은 `04_RAE_UPOM/logs/`다. 이름은 `RAE-UPOM-temporal-adaptation`으로 기록한다. 원 논문의 full Python operational language, 복수 root stack scheduler, LearnH/Learnπ, progressive-deepening 구현 전체를 재현한 것은 아니다. 현재는 finite method DSL·단일 agenda·depth-bounded UCT·goal-success utility를 사용한다. Temporal cleanup·재시작은 이 프로젝트의 [공통 환경](../00_changmin/baseline_runtime/README.md)에서 추가한 의미다.
