# KIST Temporal Planning

부분관측 환경에서 durative·concurrent action과 시간 제약을 다루는 온라인 계획 연구 프로젝트다. 01_offline에서 인코딩 무결성, 02_mdp에서 TP-MCTS 실행을 확인한 뒤 03_pomdp에서 연구 방법을 발전시킨다. 각 단계는 여섯 도메인·24개 문제다.

## 지금 사용할 위치

| 무엇을 찾는가 | 위치 |
|---|---|
| offline·mdp·pomdp 벤치마크 | [benchmark/](benchmark/README.md) |
| Offline 실행 설정 | [run/run_offline.sh](run/run_offline.sh) — OPTIC |
| MDP 실행 설정 | [run/run_mdp.sh](run/run_mdp.sh) — TP-MCTS |
| 공통 PO 실행 설정 | [run/run_pomdp.sh](run/run_pomdp.sh) — 상단 변수 수정 |
| POMCP C++·시간 환경 | [code/09_POMCP_cpp/](code/09_POMCP_cpp/README.md) |
| TP-MCTS C++ | [code/01_TP_MCTS_CPP/](code/01_TP_MCTS_CPP/README.md) |
| 코드 역할 안내 | [code/README.md](code/README.md) |
| 연구 기록 | [docs/연구노트/](docs/연구노트/) |
| 이전 비교 구현·원본 | [code/reference/](code/reference/README.md) |

## PO 실험

프로젝트 루트에서 실행한다. Docker 환경은 `./run_docker.sh`로 들어간다.

```bash
# 여섯 도메인의 전체 24개 입력 확인
./run/run_pomdp.sh --check-input --instances all

# 상단 BENCHMARKS·INSTANCES로 선택한 문제들을 순서대로 실행
./run/run_pomdp.sh

# 하나만 선택
./run/run_pomdp.sh butler_po p1
./run/run_pomdp.sh cafe_po all
```

실행 설정은 `run/run_pomdp.sh` 상단에 모았다. 공통 기준은 원본 POMCP의 `random` rollout / `tree` belief 갱신이다. 기본 512 simulations, depth 40, particles 1024, 결정 5초·문제당 300초, CPU 2개·가상 메모리 12GiB다. 입력 검사·환경 재생·탐색 성공은 구분해서 기록한다. 계산 중 모델 시간은 정지한다.

결과는 `results/po/<실행폴더>/`에 모인다. `summary.md`·`summary.json`에서 도메인별 결과를 확인하고, 각 도메인/문제 폴더의 `console.log`·`trace.jsonl`·`result.json`에서 상세 원인을 확인한다. 실패나 시간 초과를 자동으로 성공 처리하지 않는다.

행동별 진행 로그는 터미널에 실시간으로 표시한다. `Ctrl+C`로 중단하면 부분 진행을 `interrupted`로 저장하고 뒤의 문제는 실행하지 않는다.

Tomato에만 있는 규칙 rollout·reachable 필터는 별도 확장 실험이다.

```bash
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable
```

Butler·Barman·Cafe는 같은 C++ 환경과 POMCP에 연결돼 있다. 실행 연결과 전체 목표 달성률 검증은 다르다. 특히 Butler·Barman·Cafe의 현재 목표 보너스·시간 비용은 별도로 정의하지 않았다. 보상·조건을 성능에 맞춰 자동 변경하지 않는다.

## 폴더 구조

```text
benchmark/                 # offline / mdp / pomdp 단계, reference 보관 자료, 테스트 fixture
code/
  09_POMCP_cpp/             # 현재 PO 실행 환경과 POMCP
  01_TP_MCTS_CPP/           # TP-MCTS 이식 구현
  tools/                   # 배치 실행·검증·분석 Python
  tests/                   # 공통 회귀 검사
  reference/               # 이전 비교 구현·원본·리뷰·검증 이력
  data/                    # 논문 원본 입력과 이전 baseline 공통 입력
results/                   # 실행 결과 (Git 제외)
run/                       # shell script만 배치
planners/                  # OPTIC 실행 파일
docs/                      # 연구노트·가이드·문헌
```

결정론적 계획 입력은 [01_offline/](benchmark/01_offline/README.md), 완전관측 확률 모델은 [02_mdp/](benchmark/02_mdp/README.md), 부분관측 모델은 [03_pomdp/](benchmark/03_pomdp/README.md)에 있다. OPTIC은 `./run/run_offline.sh 05_barman_fo all`, POMDP 환경 재생은 `./run/run_pomdp.sh <도메인> <문제> --replay <commands.json>`을 사용한다. [PO 입력·관측·실행 계약](benchmark/README.md)을 따른다.

[이전 경로 → 현재 경로 이동표](docs/PROJECT_LAYOUT.md). 과거 연구노트·실험 JSON은 당시 경로를 보존한다.

## 개발·검증

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s code/09_POMCP_cpp/tests -v
python3 -m unittest discover -s code/tests -v
```

Native 바이너리는 실행 시 자동 다운로드·빌드하지 않는다. 시스템 CMake/C++ 또는 저장소의 Zig toolchain 설정으로 빌드한다. [POMCP 빌드 안내](code/09_POMCP_cpp/README.md)와 [Docker 레시피](docs/DOCKER_RECIPE.md)를 확인한다. 기존 이미지가 있으면 코드·벤치마크 경로 변경만으로 Docker 재빌드할 필요는 없다.

## run/에 남긴 실행 스크립트

| 스크립트 | 용도 |
|---|---|
| `run_offline.sh` | 01_offline: OPTIC으로 결정론적 계획 확인 |
| `run_mdp.sh` | 02_mdp: 완전관측 확률 입력을 TP-MCTS로 실행 |
| `run_pomdp.sh` | 03_pomdp: 공통 POMCP 실행·입력 검사·환경 재생 |
| `run_tp_mcts_po.sh` | 03_pomdp: 현재 Tomato PTRPG/STN 연구 실험 |
| `build_tp_mcts_cpp.sh` | TP-MCTS native 실행기 빌드 |

설정은 각 스크립트 상단에서 수정한다. 원본 비교는 필요할 때 `code/tools/compare_tp_mcts_upstream.py`, `compare_tp_mcts_fo.py`, `compare_pomcp_cpp.py`를 직접 실행한다. 중복·과거 환경 전용 shell은 제거했다.

OPTIC의 `BENCHMARK="01_offline"`은 모든 offline 도메인을 선택한다. `INSTANCES=("p3")`은 도메인별 p3, `("all")`은 전체 24개 문제다. `./run/run_offline.sh 01_offline all`로도 지정할 수 있다. 단계 실행의 로그와 계획은 도메인별로 분리하고 전체 `summary.json`에 결과를 모은다.
