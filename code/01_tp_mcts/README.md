# TP-MCTS C++

완전관측 MDP의 시간 계획을 실행한다. Python이 벤치마크 입력을 C++ 모델로 바꾸고 C++가 시간 제약, 상태 전이, 탐색을 처리한다.

```bash
./code/01_tp_mcts/tools/build_tp_mcts_cpp.sh
./run/run_mdp.sh --benchmarks 4 --instances p1
./run/run_mdp.sh --check-input --instances all
```

`4`는 Cafe다. 실제 실험 입력은 `benchmark/02_mdp`에서 읽으며 출력은 `results/tp_mcts_mdp`에 저장한다. [MDP 입력과 도메인 번호](../../benchmark/02_mdp/README.md)

| 위치 | 역할 |
| --- | --- |
| `main.py`, `tp_mcts_cpp/` | CLI, PDDL·YAML 컴파일, 실행과 검증 |
| `src/core/` | 탐색, STN, 상태 전이와 가치 집계 |
| [src/heuristic/](src/heuristic/README.md) | 휴리스틱별 구현 파일과 계산 방법 |
| `src/online/` | `--experimental-online` 구현 |
| `include/`, `third_party/` | C++ 헤더와 로컬 빌드 의존성 |
| `tests/`, `tools/` | 회귀 테스트와 검증 도구 |

[구현·실험 이력](docs/HISTORY.md) · [이식 기록](docs/MIGRATION.md) · [원본 대조](docs/UPSTREAM_ALIGNMENT.md)

## 여섯 도메인의 휴리스틱 비교

`./run/run_mdp.sh <휴리스틱>`은 Tomato, Butler, Barman, Cafe, Machine Shop, Prob Match Cellar 순서로 각 도메인의 p1을 실행한다. 비교 모드의 기본값은 decision당 탐색 5초, 응답 상한 10초, run당 최대 200 events다. 확률적 MDP 입력이 기본이며 결정론적 입력은 `pddl`로 선택한다. 두 입력 모두 C++ TP-MCTS의 `rootInterval`이 기본이다.

기본 실행, 순차 비교, 병렬 배치 모두 [run_mdp.sh](../../run/run_mdp.sh) 상단의 `HEURISTIC=("ptrpg")`와 `SEED=("0")`을 읽는다. 아래는 수정 예다.

```bash
HEURISTIC=("all")    # 문헌 기반 8개와 프로젝트 변형·대조군 5개. 개별 선택 예시는 ("optic" "lpg_time_threats")
SEED=("1-10")        # 양 끝을 포함한 10개. ("2-10")은 9개, ("1" "2" "3")은 3개
```

`SEED=("random")`은 실행할 때 숫자 하나를 뽑아 선택한 모든 휴리스틱·문제에 공통으로 쓴다. 터미널과 결과 파일에 기록된 숫자를 `SEED=("숫자")`에 넣으면 같은 seed를 다시 쓸 수 있다. 명령행 `--heuristics`, `--seeds`는 상단 설정을 덮어쓴다.

| 명령의 인수 | TP-MCTS가 읽는 입력과 선택하는 휴리스틱 |
| --- | --- |
| `mdp ptrpg` | `02_mdp`의 확률적 효과를 사용하는 원 TP-MCTS 휴리스틱 |
| `mdp all` 또는 `pddl all` | 문헌 기반 평가 8개와 `variant:` 5개, 총 13개 실행 설정 |
| `mdp paper` 또는 `pddl paper` | PTRPG, Temporal Landmarks, OPTIC, Sapa Minimum Slack, LPG-td TimeThreats, TIL-Relaxed, Sapa Max-Span, Sapa Sum-Duration |
| `mdp variants` 또는 `pddl variants` | 목표 도달 시간 합, OPTIC 길이 대조군, 두 component의 score를 곱하는 조합 세 개 |
| `mdp legacy` | 예전 실험을 재현하는 13개 설정. PTRPG와 `legacy:` 12개 |
| `mdp legacy:optic legacy:work_slack` | 지정한 과거 구현 두 개만 실행 |

MDP의 결정론적 휴리스틱은 TP-MCTS가 방문한 leaf까지 관측된 결과를 유지한다. 그 이후에는 leaf마다 grounded action의 각 조건부 확률분포에서 결과 하나를 뽑는다. 한 leaf 안의 두 component는 같은 샘플을 사용한다. 원래 TP-MCTS 전이용 난수와 leaf 평가용 난수는 독립이다. `--native-trace`는 해당 leaf의 `scenario_seed`, component별 `raw h`, 최종 `value`를 기록한다. `--evaluate-initial`은 첫 decision 직전 값만 기록한다.

MDP의 PTRPG는 벤치마크에 명시된 전체 종료 시각을 사용한다. 전체 종료 시각이 없는 Barman·Cafe에서는 원본 점수식이 유한한 값을 제공할 수 없어 `unsupported_input`을 기록한다. Barman의 접시별 서빙 시간 제약은 모델에 그대로 적용된다. 기존 실험에서 사용한 3,600초는 당시 YAML 실행기의 평가 설정이다. [실험 기록](../../asset/docs/연구노트/20261124_MDP_p1_실험보고서.md)

```bash
./run/run_mdp.sh --list
./run/run_mdp.sh ptrpg
./run/run_mdp.sh legacy --seeds 1-10
./run/run_mdp.sh pddl optic --evaluate-initial
./run/run_mdp.sh pddl optic --benchmarks 3 4 --instances p1 p2
```

인수 없이 실행하면 `BENCHMARKS`를, 비교 모드에서는 `COMPARE_BENCHMARKS`를 사용한다. `INSTANCES`와 `MAX_STEPS`는 공통이다. `./run/run_mdp.sh --dry-run`은 상단 설정으로 실행할 조합을 출력한다. `--evaluate-initial`을 생략하면 실제 action selection을 수행한다. Machine Shop과 Prob Match Cellar의 offline p1은 PDDL 입력기가 아직 지원하지 않는 `within`을 사용한다.

순차 비교 결과는 `results/tp_mcts_heuristics/` 아래 새 폴더에 저장한다. `settings.json`은 실행 설정이고, `summary.csv`는 도메인·휴리스틱·seed별 종료 상태, 사유와 `result.json` 경로를 담는다. 초기 평가에는 원래 값과 점수도 기록한다. 모든 행이 `solved` 또는 `heuristic_evaluated`이면 종료 코드 0, 그 외 결과가 포함되면 2다.

### 같은 state에서 decision 한 번 비교

```bash
./code/01_tp_mcts/tools/build_tp_mcts_cpp.sh
./run/run_debug_60.sh
./run/run_debug_60.sh --benchmarks 1 2 --cases 1 3 --heuristics ptrpg optic legacy:optic
./run/run_debug_60.sh --cases-only
./run_docker.sh ./run/run_debug_60.sh
```

상황과 휴리스틱의 조합을 CPU당 한 건씩 최대 20개 병렬 실행한다. `--jobs`로 동시 작업 수를 바꿀 수 있다. 위 Docker 명령의 기본 CPU 한도는 20이다. 예를 들어 4개로 줄이려면 `TEMPORAL_DOCKER_CPUS=4 ./run_docker.sh ./run/run_debug_60.sh --jobs 4`를 사용한다.

[고정 prefix와 상황](tools/decision_cases.json)을 재생해 도메인당 10개, 총 60개 state/STN을 만든다. Prob Match Cellar는 수리 실패와 다른 성냥을 사용하는 분기를 포함하기 위해 p2, 나머지는 p1을 사용한다. Prefix의 각 행은 native action ID, 이벤트 시각, 전이 seed 순이다. `cases.json`에는 action 이름을 포함한 prefix, state, STN 및 root 후보가 저장된다.

기본 설정은 [run_debug_60.sh](../../run/run_debug_60.sh) 상단에서 바꾼다. `BENCHMARKS=("all")`과 `CASES=()`는 60개 상황을 선택한다. `HEURISTIC=("all")`은 문헌 기반 평가 8개와 프로젝트 변형·대조군 5개를 선택한다. 명령행에 지정한 값이 상단 설정보다 우선한다.

기본값은 seed 1, decision당 128 MCTS iterations, depth 40, UCT 10, discount 0.95, `rootInterval`이다. `avg`와 `rootIntervalConditional`도 선택할 수 있다. 모든 휴리스틱은 같은 root 후보에서 시작한다. 확률 전이와 휴리스틱에 따라 실제 탐색 경로와 샘플링한 leaf는 달라질 수 있다. 원본 OPTIC과 TIL-Relaxed는 각 reference binary를 사용하며 지원 범위를 벗어난 조합에는 사유를 기록한다. 과거 구현을 비교하려면 `legacy:optic`과 같은 등록 이름을 선택한다.

`run_debug_60.sh`는 decision trace 형식을 실행 전에 확인한다. 사전 검사에 실패하면 실행할 서버에서 `./code/01_tp_mcts/tools/build_tp_mcts_cpp.sh`로 다시 빌드한다. `TP_MCTS_CPP_BINARY`를 설정했다면 그 경로가 새 바이너리를 가리키는지 확인한다.

`results/tp_mcts_decision_debug/`의 새 폴더에서 `report.md`를 열면 상황별로 현재 state score, 첫 leaf score에서 첫 root return까지의 할인, 방문 수, 최종 점수의 분자·분모와 선택된 후보를 확인할 수 있다. `candidates.csv`는 후보별 비교에 사용한다. 각 휴리스틱의 `trace.jsonl`은 iteration별 root의 UCT, leaf 평가, backup, 시작 시각 구간별 합계를 담는다. 실제 decision에서 선택한 action을 환경에 적용하기 전에 종료한다.

### 서버에서 MDP 실험 병렬 실행

`batch`에서 실험 1건은 한 휴리스틱으로 한 도메인의 한 instance를 한 seed에서 푸는 단위다. 기본은 실험당 물리 코어 1개, 전체 상한 10개다. 아래 설정에서는 휴리스틱 하나당 60건을 실행한다. 코어가 빌 때마다 다음 실험을 시작하고, 60건을 마치면 다음 휴리스틱으로 넘어간다.

```bash
./run/run_mdp.sh batch all --seeds 1-10 --dry-run
./run/run_mdp.sh batch all --seeds 1-10
./run/run_mdp.sh batch all --seeds 1-10 --cores-per-run 2
./run/run_mdp.sh batch ptrpg --selections avg rootIntervalConditional
```

배치 시작 시 Linux CPU affinity가 허용하는 물리 코어 중에서 중복 없이 무작위로 뽑는다. CPU 표본은 배치 내에서 재사용하며, 실험 seed와 별도로 뽑는다. `--dry-run`은 해당 호출에서 뽑은 CPU ID와 동시 실행 수를 출력한다. 실제 배치 호출에서 독립적으로 다시 뽑는다. `--max-cores`와 cgroup CPU quota도 적용한다. 물리 코어 10개를 배정할 수 있으면 `--cores-per-run 1`은 최대 10건, `--cores-per-run 2`는 최대 5건이다. 스크립트 상단의 기본값은 각각 `BATCH_MAX_CORES`와 `COMPARE_CPU_CORES`에서 바꿀 수 있다. Docker에서 코어 10개를 허용하려면 `TEMPORAL_DOCKER_CPUS=10 ./run_docker.sh ./run/run_mdp.sh batch all --seeds 1-10`을 사용한다.

배치의 CPU 배정은 `cpu_allocation.json`에 기록한다. 각 `seed<N>/<heuristic>/`의 `run.log`에는 실험별 CPU ID와 로그 경로가, `summary.json`에는 같은 seed의 결과가 모인다. 도메인별 탐색량은 `search_volume.md`에, `--selections`로 요청한 선택 방식 비교는 `selection_comparison.md`에 기록한다.

## 휴리스틱별 raw h와 지원 입력

아래 명령은 Barman p1의 첫 행동을 고르기 전 OPTIC의 relaxed plan length와 TP-MCTS 점수를 구한다. PDDL 컴파일러에는 NumPy와 NetworkX가 필요하다. OPTIC과 TIL-Relaxed는 Linux의 C++ 컴파일러, CMake 3.x, Flex, Bison, COIN-OR의 CBC·CGL·CLP·OSI 및 수치 라이브러리 개발 파일을 사용해 빌드한다. 빌드 시 스크립트는 고정한 버전의 저자 소스를 가져온다.

```bash
./code/01_tp_mcts/tools/build_tp_mcts_cpp.sh
code/01_tp_mcts/tools/build_optic_reference.sh
python3 -m venv code/01_tp_mcts/build/pddl-python
code/01_tp_mcts/build/pddl-python/bin/python -m pip install -r code/01_tp_mcts/requirements-pddl.txt
code/01_tp_mcts/build/pddl-python/bin/python code/01_tp_mcts/main.py --online --heuristic optic --evaluate-initial \
  --problem benchmark/01_offline/03_barman/instance/p1.pddl \
  --output results/heuristic_check/barman_p1
```

이 문제에서는 `result.json`의 `initial_heuristic`에 `{"raw": 24, "score": 0.04}`가 기록된다. 탐색 중에도 같은 계산을 사용하려면 `--evaluate-initial`을 빼고 실행한다. `--trace-search`는 각 실제 decision 이후 값을, `--native-trace`는 각 시뮬레이션에서 호출한 평가를 기록한다. OPTIC과 TIL-Relaxed는 실행한 행동과 시각을 원래 planner에 재생하므로 decision 시간에 외부 계산도 포함된다.

| `--heuristic` | 준비 및 입력 |
| --- | --- |
| `optic` | 위 스크립트가 빌드한 OPTIC. `--optic-binary`로 다른 경로를 지정할 수 있다. |
| `til_relaxed` | `code/01_tp_mcts/tools/build_til_reference.sh`가 COLIN-TRH와 표준 COLIN을 함께 빌드한다. 기존 실행 파일을 쓸 때는 `--trh-binary`와 `--colin-binary`로 지정한다. |
| `til_relaxed_mod` | 같은 스크립트에서 별도의 replay 수정판을 빌드한다. 실행 이름을 직접 지정해 원본과 비교할 수 있다. [수정 범위와 실행 방법](src/heuristic/README.md#til-relaxed-mod-비교) |
| `temporal_landmark` | Grounded action에서 fact/action landmark와 시간 제약을 추출한다. 이미 실행한 action과 그 시각, 아직 끝나지 않은 action을 반영한 simple temporal problem에서 남은 makespan의 하한을 계산한다. |
| `lpg_time_threats` | Leaf에서 목표까지 추출한 relaxed plan으로 부분 일정을 만든다. 선행 작업을 넣을 때 발생하는 지연이 각 후속 작업의 slack을 넘는지 검사하고, 위협받는 후속 작업 수를 센다. |
| `sapa_maxspan`, `sapa_sumduration`, `sapa_min_slack` | 같은 Sapa RTPG에서 가장 늦은 목표의 도달 시간, 목표를 지지하는 행동의 duration 합, 목표별 최소 slack을 계산한다. Minimum Slack은 유한한 목표 deadline이 필요하다. |

OPTIC과 COLIN-TRH는 각 leaf의 결정론적 PDDL을 받아 평가한다. Cafe의 시작 결과와 그 시각에 시작하는 hold는 한 물리 행동으로 표현한다. 현재 PDDL 변환기는 Tomato의 급수 성공 직후 시작하는 cooldown과 Butler의 기기 가동 직후 시작하는 cycle의 시작 시각을 강제할 수 없어 해당 모델에서 두 외부 planner를 쓰는 설정에 `unsupported_input`을 기록한다. `legacy:`는 예전 실험의 값이 필요한 경우에 선택한다. [논문, MDP 변환 및 수치 대조](../../asset/docs/연구노트/20261209.md)

확률을 1로 둔 MDP와 기존 deterministic 입력을 비교하는 테스트는 같은 상태의 `raw`와 `score`를 각각 검사한다. Barman·Cafe는 같은 물리 행동의 시작 전·직후·종료 직후, Machine Shop·Prob Match Cellar는 기존 offline p1의 초기 상태가 기준이다. 원래 시각이 같은 endpoint들의 순서까지 비교하려면 위 빌드 스크립트로 생성한 OPTIC과 COLIN-TRH를 사용한다. [결정론적 대조 테스트](tests/test_deterministic_leaf_parity.py)
