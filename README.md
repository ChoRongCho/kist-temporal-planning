# KIST Temporal Planning

부분관측 환경에서 durative·concurrent action과 시간 제약을 다루는 온라인 계획 연구 프로젝트다. 01_offline에서 인코딩 무결성, 02_mdp에서 TP-MCTS 실행을 확인한 뒤 03_pomdp에서 연구 방법을 발전시킨다. 각 단계는 여섯 도메인·24개 문제다.

## 지금 사용할 위치

| 무엇을 찾는가 | 위치 |
|---|---|
| offline·mdp·pomdp 벤치마크 | [benchmark/](benchmark/README.md) |
| Offline 실행 설정 | [run/run_offline.sh](run/run_offline.sh) — OPTIC |
| MDP 실행·여섯 도메인의 휴리스틱 비교 | [run/run_mdp.sh](run/run_mdp.sh) — TP-MCTS |
| 공통 PO 실행 설정 | [run/run_pomdp.sh](run/run_pomdp.sh) — 상단 변수 수정 |
| TP-MCTS C++ | [code/01_tp_mcts/](code/01_tp_mcts/README.md) |
| POMCP C++·시간 환경 | [code/02_pomcp/](code/02_pomcp/README.md) |
| 코드 역할 안내 | [code/README.md](code/README.md) |
| 연구 문서 | [안내](asset/docs/README.md) · [논문 모음](asset/docs/02_literature/README.md) · [연구노트와 보고서](asset/docs/04_연구노트/README.md) |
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
  01_tp_mcts/              # TP-MCTS 이식 구현
  02_pomcp/                # 현재 PO 실행 환경과 POMCP
  tools/                   # 배치 실행·검증·분석 Python
  tests/                   # 공통 회귀 검사
  reference/               # 이전 비교 구현·원본·리뷰·검증 이력
  data/                    # 논문 원본 입력과 이전 baseline 공통 입력
results/                   # 실행 결과 (Git 제외)
run/                       # shell script만 배치
planners/                  # OPTIC 실행 파일
asset/
  docs/                    # 연구노트·가이드·문헌
```

결정론적 계획 입력은 [01_offline/](benchmark/01_offline/README.md), 완전관측 확률 모델은 [02_mdp/](benchmark/02_mdp/README.md), 부분관측 모델은 [03_pomdp/](benchmark/03_pomdp/README.md)에 있다. OPTIC은 `./run/run_offline.sh 3 all`, POMDP 환경 재생은 `./run/run_pomdp.sh <도메인> <문제> --replay <commands.json>`을 사용한다. [PO 입력·관측·실행 계약](benchmark/README.md)을 따른다.

[이전 경로 → 현재 경로 이동표](asset/docs/01_guideline/PROJECT_LAYOUT.md). 과거 연구노트·실험 JSON은 당시 경로를 보존한다.

## 개발·검증

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s code/02_pomcp/tests -v
python3 -m unittest discover -s code/tests -v
```

Native 바이너리는 실행 시 자동 다운로드·빌드하지 않는다. 시스템 CMake/C++ 또는 저장소의 Zig toolchain 설정으로 빌드한다. [POMCP 빌드 안내](code/02_pomcp/README.md)와 [Docker 레시피](asset/docs/01_guideline/DOCKER_RECIPE.md)를 확인한다. 기존 이미지가 있으면 코드·벤치마크 경로 변경만으로 Docker 재빌드할 필요는 없다.

## 실행 스크립트

| 스크립트 | 용도 |
|---|---|
| [run_offline.sh](run/run_offline.sh) | OPTIC으로 결정론적 계획 확인 |
| [run_mdp.sh](run/run_mdp.sh) | TP-MCTS 실행, 도메인·instance·seed별 병렬 실행과 휴리스틱·action selection 비교 |
| [run_pomdp.sh](run/run_pomdp.sh) | POMCP 실행, 입력 검사·재생, seed 병렬 실행, Tomato PTRPG/STN 실험 |
| [run_debug_60.sh](run/run_debug_60.sh) | 60개 MDP 상황에서 휴리스틱별 TP-MCTS decision 비교 |

기본 실행 스크립트의 설정은 각 파일 상단에 있다. 아래 명령으로 여섯 도메인의 p1에서 실행하거나 디버거에서 특정 상황을 비교할 수 있다.

```bash
./run/run_mdp.sh --list
./run/run_mdp.sh ptrpg                      # 확률적 MDP 6개, PTRPG
./run/run_mdp.sh legacy                     # 같은 MDP 6개, 과거 비교 13종
./run/run_mdp.sh pddl optic                 # 결정론적 PDDL, OPTIC의 h를 사용하는 TP-MCTS
./run/run_mdp.sh batch all --seeds 1-10     # 휴리스틱 13종 × 도메인 6개(p1) × seed 10개
./run/run_mdp.sh batch ptrpg --seeds 1-10 --selections avg rootIntervalConditional
./run/run_debug_60.sh --benchmarks 1 --cases 1 9 --heuristics ptrpg legacy:optic
./run/run_pomdp.sh batch                    # POMDP seed 병렬 실행
./run/run_pomdp.sh ptrpg-stn                # Tomato PO 순차 PTRPG/STN
```

MDP 스크립트 상단에서 `HEURISTIC=("all")`과 `SEED=("2-10")`을 지정하면 선택한 도메인마다 전체 휴리스틱을 seed 2부터 10까지 실행한다. `SEED=("random")`은 공통 seed 하나를 추첨한다. 설정한 조합은 `./run/run_mdp.sh --dry-run`으로 확인할 수 있다. [TP-MCTS 실행 안내](code/01_tp_mcts/README.md#여섯-도메인의-휴리스틱-비교)

OPTIC은 `./run/run_offline.sh all p3`으로 여섯 도메인의 p3을, `./run/run_offline.sh all all`로 각 도메인에 있는 모든 문제를 실행한다. 로그와 계획은 도메인별로 저장하고 전체 결과는 `summary.json`에 모은다.
