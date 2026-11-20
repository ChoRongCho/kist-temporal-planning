# 05_MRTA — 이종 로봇 작업 배정·스케줄링과 온라인 갱신

논문 원문: [MRTA.pdf](MRTA.pdf) · [7편 통합 비교](../../../docs/review/10_온라인_계획_baseline_7편_통합_리뷰.md#comparison) · [출처·검증 정보](metadata.json) · [전체 안내](../../README.md).

## 논문 정보

| 항목 | 내용 |
|---|---|
| 제목 | *Heterogeneous Multirobot Task Allocation for Long-Endurance Missions in Dynamic Scenarios* |
| 저자 | Álvaro Calvo; Jesús Capitán |
| 출판 | IEEE Transactions on Robotics, Vol. 41, pp. 6494–6513, **2025** |
| DOI | [10.1109/TRO.2025.3626651](https://doi.org/10.1109/TRO.2025.3626651) |
| 로컬 원문 | [MRTA.pdf](MRTA.pdf), **20쪽 저자 공개본**. 원고 제목의 Multi-robot과 출판사 제목의 Multirobot 표기를 구분 |
| 다운로드 출처 | [저자 홈페이지 PDF](https://personal.us.es/jcapitan/preprint/calvo_tro25_web.pdf) |

`MRTA`는 이 폴더를 식별하기 위한 문제 분야 약칭이다. 다른 논문들의 MRTA 알고리즘과 동일한 방법이라는 뜻이 아니다.

## 풀려는 문제

배터리·작업 마감·협력 조건을 만족하며 서로 다른 능력의 로봇들에게 작업을 배정하고 실행 시점을 정한다. 장시간 임무 중 새 작업이 도착하거나 로봇에 고장·지연이 생기면 남은 계획을 수정한다.

**입력:** 로봇의 능력·위치·배터리, 충전 위치, 작업 위치·고정 duration·deadline·협력 요구, 작업의 분할·인계 가능 유형, 실행 중 상태와 새 요청.

**출력:** 로봇별 작업 배정·순서·시작 시각을 포함한 schedule, 지연을 반영해 수정한 계획 또는 재계산한 계획.

## 방법론

- MILP로 배정·충전·협력·시간 제약을 함께 정식화한다.
- 큰 문제는 휴리스틱으로 근사 계획을 만든다.
- 지연 시 대기시간과 동기화 시점을 조정하는 plan repair를 시도한다.
- 새 작업, 계획을 무효화하는 고장, 복구 실패 시 남은 작업을 재계획한다.

관련 원문: [문제 정의, PDF 3쪽 시작](MRTA.pdf#page=3) · [온라인 갱신 절은 PDF의 Mission Replanning and Execution 참조](MRTA.pdf).

## 우리 문제와의 비교 범위

시간·자원 제약과 실행 중 새 요청 대응을 함께 비교할 후보다. Task fragmentation·relay는 완료한 진행률을 버리는 재시작과 다르다. 진행 중 작업은 원칙적으로 중단·재배정하지 않으며, 협력 로봇 수가 부족해진 경우를 예외로 둔다. 일반적인 symbolic start/overall/end 확률 효과, 조건부 cleanup 후 전체 duration 재시작은 별도 연결이 필요하다.

## Python 포팅과 현재 상태

**기본 실행은 Python 표준 라이브러리만 사용한다. MATLAB·Octave·Docker가 필요하지 않다.** 저자 소스의 기본 휴리스틱 v9, 비교용 v4/v6/v12, 지연 repair와 repair 실패 뒤 v13 재계획을 [mrta_python/](mrta_python)으로 옮겼다. 원본 `.m` 파일을 외부 프로그램으로 실행하는 방식이 아니다.

저자 저장소 [multirobot-use/mrta_heuristic_planner](https://github.com/multirobot-use/mrta_heuristic_planner)의 commit `c69509e8d2370f55824519dda0a13252e1817415`를 기준으로 했다. 원본 25개 파일과 MIT 라이선스는 [upstream/](upstream/README.md)에 보존하며, 포팅 패키지에도 [LICENSE](mrta_python/LICENSE)를 포함했다. 원본 함수와의 대응, 이식 중 수정한 데이터 일관성 문제, 검증 결과는 [PYTHON_PORT.md](PYTHON_PORT.md)에 정리했다.

## 공통 PDDL 입력

```bash
python3 code/reference/05_MRTA/main.py --instance baselines/common_independent
python3 code/tools/compare_baselines.py --instance baselines/common_independent \
  --baselines mrta hops pdts_ipdts
```

[공통 입력 adapter](mrta_native/temporal_adapter.py)는 독립적인 필수 작업을 Python MRTA에 연결한다. 정적인 초기 조건, 양의 duration과 end 효과, 목표별 단일 생성 행동, 마감, 자원이 없거나 하나의 공통 배타 자원인 입력을 지원한다. 분할·인계는 끄고, 원 입력에 없는 이동·배터리 조건이 해를 제한하지 않도록 동일 위치·충분한 배터리를 사용한다.

동적 precondition·선후관계·선택적 행동·확률/조건부 효과·외생 이벤트·중단·release time은 `unsupported`로 보고한다. 기존 PDDL 25개 중 현재 변환 조건을 만족하는 것은 5개다. `--check-input`은 지원 여부만 확인한다.

## MRTA 전용 JSON 실행

`--native`는 기존 `mrta-native-1` JSON 형식을 선택한다. 계산은 Python으로 한다. 기본 입력은 [repair_delay.json](../../data/baselines/mrta/repair_delay.json)이다.

```bash
# 원본 JSON 형식, Python으로 할당
python3 code/reference/05_MRTA/main.py --native --output code/results/mrta_python.json

# 1번 로봇의 1번 슬롯에 2초 지연을 주고 복구
python3 code/reference/05_MRTA/main.py --native --repair-delay 2 1 1 \
  --output code/results/mrta_python_delay.json

# 복구 실패 시 v13으로 미착수 작업 재할당
python3 code/reference/05_MRTA/main.py --native \
  --instance baselines/mrta/reallocation.json \
  --repair-delay 30 1 1 --replan-on-failure

# 배터리 제약으로 인한 작업 분할·인계
python3 code/reference/05_MRTA/main.py --native --instance baselines/mrta/fragmentation.json
python3 code/reference/05_MRTA/main.py --native --instance baselines/mrta/relay.json
```

`--version 9`가 기본이고 `4`, `6`, `12`도 선택할 수 있다. `--seed`로 동률·무작위 선택을 재현한다. 원본은 일부 버전에서 `rng('shuffle')`로 외부 seed를 덮어쓰므로 난수열을 그대로 재현했다고 주장하지 않는다. `--timeout`은 Python 계산과 복구에 적용하는 cooperative wall-clock 한도다.

## 결과와 검증

결과는 성공 플래그 외에도 마감·작업 누락·duration·이동·배터리·복귀 reserve·협력 동기화·relay 연속성을 별도로 검사한다. 마감 위반은 원본의 비용값과 관계없이 실패로 판정한다. 성공 exit 0, 계획 실패 exit 1, timeout exit 2다. `--check-input`의 성공 여부는 `null`이다.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s code/reference/05_MRTA/tests -v
```

**38개 테스트 통과**: 기존 bridge·독립 검사 14개와 Python 할당·복구·CLI 24개. 기본 할당 14초, 지연 복구 16초, fragment overhead와 충전 56초, 연속 relay 40초, relay 지연 복구 42초, repair 실패 뒤 재할당 46초를 실제 Python으로 실행했다. 공통 독립 작업 입력은 3초에 완료했다. [실행·검증 기록](verification.json).

MATLAB 원본 실행 결과와의 수치 동등성은 아직 검증하지 않았다. 원본 소스의 선택 규칙을 옮긴 Python 포팅이며, MILP/Gurobi·시각화·실험용 나머지 버전은 포함하지 않는다. 원본 MATLAB/Octave bridge는 비교용 `--reference` 진입점으로 보존했으며 자동으로 호출하지 않는다.
