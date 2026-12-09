# TP-MCTS C++

완전관측 MDP의 시간 계획을 실행한다. Python이 벤치마크 입력을 C++ 모델로 바꾸고 C++가 시간 제약, 상태 전이, 탐색을 처리한다.

```bash
./run/build_tp_mcts_cpp.sh
./run/run_mdp.sh --benchmarks 4 --instances p1
./run/run_mdp.sh --check-input --instances all
```

`4`는 Cafe다. 실제 실험 입력은 `benchmark/02_mdp`에서 읽으며 출력은 `results/tp_mcts_mdp`에 저장한다. [MDP 입력과 도메인 번호](../../benchmark/02_mdp/README.md)

| 위치 | 역할 |
| --- | --- |
| `main.py`, `tp_mcts_cpp/` | CLI, PDDL·YAML 컴파일, 실행과 검증 |
| `src/core/` | 탐색, STN, 상태 전이와 가치 집계 |
| `src/heuristic/` | PTRPG 등 temporal heuristic |
| `src/online/` | `--experimental-online` 구현 |
| `include/`, `third_party/` | C++ 헤더와 로컬 빌드 의존성 |
| `tests/`, `tools/` | 회귀 테스트와 검증 도구 |

[구현·실험 이력](docs/HISTORY.md) · [이식 기록](docs/MIGRATION.md) · [원본 대조](docs/UPSTREAM_ALIGNMENT.md)

## 여섯 도메인의 휴리스틱 비교

`./run/run_mdp.sh <휴리스틱>`은 Tomato, Butler, Barman, Cafe, Machine Shop, Prob Match Cellar 순서로 각 도메인의 p1을 실행한다. 비교 모드의 기본값은 decision당 탐색 5초, 응답 상한 10초, run당 최대 200 events다. 확률적 MDP 입력이 기본이며 결정론적 입력은 `pddl`로 선택한다. 두 입력 모두 C++ TP-MCTS의 `rootInterval`이 기본이다.

기본 실행, 순차 비교, 병렬 배치 모두 [run_mdp.sh](../../run/run_mdp.sh) 상단의 `HEURISTIC=("ptrpg")`와 `SEED=("0")`을 읽는다. 아래는 수정 예다.

```bash
HEURISTIC=("all")    # MDP에 등록된 17종. 개별 선택은 ("ptrpg" "legacy:optic")
SEED=("1-10")        # 양 끝을 포함한 10개. ("2-10")은 9개, ("1" "2" "3")은 3개
```

`SEED=("random")`은 실행할 때 숫자 하나를 뽑아 선택한 모든 휴리스틱·문제에 공통으로 쓴다. 터미널과 결과 파일에 기록된 숫자를 `SEED=("숫자")`에 넣으면 같은 seed를 다시 쓸 수 있다. 명령행 `--heuristics`, `--seeds`는 상단 설정을 덮어쓴다.

| 명령의 인수 | TP-MCTS가 읽는 입력과 선택하는 휴리스틱 |
| --- | --- |
| `mdp ptrpg` | `02_mdp`의 확률적 효과를 사용하는 원 TP-MCTS 휴리스틱 |
| `mdp all` 또는 `pddl all` | 해당 입력에 등록된 전체 이름을 한 번씩 실행. MDP 17종, PDDL 6종 |
| `mdp legacy` | 과거 실험 13종. PTRPG와 `legacy:`로 표시한 프로젝트 구현 12종 |
| `mdp legacy:optic legacy:work_slack` | 지정한 과거 구현 두 종만 실행 |
| `mdp paper` | MDP 실행기에 등록한 PTRPG 및 Sapa 3종. 현재 여섯 p1은 Sapa의 결정론적 명제 입력 범위를 벗어나므로 Sapa는 `unsupported_input`을 기록 |
| `pddl paper` | `01_offline` PDDL로 PTRPG, OPTIC, TIL-Relaxed, Sapa Max-Span·Sum-Duration·Minimum Slack을 평가. 문제별 지원 범위는 아래에 설명 |
| `pddl optic` 또는 `pddl til_relaxed` | TP-MCTS가 해당 원 구현으로 탐색 중 상태를 평가. 독립 빌드와 Python 환경 설치는 다음 절 참고 |

MDP의 PTRPG는 벤치마크에 명시된 전체 종료 시각을 사용한다. 전체 종료 시각이 없는 Barman·Cafe에서는 원본 점수식이 유한한 값을 제공할 수 없어 `unsupported_input`을 기록한다. Barman의 접시별 서빙 시간 제약은 모델에 그대로 적용된다. 기존 실험에서 사용한 3,600초는 당시 YAML 실행기의 평가 설정이다. [실험 기록](../../docs/연구노트/20261124_MDP_p1_실험보고서.md)

```bash
./run/run_mdp.sh --list
./run/run_mdp.sh ptrpg
./run/run_mdp.sh legacy --seeds 1-10
./run/run_mdp.sh pddl optic --evaluate-initial
./run/run_mdp.sh pddl optic --benchmarks 3 4 --instances p1 p2
```

인수 없이 실행하면 `BENCHMARKS`를, 비교 모드에서는 `COMPARE_BENCHMARKS`를 사용한다. `INSTANCES`와 `MAX_STEPS`는 공통이다. `./run/run_mdp.sh --dry-run`은 상단 설정으로 실행할 조합을 출력한다. `--evaluate-initial`은 PDDL에서 첫 행동을 고르기 전의 값을 계산한다. 그 옵션을 생략하면 실제 action selection을 수행한다. Machine Shop과 Prob Match Cellar의 offline p1은 PDDL 입력기가 아직 지원하지 않는 `within`을 사용한다. 원 논문의 Temporal Landmarks와 LPG-td TimeThreats는 일반 TP-MCTS 탐색에 아직 연결되지 않았다.

순차 비교 결과는 `results/tp_mcts_heuristics/` 아래 새 폴더에 저장한다. `settings.json`은 실행 설정이고, `summary.csv`는 도메인·휴리스틱·seed별 종료 상태, 사유와 `result.json` 경로를 담는다. 초기 평가에는 원래 값과 점수도 기록한다. 모든 행이 `solved` 또는 `heuristic_evaluated`이면 종료 코드 0, 그 외 결과가 포함되면 2다.

MDP seed를 코어별로 병렬 실행할 때는 같은 스크립트에 `batch`를 붙인다. `--selections`를 주면 같은 seed와 입력에서 선택 방식을 바꿔 `selection_comparison.md`를 만든다. 탐색량은 `search_volume.md`에 기록한다.

```bash
./run/run_mdp.sh batch legacy --seeds 1-10
./run/run_mdp.sh batch ptrpg --selections avg rootIntervalConditional
```

## 결정론적 PDDL에서 원 논문의 휴리스틱 값 확인

아래 명령은 Barman p1의 첫 행동을 고르기 전 OPTIC의 relaxed plan length와 TP-MCTS 점수를 구한다. PDDL 컴파일러에는 NumPy와 NetworkX가 필요하다. OPTIC과 TIL-Relaxed는 Linux의 C++ 컴파일러, CMake 3.x, Flex, Bison, COIN-OR의 CBC·CGL·CLP·OSI 및 수치 라이브러리 개발 파일을 사용해 빌드한다. 빌드 시 스크립트는 고정한 버전의 저자 소스를 가져온다.

```bash
./run/build_tp_mcts_cpp.sh
code/01_tp_mcts/tools/build_optic_reference.sh
python3 -m venv code/01_tp_mcts/build/pddl-python
code/01_tp_mcts/build/pddl-python/bin/python -m pip install -r code/01_tp_mcts/requirements-pddl.txt
code/01_tp_mcts/build/pddl-python/bin/python code/01_tp_mcts/main.py --online --heuristic optic --evaluate-initial \
  --problem benchmark/01_offline/03_barman/instance/p1.pddl \
  --output results/heuristic_check/barman_p1
```

이 문제에서는 `result.json`의 `initial_heuristic`에 `{"raw": 24, "score": 0.04}`가 기록된다. 탐색 중에도 같은 계산을 사용하려면 `--evaluate-initial`을 빼고 실행한다. `--trace-search`는 각 실제 결정 이후 값을, `--native-trace`는 각 시뮬레이션에서 호출한 평가를 기록한다. OPTIC과 TIL-Relaxed는 실행한 행동과 시각을 원래 planner에 재생하므로 decision 시간에 외부 계산도 포함된다.

| `--heuristic` | 준비 및 입력 |
| --- | --- |
| `optic` | 위 스크립트가 빌드한 OPTIC. `--optic-binary`로 다른 경로를 지정할 수 있다. |
| `til_relaxed` | `code/01_tp_mcts/tools/build_til_reference.sh`가 COLIN-TRH와 표준 COLIN을 함께 빌드한다. 기존 실행 파일을 쓸 때는 `--trh-binary`와 `--colin-binary`로 지정한다. |
| `sapa_maxspan`, `sapa_sumduration`, `sapa_min_slack` | TP-MCTS에 포함된 명제형 RTPG. 고정 duration, 양의 시작 전제조건, 최종 목표와 deadline을 지원한다. |

위 두 외부 planner는 결정론적 PDDL 입력을 받는다. 확률적 YAML 실험의 `legacy:optic` 및 `legacy:til_relaxed`는 과거 C++ 변형을 선택한다. [원 논문, 수치 대조 및 지원 범위](../../docs/연구노트/20261209.md)
