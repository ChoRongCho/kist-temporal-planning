# KIST Temporal Planning

부분관측 환경에서 durative·concurrent action과 시간 제약을 다루는 온라인 계획 연구 프로젝트다. 현재 실험은 네 PO 벤치마크와 C++ POMCP를 기준으로 한다.

## 지금 사용할 위치

| 무엇을 찾는가 | 위치 |
|---|---|
| 네 PO 도메인·문제 | [benchmark/](benchmark/README.md) |
| 공통 PO 실행 설정 | [run/run_po.sh](run/run_po.sh) — 상단 변수 수정 |
| POMCP C++·시간 환경 | [code/09_POMCP_cpp/](code/09_POMCP_cpp/README.md) |
| TP-MCTS C++ | [code/01_TP_MCTS_CPP/](code/01_TP_MCTS_CPP/README.md) |
| 코드 역할 안내 | [code/README.md](code/README.md) |
| 연구 기록 | [docs/연구노트/](docs/연구노트/) |
| 이전 비교 구현·원본 | [code/reference/](code/reference/README.md) |

## PO 실험

프로젝트 루트에서 실행한다. Docker 환경은 `./run_docker.sh`로 들어간다.

```bash
# 네 도메인의 전체 16개 입력 확인
./run/run_po.sh --check-input --instances all

# 상단 BENCHMARKS·INSTANCES로 선택한 문제들을 순서대로 실행
./run/run_po.sh

# 하나만 선택
./run/run_po.sh butler_po p1
./run/run_po.sh cafe_po all
```

실행 설정은 `run/run_po.sh` 상단에 모았다. 공통 기준은 원본 POMCP의 `random` rollout / `tree` belief 갱신이다. 기본 512 simulations, depth 40, particles 1024, 결정 5초·문제당 300초, CPU 2개·가상 메모리 12GiB다. 입력 검사·환경 재생·탐색 성공은 구분해서 기록한다. 계산 중 모델 시간은 정지한다.

결과는 `code/results/po/<실행폴더>/`에 모인다. `summary.md`·`summary.json`에서 도메인별 결과를 확인하고, 각 도메인/문제 폴더의 `console.log`·`trace.jsonl`·`result.json`에서 상세 원인을 확인한다. 실패나 시간 초과를 자동으로 성공 처리하지 않는다.

행동별 진행 로그는 터미널에 실시간으로 표시한다. `Ctrl+C`로 중단하면 부분 진행을 `interrupted`로 저장하고 뒤의 문제는 실행하지 않는다.

Tomato에만 있는 규칙 rollout·reachable 필터는 별도 확장 실험이다.

```bash
./run/run_po.sh tomato_po p1 --rollout tomato --belief-update reachable
```

Butler·Barman·Cafe는 같은 C++ 환경과 POMCP에 연결돼 있다. 실행 연결과 전체 목표 달성률 검증은 다르다. 특히 Butler·Barman·Cafe의 현재 목표 보너스·시간 비용은 별도로 정의하지 않았다. 보상·조건을 성능에 맞춰 자동 변경하지 않는다.

## 폴더 구조

```text
benchmark/                 # 현재 PO 4개, reference FO/MDP, 테스트 fixture
code/
  09_POMCP_cpp/             # 현재 PO 실행 환경과 POMCP
  01_TP_MCTS_CPP/           # TP-MCTS 이식 구현
  tools/                   # 배치 실행·검증·분석 Python
  tests/                   # 공통 회귀 검사
  reference/               # 이전 비교 구현·원본·리뷰·검증 이력
  data/                    # 논문 원본 입력과 이전 baseline 공통 입력
  results/                 # 실행 결과; Git 제외
run/                       # shell script만 배치
planners/                  # OPTIC 실행 파일
docs/                      # 연구노트·가이드·문헌
```

FO·완전관측 확률 모델은 [benchmark/reference/](benchmark/reference/README.md)에 보존했다. OPTIC은 `./run/run_optic_fo.sh 05_barman_fo all`, 환경 재생은 `run/run_po_env.sh`·`run/run_mdp_env.sh`를 사용한다. [PO 입력·관측·실행 계약](benchmark/README.md)을 따른다.

[이전 경로 → 현재 경로 이동표](docs/PROJECT_LAYOUT.md). 과거 연구노트·실험 JSON은 당시 경로를 보존한다.

## 개발·검증

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s code/09_POMCP_cpp/tests -v
python3 -m unittest discover -s code/tests -v
```

Native 바이너리는 실행 시 자동 다운로드·빌드하지 않는다. 시스템 CMake/C++ 또는 저장소의 Zig toolchain 설정으로 빌드한다. [POMCP 빌드 안내](code/09_POMCP_cpp/README.md)와 [Docker 레시피](docs/DOCKER_RECIPE.md)를 확인한다. 기존 이미지가 있으면 코드·벤치마크 경로 변경만으로 Docker 재빌드할 필요는 없다.
