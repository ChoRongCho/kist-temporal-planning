# 구현 및 실험 이력

현재 실행 방법은 [플래너 안내](../README.md)에 있다.

# TP-MCTS C++ — 저자 원본 기준

저자 원본 `C_MCTS`를 C++로 옮긴다. **확률 상태 전이·확률 결과별 트리 분기·샘플링 PTRPG·순간 행동·start/end·STN·earliest/root-interval/max**를 C++ 프로세스에서 실행한다. Python은 입력 생성·grounding·모델 컴파일과 프로세스 제어를 맡는다. 원본 확률 함수를 매 검색 단계 Python으로 호출하거나 Python 검색기로 대체하지 않는다. 이전 맞춤 UCT는 `--experimental-online`에 남아 있다.

2026-11-11 원본 `Fraction`과 수 연산을 기준으로 다시 이식했다. 직전 수정에 임의로 넣었던 시간 격자·범위 제한·반올림은 제거했다. STN은 임의 정밀도 유리수로, 구간 경계는 원본의 Fraction/float 구분을 보존해 계산한다. [현재 구현·검사](../../../results/tp_mcts_fraction_port_20261111/REPORT.md). 이전의 밀리초 격자 수정은 철회된 구현 기록이며 현재 동작이 아니다.

## 원본과 비교 근거

- 저장소: [taliBerman5/TP_MCTS](https://github.com/taliBerman5/TP_MCTS)
- 고정 커밋: `b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239`
- 직접 받은 원본 코드: `code/reference/01_TP_MCTS_UPSTREAM/` — 101개 파일의 Git blob 해시 검증. Git clone이 아니라 GitHub 연결 도구를 통한 커밋 고정 스냅샷이다. 생성 pickle·실험 로그·논문 PDF는 제외했다.
- [파일별 원본 해시](../upstream_source.json), [원본 대조와 변경 설명](UPSTREAM_ALIGNMENT.md), [차등 검사 결과](../../../results/tp_mcts_alignment_20261110/comparison.json)

런타임의 Python 모델 변환 지원 코드는 원본에서 패키지 namespace만 바꾼 `vendor_model`을 사용한다. 포함된 73개 Python 파일 전체가 GitHub 원본과 namespace를 제외하고 일치하는지도 검사한다. 탐색 자체는 C++ 프로세스에서 수행한다.

처음 구현은 결정적 7개만 지원했고 나머지 18개를 거부해 사용자 요청을 충족하지 못했다. 그 제한을 보완해 원본 25개 입력의 확률 함수와 NASA Rover의 순간 행동을 지원한다. [확률 마이그레이션 설명](MIGRATION.md), [25개 × 세 선택 방식 대조](../../../results/tp_mcts_upstream/audit_3o4566dm/REPORT.md). 이전의 [18개 미지원 감사 결과](../../../results/tp_mcts_upstream/audit_jpn5l43x/REPORT.md)는 수정 전 기록이다.

[C++ 75개 전체 실행과 원본 MDP/STN 재생](../../../results/tp_mcts_upstream/native_replay_734pxgoo/REPORT.md)은 목표 도달 62개·탐색 실패 13개이며, 모든 실행의 선택·확률 결과·시각·목표 상태 검사가 통과했다. 고정 16회 검색의 결과이며 1초 예산 성공률과 구분한다.

확률 함수는 입력 컴파일 시 Boolean 상태 조건별 결과 분포로 변환한다. 원본의 상태 조회·결과 순서·독립 효과 그룹·동시 add/delete 우선순위를 보존한다. NumPy `RandomState`와 CPython `Random`의 서로 다른 MT19937 스트림도 C++에서 구현한다. 원본 입력에 쓰이지 않는 임의의 Python callback 문법 전체를 지원하는 것은 아니다. PO belief 검색, 확률 duration, 다른 baseline인 combination/RTDP는 이 TP-MCTS 마이그레이션의 대상이 아니다.

원본 생성기를 다시 실행해 Python/C++를 비교하려면 다음을 사용한다. 토마토·집사 PDDL이나 확률을 지운 변환본을 입력하지 않는다.

```bash
python3 -B code/tools/compare_tp_mcts_upstream.py

# C++ 전체 실행을 원본의 합법 행동·확률 결과 support·STN으로 재생 검사
python3 -B code/tools/validate_tp_mcts_native.py
```

[비교 Python 도구](../../tools/compare_tp_mcts_upstream.py)의 CLI로 예산·깊이·seed·고정 반복 수를 지정한다. 기본은 25개 × 세 선택 방식의 고정 반복 비교와, 결정당 1초·깊이 30·seed 0의 Python/C++ 실행 비교다. `--parity-only`는 차등 검사만, `--execution-only`는 시간 예산 실행만 수행한다. 논문의 100회 반복·10초 예산 결과는 아직 재현하지 않았다.

## 실행

### 원본 벤치마크의 PDDL 변환본

`code/data/paper/`의 입력은 **`domain.pddl` + `problem.pddl` + `config.json` 세 파일**이다. C++ 실행기도 이 묶음을 지원한다. `--config`를 생략하면 `problem.pddl` 옆의 파일을 자동으로 읽는다.

```bash
TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh python3 -B code/01_tp_mcts/main.py \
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

기존 PDDL 경로는 JSON을 읽지 않아 확률 효과가 누락되었다. 이전의 생성기 직접 비교는 이 파일 입력 경로를 검증한 결과가 아니었다. [PDDL 왕복 변환 검증](../../../results/tp_mcts_pddl_roundtrip_20261111/REPORT.md)은 두 모델을 독립적으로 만들고 상태·확률 분포·검색 값·행동·실행 시각을 대조한다. 같은 seed·고정 반복 수에서도 탐색 실패가 양쪽에 일치할 수 있으며, 성공률 실험과 구분한다.

2026-11-11 검증 결과는 다음과 같다. 결정당 8회, 깊이 20, seed 0으로 비교했다.

| 비교 | 결과 |
|---|---|
| 25개 파일 입력과 원본 모델 | 25/25 일치. 확률 조건·결과 순서 비교 2,560건 통과 |
| [원본 모델/C++ ↔ 파일 입력/C++](../../../results/tp_mcts_pddl_native_roundtrip_20261111/REPORT.md) | 75/75 종료까지 일치, 전이 2,531개. 목표 도달 54개·같은 탐색 실패 21개 |
| [원본 Python ↔ 파일 입력/C++](../../../results/tp_mcts_pddl_roundtrip_20261111/REPORT.md) | 71개 종료까지 일치, 전이 1,915개. 나머지 4개는 원본 Python 비교의 60초 한도 초과 |
| [큰 입력의 Python 추가 비교](../../../results/tp_mcts_pddl_python_prefix_20261111/REPORT.md) | 시간 초과했던 NASA Rover(3)의 세 방식·Machine Shop(4)의 max는 각각 첫 10단계 일치. 전체 종료 검증으로 세지 않음 |

75개는 25개 입력 × root-interval/earliest/max다. CLI에서 Hosting·Prob Conc·Prob Match Cellar를 직접 실행해 원본 Python의 검색 값·행동·시각을 비교하는 회귀 검사도 통과했다. 파일 입력 회귀 7개와 기존 원본 정합성 회귀 7개가 통과했다. 원본 소스·벤치마크 파일·C++ 검색 알고리즘은 수정하지 않았다.

### 현재 네 도메인의 완전관측 확률 YAML

```bash
./run/run_mdp.sh --check-input --instances all
./run/run_mdp.sh --benchmarks tomato_fo --instances p1
./run/run_mdp.sh --benchmarks butler_fo barman_fo cafe_fo --instances p1
```

현재 네 YAML 도메인 입력은 `benchmark/02_mdp/01_tomato`–`04_cafe_fo`의 `domain.yaml`과 `instance/pN.yaml`이다. 대응 PO에서 초기 정보와 관측성만 바꿨으며 확률 전이·duration·목표·작업 규칙은 유지한다. `main.py --yaml-fo`는 이 폴더 내부의 `yaml_grounding.py`·`yaml_compiler.py`·`yaml_runner.py`만 사용한다. 다른 알고리즘 폴더를 import/include/link하지 않는다.

`TPMCTS5`는 기존 참조 코어에 입력 인코딩용 메타데이터를 추가한다. UCT·`Values`·PTRPG·avg/max/rootInterval의 계산식은 변경하지 않는다. 기존 TPMCTS1–4 입력은 기존 동작을 유지한다.

- 유한 수량은 정확한 one-hot fact로 표현한다. 조건·다른 효과·목표가 읽지 않는 `loaded-count` 같은 기록용 수량은 탐색에서 투영하고 독립 재생에서 유지한다. 반복 과정에 임의 상한을 추가하지 않는다.
- 실패 시 시작에서 예약한 자원만 복원한다. 자동 기계 과정·급수 cooldown은 트리 안에서 같은 시각에 시작하는 강제 보조 snap으로 표현한다. 실제 실행에서는 자동 시작을 별도 로봇 선택 없이 처리한다. 10초 버튼이 끝난 뒤 1800초 과정이 시작되는 시각을 보존한다.
- Cafe hold의 성공/실패는 시작에 결정한다. 실패하면 같은 시각에 자원을 반환하고, 성공하면 8초 지지를 유지한다.
- 공개 달력·필수 마감은 고정된 종료를 가진 보조 snap으로 표현한다. STN 의존성에 추가하는 시간 간격은 0이다.
- Barman/Cafe는 작업 마감이 없으므로 STN의 전역 실행 상한도 두지 않는다. 3600초는 PTRPG 평가용 horizon이며 물리 행동을 3600초 이후에 금지하지 않는다.

`yaml_validation.py`는 실제 native 실행의 각 snap을 원래 YAML 조건·효과로 독립 재생한다. 실패 복원·숫자·자동 시작·duration·cooldown·달력·마감·목표를 검사한다. 짧은 prefix 검증을 전체 목표 도달로 보고하지 않는다. 결과는 `results/tp_mcts_mdp/<실행>/summary.json`, 문제별 `result.json`·`trace.jsonl`·`symbols.json`·`input.native`에 둔다.

현재 스크립트의 할인율은 0.95, 선택 방식은 rootInterval, 탐색 soft 예산 1초, 실제 응답 한도 5초다. 탐색 중 모델 시계는 원본처럼 정지한다. POMCP 쪽의 설정과 자동으로 같아지는 것은 아니므로 연구 비교 시 할인율·시계·예산을 함께 기록한다. start/end snap과 POMCP의 start/advance는 결정 횟수의 단위도 다르다.

### 원본 FO: Machine Shop·Probabilistic Match Cellar

`benchmark/02_mdp/05_machine_shop`(p1–p3)과 `benchmark/02_mdp/06_prob_match_cellar`(p1–p5)는 원본 PDDL·config와 미리 변환한 `instance/pN.native.json`을 함께 제공한다. Native 입력에는 원본 config의 확률적 효과가 들어간다.

```bash
./run/run_mdp.sh --benchmarks 05_machine_shop_fo 06_prob_match_cellar_fo --instances all --check-input
./run/run_mdp.sh --benchmarks 06_prob_match_cellar_fo --instances p1
```

공통 진입점 `main.py --fo`는 네 YAML에 기존 변환기를 사용한다. 두 원본 FO는 `paper_fo_runner.py`에서 저장된 native 입력을 C_MCTS에 직접 전달하므로 MDP 실행에는 NumPy가 필요 없다. 원본의 STN 시각 선택, 실행 중 목표 종료 규칙, 확률표를 유지한다. 실행기는 원본 파일의 SHA-256을 확인하고 실행 옵션의 할인율을 native 입력에 반영한다.

PDDL이나 config를 바꾼 뒤에는 원본 변환기의 Python 의존성이 설치된 환경에서 native 입력을 다시 생성한다.

```bash
PYTHONHASHSEED=0 PYTHONPATH=code/01_tp_mcts python3 -m tp_mcts_cpp.export_paper_fo --native-only
```

### 보관본의 결정론적 PDDL 비교

`benchmark/01_offline/01_tomato`·`02_butler_fo`는 이전의 결정론적 FO다. 새 확률 YAML과 같은 입력으로 해석하지 않는다.

```bash
python3 -B code/tools/compare_tp_mcts_fo.py --domains 02_butler_fo --instances p1
python3 code/01_tp_mcts/main.py --online \
  --domain benchmark/01_offline/01_tomato/domain.pddl \
  --problem benchmark/01_offline/01_tomato/instance/p1.pddl
```

이전 `FiniteInput` 경로는 PDDL 끝점 분리를 위해 0.001초를 사용하는 별도 인코딩이다. 새 YAML 경로는 이 간격을 사용하지 않는다. `--native-trace`는 방문한 분기·PTRPG 층·STN·선택·역전파를 기록하며, 계측 비용이 탐색 예산에 포함되므로 고정 반복 검사와 성공률 실험을 구분한다.

## 빌드

이미 정적 바이너리가 있으면 바로 실행한다. C++를 수정하거나 새 체크아웃에서는 다음을 실행한다. APT나 Docker 이미지 재빌드는 필요 없다.

```bash
python3 -m pip install --target asset/cache/tp_mcts_cpp/build-tools \
  -r code/01_tp_mcts/requirements-build.txt
./run/build_tp_mcts_cpp.sh
```

도구는 `asset/cache/tp_mcts_cpp/build-tools`, 결과는 `build/portable/tp_mcts`에 둔다. Zig의 정적 Linux musl 바이너리여서 같은 CPU 아키텍처의 호스트·Docker에서 사용할 수 있다. 실행 중 자동 컴파일·다운로드는 하지 않는다. `TP_MCTS_CPP_BINARY` 지정이 우선이고, 미지정 시 `build/portable/tp_mcts` → `build/online/tp_mcts` → `build/tp_mcts`를 찾는다. 배치는 시작 전에 원본 코어의 `TPMCTS_PROCESS1` 프로토콜을 검사한다.

## 검사와 기록

```bash
# 새로 받은 GitHub 원본과 직접 대조하는 회귀 검사 7개
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p test_upstream_alignment.py -v

# 원본 25개 입력·확률 분기·독립 그룹·두 난수 스트림·확률 트리 검사 6개
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p test_stochastic_migration.py -v

# PDDL/config 왕복 변환·확률표·실제 CLI·원본 계획 대조 7개
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p test_pddl_bundle.py -v

# STN 수치 회귀: 빌드한 환경 안에서 실행
asset/cache/tp_mcts_cpp/build-tools/cmake/data/bin/ctest \
  --test-dir code/01_tp_mcts/build/portable --output-on-failure

# FO 원본 대조 및 바이너리 변경 후 결과 재사용 방지
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p test_fo_comparison_adapter.py -v
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p test_fo_resume.py -v

# 이전 실험 모드의 회귀 검사는 별도임
python3 -B -m unittest discover -s code/01_tp_mcts/tests -p test_online.py -v
```

배치 결과는 `results/tp_mcts_fo/<새 실행폴더>/`에 저장한다. `summary.json`의 전체 결과와 각 인스턴스의 `result.json`, `decisions.jsonl`, `plan.txt`을 확인한다. 선택한 snap·원본 행동 대응표·후보별 방문/가치·현재 물리 상태·시각을 남긴다. 성공은 원본 PDDL로 별도 재생 검사를 통과해야 한다. 이는 자체 검사이며 VAL 인증은 아니다.

2026-11-10의 짧은 연결 검사에서 토마토 p1은 탐색 실패, 집사 p1은 실행시간 한도였다. 새 경로로 실행됐다는 것과 모든 벤치마크를 풀었다는 것은 다르다. 2026-11-09의 토마토 성공 및 다른 실패 기록은 **이전 맞춤 UCT**의 결과다. [오늘 기록](../../../docs/연구노트/20261110.md)에서 설정·범위를 구분한다.

## 소스 대응

| 원본 부분 | C++ 대응 |
|---|---|
| `engines/solvers/mcts.py::C_MCTS` | `src/core/search.cc` |
| `engines/heuristics/trpg.py` | [src/heuristic/ptrpg.cc](../src/heuristic/ptrpg.cc) — 확률 결과 샘플링·반복 적용 포함 |
| `engines/node.py`, `linked_list.py` | `src/core/values.cc` |
| `plans/stn/`, `engines/utils.py` | `src/core/stn.cc` |
| `engines/mdp.py` | `src/core/model.cc` — 조건별 확률 결과·독립 그룹 결합 |
| NumPy `choice`, Python `sample` | `include/random.h` — 별도 MT19937 스트림 |
| 확률 callback 입력 | `tp_mcts_cpp/probability_compiler.py` — 조건별 결과 분포 컴파일 |
| 원본에 바로 없는 숫자·달력 입력 | `tp_mcts_cpp/finite_input.py` |
| 외부 응답 제한·snap 실행·기록 | `tp_mcts_cpp/reference_runner.py` |

이전 `src/online/online_search.cc`, `online_model.cc`, `online_protocol.cc`, `tp_mcts_cpp/online_runner.py`는 `--experimental-online` 전용이다. 기본 FO 실행에서는 해당 탐색·휴리스틱을 호출하지 않는다.

### Offline 결정론화 입력 생성

`tp_mcts_cpp/export_offline_paper.py`는 원본 Machine Shop·Match Cellar의 각 조건별 최대 확률 결과를 고정해 `benchmark/01_offline/05_machine_shop`·`06_prob_match_cellar`를 생성한다. source PDDL/config는 바꾸지 않는다. 이 입력은 OPTIC 인코딩 검사용이며, `02_mdp`의 원본 확률 입력과 구분한다. 조건별 선택·원본 해시·마감은 provenance에 기록한다.

## 잎 노드 휴리스틱 추가

탐색은 [heuristic.cc](../src/heuristic/heuristic.cc)의 `heuristic()`을 호출한다. 기본 평가는 [PTRPG](../src/heuristic/ptrpg.cc)다. 새 평가 함수는 [evaluators.h](../src/heuristic/evaluators.h)의 `EvaluationContext`를 받아 `double`을 반환하도록 선언하고, `src/heuristic/`에 구현한 파일을 `CMakeLists.txt`의 `tp_mcts_core`에 등록한다. 여러 평가를 함께 쓰려면 `heuristic()`에서 같은 상태와 STN을 전달하고 반환값을 조합한다. 확률을 샘플링하는 함수끼리는 난수 생성기를 공유하므로 호출 순서도 실험 설정에 포함한다.

### MDP에서 temporal landmark로 평가하기

`run_mdp.sh`의 `HEURISTIC` 또는 명령행에서 평가 함수를 선택한다. 기본값은 `ptrpg`다. 두 실행의 탐색 횟수를 같게 두려면 다음처럼 실행한다.

```bash
./run/run_mdp.sh --benchmarks 3 --instances p1 --iterations 128 --heuristic ptrpg
./run/run_mdp.sh --benchmarks 3 --instances p1 --iterations 128 --heuristic temporal_landmark
```

`temporal_landmark`는 Karpas 등의 시간 랜드마크 역추론 중 목표 사실, 가능한 달성 이벤트들의 공통 전제조건, 시작과 종료 사이의 최소 소요시간을 구현한다. 잎마다 현재 사실에서 남은 목표를 다시 분석한다. 모든 달성 방법이 요구하는 선행 조건만 거슬러 올라가며, 선후관계가 있는 구간은 시간을 더하고 독립 조건은 가장 늦은 시각을 취한다. 예를 들어 5초 작업 뒤에 3초 작업이 필수이고 별개의 7초 작업도 필요하다면 최초 목표 달성 시각의 하한은 시작 후 8초다. 이미 시작한 행동은 STN에서 가능한 가장 이른 종료 시각을 읽는다. [원 논문](https://groups.csail.mit.edu/mers/publication_uploads/Publications/2015/Karpas_Wang_Williams_Haslum_ICAPS_2015/TemporalLandmarks_ICAPS_2015.pdf)

확률적 효과는 확률이 양수인 모든 결과를 가능한 달성 방법에 포함한다. 현재 구현은 결과별 조건, 성공 확률의 크기, 유지 구간의 충돌, 논문의 전체 추론 규칙을 생략하므로 하한이 느슨할 수 있다. 두 행동의 하한이 같으면 이 평가만으로 둘을 구별할 수 없다. 트리에 전달할 때는 PTRPG에서 사용하던 목표 시각 점수 변환을 적용한다. 마감이 없는 문제에서도 설정한 평가 지평을 넘으면 점수는 0이다. 실제 작업의 마감은 벤치마크에서 정한다. `--native-trace`를 켜면 `native_trace.jsonl`의 `temporal_landmark_end`에서 시각 하한과 변환된 점수를 함께 볼 수 있다.

### MDP에서 OPTIC 방식의 완화 계획 길이로 평가하기

```bash
./run/run_mdp.sh --heuristic optic --benchmarks 1 --instances p1
```

`optic`은 TP-MCTS의 잎에서 시간 완화 계획을 추출한다. 먼저 현재 상태에서 도달 가능한 사실과 그 사실을 처음 성립시킨 행동을 시간 순서로 기록한다. 이미 얻은 사실은 완화 그래프에 남는다. 목표부터 역순으로 필요한 행동과 그 전제조건을 선택하고, 같은 시점의 행동 하나가 여러 목표를 달성하면 한 번 센다. 독립적인 행동은 시간상 겹칠 수 있다. 진행 중인 행동은 STN의 종료 가능 시각부터 종료 효과를 제공하며, 이미 수행한 시작은 다시 세지 않는다. [OPTIC 논문](https://planning.wiki/_citedpapers/optic2012.pdf) · [OPTIC 공개 소스의 extractRP](https://github.com/roveri-marco/optic/blob/770a60c4e0c0914924326329bd250722d1342d3e/src/optic/RPGBuilderEvaluation.cpp#L7417)

평가 기준은 남은 시작·종료·순간 행동의 수 `h`다. OPTIC 원본은 압축 가능한 행동의 종료를 생략할 수 있다. 이 구현은 MDP가 표현하는 각 끝점을 세므로 결정론적 예제를 대조할 때는 OPTIC의 `-k` 옵션을 쓴다. MDP의 목표 판정과 유한 사실로 변환된 입력을 사용한다. OPTIC의 수치 완화, 선호 비용, 동일 시각의 지지 행동 선택까지 재현하는 모드는 아니다.

확률적 효과는 **평가 안에서만** 조건별 최대 확률 결과를 선택한다. 동률이면 입력에서 먼저 나온 결과를 사용한다. 이 선택은 기존 원본 벤치마크의 offline 변환 규칙을 따른다. MCTS의 모의 전이와 환경 실행은 원래 분포에서 샘플링한다. 따라서 완화 그래프에서 도달 불가인 경우에도 실제 MDP에서는 낮은 확률의 결과로 목표를 달성할 수 있다.

MCTS에는 짧은 계획일수록 큰 값이 되도록 `1 / (1 + h)`를 전달하며, 완화 목표가 도달 불가이면 0을 전달한다. 이 변환은 프로젝트의 MCTS 연결 규칙이다. PTRPG와 탐험 상수가 같아도 잎 점수의 크기는 다를 수 있다. `--native-trace`를 켜면 `optic_relaxed_plan_end`의 `length`에서 원래 행동 수(도달 불가는 `null`), `value`에서 변환값을 확인할 수 있다.

### 마감과 영업시간을 반영하는 leaf 평가

`run_mdp.sh --heuristic`에는 `sapa` (`sapa_min_slack`), `lpg` (`lpg_time_threats`), `til` (`til_relaxed`) 중 하나를 지정한다. 결과에는 정식 이름을 기록한다. 세 함수는 같은 상태와 STN에서 남은 작업의 temporal relaxed plan을 추출한다. 각 조건부 전이에서 확률이 가장 큰 결과를 사용한다. 점수는 MCTS가 큰 값을 선호하도록 변환한다.

| 옵션 | 계산하는 값 | MCTS 점수 |
|---|---|---|
| `sapa_min_slack` | 달성할 목표와 선택된 중간 행동에 대해 마감에서 예상 달성 시각을 뺀 최솟값 s (초) | 0.5 + 0.5 × s / (D + abs(s)). D는 모델의 평가 시간 범위(최소 1초) |
| `lpg_time_threats` | 현재 relaxed plan에서 시간 구간을 넘기는 작업 수 n. 같은 작업의 시작과 종료는 한 번 센다. | 1 / (1 + n) |
| `til_relaxed` | 같은 relaxed plan의 window, 선후관계와 현재까지의 실행을 고정했을 때, 앞으로의 행동 duration 상·하한을 조정해야 하는 최소 총량 c (초) | 1 / (1 + c). 고정된 제약끼리 모순이면 0 |

시간 구간은 달력만 변경할 수 있는 fact의 시작·종료 효과에서 읽는다. 각 행동에 대해 준비가 끝난 뒤 처음으로 들어맞는 구간을 고른다. 오전 영업시간이 부족하면 오후 영업시간도 후보가 된다. 모든 구간을 놓쳤으면 위반 시간을 계산한다. 근무 종료와 아직 검사할 개별 목표 마감도 포함한다. 유한한 마감이 없으면 Sapa는 1점을 준다. 위반이 0개이면 LPG도 1점이다. TIL 점수는 외부 마감이 없어도 진행 중 행동과 인과 순서가 요구하는 duration 조정량에 따라 달라진다. relaxed plan을 찾지 못하면 0점이다.

이 구현은 논문의 평가 기준을 TP-MCTS의 leaf에 적용한 변형이다. Sapa의 목표별 min-slack을 선택된 중간 행동의 time window에도 적용한다. LPG-td의 time threat는 leaf에서 추출한 계획에 대해 센다. TIL-relaxed는 같은 계획의 causal supporter들로 시간 제약망을 만들고 고정된 window에서 duration 조정량을 계산한다. Allard 등의 원본은 내부 temporal planner로 계획을 구한 뒤 deordering을 수행한다. 여기서 구한 최소 조정량은 선택된 계획과 구간에 한정된다. [Sapa](https://cdn.aaai.org/ocs/7285/7285-37826-1-PB.pdf) · [LPG-td](https://lpg.unibs.it/lpg/pubblications/ijcai05.pdf) · [TIL-relaxed](https://doi.org/10.1609/icaps.v28i1.13884)

```bash
./run/run_mdp.sh --benchmarks 2 --instances p1 --heuristic sapa_min_slack --native-trace
```

`native_trace.jsonl`의 `deadline_heuristic_end`에서 `relaxed_plan_found`, `min_slack_seconds`, `threatened_tasks`, `duration_change_seconds`, `value`를 확인한다. `min_slack_seconds`가 null이면 유한한 마감 여유가 기록되지 않은 경우다. `duration_change_seconds`는 `til_relaxed`와 `work_til`에서 계산하며, 고정 제약의 충돌로 필요한 조정량이 무한대인 경우에도 null이다.


### p1 실험용 추가 leaf 평가

- `sapa_maxspan`은 nominal temporal graph에서 목표별 가장 빠른 도달 지연의 최댓값을 쓴다. `sapa_sumspan`은 같은 지연의 합을 쓰는 이 프로젝트의 대조군이다.
- `window_work`는 시간 창을 고려해 추출한 계획의 endpoint 수를 센다. `duration_work`는 선택된 durative action의 남은 duration을 합산한다.
- `work_slack`, `work_threats`, `work_til`은 각각 `window_work` 점수에 Sapa, LPG, TIL의 마감 점수를 곱한다. 세 곱의 작업량은 같은 window-aware graph에서 구한다.

```bash
./run/run_mdp.sh --benchmarks all --instances p1 --iterations 512 --heuristic work_til
```

[계산식·비교 결과](../../../docs/연구노트/20261126_temporal_heuristics.md) · [문헌 및 PDF](../../../docs/literature/14_Temporal_Heuristic_Comparisons/README.md)
