# 2026-11-20 프로젝트 경로 정리

현재 실험은 루트 [benchmark](../benchmark/README.md)의 PO 네 개와 [run/run_po.sh](../run/run_po.sh)를 사용한다. 과거 연구노트·JSON 실행 기록의 경로와 해시는 수정하지 않고 아래 이동표로 해석한다.

| 이전 | 현재 |
|---|---|
| code/data/benchmarks/03_tomato_po | benchmark/tomato_po |
| code/data/benchmarks/04_butler_po | benchmark/butler_po |
| code/data/benchmarks/09_barman_po | benchmark/barman_po |
| code/data/benchmarks/10_cafe_po | benchmark/cafe_po |
| code/data/benchmarks/01_tomato_fo | benchmark/reference/01_tomato_fo |
| code/data/benchmarks/02_butler_fo | benchmark/reference/02_butler_fo |
| code/data/benchmarks/05_barman_fo | benchmark/reference/05_barman_fo |
| code/data/benchmarks/06_cafe_fo | benchmark/reference/06_cafe_fo |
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
