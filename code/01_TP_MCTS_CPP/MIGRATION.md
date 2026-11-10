# 원본 TP-MCTS의 C++ 마이그레이션

기준은 `01_TP_MCTS_UPSTREAM`의 고정 커밋 `b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239`다. 원본 파일은 수정하지 않는다. 원본 `engines/solvers/mcts.py::C_MCTS`에서 제공하는 `avg`, `rootInterval`, `max`가 대상이며, 별도 비교 baseline인 combination MCTS와 RTDP를 TP-MCTS라고 바꿔 호출하지 않는다.

## 결정적 부분집합에서 빠졌던 내용

| 원본 동작 | C++ 구현 |
|---|---|
| 상태에 따라 달라지는 확률 함수 | `ProbabilityCase`의 양/음 조건과 순서 있는 결과 분포 |
| 여러 독립 효과 그룹 | 각 그룹을 같은 입력 상태에서 샘플링한 뒤 add/delete 합집합 적용 |
| 하나의 행동이 여러 다음 상태를 생성 | `ActionNode.children`에 관측된 상태별 `StateNode` 보관 |
| PTRPG에서도 확률 효과 샘플링 | 새 행동과 이미 합법화된 확률 행동을 원본 순서대로 반복 적용 |
| 확률 end 행동의 반복 주기 | 첫 적용과 재적용 시각을 원본 duration 기준으로 갱신 |
| 순간 행동 | start/end 쌍을 만들지 않는 독립 STN 이벤트 |
| start 행동의 무의미성 검사 | end의 결정적 효과뿐 아니라 확률 효과의 declared fluents도 검사 |
| `max` 초기화 | 후보 k개 샘플링·초기 휴리스틱 가치·최대 자식 backup |
| 확률 결과 샘플링 난수 | NumPy RandomState와 동일한 MT19937·53bit uniform·누적 분포 선택 |
| `max` 후보 샘플링 난수 | CPython 정수 seed·getrandbits·randbelow·sample의 pool/set 분기 |

기존 `Node.update` 산식, UCT의 추가 count 나눗셈, root-interval 값 누적, 최초 후보 순서는 그대로 보존한다. 표준 UCT 식이나 기대 확률 계산으로 원본을 교정하지 않는다.

## 입력 컴파일과 네이티브 실행

Python 입력 컴파일러는 확률 callback이 `state.predicates`에 묻는 Boolean membership 조건을 분기시켜, 모든 조건 경로의 결과 분포를 만든다. declared output fluents를 입력 의존성으로 잘못 간주하지 않는다. 각 경로의 확률·결과 순서·빈 결과·True/False 쓰기를 보존한다. 원본 25개 생성기에 있는 callback들이 이 방식으로 표현되는지 실제 `State`로 검사한다.

이 테이블은 `TPMCTS3` 모델로 전달된다. C++ 모델·MDP·PTRPG·검색은 이후 Python callback을 호출하지 않는다. `TPMCTS1/2` 결정적 입력과 유한 수량·달력 어댑터도 계속 읽는다. `CONFIG seed k`는 NumPy와 Python의 별도 난수 스트림 및 max 초기화 후보 수를 설정한다. Python 입력 코드가 NumPy 난수를 대신 뽑아 C++에 보내는 방식이 아니다.

검색 전이·PTRPG·실제 실행의 NumPy 샘플링은 원본처럼 한 스트림을 공유한다. 같은 seed라도 검색 반복 수가 달라지면 실제 실행의 확률 결과도 달라질 수 있다. 따라서 알고리즘 차등 검사는 같은 반복 수를 사용하고, 벽시계 예산 비교는 별도 실험으로 기록한다.

MDP는 **행동 전 상태**를 모든 확률 그룹에 전달한다. 결정적 add/delete 후 확률 add/delete를 적용하며, 그룹 간 delete가 우선한다. PTRPG는 원본과 같이 deterministic add를 먼저 완화 상태에 합친 뒤 그 완화 상태에서 확률을 샘플링하고, negative 집합을 증가시키면서 positive 집합은 삭제하지 않는다. 두 경로의 차이를 유지한다.

입력 컴파일은 원본에 있는 순수한 Boolean membership 함수를 입력 계약으로 삼는다. 상태 집합 전체 순회는 명시적으로 거부한다. 외부 I/O·숨은 난수·가변 캡처에 의존하는 callback은 이 변환의 검증 범위 밖이며, 그러한 모델에는 네이티브 표현을 추가해야 한다. 원본 25개의 모든 callback이 현재 계약에 맞는지는 별도로 검사했다.

## 검증

- 원본 101개 파일의 Git blob 및 생성기/실행 설정 14개 SHA-256을 확인한다.
- 입력 지원용 vendor_model의 73개 Python 파일 모두가 namespace 변경 외에는 원본과 동일한지 검사한다.
- 원본 25개를 모두 실제 C++ 모델로 로드하고 초기 상태·목표 상태 여부·합법 행동을 원본과 대조한다.
- 모든 원본 callback의 각 조건 경로를 실제 upstream `State`의 최소/최대 확장 상태에서 평가해 분포가 같은지 검사한다.
- 네 seed에서 독립 확률 그룹·행동 전 상태 조회를 포함한 총 400개 전이를 NumPy 원본과 대조한다.
- 같은 행동에서 복수의 다음 상태가 실제로 생성되어 트리에 보관되는지 검사한다.
- CPython `random.sample`의 pool/set 분기를 여러 seed와 k로 대조한다.
- 원본 25개 × 세 선택 방식의 고정 반복 검색과 실행 전이를 대조한다. 성공/실패가 같다는 것 외에 상태·합법 행동·후보 방문·가치·구간·확률 결과별 하위 상태를 확인한다.

기본 전체 비교는 추가 진단 probe를 끈다. 확률 PTRPG를 별도로 호출하면 원본 난수열을 소비하므로, 추가 probe가 들어간 검사 경로와 원래 검색 경로를 구분해야 한다. `--probe-every 1`은 별도 진단용으로 각 후보의 PTRPG·STN 구간을 직접 대조한다. 실제 시간 예산 비교는 진단 probe 없이 원본 `plan()`과 C++ 검색을 실행한다.

```bash
./run/build_tp_mcts_cpp.sh
./run/compare_tp_mcts_upstream.sh --parity-only
./run/compare_tp_mcts_upstream.sh --execution-only
python3 -B run/validate_tp_mcts_native.py
```

차등 검사는 같은 실패가 일치한 경우도 포함한다. 단일 seed와 유한한 실행 경로의 일치를 전체 상태 공간에 대한 증명이나 논문의 100회 성공률 재현으로 표현하지 않는다. 원본 종료 기준은 목표가 참이면 진행 중 행동이 있어도 성공이고, 탐색 중 모델 시계는 정지한다. 토마토/집사의 idle 종료·수량·TIL 어댑터와 PO 설계는 별도로 검증한다.

## C++ 전체 실행의 독립 재생

[원본 25개 × 세 방식의 C++ 전체 실행](../results/tp_mcts_upstream/native_replay_734pxgoo/REPORT.md)은 62개 목표 도달, 13개 탐색 실패다. 75개 모두 모든 선택이 원본 MDP에서 합법이고, 관측된 다음 상태가 원본 확률 함수의 비영 joint support에 있으며, 원본 STN이 확정 시각을 수용하는지 확인했다. 원본의 진행 중 행동 수·makespan·목표 참값도 대조했다. 검색을 Python으로 대신하지 않는다.

이 독립 재생 검사는 C++ 실행이 원본 모델의 의미론을 지킨다는 검증이다. 같은 seed/작업량에서 후보 가치와 행동까지 같은지는 별도의 C_MCTS 차등 비교로 확인한다. 확률 결과 support 검사만으로 샘플러 분포나 MCTS 동등성을 주장하지 않는다.

## 최종 비교 집계

원본 25개 × 세 방식의 고정 16회·깊이 30·seed 0 대조에서 73개가 목표 또는 같은 탐색 실패까지 일치했다. 목표 도달 일치 62개·같은 탐색 실패 11개·완료된 snap 전이 2,172개다. root-interval과 earliest는 각각 25개 모두 일치했다. max는 23개가 끝까지 일치했다.

NASA Rover(3) max와 Machine Shop(4) max는 원본 Python 대조가 각각 600초 한도에 도달했다. 각각 56개·34개 전이까지 불일치가 없었으며, 이를 전체 종료까지의 일치로 세지 않는다. C++ 단독 실행은 각각 160개·64개 snap 후 탐색 실패로 끝났고 그 전체 실행의 원본 MDP/STN 재생은 유효했다. 입력 미지원으로 처리한 경우는 없다.

회귀 검사 13개도 통과했다. [최종 검사 로그](../results/tp_mcts_migration_20261110/final_13_tests.log), [직접 대조 보고서](../results/tp_mcts_upstream/audit_3o4566dm/REPORT.md), [C++ 전체 실행 보고서](../results/tp_mcts_upstream/native_replay_734pxgoo/REPORT.md).
