# TP-MCTS 모듈 구성

**`00_changmin` 안에서 입력 읽기부터 TP-MCTS 탐색·시간 추론·온라인 실행까지 처리한다.** 공통 입력은 형제 폴더 `code/data`에서 읽는다. 수정된 Unified Planning은 `vendor/`에 포함되어 있어, 실행할 때 형제 폴더 `code/reference/01_TP_MCTS`가 필요하지 않다.

## 폴더 구조

```text
00_changmin/
├── main.py                    # 명령행 인자와 실행 시작
├── requirements.txt           # Python 의존성
├── logs/                      # 실행별 메타데이터·탐색·실행·결과 기록
├── scripts/
│   ├── _bootstrap.py          # 포함된 Unified Planning 초기화
│   ├── input/
│   │   ├── pddl.py            # PDDL 해석
│   │   ├── config.py          # JSON 읽기와 입력 검증
│   │   ├── builder.py         # 결합한 정의 → symbolic Problem
│   │   └── loader.py          # 세 입력 파일 결합
│   ├── model/
│   │   ├── action.py          # 시작·종료 이벤트
│   │   ├── state.py           # 현재 명제 상태
│   │   ├── mdp.py             # 실행 가능 행동·확률적 전이
│   │   └── compiler.py        # grounding과 start/end 변환
│   ├── temporal/
│   │   ├── stn.py             # STN·일관성·가능 시간 구간
│   │   ├── constraints.py     # 행동 제약 추가·실행 시각 고정
│   │   └── inspection.py      # 초기 상태·STN 출력
│   ├── search/
│   │   ├── mcts.py            # UCT·탐색·휴리스틱 호출
│   │   ├── node.py            # 상태 노드·행동 노드
│   │   ├── ptrpg.py           # 시간·확률 휴리스틱
│   │   ├── backup.py          # scalar·max·root-interval 값 갱신
│   │   ├── intervals.py       # 구간별 값 저장
│   │   ├── statistics.py      # 탐색·휴리스틱·STN 카운터
│   │   └── reporting.py       # 루트 후보와 실행 상태 스냅샷
│   ├── execution/
│   │   ├── planner.py         # 탐색 → 실행 → 갱신 반복
│   │   ├── environment.py     # 받아들인 실행 상태·시간 진행
│   │   └── recorder.py        # 메타데이터·추적·결과 저장
│   ├── tools/                 # 논문 데이터 생성·원본 비교
│   └── run_in_docker.sh       # 실행 도우미
├── tests/                     # 회귀·원본 동등성·독립 실행 검사
│   └── fixtures/              # 비교용 작은 문제들
└── vendor/                    # 수정된 UP와 보존한 원본 비교 구현
```

## 코드 읽는 순서

1. [main.py](main.py): 세 입력 경로를 받아 문제와 플래너를 구성한다.
2. [input/loader.py](scripts/input/loader.py): PDDL 두 파일과 JSON을 결합한다.
3. [model/compiler.py](scripts/model/compiler.py): 행동을 시작·종료 이벤트로 바꾸고 MDP를 만든다.
4. [execution/planner.py](scripts/execution/planner.py): 현재 상태에서 MCTS를 호출하고 선택한 이벤트를 환경에 적용한다.
5. [search/mcts.py](scripts/search/mcts.py): 가상 상태들을 탐색하고 다음 이벤트를 선택한다.
6. [temporal/constraints.py](scripts/temporal/constraints.py): 후보별 STN을 갱신하고 실행 시각을 고정한다.

```text
main → input → model.compiler → execution.planner
                                  ├─ search.mcts
                                  │    ├─ temporal: 후보의 시간 제약 검사
                                  │    ├─ ptrpg: 말단 평가
                                  │    └─ backup: 값과 구간 역전파
                                  └─ environment: 실행 결과·State·STN 갱신
                                       ↓
                                  다시 search.mcts
```

**탐색 중 가상 전이는 `model/mdp.py`, 현재 실행 상태의 소유·갱신은 `execution/environment.py`가 담당한다.** MCTS는 환경의 State와 STN을 직접 진행시키지 않는다. 기존처럼 실제 선택을 받아들인 뒤에 환경이 결과를 샘플링하고 시간을 고정한다.

## 실행

프로젝트 루트에서 기존 `tp-mcts:local` 이미지를 사용한다. 도우미는 `00_changmin`을 `/work`, 공통 `code/data`를 `/data`에 읽기 전용으로 마운트한다.

```bash
bash code/reference/00_changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /data/paper/03_hosting_1/domain.pddl \
  --problem /data/paper/03_hosting_1/problem.pddl \
  --config /data/paper/03_hosting_1/config.json \
  --solve --search-time 1
```

`--instance paper/03_hosting_1`로 같은 입력을 선택할 수 있다. 입력 인자를 생략해도 이 공통 인스턴스를 읽는다. `--solve`를 빼면 초기화만 확인한다. 기본 선택 방식은 `rootInterval`이며, earliest 설정은 `--selection-type max`다. 논문 입력에 기록된 탐색 깊이·탐색 상수를 기본으로 읽고, 필요하면 `--search-depth`와 `--exploration-constant`로 바꾼다.

의존성이 준비된 Python 환경에서는 `python3 code/reference/00_changmin/main.py` 뒤에 로컬 파일 경로를 같은 인자로 넘겨 실행한다. 의존성은 [requirements.txt](requirements.txt)에 있다.

## 실행 결과 저장

실행할 때마다 `logs/<실행시각>_<인스턴스>_<고유ID>/`에 자동 저장한다. 초기화만 실행해도 메타데이터와 초기 상태를 기록한다.

- `metadata.json`, `inputs/`: 유효한 실행 설정·seed·코드/환경 정보·입력 사본과 해시.
- `search.jsonl`: 단계별 탐색 횟수·노드·휴리스틱·STN 통계, 루트 후보별 값·방문 횟수·시간 구간.
- `execution.jsonl`, `plan.json`: 선택한 이벤트·실행 시각·상태 변화·목표 진행·STN.
- `summary.json`, `console.log`: 최종 결과·집계 통계·터미널 출력. 예외와 중단은 `error.json`에도 기록한다.

자세한 필드 의미와 결과 상태는 [logs/README.md](logs/README.md)에 있다. 기본 경로는 실행 위치와 관계없이 `00_changmin/logs`다. Docker 도우미는 이 경로만 쓰기 가능하게 마운트한다. 테스트용 경로는 `--log-dir`로 지정한다.

- [데이터 설명](../../data/readme.md): 세 파일의 역할과 온라인 실행 흐름.
- [논문 표 1의 25개 인스턴스](../../data/paper/readme.md): 목록과 실행 예시.

## 테스트와 원본 비교

```bash
# 회귀 테스트 + 모듈·검색 동등성 검사
bash code/reference/00_changmin/scripts/run_in_docker.sh

# 논문 인스턴스 25개와 보존한 원본을 비교
bash code/reference/00_changmin/scripts/run_in_docker.sh \
  python3 -m scripts.tools.verify_instances
```

같은 문제·같은 난수로 **평균·max·root-interval 각 40회 탐색**을 원본과 새 구현에서 실행하여 루트 값·구간·방문 횟수·자식 상태·최종 행동이 일치하는지 검사한다. 시간 제한으로 돌린 탐색 횟수는 실행 환경에 따라 달라질 수 있으므로, 동등성 비교에는 고정 탐색 횟수를 사용한다.

데이터 생성 도구는 `python3 -m scripts.tools.export_instances`다. 기본 Docker 도우미는 읽기 전용이므로, 파일을 생성할 때는 별도의 쓰기 가능한 출력 경로를 마운트하여 `--output`을 지정한다.

상세 결과는 [TEST_RESULTS.md](TEST_RESULTS.md)에 기록한다. 기반 코드의 출처와 역할은 [vendor/README.md](vendor/README.md)에 있다.

## 이번 이식의 범위

MCTS·노드·PTRPG·역전파·상태 전이·start/end 변환·STN과 온라인 루프를 `scripts/`로 옮기고 모듈 간 직접 참조로 연결했다. 수식·할인율·보상·시간 제약 처리 규칙은 원본 그대로 유지했다.

현재 환경은 확률 모델에서 결과를 생성하는 완전 관측 시뮬레이션이다. 외생 이벤트·belief 갱신·실제 장치 연결은 이후 `execution`과 `model`을 중심으로 추가할 부분이다.

## 외생 이벤트·중단 baseline 공통 환경

새 [baseline_runtime](baseline_runtime/README.md)은 형제 폴더 `02_HOPS`·`03_OnPlan`·`04_RAE_UPOM`이 공유하는 별도 실행 모델이다. 기존 `scripts/` TP-MCTS의 수식·실행 의미를 바꾸지 않았다. 전체 실행과 비교는 [code 안내](../../README.md)를 따른다.
