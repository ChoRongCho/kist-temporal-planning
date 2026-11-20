# TP-MCTS C++ — 저자 원본 기준

저자 원본 `C_MCTS`를 C++로 옮긴다. **확률 상태 전이·확률 결과별 트리 분기·샘플링 PTRPG·순간 행동·start/end·STN·earliest/root-interval/max**를 C++ 프로세스에서 실행한다. Python은 입력 생성·grounding·모델 컴파일과 프로세스 제어를 맡는다. 원본 확률 함수를 매 검색 단계 Python으로 호출하거나 Python 검색기로 대체하지 않는다. 이전 맞춤 UCT는 `--experimental-online`에 남아 있다.

2026-11-11 원본 `Fraction`과 수 연산을 기준으로 다시 이식했다. 직전 수정에 임의로 넣었던 시간 격자·범위 제한·반올림은 제거했다. STN은 임의 정밀도 유리수로, 구간 경계는 원본의 Fraction/float 구분을 보존해 계산한다. [현재 구현·검사](../results/tp_mcts_fraction_port_20261111/REPORT.md). 이전의 밀리초 격자 수정은 철회된 구현 기록이며 현재 동작이 아니다.

## 원본과 비교 근거

- 저장소: [taliBerman5/TP_MCTS](https://github.com/taliBerman5/TP_MCTS)
- 고정 커밋: `b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239`
- 직접 받은 원본 코드: `code/reference/01_TP_MCTS_UPSTREAM/` — 101개 파일의 Git blob 해시 검증. Git clone이 아니라 GitHub 연결 도구를 통한 커밋 고정 스냅샷이다. 생성 pickle·실험 로그·논문 PDF는 제외했다.
- [파일별 원본 해시](upstream_source.json), [원본 대조와 변경 설명](UPSTREAM_ALIGNMENT.md), [차등 검사 결과](../results/tp_mcts_alignment_20261110/comparison.json)

런타임의 Python 모델 변환 지원 코드는 원본에서 패키지 namespace만 바꾼 `vendor_model`을 사용한다. 포함된 73개 Python 파일 전체가 GitHub 원본과 namespace를 제외하고 일치하는지도 검사한다. 탐색 자체는 C++ 프로세스에서 수행한다.

처음 구현은 결정적 7개만 지원했고 나머지 18개를 거부해 사용자 요청을 충족하지 못했다. 그 제한을 보완해 원본 25개 입력의 확률 함수와 NASA Rover의 순간 행동을 지원한다. [확률 마이그레이션 설명](MIGRATION.md), [25개 × 세 선택 방식 대조](../results/tp_mcts_upstream/audit_3o4566dm/REPORT.md). 이전의 [18개 미지원 감사 결과](../results/tp_mcts_upstream/audit_jpn5l43x/REPORT.md)는 수정 전 기록이다.

[C++ 75개 전체 실행과 원본 MDP/STN 재생](../results/tp_mcts_upstream/native_replay_734pxgoo/REPORT.md)은 목표 도달 62개·탐색 실패 13개이며, 모든 실행의 선택·확률 결과·시각·목표 상태 검사가 통과했다. 고정 16회 검색의 결과이며 1초 예산 성공률과 구분한다.

확률 함수는 입력 컴파일 시 Boolean 상태 조건별 결과 분포로 변환한다. 원본의 상태 조회·결과 순서·독립 효과 그룹·동시 add/delete 우선순위를 보존한다. NumPy `RandomState`와 CPython `Random`의 서로 다른 MT19937 스트림도 C++에서 구현한다. 원본 입력에 쓰이지 않는 임의의 Python callback 문법 전체를 지원하는 것은 아니다. PO belief 검색, 확률 duration, 다른 baseline인 combination/RTDP는 이 TP-MCTS 마이그레이션의 대상이 아니다.

원본 생성기를 다시 실행해 Python/C++를 비교하려면 다음을 사용한다. 토마토·집사 PDDL이나 확률을 지운 변환본을 입력하지 않는다.

```bash
./run/compare_tp_mcts_upstream.sh

# C++ 전체 실행을 원본의 합법 행동·확률 결과 support·STN으로 재생 검사
python3 -B code/tools/validate_tp_mcts_native.py
```

[비교 스크립트](../../run/compare_tp_mcts_upstream.sh) 상단의 예산·깊이·seed·고정 반복 수를 수정할 수 있다. 기본은 25개 × 세 선택 방식의 고정 반복 비교와, 결정당 1초·깊이 30·seed 0의 Python/C++ 실행 비교다. `--parity-only`는 차등 검사만, `--execution-only`는 시간 예산 실행만 수행한다. 논문의 100회 반복·10초 예산 결과는 아직 재현하지 않았다.

## 실행

### 원본 벤치마크의 PDDL 변환본

`code/data/paper/`의 입력은 **`domain.pddl` + `problem.pddl` + `config.json` 세 파일**이다. C++ 실행기도 이 묶음을 지원한다. `--config`를 생략하면 `problem.pddl` 옆의 파일을 자동으로 읽는다.

```bash
TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh python3 -B code/01_TP_MCTS_CPP/main.py \
  --problem code/data/paper/16_prob_conc_7/problem.pddl \
  --search-iterations 8 --seed 0

# 원본 Python 생성기와 PDDL/config를 각각 입력해 같은 작업량으로 비교
TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh python3 -B code/tools/verify_tp_mcts_pddl.py

# 같은 C++ 코어에 원본 모델/파일 입력 모델을 각각 넣는 전체 실행 비교
TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh python3 -B code/tools/verify_tp_mcts_pddl.py \
  --oracle native --max-steps 500
```

이 경로는 PDDL의 조건·효과와 JSON의 확률 효과·허용 grounding을 합친다. 원본 생성기를 다시 호출하여 입력 파일을 대신하지 않는다. 이름 대응표로 원본 이름과 행동 순서를 복원하며 NASA Rover의 순간 행동도 보존한다. 마감·깊이·탐색 상수는 파일의 설정을 기본으로 사용하고 CLI로 덮어쓸 수 있다.

목표가 참이면 실행 중인 행동이 있어도 종료하는 원본 규칙과 STN 실행 시각을 사용한다. 사후 retiming은 하지 않는다. `plan.txt`는 시작·종료·순간 행동의 이벤트 기록이며 실패하면 부분 기록이다. 벽시계 `--time-limit`는 결정 사이에서 확인한다. 아래 FO 경로의 `--decision-limit` watchdog과 구분한다.

기존 PDDL 경로는 JSON을 읽지 않아 확률 효과가 누락되었다. 이전의 생성기 직접 비교는 이 파일 입력 경로를 검증한 결과가 아니었다. [PDDL 왕복 변환 검증](../results/tp_mcts_pddl_roundtrip_20261111/REPORT.md)은 두 모델을 독립적으로 만들고 상태·확률 분포·검색 값·행동·실행 시각을 대조한다. 같은 seed·고정 반복 수에서도 탐색 실패가 양쪽에 일치할 수 있으며, 성공률 실험과 구분한다.

2026-11-11 검증 결과는 다음과 같다. 결정당 8회, 깊이 20, seed 0으로 비교했다.

| 비교 | 결과 |
|---|---|
| 25개 파일 입력과 원본 모델 | 25/25 일치. 확률 조건·결과 순서 비교 2,560건 통과 |
| [원본 모델/C++ ↔ 파일 입력/C++](../results/tp_mcts_pddl_native_roundtrip_20261111/REPORT.md) | 75/75 종료까지 일치, 전이 2,531개. 목표 도달 54개·같은 탐색 실패 21개 |
| [원본 Python ↔ 파일 입력/C++](../results/tp_mcts_pddl_roundtrip_20261111/REPORT.md) | 71개 종료까지 일치, 전이 1,915개. 나머지 4개는 원본 Python 비교의 60초 한도 초과 |
| [큰 입력의 Python 추가 비교](../results/tp_mcts_pddl_python_prefix_20261111/REPORT.md) | 시간 초과했던 NASA Rover(3)의 세 방식·Machine Shop(4)의 max는 각각 첫 10단계 일치. 전체 종료 검증으로 세지 않음 |

75개는 25개 입력 × root-interval/earliest/max다. CLI에서 Hosting·Prob Conc·Prob Match Cellar를 직접 실행해 원본 Python의 검색 값·행동·시각을 비교하는 회귀 검사도 통과했다. 파일 입력 회귀 7개와 기존 원본 정합성 회귀 7개가 통과했다. 원본 소스·벤치마크 파일·C++ 검색 알고리즘은 수정하지 않았다.

### 토마토·집사 FO 입력

현재 토마토·집사 FO 입력을 **원본 Python C_MCTS와 C++ 양쪽**에서 비교하는 별도 배치도 제공한다.

```bash
./run/compare_tp_mcts_fo.sh
./run/compare_tp_mcts_fo.sh --domains 02_butler_fo --instances p1
```

이 비교는 원본 `C_MCTS`·MDP·PTRPG를 직접 import하고 공통 FO 수량·TIL 입력을 사용한다. 입력 컴파일의 공통 시간 단위와 검색기의 초 단위를 정확한 분수로 변환한다. 휴리스틱·UCT·backup 규칙은 변경하지 않는다. 같은 1초 예산이라도 구현 속도에 따라 반복 수와 선택은 달라질 수 있다. `--parity-only`는 같은 고정 반복 수로 초기 상태·가치·전이 일치를 별도 검사한다. 결과는 `code/results/tp_mcts_fo_comparison/`에 저장하며, 공통 입력 준비 시간·검색 시간·미완료 이유를 구분한다. 이는 PO 정책 실행 검사가 아니다.

[2026-11-11 FO 비교 결과](../results/tp_mcts_fo_comparison/compare_a9ue430p/REPORT.md)는 수정 전 입력 변환의 기록이다. 2026-11-12에 원본 컴파일러의 전체 구간 mutex가 FO의 필수 행동 겹침을 차단하는 문제를 확인했다. 이 과거 FO 실행 결과를 수정 후 모델의 성능 결과로 사용하지 않는다. 원본 논문 벤치마크에 대한 코어 정합성 검사와 구분한다.

FO 입력은 [fo_temporal_compiler.py](tp_mcts_cpp/fo_temporal_compiler.py)에서 원본의 start/end 분할을 재사용하고, `over all` 조건을 위반하는 시작·종료 효과에만 실행 중인 소유 행동의 guard를 추가한다. 서로 다른 끝점에서 반대 효과가 있다는 이유만으로 전체 실행 구간을 mutex로 만들지 않는다. 따라서 급수 사이클 내부의 버튼 누르기, 조리·세탁·건조 과정 내부의 작업이 허용되며, 진행 중 불변조건을 깨는 효과는 계속 차단된다. 원본 PDDL, C++ 탐색·PTRPG·보상·STN 및 논문 입력의 변환 경로는 수정하지 않는다.

이 입력 수정의 검사는 실제 두 FO 도메인의 완료 플랜을 변환 모델과 원본 PDDL 양쪽에서 재생하고, 양·음 불변조건을 깨는 시작·종료 효과를 거부하는지 확인한다. 재생 플랜은 기존 0.001초 끝점 간격에 맞게 시각을 조정한 feasibility witness이며 MCTS가 찾은 플랜으로 집계하지 않는다. `test_fo_temporal_compiler.py`를 실행한다. 새 결과의 `input_adapter_sha256`은 FO 변환 코드의 해시다. `--resume`은 이 값이 없거나 현재 변환과 다른 과거 Python/C++ 결과를 재사용하지 않는다.

수정 전 집사 p1은 고정 8회 검색의 6결정까지 원본과 일치한 뒤 `STN::upper`에서 응답하지 않았다. 현재는 원본 Fraction 및 NetworkX Bellman–Ford의 판정을 이식하고, 시간 경계를 double로 잘라 버리던 부분을 제거했다. 판정을 우회하는 새 예외·허용 오차는 없다. `--resume`은 FO 입력 어댑터 해시와 C++ 바이너리 SHA-256이 다른 과거 결과를 재사용하지 않는다.

프로젝트 루트 또는 공통 Docker에서 실행한다.

```bash
./run/run_tp_mcts_fo.sh --benchmarks 01_tomato_fo --instances p1
./run/run_tp_mcts_fo.sh --benchmarks 02_butler_fo --instances p1
```

[배치 스크립트](../../run/run_tp_mcts_fo.sh) 상단에서 도메인·인스턴스·한도를 바꾼다. 기본은 두 도메인의 p1–p5 순차 실행, root-interval, 결정당 탐색 1초, 실제 결정 응답 제한 5초, CPU 2개·native 가상 메모리 12GiB, 인스턴스 실행 300초·최대 snap 1000개다. `SEARCH_ITERATIONS=0`은 시간 기반 탐색이고 양수는 고정 반복 차등 비교용이다. 고정 반복은 탐색 soft 시간 대신 반복 수를 사용하지만 외부 5초 watchdog은 유지한다.

직접 호출:

```bash
python3 -B code/01_TP_MCTS_CPP/main.py --online \
  --domain benchmark/reference/01_tomato_fo/domain.pddl \
  --problem benchmark/reference/01_tomato_fo/instance/p1.pddl \
  --selection-type rootInterval --search-time 1 --decision-limit 5

# 입력·유한 수량 변환·원본 컴파일러 연결만 검사
python3 -B code/01_TP_MCTS_CPP/main.py --online \
  --problem benchmark/reference/02_butler_fo/instance/p1.pddl --check-input
```

기존 `run_tomato_online.sh`도 같은 원본 기준 경로를 사용한다. `--selection-type avg`는 원본 earliest, `--selection-type max`는 원본 max 방식이다. `--online` 없이 호출하는 기존 Boolean PDDL 경로도 같은 C++ 코어를 사용하지만, 그 경로의 사후 retiming과 현재 FO 실행기는 구분한다.

## 입력과 실행 의미

### C++의 모든 탐색 분기 기록

`run/run_tp_mcts_fo.sh` 상단의 `NATIVE_TRACE=1` 또는 CLI의 `--native-trace`로 활성화한다. 기본은 비활성이다. `native_trace.jsonl`에 실제 탐색한 모든 분기의 후보 전제조건 실패, STN 탈락과 그래프, UCT 선택, 확률 샘플, 상태 전이, PTRPG 층별 행동 적용·평가, 역전파, 최종 선택과 dispatch를 기록한다. 방문하지 않은 이론적 전체 트리를 열거하는 기능은 아니다. `native_symbols.json`에서 숫자 ID를 PDDL 행동·사실로 대응시킨다. 마지막 실패 결정도 `result.json`의 `failed_decision`에 남는다.

```bash
# 계측의 입출력 비용과 탐색량을 분리하기 위한 고정 반복 진단
./run/run_tp_mcts_fo.sh --benchmarks 01_tomato_fo --instances p1 \
  --native-trace --search-iterations 8

python3 -B code/tools/analyze_tp_mcts_trace.py \
  code/results/tp_mcts_fo/<실행폴더>/01_tomato_fo/p1
```

분석 결과는 해당 인스턴스의 `trace_analysis/analysis.md`, `analysis.json`, `temporal_overruns.jsonl`이다. 기록 입출력도 실제 시간 제한에 포함되므로 같은 1초의 반복 수와 선택이 비계측 실행과 달라질 수 있다. 이 결과를 시간 예산 성공률 실험으로 집계하지 않는다. 로그는 샘플링하지 않아 수 GiB가 될 수 있다. 로그 활성/비활성에서 같은 고정 반복 수의 세 선택 방식·확률 전이·행동·가치·시각이 일치하는지 `test_native_trace.py`로 검사한다. 판정식·보상·휴리스틱을 변경하는 옵션은 아니다.

`finite_input.py`가 공개 PDDL을 읽고 용량·급수 목표로 제한된 정수 수량을 one-hot 명제로 변환한다. 조건·효과·목표·행동 duration은 완화하지 않는다. 어떤 조건·효과식·duration·목표에도 읽히지 않는 `loaded-count` 같은 기록용 숫자는 탐색 상태에서만 투영하며 실제 trace 재생에는 유지한다. PDDL에 없는 가짜 수량 상한을 추가하지 않는다.

원본 컴파일러에는 모든 duration·달력 시각을 정확히 나타내는 공통 단위를 사용한다. 밀리초보다 세밀한 값은 공통 분모를 확대해서 표현하며 거부하거나 반올림하지 않는다. `TPMCTS4` 전송은 원본 STN의 분자/분모·duration 양끝을 보존한다. PTRPG 시간 점수는 계속 초 단위다. 공개 TIL은 시각 0에 시작하고 지정 시각에 끝나는 dummy action으로 초기화한다. 달력 dummy끼리는 실제 활동의 mutex로 취급하지 않고 STN 고정 종료 순서로 처리한다. 달력과 실제 행동 사이의 조건 보호는 유지한다.

PDDL의 끝점 간섭 규칙을 위해 STN 이벤트 사이에 0.001초 간격을 적용한다. 기존 원본 비교 모드의 간격 0과 별도 입력 옵션이다. 모든 실제 행동 종료를 요구하는 idle 명제도 추가한다. 이 세부 입력·실행 어댑터는 원본 알고리즘 자체와 구분한다.

**원본 가정대로 탐색 중 모델 시간은 정지한다.** 실제 결정시간은 측정하고 5초를 넘으면 실패하지만, 계산시간을 모델 시계에 더하지 않는다. 이미 확정한 snap 시각과 duration은 STN에 고정하며 마지막에 플랜을 재배치하지 않는다. 따라서 이전 실험 확장의 계산시간 차감 결과와 같은 실험 조건으로 묶지 않는다.

## 빌드

이미 정적 바이너리가 있으면 바로 실행한다. C++를 수정하거나 새 체크아웃에서는 다음을 실행한다. APT나 Docker 이미지 재빌드는 필요 없다.

```bash
python3 -m pip install --target asset/cache/tp_mcts_cpp/build-tools \
  -r code/01_TP_MCTS_CPP/requirements-build.txt
./run/build_tp_mcts_cpp.sh
```

도구는 `asset/cache/tp_mcts_cpp/build-tools`, 결과는 `build/portable/tp_mcts`에 둔다. Zig의 정적 Linux musl 바이너리여서 같은 CPU 아키텍처의 호스트·Docker에서 사용할 수 있다. 실행 중 자동 컴파일·다운로드는 하지 않는다. `TP_MCTS_CPP_BINARY` 지정이 우선이고, 미지정 시 `build/portable/tp_mcts` → `build/online/tp_mcts` → `build/tp_mcts`를 찾는다. 배치는 시작 전에 원본 코어의 `TPMCTS_PROCESS1` 프로토콜을 검사한다.

## 검사와 기록

```bash
# 새로 받은 GitHub 원본과 직접 대조하는 회귀 검사 7개
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_upstream_alignment.py -v

# 원본 25개 입력·확률 분기·독립 그룹·두 난수 스트림·확률 트리 검사 6개
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_stochastic_migration.py -v

# PDDL/config 왕복 변환·확률표·실제 CLI·원본 계획 대조 7개
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_pddl_bundle.py -v

# STN 수치 회귀: 빌드한 환경 안에서 실행
asset/cache/tp_mcts_cpp/build-tools/cmake/data/bin/ctest \
  --test-dir code/01_TP_MCTS_CPP/build/portable --output-on-failure

# FO 원본 대조 및 바이너리 변경 후 결과 재사용 방지
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_fo_comparison_adapter.py -v
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_fo_resume.py -v

# 이전 실험 모드의 회귀 검사는 별도임
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_online.py -v
```

배치 결과는 `code/results/tp_mcts_fo/<새 실행폴더>/`에 저장한다. `summary.json`의 전체 결과와 각 인스턴스의 `result.json`, `decisions.jsonl`, `plan.txt`을 확인한다. 선택한 snap·원본 행동 대응표·후보별 방문/가치·현재 물리 상태·시각을 남긴다. 성공은 원본 PDDL로 별도 재생 검사를 통과해야 한다. 이는 자체 검사이며 VAL 인증은 아니다.

2026-11-10의 짧은 연결 검사에서 토마토 p1은 탐색 실패, 집사 p1은 실행시간 한도였다. 새 경로로 실행됐다는 것과 모든 벤치마크를 풀었다는 것은 다르다. 2026-11-09의 토마토 성공 및 다른 실패 기록은 **이전 맞춤 UCT**의 결과다. [오늘 기록](../../docs/연구노트/20261110.md)에서 설정·범위를 구분한다.

## 소스 대응

| 원본 부분 | C++ 대응 |
|---|---|
| `engines/solvers/mcts.py::C_MCTS` | `src/search.cc` |
| `engines/heuristics/trpg.py` | `src/heuristic.cc` — 확률 결과 샘플링·반복 적용 포함 |
| `engines/node.py`, `linked_list.py` | `src/values.cc` |
| `plans/stn/`, `engines/utils.py` | `src/stn.cc` |
| `engines/mdp.py` | `src/model.cc` — 조건별 확률 결과·독립 그룹 결합 |
| NumPy `choice`, Python `sample` | `include/random.h` — 별도 MT19937 스트림 |
| 확률 callback 입력 | `tp_mcts_cpp/probability_compiler.py` — 조건별 결과 분포 컴파일 |
| 원본에 바로 없는 숫자·달력 입력 | `tp_mcts_cpp/finite_input.py` |
| 외부 응답 제한·snap 실행·기록 | `tp_mcts_cpp/reference_runner.py` |

이전 `src/online_search.cc`, `online_model.cc`, `online_protocol.cc`, `tp_mcts_cpp/online_runner.py`는 `--experimental-online` 전용이다. 기본 FO 실행에서는 해당 탐색·휴리스틱을 호출하지 않는다.
