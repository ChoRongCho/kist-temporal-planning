# TP-MCTS C++ 실행기와 FO 온라인 확장

이 폴더는 자체 Python 입력 처리와 미리 빌드한 C++ 프로세스를 사용한다. `01_TP_MCTS`를 import하지 않는다. 원본 변환기 지원 코드는 `tp_mcts_cpp.vendor_model` namespace에 보존했으며 출처는 [provenance.json](tp_mcts_cpp/vendor_model/provenance.json)에 있다.

## 두 실행 모드

| 모드 | 지원 범위 | 실행 의미 |
|---|---|---|
| 기존 기본 모드 | 결정적 Boolean temporal PDDL, 양의 정수 duration | 보존된 TP-MCTS/STN/TRPG 경로. 마지막에 전체 일정 retiming·검증 |
| `--online` | `01_tomato_fo`·`02_butler_fo` p1–p5 입력, 완전관측·고정 duration·돌발 이벤트 없음 | C++ 숫자 상태·고정 종료 event queue, 현재 상태에서 다음 행동/대기 선택·실행. 사후 retiming 없음. 입력 지원과 탐색 성공은 구분 |

**온라인 모드는 새 연구용 확장이다.** UCT, 할인된 진행도 보상과 결정적 rollout을 사용한다. 토마토는 공개 과실 상태·단일 바구니·여러 상자·급수·벌통의 진행도를 사용한다. 집사는 아침·보충 장보기·냄비 재사용·빨래·주방 이외 청소·저녁·마지막 설거지/주방 청소 순의 공개 milestone agenda와 relaxed-distance를 휴리스틱으로 사용한다. 이 순서는 추가한 도메인 지식이며 일반 TP-MCTS의 성능이라고 주장하지 않는다. 미리 만든 행동열이나 OPTIC 계획을 읽지 않으며, 행동의 실제 시간·조건·효과와 최종 성공은 원본 PDDL로 검사한다. 기존 Boolean/STN 기본 모드와 구분해서 비교해야 한다.

## 두 FO 도메인 온라인 실행

프로젝트 루트에서 실행한다. 빌드된 온라인 바이너리가 있으면 Python 표준 라이브러리만으로 동작한다.

```bash
./run/run_tp_mcts_fo.sh
# 집사 p1만 확인
./run/run_tp_mcts_fo.sh --benchmarks 02_butler_fo --instances p1
```

[스크립트](../../run/run_tp_mcts_fo.sh) 상단에서 도메인·인스턴스·탐색량·자원 제한을 바꾼다. 기본값은 두 도메인의 p1–p5, 탐색 soft budget 0.5초·최대 16회, 깊이 40, 전체 결정 응답 제한 5초, CPU affinity 2개·native 가상 주소 공간 12GiB, 에피소드 계산시간 60초다. 인스턴스는 순서대로 실행한다. 최대 반복 수와 soft 시간 제한을 모두 적용한다. 기존 `run_tomato_online.sh`도 같은 `01_tomato_fo`를 읽는 편의 실행기로 유지한다.

직접 호출하거나 입력만 확인할 수도 있다.

```bash
python3 code/01_TP_MCTS_CPP/main.py --online \
  --domain code/data/benchmarks/01_tomato_fo/domain.pddl \
  --problem code/data/benchmarks/01_tomato_fo/instance/p1.pddl \
  --search-time 0.5 --search-iterations 16 --decision-limit 5

python3 code/01_TP_MCTS_CPP/main.py --online \
  --problem code/data/benchmarks/01_tomato_fo/instance/p1.pddl --check-input
```

단순 입력 검사는 온라인 성공을 뜻하지 않는다. OPTIC과 같은 FO 입력을 읽으므로 모든 과실 상태와 집 안의 상태를 공개한다. PO·센서·belief·외생 목표·확률 duration은 아직 추가하지 않았다.

## C++ 빌드

호스트와 Docker에서 함께 사용할 때는 **정적 musl 빌드**를 사용한다. 호스트의 최신 glibc로 빌드한 실행 파일은 Debian bookworm 기반 컨테이너에서 `GLIBC_2.38 not found`로 종료될 수 있다. 아래 빌드는 Zig·CMake·Ninja wheel을 사용하며 APT가 필요 없다. 이미 `build/portable/tp_mcts`가 있으면 패키지 설치나 재빌드 없이 실행한다.

```bash
# 빌드 도구가 없을 때 한 번만 설치. 프로젝트 Docker 안에서도 실행 가능
python3 -m pip install --target asset/cache/tp_mcts_cpp/build-tools \
  -r code/01_TP_MCTS_CPP/requirements-build.txt
./run/build_tp_mcts_cpp.sh
./run/run_tp_mcts_fo.sh --benchmarks 01_tomato_fo --instances p1
```

빌드 도구는 `asset/cache/tp_mcts_cpp/build-tools`, 결과는 `build/portable`에 저장한다. 스크립트가 해당 Python 도구 경로를 연결하고 CMake 절대 경로 캐시를 갱신한다. Linux x86_64/aarch64 중 빌드한 CPU 아키텍처에서 사용한다. 런타임에는 자동으로 컴파일하거나 다운로드하지 않는다. Docker 이미지 변경·재빌드는 이 호환성 수정에 필요 없다.

온라인 모드는 `TP_MCTS_CPP_BINARY`를 우선하며, 미지정 시 `build/portable/tp_mcts` → `build/online/tp_mcts` → `build/tp_mcts` 순서로 선택한다. 배치 시작 전에 실제 프로세스의 온라인 프로토콜을 검사한다. 호환성 오류가 있으면 원인을 출력하고 인스턴스를 실행하기 전에 종료한다. 다른 빌드 결과를 쓸 때는 다음처럼 명시한다.

```bash
TP_MCTS_CPP_BINARY="$PWD/code/01_TP_MCTS_CPP/build/docker-online/tp_mcts" \
  ./run/run_tomato_online.sh
```

C++ 소스 변경 후에는 `./run/build_tp_mcts_cpp.sh`를 다시 실행한다. Python 코드만 바꾸면 재빌드가 필요 없다.

## 온라인 실행 시계와 검증

1. C++ 프로세스가 숫자·Boolean 상태, 공개 달력, 진행 중 자동 과정의 고정 종료 시각을 소유한다.
2. Python은 현재 FO 상태를 받아 C++ MCTS에 다음 로봇 행동 또는 알려진 다음 이벤트까지 대기를 요청한다.
3. 상태 전달·탐색·IPC를 거쳐 **dispatch 전까지 측정한 계산시간**을 환경 시계에 더한다. 그 사이 달력 변화와 자동 종료를 먼저 반영하고 실제 applicability를 다시 검사한다.
4. 다음 행동만 확정한다. 시작할 때 정한 duration과 종료 시각을 이후 탐색으로 옮기지 않는다. 전체 결정 호출 응답은 dispatch 후의 짧은 응답 처리까지 포함해 별도로 5초 제한을 검사한다. C++ 응답이 막히면 외부 watchdog이 실패 처리하고 자식 프로세스를 종료한다.
5. 로봇 행동 종료까지 시뮬레이션을 진행하고 새 상태에서 반복한다. 자동 설비·달력은 로봇 행동과 독립적으로 진행한다.

물리 시간은 event simulation으로 전진한다. 실제 벽시계로 3시간 30분을 기다리는 로봇 하드웨어 연동은 아니다. 초기 파싱·grounding·프로세스 시작은 `preprocessing_seconds`로 별도 기록하며 첫 행동 결정부터 응답 제한을 적용한다.

토마토의 `water-cycle-final/repeat`·`automatic-cooldown`은 기존 PDDL의 timing envelope다. 버튼 dispatch와 연계해 실행기가 자동 배치한다. 반복 급수는 버튼 종료 뒤 1800초가 지나야 한다. 집사의 조리·식기세척·세탁·건조·바닥 건조도 대응하는 setup·envelope·자동 cycle을 등록했다. 자동 cycle은 setup 종료 0.001초 뒤 시작하며 기존 duration으로 끝난다. 로봇이 0.010초 내부 경계 사이에서 새 결정을 계산하게 하지 않는다. 모든 실제 시작은 출력 PDDL trace에 남긴다. 임의 도메인의 자동 과정은 등록되어 있지 않으면 입력을 거부한다.

`online_model.py`는 무타입 종류 predicate로 grounding을 줄이고, 합성 AND Boolean 조건·`+/-` 숫자 비교와 증감·고정 실수 duration·timed initial literal을 처리한다. 임의 PDDL 전체나 PDDL+ event/process의 일반 구현은 아니다. 두 도메인의 휴리스틱은 공개 metadata에서 구성하며, 추정치를 물리 전이 규칙으로 사용하지 않는다. 집사 agenda는 현재 두 끼·단일 냄비/장바구니/수납장인 벤치마크 구조에 맞춘다. 탐색 경로 안의 동일 상태 순환은 가지치기하지만, 실제 실행에서 이전 상태로 돌아가 복구하는 행동은 막지 않는다.

## 결과 파일

배치 스크립트는 매번 `code/results/tp_mcts_fo/` 아래 새 폴더를 만들고 `summary.json`에 모든 실행 상태를 기록한다. 토마토 전용 편의 스크립트는 기존 `code/results/tp_mcts_cpp_online/`을 사용한다.

- `plan.txt`: 실제로 확정한 PDDL 행동과 고정 시각. 실행 중 append하며 최종 retiming을 하지 않는다.
- `decisions.jsonl`: 결정 전후 전체 상태, 고정 pending ends, 후보별 방문/가치, 실제 결정시간·시계 반영 시간.
- `result.json`: 성공/실패, native 바이너리·입력 해시, 설정·자원 제한, 전처리·최대 결정시간, 전체 목표와 독립 재생 검증 결과.
- `fo_replay.json`: 성공 시 별도 `run/validate_fo_plan.py`가 원본 PDDL과 실제 행동 시각을 대조한 결과.

성공은 C++가 현재 물리 목표를 만족하고 진행 중 행동이 없는 것과, 별도 Python numeric trace replay가 시작·끝·유지 조건·동시 충돌·용량·급수 간격·최종 목표를 통과하는 것을 함께 요구한다. 자체 검사이며 VAL 인증은 아니다. 탐색이 실패하거나 기한을 넘기면 실패로 기록한다. 성공률 보장은 하지 않는다.

## 구현 구조

| 파일 | 역할 |
|---|---|
| `src/model.cc`, `stn.cc`, `heuristic.cc`, `search.cc`, `values.cc` | 기존 Boolean/STN TP-MCTS 경로 |
| `src/online_model.cc` | 숫자·Boolean 물리 상태, 고정 종료 queue, 달력·동시 조건·효과 |
| `src/online_search.cc` | 다음 행동을 위한 UCT·진행도 rollout·순환 처리 |
| `src/online_protocol.cc` | 별도 `--online-server` 프로세스 프로토콜 |
| `tp_mcts_cpp/online_model.py` | 원본 numeric PDDL grounding·직렬화·공개 heuristic metadata |
| `tp_mcts_cpp/online_runner.py` | 외부 watchdog·시계·자원·결정·즉시 기록 |
| `tp_mcts_cpp/online_validation.py` | 독립 Python 실행 기록 재생 |

기존 기본 모드는 `TPMCTS_PROCESS1` 프로토콜의 `snapshot/decide/apply`를 그대로 유지한다. 온라인 모드는 `TPMCTS_ONLINE1`이며 상태를 매 결정마다 native 프로세스에 유지한다. 두 모드 모두 같은 실행 바이너리 안에 있다.

## 확인된 결과와 검사

2026-11-09 두 FO 도메인의 p1–p5를 각각 실행했다. 토마토 p1은 성공·독립 재생 검사를 통과했고, p2는 300단계 한도, p3–p5는 탐색 실패였다. 집사 p1–p5는 각각 에피소드 60초 한도에 도달했다. 10개 모두 개별 결정 5초 timeout은 없었다. 입력 지원을 전체 탐색 성공으로 해석하지 않는다. [현재 실행 표·진단·검사](../../docs/연구노트/20261109.md), [실행 원본](../results/tp_mcts_fo/fo_online_sz01q10_/summary.json).

2026-11-05 실행 `tomato_p1_seed0_ZQJaipfe`에서 전체 목표 18개를 만족했다. 31번 결정, PDDL 행동 30개(로봇 행동 28개+급수 envelope 2개), 최대 전체 결정 호출 0.229초 미만, 환경 종료 13420.267144초다. 원본 PDDL을 읽는 프로젝트 FO 검증기로도 재생 검사했다. 이 수치는 한 실행의 기록이며 모든 실행의 5초 성공을 보장하는 수치는 아니다.

```bash
python3 -B -m unittest discover -s code/01_TP_MCTS_CPP/tests -p test_online.py -v

python3 run/validate_fo_plan.py \
  code/data/benchmarks/01_tomato_fo/domain.pddl \
  code/data/benchmarks/01_tomato_fo/instance/p1.pddl \
  code/results/tp_mcts_cpp_online/<실행폴더>/plan.txt
```

온라인 검사 17개는 외부 `benchmark/` 없이 실행된다. 두 도메인의 입력 10개, 토마토 p1 전체 실행, 고정 duration·계산시간 반영, 달력 자동 반영, 미래 시간창 위반 거부, 실제 상태 복귀 허용, 쿨다운, 집사 자동 cycle·조리 중 이동·미래 재오염 거부, 잘못된 trace 거부, watchdog, 기존 프로토콜, 호환되지 않는 바이너리의 배치 사전 거부와 정적 바이너리 선택을 검사한다. 2026-11-09 프로젝트 Docker 이미지에서도 17개를 통과했다. 기존 Boolean/STN CLI도 이전에 재빌드한 바이너리로 2초 소형 문제를 풀고 재생 검사했다. 과거 전체 회귀 테스트는 현재 체크아웃에 없는 루트 `benchmark/`의 원본 입력을 요구하므로 전체 통과를 새로 주장하지 않는다.
