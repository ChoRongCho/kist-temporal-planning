# 완전관측 확률 전이 — Barman / Cafe

2026-11-19. 기존 결정론적 `05_barman_fo`, `06_cafe_fo` PDDL은 보존하고, 완전관측 확률 전이 버전을 추가했다.

이 문서는 MDP 버전의 설명이다. 이후 추가한 숨은 재고 PO 버전은 [Barman / Cafe PO 가이드](PARTIALLY_OBSERVED_DUAL_ARM.md)에 별도로 정리한다.

| 입력 | 대응하는 결정론적 입력 | 문제 |
|---|---|---|
| `code/data/benchmarks/07_barman_mdp` | `05_barman_fo` | p1–p3 |
| `code/data/benchmarks/08_cafe_mdp` | `06_cafe_fo` | p1–p3 |

폴더마다 `domain.yaml`, `instance/p1.yaml`–`p3.yaml`이 있다. `temporal-mdp-v1`은 프로젝트 생성 모델 형식이다. 표준 PDDL의 확률 효과 문법이 아니며 OPTIC에 직접 넣지 않는다. MDP는 **완전관측**을 뜻한다. 초기 상태는 `initial_state.facts`와 closed-world 규칙으로 주어지며 hidden 상태·초기 belief·sensing 행동은 없다. 모든 전이 후 전체 fact의 참/거짓, 수치, 시각, 실행 중 행동과 확정된 시작 결과가 공개된다.

## 행동 전이분포

모든 행동에 성공 0.9 / 실패 0.1을 명시했다. 이는 측정된 신뢰도가 아닌 실험 가정이다. 행동 duration은 기존 FO의 합성 시간값을 유지한다. 동시 행동의 확률 추첨은 독립이며, 행동 조건·공유 자원·불변조건은 상태를 통해 결합된다.

| 행동 | 결과 결정 시점 | 성공 | 실패 |
|---|---|---|---|
| Barman 9개 행동 전체 | 종료 | 기존 작업 효과 적용 | duration 소모, 작업 효과 없음, 자신의 시작 예약 복구 |
| Cafe `hold-cup` | **시작** | 즉시 `cup-held`, 지정된 8초 동안 유지 후 해제 | `cup-held`를 만들지 않음. 실패를 즉시 알지만 시도 시간 8초 동안 해당 손은 점유 |
| Cafe 나머지 7개 행동 | 종료 | 기존 작업 효과 적용 | duration 소모, 작업 효과 없음, 자신의 시작 예약 복구 |

다른 팔이 수행한 독립 작업까지 되돌리는 전체 상태 rollback은 하지 않는다. 일반적인 행동 실패는 즉시 episode 실패가 아니며, 후속 행동의 조건과 시간 제약이 허용하면 재시도할 수 있다.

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
```

손 점유·해제는 공통 시작·종료 효과다. 성공 여부는 시작 시 한 번만 뽑고 pending 행동에 보관한다. 종료 때 다시 뽑지 않는다. `completion_effects`는 선택한 시작 결과에 대응하는 결정론적 정리다. 실패한 지지 시도는 컵 지지 fact를 쓰지 않았으므로 종료 때도 그 fact를 지우지 않는다. 따라서 다른 손이 별도로 지지를 시작했을 때 그 상태를 덮어쓰지 않는다.

지지 성공 후에는 다른 손으로 `stir-fast-held`를 시작할 수 있다. 실패 후에는 `cup-held`가 거짓이므로 시작할 수 없다. 성공·실패 확인은 full-state feedback이며 부분관측 센서를 추가한 것이 아니다.

### Cafe의 협동 작업 재시도

`stir-slow-task`는 종료 전 냅킨 준비 완료를 요구하고, `prepare-napkin`은 젓기 구간 안에서 수행해야 한다. 이 조건은 유지한다. 냅킨 행동이 실패하여 종료 전 완료를 못 하면 제약 위반이며 이를 성공으로 간주하지 않는다.

각 젓기 **시도**마다 부가 작업이 필요하므로 `stir-slow-task` 시작에서 다음 기록을 갱신한다.

```text
napkin-ready = false
napkin-job-done = false
napkin-pending = true
```

이것은 해당 시도의 협동 완료 기록이다. 이전 시도의 완료 기록만으로 새 시도를 끝낼 수 없게 한다. 부모 젓기가 실패하면 시작 예약 및 해당 시도 기록을 복구하고, 재시도에서 다시 부가 작업을 요구한다. 실제 냅킨의 수량·폐기·교체는 현재 도메인에 포함하지 않았다.

## 현재 구현 범위와 실행

YAML grounding은 `code/09_POMCP_cpp/pomcp_cpp/temporal_input.py`, 실제 전이는 같은 모듈의 C++ `TemporalModel`·`Environment`를 재사용한다. 새 native 입력 식별자는 `TEMPORAL_MDP1`이고 기존 Tomato의 `TOMATO_PO5`도 계속 읽는다. POMCP의 selection·expansion·backup·rollout 코어는 변경하지 않았다.

현재는 **환경 입력 검사와 행동 목록 재생**까지 연결했다. MDP 탐색 planner나 새 rollout을 만들지 않았다. 별도 PO 모델·particle 갱신도 추가하지 않았다. 기존 `__advance__`는 다음 행동 종료/달력/타이머로 이동하며 임의 중간 시각을 선택하는 기능은 그대로 미구현이다.

```bash
# 빈 REPLAY 설정은 입력 검사. 상단 전역 변수로 대상·seed·자원 제한 수정 가능
./run/run_mdp_env.sh 07_barman_mdp p1
./run/run_mdp_env.sh 08_cafe_mdp p1

# JSON 문자열 목록을 C++ 환경에서 순서대로 실행
./run/run_mdp_env.sh 08_cafe_mdp p1 --replay <commands.json> --seed 0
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
