# 2026-11-20 프로젝트 경로 정리

현재 실험은 루트 [benchmark](../../../benchmark/README.md)의 FO 6개·PO 6개와 [run/run_pomdp.sh](../../../run/run_pomdp.sh)를 사용한다. 과거 연구노트·JSON 실행 기록의 경로와 해시는 수정하지 않고 아래 이동표로 해석한다.

| 이전 | 현재 |
|---|---|
| docs | asset/docs |
| code/results | results |
| code/data/benchmarks/03_tomato_po | benchmark/03_pomdp/01_tomato |
| code/data/benchmarks/04_butler_po | benchmark/03_pomdp/02_butler |
| code/data/benchmarks/09_barman_po | benchmark/03_pomdp/03_barman |
| code/data/benchmarks/10_cafe_po | benchmark/03_pomdp/04_cafe |
| code/data/benchmarks/01_tomato_fo | benchmark/01_offline/01_tomato |
| code/data/benchmarks/02_butler_fo | benchmark/01_offline/02_butler |
| code/data/benchmarks/05_barman_fo | benchmark/01_offline/03_barman |
| code/data/benchmarks/06_cafe_fo | benchmark/01_offline/04_cafe |
| code/data/benchmarks/07_barman_mdp | benchmark/reference/07_barman_mdp |
| code/data/benchmarks/08_cafe_mdp | benchmark/reference/08_cafe_mdp |
| code/data/benchmarks/fixtures | benchmark/fixtures |
| code/00_changmin, code/01_TP_MCTS, code/01_TP_MCTS_UPSTREAM | code/reference/ 아래 같은 이름 |
| code/02_HOPS ~ code/08_TraCE | code/reference/ 아래 같은 이름 |
| code/09_POMCP | code/reference/09_POMCP |
| code/COMMON_INPUT_STATUS.md, TEST_RESULTS.md, verification.json, upstream_source_status.json | code/reference/reports/ |
| code/review | code/reference/review |
| code/이것저것 | code/reference/notes |
| code/compare_baselines.py | code/tools/compare_baselines.py |
| code/benchmark_domains.py | code/tools/benchmark_domains.py |
| code/render_benchmark_report.py | code/tools/render_benchmark_report.py |

현재 두 C++ 구현 `code/01_TP_MCTS_CPP`, `code/09_POMCP_cpp`는 옮기지 않았다. `code/data/paper`, `code/data/baselines`는 기존 위치에 있다. 실행 결과는 프로젝트 루트의 `results/`에 모은다. 테스트 대상·구현·실행 설정·결과의 위치를 분리했다. `run/`에는 shell script만 둔다.

모델 파일은 복제하지 않고 이동했다. 도메인의 확률·목표·시간창·duration을 변경하는 정리는 하지 않았다. Butler에 공개 category 목록을 선언하고 YAML 입력기가 공개 불변 travel-time을 읽도록 확장했다. 시작 효과로 성립하는 유지조건과 달력에서 바뀌는 전제조건을 잘못 처리하던 실행기/grounder 버그도 별도로 수정했다.

폴더 이동과 환경 연결이 planner의 전체 목표 달성을 보장하는 것은 아니다. 공통 실행기는 원본 POMCP random/tree를 기본으로 쓰고, 각 실패 상태와 계산 예산 초과를 그대로 결과에 기록한다.

## 2026-11-24 단계별 벤치마크

- `benchmark/01_offline/`: 결정론적 FO, OPTIC. 도메인 01–06, 24개 문제.
- `benchmark/02_mdp/`: 완전관측·확률 전이, TP-MCTS online. 도메인 01–06, 24개 문제.
- `benchmark/03_pomdp/`: 부분관측·확률 전이, POMCP online. 도메인 01–06, 24개 문제.

번호는 Tomato·Butler·Barman·Cafe·Machine Shop·Prob Match Cellar 순서다. Offline 두 도메인은 조건별 최대 확률 결과를 고정해 추가했다. 모델 내용은 바꾸지 않고 경로를 이동했다. `reference/`에는 이전 양팔 MDP 두 개만 남긴다. 기존 결과 파일과 해시는 수정하지 않는다.

## run/ 정리

`run/`에는 Offline, MDP, POMDP 실행 스크립트와 60개 MDP 상황을 비교하는 `run_debug_60.sh`가 있다. PO 재생에는 `run_pomdp.sh --replay`를 사용한다. TP-MCTS 빌드 스크립트는 [플래너의 tools 폴더](../../../code/01_tp_mcts/tools/build/build_tp_mcts_cpp.sh)에 둔다.

실험 실행 스크립트는 도메인, 휴리스틱, seed와 같이 사용자가 바꾸는 기본값을 파일 상단의 `여기만 수정` 블록에 둔다. 명령행으로 지정한 값이 상단 기본값보다 우선한다.

## 2026-11-25 실행 스크립트 이름

기본 실행 스크립트 이름을 벤치마크의 세 단계와 맞췄다. 각 파일의 상단 설정, 전달 인자와 실행 대상은 유지한다.

| 이전 이름 | 현재 이름 | 실행 대상 |
|---|---|---|
| `run/run_optic_fo.sh` | `run/run_offline.sh` | OPTIC, `01_offline` |
| `run/run_tp_mcts_fo.sh` | `run/run_mdp.sh` | TP-MCTS, `02_mdp` |
| `run/run_po.sh` | `run/run_pomdp.sh` | POMCP, `03_pomdp` |

과거 연구노트·실험 기록의 이전 이름은 이 표로 해석한다. 이전의 `run/build_tp_mcts_cpp.sh`는 `code/01_tp_mcts/tools/build/build_tp_mcts_cpp.sh`로 이동했다.

## 2026-12-03 C++ 플래너 폴더

| 이전 | 현재 |
| --- | --- |
| `code/01_TP_MCTS_CPP/` | [`code/01_tp_mcts/`](../../../code/01_tp_mcts/README.md) |
| `code/09_POMCP_cpp/` | [`code/02_pomcp/`](../../../code/02_pomcp/README.md) |
| `code/benchmark_catalog.py` | [`code/tools/benchmark_catalog.py`](../../../code/tools/benchmark_catalog.py) |
| 이전 MDP Cafe 모델 | [`benchmark/reference/cafe_stir_mdp/`](../../../benchmark/reference/cafe_stir_mdp/domain.yaml) |

각 플래너의 README에서 실행 명령과 소스 위치를 찾을 수 있다. 구현 내부의 이전 비교 결과와 이식 기록은 각 플래너의 `docs/`에 있다. 기존 연구노트와 실행 기록에 적힌 경로는 당시 위치다.

## 2026-12-09 실행 스크립트

| 이전 스크립트 | 현재 명령 |
| --- | --- |
| `run_tp_mcts_heuristics.sh` | `./run/run_mdp.sh mdp <휴리스틱>` 또는 `./run/run_mdp.sh pddl <휴리스틱>` |
| `run_mdp_steps200.sh` | `./run/run_mdp.sh batch ptrpg --seeds 1-10` |
| `run_mdp_selection.sh` | `./run/run_mdp.sh batch ptrpg --seeds 1-10 --selections avg rootIntervalConditional` |
| `run_pomdp_batch.sh` | `./run/run_pomdp.sh batch` |
| `run_tp_mcts_po.sh` | `./run/run_pomdp.sh ptrpg-stn` |
