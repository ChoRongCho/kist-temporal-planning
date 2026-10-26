# 실행 결과 저장

`main.py`를 실행하면 이 폴더 아래에 **실행마다 새 폴더**를 만든다. 초기화만 실행한 경우도 기록한다. 실행 중인 폴더 이름은 시작 시 출력되는 `log_dir`에서 확인한다.

```text
logs/
└── <실행시각>_<인스턴스>_<고유ID>/
    ├── metadata.json       # 입력 해시·실행 설정·seed·코드·환경
    ├── inputs/
    │   ├── domain.pddl     # 실제로 읽은 입력 사본
    │   ├── problem.pddl
    │   └── config.json
    ├── initial_state.json  # 초기 명제·목표·STN
    ├── search.jsonl        # 의사결정마다 탐색 요약과 루트 후보
    ├── execution.jsonl     # 적용한 이벤트와 전후 상태·시간
    ├── plan.json           # 적용한 이벤트·실행 시각의 간결한 목록
    ├── summary.json        # 상태·성공 여부·makespan·전체 통계
    ├── console.log         # 터미널 출력과 오류 출력
    └── error.json          # 오류·중단이 발생했을 때 예외 정보
```

## 먼저 볼 파일

1. **`summary.json`**: 성공 여부, 최종 시간, 달성하지 못한 목표와 탐색량을 확인한다.
2. **`plan.json`**: 선택한 행동의 시작·종료 이벤트가 언제 적용됐는지 본다. 실패한 실행에서도 그때까지 적용한 기록이 남는다.
3. **`search.jsonl`**: 각 선택에서 어떤 후보와 점수·시간 구간을 비교했는지 확인한다.
4. **`execution.jsonl`**: 실제 샘플링 결과로 어떤 명제가 추가·삭제됐고 STN이 어떻게 바뀌었는지 확인한다.

JSONL은 한 줄이 JSON 객체 하나다. `step` 값으로 같은 의사결정의 탐색 기록과 실행 기록을 연결한다. 초기 상태는 `initial_state.json`에 있고, 다음 단계의 실제 상태는 직전 `execution.jsonl` 항목의 `after`다.

## 저장하는 주요 탐색 요소

| 요소 | 내용 |
|---|---|
| 탐색량 | 반복 횟수, 가상 상태 전이 수, 생성한 상태·행동 노드 수, 최대 생성 깊이 |
| 휴리스틱 | 호출 수, 계산 시간, 평가값의 최소·최대·합·평균 |
| 시간 검사 | 후보 노드의 STN 일관성 검사 수와 시간 불일치로 제거한 수 |
| 루트 후보 | 이벤트 종류·지속시간, 시간적 실행 가능 여부, 방문 횟수, 값, UCT 구성 요소 |
| 시간 구간 | 루트 후보의 가능한 시간 구간, 가장 좋은 값의 구간, 구간별 누적 값 |
| 선택 | 선택한 이벤트, 후보의 제안 시각, 실제로 고정한 실행 시각 |

`value`는 원본 구현의 `best_action()`이 비교하는 노드 값이다. `uct_exploitation`은 탐색 선택에서 쓰는 `value / visits`다. `uct_exploration`과 `uct_score`는 탐색 종료 시점의 루트 통계로 계산한 값이며, 과거 매 반복의 UCT 이력은 아니다. 아직 방문하지 않은 후보의 점수는 `null`로 남긴다.

`value_intervals[].value_sum`은 구간에 누적된 값이고, `best_value_interval`은 그 누적 값이 최대인 구간이다. `suggested_time`은 root-interval에서 그 구간의 시작, earliest에서 가능한 가장 이른 시각이다. 실제로 적용한 시각은 `execution.jsonl`과 `plan.json`의 `execution_time`이다.

`search_seconds`는 MCTS 탐색 반복에 든 시간, `decision_seconds`는 루트 구성과 초기 평가를 포함한 의사결정 시간이다. 노드·휴리스틱 통계는 루트 구성 과정도 포함한다. `stn_checks`는 생성한 행동 후보 노드의 일관성 검사 수이며 STN 내부의 모든 연산 횟수를 뜻하지 않는다. `summary.json`의 `wall_seconds`는 입력 처리와 저장을 포함한 전체 실제 시간이다. 이 시간들은 모델 속 실행 시각·makespan과 구분한다.

탐색 통계와 루트 후보는 저장하지만 전체 MCTS 트리나 모든 시뮬레이션 경로를 저장하지는 않는다. 기록을 위해 휴리스틱을 다시 평가하거나 확률 결과를 새로 샘플링하지 않는다.

## 메타데이터와 결과 상태

`metadata.json`에는 원래 입력 경로와 사본의 SHA-256, 명령행 인자, 실제 적용한 탐색 설정, NumPy·Python random의 seed, Python·의존성 버전, 실행 환경, Git revision·변경 여부, 구현 파일별 해시가 있다. 실행은 `inputs/`에 복사한 파일을 읽어서 진행한다.

`--seed`는 NumPy와 Python random에 함께 적용한다. 시간 제한 탐색은 실행 환경에 따라 반복 횟수가 달라질 수 있으므로 seed만으로 동일한 결과를 보장하지 않는다. Python hash seed 환경변수도 메타데이터에 기록한다.

| `summary.status` | 의미 |
|---|---|
| `running` | 실행 중이거나 강제 종료로 마무리되지 않은 상태 |
| `initialized` | `--solve` 없이 문제 초기화만 완료 |
| `succeeded` | 목표 달성 |
| `failed` | 선택 가능한 이벤트가 없거나 마감 초과로 계획 실패 |
| `interrupted` | KeyboardInterrupt로 중단 |
| `error` | 입력 오류나 실행 예외 |

`makespan`은 목표를 달성했을 때 저장하고, 실패·중단에서는 `null`이다. 마지막 모델 시간과 남은 목표는 `summary.final_state`에 별도로 남는다. 숫자로 표현할 수 없는 점수나 상한은 표준 JSON을 유지하기 위해 `null`로 저장한다.

입력 오류로 초기화 전에 끝난 경우에는 초기 상태와 탐색 기록이 아직 없을 수 있다. 오류 원인은 `error.json`과 `console.log`에 남는다.

단계별 JSONL은 즉시 flush하고, 요약·계획 파일은 임시 파일을 작성한 뒤 교체한다. 정상 완료·계획 실패·KeyboardInterrupt·예외를 구분하여 저장한다. 실행 폴더는 Git에서 제외되어 있다.

## 실행

기존 실행 명령을 그대로 사용하면 자동 저장된다.

```bash
bash code/changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /work/data/paper/03_hosting_1/domain.pddl \
  --problem /work/data/paper/03_hosting_1/problem.pddl \
  --config /work/data/paper/03_hosting_1/config.json --solve
```

Docker 도우미는 코드·입력은 읽기 전용, `/work/logs`만 쓰기 가능하게 마운트한다. 컨테이너의 `/work/logs`가 호스트의 `code/changmin/logs`다. 테스트용으로 다른 경로가 필요하면 `--log-dir`로 지정할 수 있다.

Python에서 `plan()`을 직접 호출할 때는 `RunRecorder` 컨텍스트를 만들고 `recorder=`로 넘긴다. CLI는 이를 자동으로 처리한다.
