# 완전관측 확률 전이 — Barman / Cafe

2026-11-19. 기존 결정론적 `05_barman_fo`, `06_cafe_fo` PDDL은 보존하고, 완전관측 확률 전이 버전을 추가했다.

2026-11-20 수정: Cafe 부모 젓기 실패가 다른 팔의 냅킨 완료를 지우던 효과를 제거했다. 지지 시작 실패는 같은 응답에서 즉시 종료하고 손을 반환한다. 성공한 지지의 8초 구간과 종료 조건은 유지한다.

이 문서는 MDP 버전의 설명이다. 이후 추가한 숨은 재고 PO 버전은 [Barman / Cafe PO 가이드](PARTIALLY_OBSERVED_DUAL_ARM.md)에 별도로 정리한다.

| 입력 | 대응하는 결정론적 입력 | 문제 |
|---|---|---|
| `benchmark/reference/07_barman_mdp` | `05_barman_fo` | p1–p3 |
| `benchmark/reference/08_cafe_mdp` | `06_cafe_fo` | p1–p3 |

폴더마다 `domain.yaml`, `instance/p1.yaml`–`p3.yaml`이 있다. `temporal-mdp-v1`은 프로젝트 생성 모델 형식이다. 표준 PDDL의 확률 효과 문법이 아니며 OPTIC에 직접 넣지 않는다. MDP는 **완전관측**을 뜻한다. 초기 상태는 `initial_state.facts`와 closed-world 규칙으로 주어지며 hidden 상태·초기 belief·sensing 행동은 없다. 모든 전이 후 전체 fact의 참/거짓, 수치, 시각, 실행 중 행동과 확정된 시작 결과가 공개된다.

## 행동 전이분포

모든 행동에 성공 0.9 / 실패 0.1을 명시했다. 이는 측정된 신뢰도가 아닌 실험 가정이다. 행동 duration은 기존 FO의 합성 시간값을 유지한다. 동시 행동의 확률 추첨은 독립이며, 행동 조건·공유 자원·불변조건은 상태를 통해 결합된다.

| 행동 | 결과 결정 시점 | 성공 | 실패 |
|---|---|---|---|
| Barman 9개 행동 전체 | 종료 | 기존 작업 효과 적용 | duration 소모, 작업 효과 없음, 자신의 시작 예약 복구 |
| Cafe `hold-cup` | **시작** | 즉시 `cup-held`, 지정된 8초 동안 유지 후 해제 | 같은 시각 실패를 보고하고 손 반환. pending을 남기지 않음 |
| Cafe 나머지 7개 행동 | 종료 | 기존 작업 효과 적용 | duration 소모, 작업 효과 없음, 자원 반환. 부모 젓기는 별도 명시 효과 사용 |

`restore_start`는 시작 때 쓴 fact의 이전 값을 복원하는 기능이다. 자원 소유권을 자동 판별하지 않으므로 다른 행동도 갱신하는 fact에는 사용하지 않는다. Cafe 부모 젓기는 명시적 실패 효과로 자기 손·컵·재시도 상태만 정리한다. 일반적인 행동 실패는 즉시 episode 실패가 아니며, 후속 행동의 조건과 시간 제약이 허용하면 재시도할 수 있다.

### hold-cup의 시작 결과와 종료 정리

```yaml
transition:
  timing: at_start
  observe_outcome: true
  outcomes:
  - name: succeeded
    probability: 0.9
    effects:
    - (cup-held ?c)
    - (not (not-cup-held ?c))
    completion_effects:
    - (not (cup-held ?c))
    - (not-cup-held ?c)
  - name: failed
    probability: 0.1
    effects: []
    completion_effects: []
    finish_at_start: true
```

손 점유·해제는 공통 시작·종료 효과다. 성공 여부는 시작 시 한 번만 뽑는다. 성공은 결과를 pending에 보관하고 8초 뒤 정리하며, 종료 때 다시 뽑지 않는다. `completion_effects`는 선택한 시작 결과에 대응하는 결정론적 정리다.

실패 branch의 `finish_at_start: true`는 같은 응답에서 공통 종료 효과와 해당 branch의 정리를 적용하고 시도를 끝낸다. 손과 `handempty`가 즉시 복구되며, 시각 변화·가짜 8초 타이머·epsilon 간격은 없다. `observation.completed`와 `outcomes`에 완료·실패를 함께 보고한다. cup-held는 만들거나 지우지 않는다. 성공한 물리 지지 단계의 duration은 여전히 8초이며, 실패한 시작 시도는 그 단계에 진입하지 않는다. 이 표시가 없는 시작 결과는 기존처럼 duration 동안 진행한다.

지지 성공 후에는 다른 손으로 `stir-fast-held`를 시작할 수 있다. 실패 후에는 `cup-held`가 거짓이므로 시작할 수 없다. 성공·실패 확인은 full-state feedback이며 부분관측 센서를 추가한 것이 아니다.

### Cafe의 협동 작업 재시도

`stir-slow-task`는 종료 전 냅킨 준비 완료를 요구하고, `prepare-napkin`은 젓기 구간 안에서 수행해야 한다. 이 조건은 유지한다. 냅킨 행동이 실패하여 종료 전 완료를 못 하면 제약 위반이며 이를 성공으로 간주하지 않는다.

각 젓기 **시도**마다 부가 작업이 필요하므로 `stir-slow-task` 시작에서 다음 기록을 갱신한다.

```text
napkin-ready = false
napkin-job-done = false
napkin-pending = true
```

이것은 해당 시도의 협동 완료 기록이다. 이전 시도의 완료 기록만으로 새 시도를 끝낼 수 없게 한다. 부모 젓기 자체가 실패해도 다른 팔이 만든 `napkin-ready`, `napkin-job-done`과 그 팔이 정리한 `napkin-pending`은 보존한다. 부모는 자기 손·컵을 반환하고 진행 표시를 해제하며 `slow-task-pending`만 다시 켠다. 다음 시도를 실제로 시작할 때 위 기록을 새로 초기화해 부가 작업을 다시 요구한다. MDP에는 실제 냅킨 수량 모델이 없고, PO에서는 소모한 재고도 부모 실패로 환불하지 않는다.

## 현재 구현 범위와 실행

YAML grounding은 `code/09_POMCP_cpp/pomcp_cpp/temporal_input.py`, 실제 전이는 같은 모듈의 C++ `TemporalModel`·`Environment`를 재사용한다. 즉시 종료 결과가 있는 Cafe는 `TEMPORAL_MDP2`, Barman은 기존 `TEMPORAL_MDP1`로 컴파일한다. reader는 이전 MDP/PO version 1과 Tomato의 `TOMATO_PO5`도 계속 읽는다. YAML 형식 이름은 그대로 `temporal-mdp-v1`이다. POMCP의 selection·expansion·backup·rollout 코어는 변경하지 않았다.

현재는 **환경 입력 검사와 행동 목록 재생**까지 연결했다. MDP 탐색 planner나 새 rollout을 만들지 않았다. 별도 PO 모델·particle 갱신도 추가하지 않았다. 기존 `__advance__`는 다음 행동 종료/달력/타이머로 이동하며 임의 중간 시각을 선택하는 기능은 그대로 미구현이다.

```bash
# 과거 모델의 환경 입력 검사. 활성 MDP 탐색은 run_tp_mcts_fo.sh 사용
python3 code/tools/run_mdp_env.py --domain benchmark/reference/07_barman_mdp/domain.yaml --problem benchmark/reference/07_barman_mdp/instance/p1.yaml
python3 code/tools/run_mdp_env.py --domain benchmark/reference/08_cafe_mdp/domain.yaml --problem benchmark/reference/08_cafe_mdp/instance/p1.yaml

# JSON 문자열 목록을 C++ 환경에서 순서대로 실행
python3 code/tools/run_mdp_env.py --domain benchmark/reference/08_cafe_mdp/domain.yaml --problem benchmark/reference/08_cafe_mdp/instance/p1.yaml --replay <commands.json> --seed 0
```

재생 파일 예시는 다음과 같다. 이는 planner 입력 정책이 아니라 환경 검사용 명령 목록이다.

```json
[
  "start:pick-spoon left spoon1",
  "__advance__",
  "start:hold-cup right cup1",
  "start:stir-fast-held left spoon1 cup1",
  "__advance__",
  "__advance__"
]
```

seed 0의 실제 0.9/0.1 분포에서는 숟가락 집기가 1초에 성공하고, 같은 시각 지지 성공을 확인한 뒤 젓기를 시작한다. 젓기는 3초에 끝나고 지지는 9초에 끝난다. 이 기록은 전체 목표 성공이 아닌 부분 일정 `replay_complete`다.

기본 자원 제한은 CPU affinity 2개, 가상 메모리 12GiB, 경과/CPU 시간 300초다. 결과는 `code/results/mdp_env`에 입력·바이너리 해시, 설정, 전체 상태 trace, 결과를 저장한다. 일반 행동 보상은 0, 제약 위반 벌점은 Tomato와 같은 -100이다. 목표 보너스·시간 비용 등 새 planner용 보상 설계는 하지 않았다.

## 검증

- 실제 0.9/0.1 입력 6개를 native reader에서 검사한다.
- 명시적인 확률 1 테스트 fixture에서 6개 문제의 nominal 전체 목표 경로를 실행한다. 이는 확률적 planner의 성공률 결과가 아니다.
- Barman의 모든 행동에서 실패 시 자신의 시작 예약 복구를 검사한다.
- 지지 시작 시 성공·실패, 지지와 젓기의 중첩, 실패한 지지 종료가 다른 손의 지지를 덮어쓰지 않는지 검사한다.
- 냅킨 실패의 종료 조건 위반 및 부모 젓기 실패 후 재시도를 검사한다.
- 기존 Tomato PO 및 POMCP C++ 테스트를 회귀 검사한다.

[구체적인 실행·해시·검증 기록](../../code/results/dual_arm_mdp_20261119_2f4rdarl/REPORT.md).
