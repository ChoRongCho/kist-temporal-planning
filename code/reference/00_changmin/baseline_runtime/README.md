# Baseline 공통 입력·실행 환경

HOPS·OnPlan·RAE+UPOM이 같은 관측·시간·중단 의미에서 실행되도록 제공하는 표준 라이브러리 기반 환경이다. 기존 `scripts/`의 TP-MCTS 모델·STN·search는 그대로 둔다. 알고리즘은 `02_HOPS`·`03_OnPlan`·`04_RAE_UPOM`에 각각 있다.

## 모듈

- [model.py](model.py): immutable state, start/end 조건·효과, action 결과 sampling, 실행 중 자원·invariant, conditional cleanup, event delivery.
- [input.py](input.py): 엄격한 scenario JSON 검증과 기존 PDDL 세 파일 subset 연결. 기존 dependency-free PDDL parser만 별도 namespace로 불러오므로 UP나 다른 프로젝트의 CLI parser를 import하지 않는다.
- [budget.py](budget.py): soft wall-clock·iteration 예산 계수. 계획 알고리즘은 포함하지 않는다.
- [cli.py](cli.py): 공통 인자·실행 loop·상태 관측·결과 로그. `World`와 event tape는 planner 객체에 넘기지 않는다.

## Scenario 입력

전체 예제: [interrupt_restart.json](../../../data/baselines/interrupt_restart.json).

```json
{
  "format": "temporal-baseline-1",
  "name": "example",
  "deadline": 8,
  "initial": [],
  "goals": [{"name": "job", "conditions": ["done"], "deadline": 8}],
  "actions": [{
    "name": "work", "duration": 4,
    "conditions": {"start": ["!done"]},
    "effects": {"start": ["spent"], "end": ["done"]},
    "resources": ["robot"],
    "interrupt": {"conditions": ["can_stop"], "duration": 1, "effects": ["clean"]}
  }]
}
```

리터럴은 `"fact"`·`"!fact"` 또는 기존 `{"atom": ["predicate", "object"], "value": true}` 형식이다. 선언하지 않은 flat fact는 false다. 조건은 `start`·`overall`·`end`, 효과는 `start`·`end`로 나눈다. `earliest`·`latest_end`로 action window를 제한할 수 있다. Duration과 시간은 유한한 비음수 값이고, `tick`은 양수다.

`probabilistic_effects`의 `start`·`end`에는 독립 group의 배열을 넣는다. 각 group은 `cases`를 가지며, case의 `when`은 조건, `outcomes`는 `probability`·`effects`의 목록이다. Guard는 상호 배타적·전체 포괄이어야 하고 각 분포의 합은 1이어야 한다. 동일 전이에서 서로 다른 효과가 같은 fact에 모순된 값을 대입하면 입력/실행 오류로 처리한다. 실제 실행은 관측한 outcome label도 보고하므로 HOPS는 그 결과를 학습할 수 있다.

`events`는 `time`, 선택적인 `name`, `effects`, 새 `goals`를 갖는다. 사건이 있는 scenario는 `finish_at_deadline: true`를 요구한다. 그래야 초기 goal을 일찍 달성한 뒤 실행을 끝내 미래 요청을 누락하는 평가를 피한다. 이 옵션은 모든 planner에 동일하게 공개하는 근무시간 규칙이고, event의 실제 시간·내용을 planner에 알려주는 것은 아니다.

## 실행 의미

`start`는 현재 시각에 시작 효과를 적용하고 정상 종료를 예약한다. 같은 ground action은 겹쳐 시작할 수 없다. 명시적 자원은 실행/cleanup 동안 capacity 1로 잠긴다. 미래 종료 시점에 end 조건을 검사한 뒤 효과를 샘플링한다. 이후의 action이 깨뜨릴 수 있는 invariant는 실행 중에도 검사한다. 확률적 결과나 외생 사건으로 위반하면 해당 episode는 실패다.

동일 시각에는 시작 명령을 순서대로 적용하며, 완료되는 모든 end의 조건은 batch 전 상태에서 검사한다. 같은 시각 end 효과는 action 이름순으로 적용한 뒤 goal·남은 invariant를 검사한다. 같은 시각에는 end batch를 먼저, 외생 event를 그다음 적용한다. 이는 명시적인 baseline simulator 규칙이며 원 TP-MCTS의 ε-separated STN 의미와 완전히 같다고 주장하지 않는다.

`wait`는 공개된 다음 종료·goal deadline·action earliest 또는 `tick`까지 진행한다. 실제 환경은 그 전에 외생 event가 오면 즉시 깨워 관측을 전달한다. Rollout 모델에는 event tape가 없으므로 미래 event를 예측하지 않는다. 시간은 이후 상태의 일부이며, 모델의 `advance`도 더 이른 goal deadline을 건너뛰어 성공시킬 수 없다.

`interrupt`는 cleanup 전제조건을 검사한다. 진행 중 정상 종료를 취소하고 cleanup을 예약한다. 이 동안 자원은 유지되고 cleanup 자체의 `invariants`를 검사한다. Cleanup 종료 때 `effects`를 적용하고 running 집합에서 제거한다. 이미 발생한 start 효과는 자동 rollback되지 않는다. 나중에 같은 action을 시작하면 전체 duration을 새로 사용한다. `interrupt`가 없는 action은 중단을 허용하지 않는다.

Goal 조건은 해당 deadline에 참이어야 하고 이후에도 유지되어야 하며, 종료 때도 모든 goal이 참이어야 한다. 일회성 달성 task는 `done`처럼 유지되는 fluent로 표현한다. `safety`는 모든 관측·전이 경계에서 검사한다. 성공하려면 진행 중 action/cleanup도 모두 끝나야 한다.

## 로그와 제한

로그는 실제 선택·시각·사건·outcome·상태·새 goal·탐색 통계와 최종 성공/실패를 담는다. Planner와 실제 환경의 RNG는 분리한다. Search 시간은 측정하지만 simulated clock에는 합산하지 않는다.

현재 지원은 완전 관측 Boolean 상태, 명시적 capacity-1 자원, 고정 duration, 시작/종료 효과와 piecewise discrete-event 실행이다. 연속 numeric dynamics·부분 관측·임의 PDDL·원 TP-MCTS와 동일한 STN scheduling·동적 action schema 생성은 구현 범위 밖이다. Safety 조건을 이미 깨뜨리는 사건을 준 뒤 복구하면 성공으로 간주하지 않는다. Cleanup이 필요한 사건을 설계할 때 회복할 수 있는 시간 여유와 전제조건을 함께 준다.
