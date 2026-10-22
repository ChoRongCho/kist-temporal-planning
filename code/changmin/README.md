# 파일로 문제를 정의해서 TP-MCTS에 넣어 보기

**작은 범위에서는 가능하고, 실제 계획 실행까지 확인했다.** 기존 도메인 Python 생성자를 호출하는 대신, 파일을 읽어 같은 `Problem` 객체를 만든다. 이후 start/end 변환·MCTS·STN은 원본 구현을 사용한다.

```text
JSON 파일 ──────────────────────────┐
                                   ↓
PDDL domain/problem → 제한된 reader → Problem → Grounder → Convert_problem → MDP → TP-MCTS
```

기존 `code/TP_MCTS` 소스는 수정하지 않았다. JSON은 추가 의존성이 필요 없어서 선택했다. 이번에 실제로 읽고 검증한 형식은 **JSON과 아래 범위의 PDDL**이며, YAML 로더는 구현하지 않았다.

## 어디부터 보면 되는가?

| 파일 | 역할 |
|---|---|
| [data/prob_conc.json](data/prob_conc.json) | 원본 `Prob_Conc(garbage_amount=2, deadline=12)`를 파일로 작성한 예제 |
| [data/two_jobs_domain.pddl](data/two_jobs_domain.pddl) | 4초짜리 작업 행동 하나를 매개변수로 정의한 PDDL 도메인 |
| [data/two_jobs_problem.pddl](data/two_jobs_problem.pddl) | 객체 a·b, 초기 상태, 두 작업의 완료 목표 |
| [data/two_jobs.json](data/two_jobs.json) | 위 PDDL과 같은 문제를 JSON으로 작성한 예제 |
| [problem_io.py](problem_io.py) | JSON 정의를 원본 UP의 객체로 구성하고 MDP로 변환 |
| [pddl_subset.py](pddl_subset.py) | 지원하는 PDDL 구문을 같은 파일 스키마로 변환 |
| [main.py](main.py) | 파일 선택·초기 상태 출력·원본 플래너 실행 |
| [scripts/test_problem_io.py](scripts/test_problem_io.py) | 원본 도메인과 파일 입력의 의미 비교 및 실제 탐색 검사 |

## 파일에는 무엇을 쓰는가?

`prob_conc.json`에는 객체 종류·객체·상태 변수·초기값·행동·목표·마감시한이 들어간다. 예를 들어 상태 변수의 정의는 다음과 같다.

```json
{"name": "got", "parameters": {"p": "Part"}, "default": false}
```

각 `Part`에 대한 `got`의 기본 초기값이 False라는 뜻이다. 초기값의 예외가 필요하면 최상위 `initial`에 다음 항목을 넣는다. 제공된 `prob_conc.json`의 `initial`은 빈 목록이다.

```json
{"atom": ["got", "a"], "value": true}
```

확률적 행동 하나는 다음처럼 쓴다. 성공·실패는 **고정된 지속시간 4초가 지난 종료 시점**의 효과다.

```json
{
  "name": "four",
  "duration": 4,
  "outcomes": [
    {"probability": 0.7, "effects": [{"atom": ["got", "b"], "value": true}]},
    {"probability": 0.3, "effects": []}
  ]
}
```

결정적 효과는 `effects.start`와 `effects.end`에, 조건은 `conditions.start`·`conditions.overall`·`conditions.end`에 같은 `atom`/`value` 형태로 넣는다. [two_jobs.json](data/two_jobs.json)에 세 시점의 조건과 시작·종료 효과를 함께 쓴 예가 있다. JSON 행동은 이미 객체가 대입된 형태이며, PDDL reader는 행동 매개변수에 객체를 대입해 이 형태로 만든다.

파일의 `deadline`은 초기 STN의 마감 상한이 된다. 행동의 `duration`은 탐색에서 해당 행동을 추가할 때 STN 제약으로 들어간다. 입력 파일에 STN 그래프를 직접 작성할 필요는 없다.

## 실행

기존 `tp-mcts:local` Docker 이미지를 사용한다. 프로젝트 루트에서 실행한다. 실행 스크립트는 원본과 이 폴더를 읽기 전용으로 마운트하고 네트워크를 끈다. 새 패키지 설치는 필요 없다.

초기 입력만 확인:

```bash
bash code/changmin/scripts/run_in_docker.sh \
  python3 /work/main.py --input /work/data/prob_conc.json
```

JSON에서 읽은 확률적 문제를 실제로 풀기:

```bash
bash code/changmin/scripts/run_in_docker.sh \
  python3 /work/main.py --input /work/data/prob_conc.json --solve --seed 0
```

PDDL에서 읽어 실제로 풀기:

```bash
bash code/changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /work/data/two_jobs_domain.pddl \
  --problem /work/data/two_jobs_problem.pddl --deadline 12 --solve
```

이 PDDL 예제에는 별도 마감 표현을 넣지 않았다. 마감은 `--deadline`으로 전달하여 초기 STN에 등록한다. JSON은 파일 안에 마감을 넣는다. `--search-time`은 각 의사결정의 실제 계산 시간이며 기본값은 1초다.

전체 비교 테스트:

```bash
bash code/changmin/scripts/run_in_docker.sh
```

Docker 밖에서도 원본의 `requirements-docker.txt` 의존성이 준비되어 있으면 `python3 code/changmin/main.py ...`로 실행할 수 있다. 이 어댑터는 원본이 import 중 자체 명령행 인자를 파싱하는 부분을 분리하여, 위 파일 입력 인자를 사용할 수 있게 한다.

## 실제 확인한 결과

테스트 9개가 통과했다. 상세 기록은 [TEST_RESULTS.md](TEST_RESULTS.md)에 있다.

| 비교·실행 | 결과 |
|---|---|
| 원본 `Prob_Conc` ↔ JSON | 초기값·목표·마감·지속시간·결정적 효과·변환 후 조건과 효과 일치 |
| 도메인 명제의 32개 상태 조합 × 행동 6개 | 종료 결과의 확률 분포 192건 일치 |
| 확률적 행동 3개 × seed 20개 | 원본 `MDP.step()`의 샘플링 결과 60쌍 일치 |
| STN 검사 | 고정 지속시간 보존, 마감을 넘는 배치의 불일치 판정 일치 |
| JSON ↔ PDDL `two_jobs` | 초기값·조건·효과·목표·변환 결과 일치 |
| `two_jobs` 실제 탐색 | 두 형식 모두 성공, 병렬 실행으로 makespan 4초 |
| `prob_conc.json` 명령행 실제 탐색 | 관측한 한 번의 실행에서 성공, makespan 8초 |

## 어느 범위까지 되는가?

이것은 입력 분리의 가능성을 확인하는 프로토타입이다. **저장소의 모든 Python 도메인을 자동으로 파일로 내보내는 exporter는 아니다.** `Prob_Conc`의 정의를 파일로 옮긴 뒤 원본과 비교했고, 원본 객체를 만드는 로더가 동작함을 확인했다.

| 항목 | 이번 지원 범위 |
|---|---|
| 상태 | Boolean 명제, fluent별 기본값과 객체별 초기값 |
| 시간 | 양의 정수인 고정 지속시간과 마감 |
| 조건·효과 | 시작·유지·종료 조건, 시작·종료 결정적 효과 |
| 확률 | JSON의 상태에 무관한 종료 결과 확률표 |
| PDDL | 평평한 객체 타입·객체·행동 매개변수, conjunction, 부정 리터럴, 고정 지속시간, timed condition/effect, 양의 목표 |

PDDL reader는 이 예제를 위한 작은 구현이다. 일반 IPC PDDL 전체를 읽는 파서는 아니며, 수치 fluent·조건부 효과·양화사·TIL·확률적 PDDL·가변 지속시간 등은 지원하지 않는다. 모르는 최상위 필드·지원하지 않는 구문은 오류로 처리한다.

또한 원본 확률 콜백은 **확률을 사전의 키**로 쓴다. 따라서 서로 다른 결과 두 개가 모두 확률 0.5인 경우 이 어댑터는 덮어쓰지 않고 오류를 낸다. 이런 일반적인 확률표까지 받으려면 원본의 확률 효과 인터페이스도 바꿔야 한다.

초기 실험용 파일 입력을 붙이는 작업은 작다. 전체 도메인으로 넓힐 때는 상태에 따라 달라지는 Python 확률 함수 등을 파일의 어떤 규칙으로 표현할지, 필요한 PDDL 기능을 어디까지 지원할지 정해야 한다. 그 범위가 변환 작업의 규모를 결정한다.
