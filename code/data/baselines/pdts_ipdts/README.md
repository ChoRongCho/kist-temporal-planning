# PDTS/IPDTS 공통 데이터

`pdts-ipdts-1`은 추상 작업 시스템(ATS)과 명시적인 global Büchi/local NFA를 표현한다. Python [실행기](../../../reference/06_PDTS_IPDTS/main.py)가 사용한다. 아래 파일들은 직접 만든 기능 검증 예제이며 원 논문의 실험 데이터를 복제한 것은 아니다.

| 파일 | 상황 | 기대 결과 |
|---|---|---|
| [nominal.json](nominal.json) | `ap1 → ap2 → ap3`의 순서로 반복 순찰 | prefix·transition·닫힌 suffix 생성 |
| [coupled_request.json](coupled_request.json) | `ap1` 완료 후 `ap4 → ap1 → ap3`의 임시 요청 관측 | 전역 작업을 필요한 위치에 끼워 넣고 local 완료 후 전역 임무 유지 |
| [robot_failure.json](robot_failure.json) | 첫 작업 후 `r1` 고장 | 이후 `r1`을 배정에서 제외 |
| [requirement_change.json](requirement_change.json) | `ap2` 요구 인원을 A 2대·B 1대로 변경 | 새 요구에 맞춰 재배정 |
| [blocked_region.json](blocked_region.json) | 필수 작업 `ap2` 구역 차단 | `no_plan` 반환 |

```bash
python3 code/reference/06_PDTS_IPDTS/main.py --native
python3 code/reference/06_PDTS_IPDTS/main.py --native \
  --instance baselines/pdts_ipdts/coupled_request.json \
  --output code/results/pdts_ipdts_coupled.json
```

로봇은 고유 `name`, 한 가지 `type`, 2D `position`, 선택적인 양의 `speed`와 `active`를 갖는다. 작업은 고유 `proposition`, 2D `position`, 유형별 요구 수 `requirements`를 갖는다. 요구 수가 현재 로봇보다 많으면 입력을 지우거나 완화하지 않고 탐색에서 수행 불가능으로 처리한다.

자동자는 `kind` (`buchi` 또는 `nfa`), `states`, `initial`, `accepting`, `alphabet`, `transitions`를 갖는다. 전이는 `{"from":"s0","to":"s1","on":["ap1"]}`이며, `on`의 목록은 나열한 명제 중 하나에 대한 전이다. `"on":"*"`는 해당 자동자 alphabet 전체를 뜻한다. 한 번에 ATS 작업 하나를 선택하고 그 명제 하나를 적용한다. 다른 자동자 alphabet에 속하지 않는 명제는 그 자동자의 상태를 바꾸지 않는다.

자동자의 LTL 문자열 변환은 수행하지 않는다. 예를 들어 nominal의 명시적 자동자는 순서를 고정한 반복 요구이고, `Fap1 ∧ GFap2 ∧ GFap3`와 동일한 입력이라고 간주하지 않는다. 필요한 명세의 NBA/NFA를 별도로 제공해야 한다.

`execution_steps: 0`은 계획만 생성한다. 양수이면 지정한 수의 추상 작업을 직선 이동 실행기로 수행한다. `events`는 `after_steps`에 지정한 수의 작업이 완료된 뒤 관측하며 다음 종류를 지원한다.

- `temporary_task`: `automaton`에 local NFA를 전달한다. 실행 예제는 초기 상태 하나, 동시에 활성화되는 요청 하나를 지원한다.
- `robot_failure`: `robot` 이름을 지정한다.
- `task_requirements`: `task`와 새 `requirements`를 지정한다.
- `region_blocked`: 수행 불가능해진 `task`를 지정한다.

모든 이벤트는 실행 horizon 전에 발생해야 한다. 미래 이벤트 목록은 탐색 함수에 넘기지 않는다. 현재 예제는 작업 완료 경계에서 사건을 전달하므로 실행 중 primitive action의 조건부 중단·정리·재시작 실험과 구분한다.

결과의 탐색 시각은 예상 위치/가용 시각에 따른 비용이고, 실행 trace는 선택한 작업을 관측한 현재 위치부터 수행한 경과시간이다. 장애물 회피·충돌 회피, 확률적 행동 결과, 수치 deadline, cleanup·전체 재시작은 이 입력 형식의 기능이 아니다.
