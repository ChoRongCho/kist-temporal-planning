# Tomato harvesting — 줄기 단위 detect와 pick 후 scan

줄기 4개·바구니·포장·급수·벌통·낙과를 논의하는 별도 [근무 환경 확장 초안](../tomato_shift_draft/scenario.robot.json)이 있다. 해당 폴더는 domain.pddl·problem.pddl·scenario.robot.json·scenarion.private.json 네 파일로 구성되며 아직 실행 adapter가 없다. 아래 기본 검증 환경과 구분한다.

로봇 1대가 줄기 `stem1`의 토마토 `t1·t2·t3`를 처리한다. 실제 ripe/unripe·fresh/rotten 상태는 환경에 고정돼 있고, 해당 관측 행동이 끝나야 결과를 알 수 있다. 외생 이벤트와 센서 오류는 없다.

행동 의미는 BRL의 [robot_skill.yaml](../../../../../08_BRL-CF/scripts/domain/tomato/robot_skill.yaml)을 기준으로 한다. BRL에서는 Sensing and Perception이 센서 입력을 symbolic observation으로 바꾸고, Planning Manager가 이를 이용해 symbolic action을 선택하고 robot skill을 호출한다. `detect`와 `scan`은 관측 대상과 반환 정보가 다른 행동이다. 별도 camera·scanner 장비나 장비별 자원 잠금을 가정하지 않는다. BRL의 질의·피드백 모듈과 관측 오류 모델은 이 기본 예제에 포함하지 않는다.

## 행동의 의미

```text
navigate → detect(줄기 전체)
              ├─ unripe: 나무에 남김
              └─ ripe: pick(1개) → scan(손에 든 1개)
                                      ├─ fresh: place(로봇에 적재)
                                      └─ rotten: discard(로봇 내부 쓰레기통)
```

| 행동 | 시간 | 범위·조건·결과 |
|---|---:|---|
| `navigate(from,to)` | 3초 | **빈손으로** depot과 작업 위치 row 사이 이동 |
| `detect(stem1)` | 2초 | **빈손으로 한 번 실행해 줄기의 토마토 3개를 모두 관측**. 끝날 때 각 토마토의 ripe/unripe 결과를 같은 시각에 전달 |
| `pick(t)` | 2초 | detect에서 ripe으로 관측한 토마토 하나를 땀. **Freshness는 몰라도 pick 가능**. 끝나야 holding(t)가 됨 |
| `scan(t)` | 3초 | **pick을 끝내 손에 들고 있는 토마토 하나만** 검사. 끝날 때 그 토마토의 fresh/rotten 결과를 전달 |
| `place(t)` | 1초 | fresh로 관측한 토마토를 현재 위치에서 로봇에 적재(`loaded`)하고 손을 비움 |
| `discard(t)` | 1초 | rotten으로 관측한 토마토를 로봇 내부 쓰레기통에 버려 `discarded`로 만들고 손을 비움 |

`detect`는 토마토별 동작 3개를 병렬로 실행하는 것이 아니라, 줄기 전체를 대상으로 하는 **동작 하나**다. 관측 범위는 공개된 `on-stem(t,stem1)` 관계에서 얻는다. `scan(t)`은 나무에 달린 토마토나 다른 손에 들지 않은 토마토를 검사할 수 없다.

**보관 위치:** 수확물과 쓰레기 모두 로봇에 보관한다. `place`와 `discard`는 현재 정차 위치에서 실행한다. 토마토를 손에 든 채 depot까지 운반하는 행동은 없다. 표의 시간은 이 temporal benchmark에서 정한 고정 duration이며, BRL YAML의 `cost`를 시간으로 해석한 값이 아니다.

## 초기 상태와 목표

환경의 고정된 실제 상태는 [environment.json](environment.json)에 분리한다. Planner에 주는 초기 상태에는 분류 결과가 없으며 토마토 이름도 상태를 암시하지 않는 t1·t2·t3다.

| 토마토 | 실행 환경의 ripeness | 실행 환경의 quality | 기대 처리 |
|---|---|---|---|
| t1 | ripe | fresh | pick → scan → place → 로봇 적재 |
| t2 | unripe | fresh | detect 후 나무에 남김. **pick·scan 안 함** |
| t3 | ripe | rotten | pick → scan → discard → internal-trash |

목표는 줄기의 전체 ripe/unripe 판정을 마치고, 각 토마토를 `resolved`로 처리한 뒤 빈손으로 depot에 돌아오는 것이다.

- Unripe 토마토는 detect 관측과 함께 resolved가 된다.
- Ripe 토마토는 pick·scan을 거친 뒤 fresh이면 **place**, rotten이면 **discard를 완료해야** resolved가 된다.
- 따라서 모든 토마토에 scan을 요구하지 않는다. Scan은 실제로 pick한 ripe 토마토에만 필요하다.
- 목표는 특정 토마토 이름의 수확을 미리 지정하지 않는다. 관측 결과가 대상과 보관 경로를 정한다.

## Temporal 제약

1. **판정은 종료 시점:** detect를 3초에 시작하면 5초에 세 토마토의 ripe/unripe 결과가 동시에 온다. 그 전에 개별 결과를 알 수 없다.
2. **순서:** `end(detect) ≤ start(pick(t))`, `end(pick(t)) ≤ start(scan(t))`, `end(scan(t)) ≤ start(place(t))` 또는 `start(discard(t))`. Place는 fresh 관측, discard는 rotten 관측이 필요하다.
3. **Holding invariant:** scan 동안 `holding(t)`를 계속 유지한다. 손에는 한 개만 들 수 있으므로 scan 대상도 하나다. Pick 실행 중에는 holding이 아직 없어 scan을 시작할 수 없다.
4. **이동 조건:** `navigate`는 빈손일 때만 시작할 수 있다. 토마토를 들었으면 scan 후 place 또는 discard로 손을 비운 뒤 이동한다. Detect·pick·scan·place·discard 동안 stationary를 유지한다.
5. **기본 실행 순서:** 이 예제는 로봇 한 대가 symbolic skill 하나씩 실행한다. `robot-idle`을 시작 시 해제하고 종료 시 복구해 동작의 중첩을 제한한다. 이는 기본 예제의 실행 가정이며 장비별 센서 자원 제약이 아니다.
6. **전체 마감 28초:** 전체 토마토를 처리하고 depot에서 빈손·실행 대기 상태가 돼야 한다.

각 ripe 토마토는 pick·scan 후 결과에 따라 place 또는 discard가 필요하다. 이 기본 benchmark는 관측·순서·유효한 실행의 검증용이다. 동시 실행과 확률적 duration의 비교는 포함하지 않는다.

## 기본 reference 실행: 20초

Reference는 현재 관측만 이용하고 ripe 토마토를 t1→t2→t3 순으로 고른다.

| 시각 | 행동·결과 |
|---|---|
| 0–3 | depot → row |
| 3–5 | **detect(stem1) 한 번**. 5초에 t1=ripe, t2=unripe, t3=ripe |
| 5–7 | pick(t1) |
| 7–10 | scan(t1). 10초에 fresh 관측 |
| 10–11 | place(t1). 현재 row에서 로봇에 적재 |
| 11–13 | pick(t3) |
| 13–16 | scan(t3). 16초에 rotten 관측 |
| 16–17 | discard(t3). 로봇 내부 쓰레기통에 폐기 |
| 17–20 | 빈손으로 row → depot |

총 observation은 **5개**다. 한 번의 detect에서 ripe/unripe 3개, pick한 두 토마토의 scan에서 quality 2개를 얻는다. T2의 quality는 끝까지 미확인으로 남는다.

실제 상태를 바꿔 ripe·fresh 토마토가 t1/t2/t3인 세 환경에서도 같은 reference controller를 실행했다. 완료 시각은 모두 **20초**다. Scan 결과가 rotten이면 discard로 내부 쓰레기통에 버리고, fresh이면 place로 로봇에 적재하는 것을 검사한다.

## 파일과 검증

| 파일 | 역할 |
|---|---|
| [domain.pddl](domain.pddl) | 6개 action template의 duration·holding·단일 실행·위치 제약 |
| [problem.pddl](problem.pddl) | 줄기 멤버·미확인 초기 분류·로봇 위치·전체 처리 목표 |
| [config.json](config.json) | 28초 마감, grounding 15개, 줄기 단위 관측과 개별 scan의 갱신 규칙 |
| [environment.json](environment.json) | **실행 환경만 읽는** 고정된 실제 분류 |
| [reference_plan.json](reference_plan.json) | 공개 상태만 이용하는 reference 규칙 |
| [validate.py](validate.py) | 관측 범위·시점·pick→scan 순서·place/discard 처리 결과 검증 |
| [verification.json](verification.json) | 실제 trace와 검사 기록 |

```bash
PYTHONDONTWRITEBYTECODE=1 python3 code/data/benchmarks/fixtures/01_tomato_harvesting/validate.py

PYTHONDONTWRITEBYTECODE=1 python3 code/compare_baselines.py \
  --instance benchmarks/fixtures/01_tomato_harvesting --check-input
```

관측 전에는 분류가 unknown이고 관측 후 해당 결과만 알려진다. 실제 상태는 변하지 않으며 확률 prior·센서 noise는 정의하지 않았다. [Sensing 구현](../../../baseline_common/sensing.py)은 detect 완료에 전체 관측 묶음을 적용하고, scan 완료에는 손에 든 토마토의 결과 하나를 적용한다.

표준 temporal PDDL의 물리 행동과 config의 sensing 확장을 함께 사용한다. Config를 무시한 결정론적 PDDL projection을 benchmark 전체로 취급하면 안 된다. 기존 01–06 adapter의 관측 분기·belief 연결은 아직 `unsupported`, 07은 `unimplemented`다. 이 기록은 benchmark/reference 검증이며 원 논문 전체의 기능·성능에 대한 판정은 아니다.
