# Temporal planning 구현과 baseline

01–07의 공통 입력은 [code/data](data/README.md) 아래의 `domain.pddl`·`problem.pddl`·`config.json`이다. 기본값은 `paper/03_hosting_1`이다. `00_changmin`의 파일과 알고리즘은 이번 변경에서 수정하지 않았다.

| 폴더 | 구현과 공통 입력 지원 |
|---|---|
| [00_changmin](00_changmin/README.md) | 기존 구현 유지. 요청할 때만 비교 실행기에 포함 |
| [01_TP_MCTS](01_TP_MCTS/README.md) | 원본 compiler·MDP·STN·MCTS. PDDL/config 입력, 실행은 `--solve` 필요 |
| [01_TP_MCTS_CPP](01_TP_MCTS_CPP/README.md) | 원본 C_MCTS의 확률 전이·PTRPG·STN·순간 행동·세 선택 방식을 C++로 이식. `--online`은 숫자·TIL 어댑터로 두 FO 도메인 연결. 이전 맞춤 UCT는 `--experimental-online` |
| [02_HOPS](02_HOPS/README.md) | 논문에 착안한 single-outcome compilation·학습·temporal 재계획 변형 |
| [03_OnPlan](03_OnPlan/README.md) | 논문에 착안한 primitive UCT·확률 rollout·temporal 변형 |
| [04_RAE_UPOM](04_RAE_UPOM/README.md) | Operational method 실행·UPOM 선택·temporal 변형. PDDL에서는 제한된 자동 method 생성 |
| [05_MRTA](05_MRTA/README.md) | 독립 필수 작업을 소스 해석 Python MRTA에 연결. MATLAB 불필요. 동적 precondition·확률 효과 등은 `unsupported` |
| [06_PDTS_IPDTS](06_PDTS_IPDTS/README.md) | 결정론적 시간 상태 그래프를 자동자로 변환한 뒤 기존 Python PDTS 실행. 확률 효과는 `unsupported` |
| [07_Modular_Printers](07_Modular_Printers/README.md) | 공통 입력 검증 진입점 추가. 원본 GitHub 미확인에 따른 기존 구현 보류 유지: `unimplemented` |
| [09_POMCP](09_POMCP/README.md) | `h2r/pomdp-py`의 일반 POMCP 원본 스냅샷. PO YAML·temporal 실행 연결 전 |
| [09_POMCP_cpp](09_POMCP_cpp/README.md) | 위 POMCP의 C++17 이식. 원본 차등 검사 54/54 통과. Tomato·Barman·Cafe PO YAML 및 C++ temporal Env 연결. 양팔 PO는 원본 random/tree 사용. Butler PO 미연결 |

02–04와 06의 공통 PDDL 연결은 **연구용 변형**이다. 05는 저자 MATLAB 소스를 해석해 Python으로 포팅했으며, PDDL에서는 독립 작업만 연결한다. 논문 원본 전체를 재현했다고 표시하지 않는다. 입력 계약·측정은 [baseline_common](baseline_common/)에 두고, 기존 [baseline_runtime](00_changmin/baseline_runtime/README.md)은 읽어서 사용한다. 각 탐색 알고리즘은 해당 폴더에 둔다. [논문 대조·지원 범위·검증 결과](COMMON_INPUT_STATUS.md)를 확인한다.

## 같은 입력으로 실행

프로젝트 루트의 `run/`에는 설정과 실행 진입점을 제공하는 셸 스크립트만 둔다. 배치 실행·비교·계획 검증을 담당하는 Python 도구는 [tools/](tools/)에 모으며, 셸 스크립트에서 해당 도구를 호출한다.

Tomato·Butler 두 FO 도메인은 `./run/run_tp_mcts_fo.sh`로 별도 실행한다. 기본 알고리즘은 원본의 start/end·STN·PTRPG·root-interval이고, 숫자 상태와 공개 TIL만 입력 어댑터로 연결한다. 원본 가정대로 탐색 중 모델 시간은 정지하고 실제 결정 응답 5초 제한은 유지한다. 코어에는 원본의 확률 전이·순간 행동·max도 추가했지만, 두 FO PDDL 자체를 확률·PO 문제로 바꾸지는 않는다. 아래 공통 baseline 비교에는 아직 연결하지 않았다. [원본 차등 검사·실행 범위](01_TP_MCTS_CPP/README.md)를 따른다.

양팔 FO 입력 `05_barman_fo`, `06_cafe_fo`는 `./run/run_optic_fo.sh <도메인> all`로 실행한다. [양팔 계획 검사기](tools/check_dual_arm_fo.py)는 기존 PDDL replay에 손 충돌·필수 중첩 검사를 더한다. 현재 POMCP 및 TP-MCTS 전용 FO 배치에 이 두 도메인의 환경 어댑터를 연결한 상태는 아니다.

별도 YAML 확장 `07_barman_mdp`, `08_cafe_mdp`는 완전관측 환경 재생, `09_barman_po`, `10_cafe_po`는 숨은 재고 PO 환경 및 원본 POMCP 연결을 지원한다. 공통 환경 실행 코드는 `09_POMCP_cpp/pomcp_cpp/env_runner.py`에 두고 `run/run_mdp_env.sh`, `run/run_po_env.sh`에서 호출한다. [양팔 PO의 전이·관측·초기 prior·검증 범위](../docs/guideline/PARTIALLY_OBSERVED_DUAL_ARM.md)를 따른다.

[Tomato harvesting 관측 benchmark](data/benchmarks/fixtures/01_tomato_harvesting/README.md)는 BRL의 행동 의미에 맞춰 줄기 전체를 `detect`하고, pick을 완료해 손에 든 토마토 하나만 `scan`한다. 고정된 실제 분류는 해당 동작 종료 후 관측한다. Fresh이면 `place`로 로봇에 적재하고 rotten이면 `discard`로 로봇 내부 쓰레기통에 버린다. 이동은 빈손일 때만 가능하며 장비별 camera·scanner 자원은 구분하지 않는다. `--instance benchmarks/fixtures/01_tomato_harvesting`으로 입력을 점검한다. 기본 reference는 20초, 마감은 28초다. 관측 분기를 처리하는 baseline 연결은 추가 구현이 필요하며 현재는 `unsupported`로 표시한다.

```bash
# 01–07 전체의 입력과 지원 범위 확인. 외부 패키지 불필요
python3 code/compare_baselines.py --instance paper/03_hosting_1 --check-input

# 실제 실행. 지원 여부·실행 환경·계획 성공을 별도로 기록
python3 code/compare_baselines.py --instance paper/03_hosting_1 \
  --seeds 0 --search-time 1 --iterations 1000 --depth 60

# 01의 의존성이 준비된 기존 Docker 이미지 사용
python3 code/compare_baselines.py --docker --instance paper/03_hosting_1 \
  --seeds 0 --search-time 1 --iterations 1000 --depth 60

# 일부 방법만 선택
python3 code/compare_baselines.py --instance baselines/common_independent \
  --baselines hops onplan rae_upom pdts_ipdts
```

기본 비교 대상은 01–07이다. `00_changmin`도 실행할 때는 `--baselines changmin tp_mcts ...`로 명시한다. 실행기는 각 방법을 별도 프로세스에서 호출하고 **입력 세 파일의 SHA-256 일치**를 검증한다. 원자료와 trace는 개별 JSON, 통합 결과는 `summary.json`으로 저장한다. 출력 기본 경로는 `code/results/baseline_<timestamp>/`이며 이전 결과를 덮어쓰지 않는다.

`success`·`plan_failed`·`unsupported`·`unimplemented`·`runtime_unavailable`·`runtime_error`·`timeout`을 구분한다. 지원 불가·미구현·환경 부재는 `success: null`이며, 계획 실패율에 섞지 않는다. `--check-input`도 성능 실험이나 계획 성공을 뜻하지 않는다.

개별 baseline도 같은 입력을 받는다. `--instance`는 실행 위치와 관계없이 `code/data` 기준이다. 인스턴스 목록은 [paper/README.md](data/paper/README.md)에 있다. `--instance .`은 data 바로 아래의 기존 확률 예제를 고른다.

```bash
python3 code/01_TP_MCTS/main.py --instance paper/03_hosting_1 --solve
python3 code/06_PDTS_IPDTS/main.py --instance paper/03_hosting_1
python3 code/05_MRTA/main.py --instance baselines/common_independent --check-input

# --instance 대신 세 경로를 모두 지정할 수 있음
python3 code/06_PDTS_IPDTS/main.py \
  --domain code/data/paper/03_hosting_1/domain.pddl \
  --problem code/data/paper/03_hosting_1/problem.pddl \
  --config code/data/paper/03_hosting_1/config.json
```

05·06의 전용 JSON 형식은 `--native`로 사용한다. 05도 Python으로 계산하며 MATLAB·Octave가 필요하지 않다. `--native`의 `--instance`는 JSON 파일을 고르는 별도 인터페이스다.

```bash
python3 code/05_MRTA/main.py --native --check-input
python3 code/06_PDTS_IPDTS/main.py --native --instance baselines/pdts_ipdts/coupled_request.json
```

## 긴급 요청과 중단·재시작

이벤트 예제도 공통 데이터 아래의 [baselines/](data/baselines/)에 있다. 현재 JSON 이벤트·cleanup 형식은 HOPS·OnPlan·RAE-UPOM과 결정론적 입력에 대한 PDTS 변형에서 지원한다. 기존 TP-MCTS 두 구현에는 외생 이벤트와 중단을 추가하지 않았다. 비교 실행기는 해당 입력을 `unsupported`로 기록한다.

```bash
python3 code/compare_baselines.py \
  --baselines hops onplan rae_upom \
  --scenario code/data/baselines/interrupt_restart.json \
  --seeds 0 --iterations 1000 --depth 60 --search-time 1
```

`interrupt_restart`에서는 환경이 시각 2에 `urgent_order`를 발생시킨다. 이때 `urgent` 상태와 “시각 6까지 `served`를 참으로 만들 것”이라는 새 목표를 추가한다. 기존 “시각 14까지 요리 완료” 목표도 유지한다. Planner는 미래 사건 목록을 받지 않고, 도착한 사건을 관측한 뒤 다음 결정을 탐색한다.

요리와 긴급 서비스는 같은 `chef` 자원을 사용한다. 요리는 총 8초이고, 칼을 든 채로는 중단할 수 없다. 먼저 `place_knife`를 실행해야 `interrupt:cook`이 가능해진다. 중단 정리는 1초이며 이 동안에도 `chef`를 점유한다. 정리가 끝나면 불·요리 중 상태를 해제하고 자원을 반환한다. 취소된 요리의 정상 종료 효과는 발생하지 않는다. 긴급 서비스는 2초이며, 이후 요리는 처음부터 8초를 다시 실행한다.

가능한 성공 경로는 `요리 0→사건 2→칼 내려놓기·중단 2→정리 완료 3→긴급 서비스 3~5→요리 재시작 5~13`이다. 사건이 곧바로 요리를 중단시키는 것은 아니며 중단 여부는 planner가 고른다. RAE-UPOM에는 중단/계속 수행에 관한 method 후보를 사람이 제공하고, HOPS·OnPlan은 primitive 명령을 탐색한다.

[continue_better.json](data/baselines/continue_better.json)은 긴급 요청 마감에 여유를 줘 기존 요리를 계속하는 편이 유리한 사례다. [stochastic_retry.json](data/baselines/stochastic_retry.json)은 확률적 결과를 관측하고 재시도하는 예제다.

## 실행 전제와 검증

기존 baseline 실행용 공통 시뮬레이터는 **완전관측 Boolean 상태·고정 duration·capacity 1 자원**을 사용한다. Tomato sensing benchmark에는 실행 후 고정 상태를 관측하는 별도 환경을 추가했으며, 기존 planner의 관측 분기·belief 연결은 아직 지원하지 않는다. 확률적 duration도 구현하지 않았다. TP-MCTS는 원래 STN을 사용한다. 같은 파일을 읽는 것과 실행 시간 모델까지 같다는 것은 구분한다.

탐색 wall time은 측정하지만 simulated mission time에는 합산하지 않는다. `--search-time`은 결정당 soft budget이다. 방법별 `--iterations`의 단위는 다르므로 공통 작업량으로 해석하지 않는다. PDTS의 상태 그래프 생성·검사 비용도 탐색 시간에 포함한다. 같은 seed여도 정책별 RNG 소비가 다르므로 동일 outcome 실현열은 보장하지 않는다.

RAE-UPOM의 자동 method는 goal별 순차 수행을 기본으로 한다. 별도 operational method가 없는 PDDL에서 병행 실행이 필요한 해를 놓칠 수 있다. 이 결과를 RAE 원 논문의 표현력 한계로 해석하지 않는다. PDTS 변환은 명시적 상태 열거 비용이 크며, 원문의 compact ATS 탐색 성능과 구분한다.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s code/tests -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s code/05_MRTA/tests -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s code/06_PDTS_IPDTS/tests -v
```

[이번 입력 통합 검증](COMMON_INPUT_STATUS.md) · [이전 검증 결과](TEST_RESULTS.md) · [7편 통합 리뷰](../docs/review/10_온라인_계획_baseline_7편_통합_리뷰.md).

이전 25개 인스턴스 × 5개 구현 점검은 [2026-10-27 보고서](../docs/연구노트/20261027_benchmark.md)에 있다. `benchmark_domains.py`와 `render_benchmark_report.py`는 그 실험의 기존 전용 실행기다. 01–07을 공통 입력으로 비교할 때는 `compare_baselines.py`를 사용한다.
