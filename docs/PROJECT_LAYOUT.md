# 2026-11-20 프로젝트 경로 정리

현재 실험은 루트 [benchmark](../benchmark/README.md)의 FO 6개·PO 6개와 [run/run_po.sh](../run/run_po.sh)를 사용한다. 과거 연구노트·JSON 실행 기록의 경로와 해시는 수정하지 않고 아래 이동표로 해석한다.

| 이전 | 현재 |
|---|---|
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

현재 두 C++ 구현 `code/01_TP_MCTS_CPP`, `code/09_POMCP_cpp`는 옮기지 않았다. `code/data/paper`, `code/data/baselines`와 과거 `code/results`도 유지한다. 테스트 대상·구현·실행 설정·결과의 위치를 분리했다. `run/`에는 shell script만 둔다.

모델 파일은 복제하지 않고 이동했다. 도메인의 확률·목표·시간창·duration을 변경하는 정리는 하지 않았다. Butler에 공개 category 목록을 선언하고 YAML 입력기가 공개 불변 travel-time을 읽도록 확장했다. 시작 효과로 성립하는 유지조건과 달력에서 바뀌는 전제조건을 잘못 처리하던 실행기/grounder 버그도 별도로 수정했다.

폴더 이동과 환경 연결이 planner의 전체 목표 달성을 보장하는 것은 아니다. 공통 실행기는 원본 POMCP random/tree를 기본으로 쓰고, 각 실패 상태와 계산 예산 초과를 그대로 결과에 기록한다.

## 2026-11-24 단계별 벤치마크

- `benchmark/01_offline/`: 결정론적 FO, OPTIC. 도메인 01–06, 24개 문제.
- `benchmark/02_mdp/`: 완전관측·확률 전이, TP-MCTS online. 도메인 01–06, 24개 문제.
- `benchmark/03_pomdp/`: 부분관측·확률 전이, POMCP online. 도메인 01–06, 24개 문제.

번호는 Tomato·Butler·Barman·Cafe·Machine Shop·Prob Match Cellar 순서다. Offline 두 도메인은 조건별 최대 확률 결과를 고정해 추가했다. 모델 내용은 바꾸지 않고 경로를 이동했다. `reference/`에는 이전 양팔 MDP 두 개만 남긴다. 기존 결과 파일과 해시는 수정하지 않는다.

## run/ 정리

현재 단계에 필요한 shell 5개만 남긴다: `run_optic_fo.sh`, `run_tp_mcts_fo.sh`, `run_po.sh`, `run_tp_mcts_po.sh`, `build_tp_mcts_cpp.sh`. 비교 wrapper 3개·과거 MDP 환경 wrapper·과거 Tomato online wrapper·중복 POMCP wrapper·별도 PO 환경 wrapper를 제거했다. Python 비교·재생 도구는 그대로 두고, PO 재생은 공통 `run_po.sh --replay`로 통합한다.
