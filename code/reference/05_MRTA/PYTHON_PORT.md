# MRTA MATLAB 소스의 Python 포팅 — 2026-10-28

05는 이제 **Python 표준 라이브러리만으로 할당·복구·재계획을 실행**한다. `.m` 파일을 MATLAB/Octave로 호출하지 않는다. `00_changmin`과 저자 원본 25개 파일은 변경하지 않았다.

기준 소스는 `multirobot-use/mrta_heuristic_planner`의 commit `c69509e8d2370f55824519dda0a13252e1817415`다. MIT 라이선스는 [포팅 패키지](mrta_python/LICENSE)에도 포함했다. 원문 논문은 [MRTA.pdf](MRTA.pdf)다.

## 원본 함수와 Python 구현

| 원본 | Python 대응 | 옮긴 내용 |
|---|---|---|
| `getConstantScenarioValues.m` | [Allocator.constants](mrta_python/allocator.py) | 위치/속도별 이동시간, 복귀 reserve, 작업별 호환 로봇·coalition 크기·fragment 수·충전 주기 |
| `heuristicTaskAllocator.m`, v9의 작업 선택 | `Allocator.solve` | 매 후보의 마감 긴급도, makespan 증가, 대기시간, 남은 작업량, 필요 인원 비율, 이동거리 순으로 사전식 정렬 |
| `compatibleRobotsTimeInformation`, MATLAB 833–871행 | `Allocator.information` | 현재 완료 시각·비충전/충전 경로·남은 배터리·고장 판정 |
| `robotSelectionGroup1`, 874–1065행 | `Allocator.select_group1` | 빠른 완료 로봇 선택, 대기로 추가 충전이 필요해지는 경우의 고정점 계산 |
| `robotSelectionGroup2`, 1069–1459행 | `Allocator.relay_pattern`, `select_group2` | 연속 작업과 충전을 엇갈리게 배치하는 relay 행렬, 불필요한 슬롯 제거, 예상 완료시각·대기 계산 |
| `allocateTaskGroup1/2`, 1465–1792행 | `Allocator.commit`, `append`, `recompute` | 로봇 큐 배정, 충전 중 대기로 동기화, 배터리 갱신, 협력·relay 슬롯 기록 |
| v4/v6/v12 | `Allocator.static_order`, selection 함수 | 무작위 작업 순서, 무작위 로봇 선택, 가중 정렬·buffet 방식 |
| `planRepair.m`, 1–386행 | [repair](mrta_python/repair.py) | 지연 영향의 전파, 실행/진행 중 작업 보존, 미착수 작업 이동, 대기 제거, 배터리 검사 |
| `coordinateTwoSlots`, `coordinateAgain` | `Coordinator` | 협력 종료시각과 relay 연결 시각을 맞추고 앞서 맞춘 제약이 깨지면 재조정 |
| v13 replanning | [execution.run](mrta_python/execution.py), `Allocator.solve(13)` | 실행/진행 중인 prefix를 보존하고 미착수 작업을 재할당 |

기본은 논문 주 휴리스틱에 해당하는 v9다. 외부에서 선택 가능한 버전은 기존 bridge와 같은 **4/6/9/12**이며, v13은 repair 실패 뒤 내부적으로 사용한다. MILP/Gurobi, 시각화, 나머지 실험 버전은 포팅 범위에 포함하지 않는다.

## 이식 과정의 차이와 보정

**원본 MATLAB 결과와의 수치 동등성은 미검증이다.** 다음 차이를 숨기지 않는다.

1. 원본은 일부 버전에서 `rng('shuffle')`로 seed를 덮어쓴다. Python판은 `random.Random(seed)`로 동률·무작위 선택을 재현한다. MATLAB과 같은 난수열은 보장하지 않는다.
2. NumPy 대신 Python list·dict를 사용한다. 소스와 대조하기 쉽도록 내부 로봇·작업·slot 인덱스는 1부터 유지했다. `Inf * 0`에 의한 NaN이나 진전 없는 반복은 명시적인 실패/timeout으로 처리한다.
3. 원본 `moveSToEnd`는 큐를 이동하면서 완료시각 anchor를 함께 옮기지 않는다. 소스대로 옮긴 Python 중간 구현에서, 미착수 작업을 협력 작업 뒤로 보낼 때 음수 delay가 생기는 반례를 확인했다. 완료시각·누적 배터리 anchor도 작업을 따라 이동시키고 이동시간을 새 선행 작업 기준으로 다시 계산하도록 보정했다. 실행 중 작업의 완료시각을 보존할 수 없는 경우는 실패로 보고한다.
4. MATLAB `planRepair`는 내부에서 바뀐 Synchs/Relays slot 번호를 호출자에게 반환하지 않는다. Python판은 갱신한 연결을 함께 유지한다. 완료된 큐 길이 밖의 이전 배열 값은 makespan과 직렬화에서 제외한다.
5. 원본의 엄격한 full-flight 비교(`<`)는 유지했다. 배터리가 소요시간과 정확히 같은 경계에서도 heuristic이 실패할 수 있다. 이를 원 문제의 불가능성 증명으로 표기하지 않는다.
6. 원본 v6의 relay 행 섞기는 첫 작업 fragment가 1–4인 행만 처리한다. 그 범위 밖은 행을 버리지 않고 명시적으로 실패시킨다.

수정한 anchor 반례는 `short(2초) → long(4초) → coalition(5초)`의 첫 작업에 1초 지연이 생긴 경우다. 복구 결과는 `short → coalition → long`이며, 두 로봇의 coalition을 모두 7–12초에 유지하고 delay를 음수가 되지 않게 했다. 전용 회귀 테스트로 검사한다.

## 실행과 공통 입력

```bash
# 공통 PDDL, Python MRTA
python3 code/reference/05_MRTA/main.py --instance baselines/common_independent

# 기존 MRTA JSON 형식, Python MRTA
python3 code/reference/05_MRTA/main.py --native --repair-delay 2 1 1

# 큰 지연으로 repair가 실패한 뒤 v13 재할당
python3 code/reference/05_MRTA/main.py --native \
  --instance baselines/mrta/reallocation.json \
  --repair-delay 30 1 1 --replan-on-failure
```

`--native`는 원본 **입력 형식**을 선택하며, 실행 언어는 Python이다. 구 MATLAB/Octave bridge는 명시적인 `--reference` 옵션으로 남겨 두었고 자동으로 사용하지 않는다.

공통 PDDL 변환은 기존대로 독립 필수 작업만 지원한다. 동적 precondition·확률 효과·외생 이벤트·조건부 중단/전체 재시작을 일반적으로 지원하는 것으로 확장하지 않았다. [공통 입력 실행기](../../tools/compare_baselines.py)에서 `mrta`를 선택하면 Python판이 실행된다.

## 검증 결과

**MRTA 테스트 38개 통과:** Python 포팅·실행 24개와 기존 source/bridge/독립 검사 14개다. 공통 입력 회귀 테스트 31개도 통과했다. 외부 실행 파일을 찾을 수 없도록 `PATH=''`로 한 별도 프로세스에서도 JSON·PDDL 실행에 성공했다.

| 실제 실행 예제 | 결과 | 완료 시각 |
|---|---|---:|
| 기존 2로봇·개별/협력 작업, v9 | 성공 | 14초 |
| 같은 예제, 로봇 1 slot 1에 2초 지연 | repair 성공 | 16초 |
| 40초 작업, 배터리 20초, fragment overhead 10% | fragment 3개와 충전으로 성공 | 56초 |
| 로봇 3대 중 2대가 40초 연속 작업 | relay 성공 | 40초 |
| 위 relay의 첫 slot에 2초 지연 | relay 연속성을 유지하며 복구 | 42초 |
| 첫 로봇에 30초 지연, 여유 로봇 존재 | repair 실패 뒤 v13 재할당 성공 | 46초 |
| 공통 독립 작업 2개 | Python MRTA·HOPS·PDTS 모두 성공 | 3초 |
| 기존 Simple 계열 5개 PDDL | 5개 모두 성공 | 각각 4초 |

기본 예제와 fragmentation·relay 예제는 노출한 버전 4/6/9/12에서 실행 가능함을 확인했다. 테스트는 위치/속도·능력 유형·coalition·초기 배터리·분할 overhead·충전·relay 연속성·마감 실패·timeout·재현 가능한 seed·큐 이동 후 slot 연결도 검사한다. 12개의 서로 다른 위치/작업 조합에서는 4개 버전의 반환 schedule을 독립 검사했다.

출력 성공 판정은 저자 heuristic의 반환 여부와 별도로 마감·duration·이동·배터리·작업 누락·협력 시각·relay 연속성을 검사한다. heuristic 실패와 timeout은 불가능성 증명이 아니다. MATLAB 원본 실행과의 직접 비교, 원 논문의 실험 수치 재현, baseline 사이의 우월성 검증은 수행하지 않았다.

[예제 원자료](../../../results/mrta_python_20261028/summary.json) · [같은 입력 비교](../../../results/mrta_python_20261028/comparison/summary.json) · [기존 PDDL 5개 실행](../../../results/mrta_python_20261028/paper_projection_runs.json) · [검증 metadata](verification.json).
