# 2026-10-27 도메인별 benchmark 연결·실행 plan 검증

공통 `code/data/paper`의 **8개 계열·25개 인스턴스 × 5개 구현 = 125회**를 실행했다. 결과는 성공 69회, 계획 실패 54회, 시간 초과 2회, 실행 오류 0회다. 성공/실패와 입력 연결 여부를 구분하고, 아래에 실제 선택·실행한 행동과 시각을 모두 기록했다.

## 1. 설정과 해석 범위

- Seed `0`, `PYTHONHASHSEED=0`, 결정당 soft search budget `0.1`초, search depth `30`.
- 새 세 변형은 결정당 최대 `200` iterations, episode 최대 `200` decisions. TP-MCTS 두 구현은 원래 루프를 유지한다.
- 각 실행을 별도 프로세스로 순차 실행하고, 프로세스당 `20.0`초 wall-clock 상한을 적용했다. 상한은 로딩·컴파일·탐색·기록을 포함한다. 시간 초과는 입력 오류나 문제의 불가능성을 뜻하지 않는다.
- Docker `tp-mcts:local`, network disabled, 코드·데이터 읽기 전용, 결과 디렉터리만 쓰기 가능. 결과는 한 seed에서의 연결·기능 점검이며 논문의 성공률 실험이나 성능 순위가 아니다.
- 실행 환경: `linux/arm64` · Python `3.10.22`. Image ID `sha256:29577c4e609d4d85877f82888572006e21891f58a560d6faef7b5b775f91145f`.
- 여기서 plan은 온라인 실행 중 실제 채택한 경로다. 확률적 결과를 관측한 뒤 선택이 바뀔 수 있으며, 탐색 내부 rollout이나 모든 분기의 정책을 나열한 것은 아니다.
- 00/01은 native STN과 rootInterval 선택을 사용한다. HOPS·OnPlan·RAE-UPOM은 explicit-event simulator를 쓰는 연구용 변형이다. 같은 입력 bytes를 사용해도 시간 처리·휴리스틱·추가 계산 제한까지 동일해지는 것은 아니다.
- TP-MCTS의 exploration constant는 config 설정(일반 10, Machine Shop 30)을 읽고 `k=10`을 사용한다. 새 변형은 CLI 기본값을 유지했다: HOPS ε=0.5, OnPlan·RAE UCT exploration=√2. 각 실행의 정확한 명령은 원자료의 `command.json`에 있다.
- RAE-UPOM은 이 PDDL 입력에 사람이 작성한 method가 없으므로 자동 생성 method를 사용한다. 기본 root method가 목표들을 직렬 수행하는 제한을 포함한 결과다.
- 0.1초는 hard realtime 보장이 아니다. 한 rollout이나 초기화 비용으로 초과할 수 있다. 탐색 wall time은 모델 속 시간에 합산하지 않는다. 고정 seed여도 wall-clock budget·상태 순서·알고리즘별 RNG 소비 차이 때문에 재실행 경로가 달라질 수 있다.
- 이번 25개 PDDL에는 외생 긴급 요청·cleanup이 없다. 이 보고서는 기존 benchmark 연결을 검사하며, 긴급 요청 대응 성능을 검증한 보고서는 아니다.

## 2. 입력 연결 검증

25개 모두 manifest의 PDDL·config SHA-256과 일치했고, 공통 adapter의 grounding 후 행동 수도 manifest와 일치했다. 각 실행 결과 또는 native 입력 snapshot으로 동일 입력을 확인한 실행은 **124/125회**다. 원본 파일을 benchmark용으로 수정하거나, 실패 후 마감·method를 바꾸지 않았다.

입력 로딩 후 실제 환경 또는 native compiler까지 도달한 기록은 **125/125회**다. 완료 결과의 해시를 회수하지 못한 OnPlan·Rover(3)은 20초 시간 초과로 결과 파일이 없지만, 초기 World 상태와 이후 실행 trace가 있어 로딩 자체는 확인된다. 해당 파일들의 manifest 해시는 별도 inventory 검사에서 통과했다.

추가로 trace에 시작과 종료가 모두 있는 행동의 `종료−시작`을 원래 duration과 비교했고, 불일치는 0건이었다. 미완료 행동은 이 검사에서 제외했다. 이는 전체 정책의 정당성 증명이나 모든 확률 분기 검증을 의미하지 않는다.

| 인스턴스 | 계열 | 행동 수 | 목표 수 | 마감 | domain / problem / config SHA-256 앞 8자리 |
|---|---|---:|---:|---:|---|
| Stuck Car(1) | Stuck Car | 7 | 1 | 15 | `4778a782 / f1d87108 / eecb7694` |
| Stuck Car(2) | Stuck Car | 24 | 2 | 20 | `57dc03d3 / 4013541d / 37878860` |
| Hosting-1 | Hosting | 2 | 2 | 10 | `48df5e7d / afd22742 / ff69156f` |
| Nasa Rover(1) | NASA Rover | 33 | 3 | 35 | `28717ace / fe09a07b / 4b68fcef` |
| Nasa Rover(2) | NASA Rover | 66 | 6 | 35 | `28717ace / 73313814 / 04daaa27` |
| Nasa Rover(3) | NASA Rover | 99 | 9 | 35 | `28717ace / 0d4acce6 / 42cea4ab` |
| Machine Shop(2) | Machine Shop | 30 | 6 | 27 | `904730b1 / d7813f8f / b8c30cad` |
| Machine Shop(3) | Machine Shop | 75 | 9 | 27 | `904730b1 / 8f2d2efb / eb21395c` |
| Machine Shop(4) | Machine Shop | 148 | 12 | 27 | `904730b1 / d944eca8 / ded284a9` |
| Simple-10 | Simple | 10 | 10 | 15 | `39618a93 / 98b36fc4 / 30ee92b9` |
| Simple-11 | Simple | 11 | 11 | 15 | `e7385438 / e38dfc01 / d309e6cb` |
| Simple-12 | Simple | 12 | 12 | 15 | `046afbb6 / f164ca25 / 5fe2af09` |
| Simple-13 | Simple | 13 | 13 | 15 | `081bd9d2 / 2fac522f / ba12ccfc` |
| Simple-15 | Simple | 15 | 15 | 15 | `c04039d7 / 7f3f9f50 / cb0622a9` |
| Conc | Conc | 9 | 9 | 15 | `df9d4cf2 / 8a1b962d / fc2cd2fe` |
| Prob Conc+7 | Prob Conc | 11 | 4 | 15 | `7c8f67b9 / 596f1e90 / 8e5b077c` |
| Prob Conc+8 | Prob Conc | 12 | 4 | 15 | `bc9340ce / ebb39821 / f86291cf` |
| Prob Conc+9 | Prob Conc | 13 | 4 | 15 | `647b75d0 / e830dd9a / 9cfdad51` |
| Prob Conc+10 | Prob Conc | 14 | 4 | 15 | `021d9f48 / 2a97333f / f8c9347a` |
| Hosting-2 | Hosting | 4 | 2 | 10 | `5ba2508f / 21640758 / b4df5299` |
| P. Match Cell.(1) | Prob Match Cellar | 2 | 1 | 10 | `06c6de4b / cc06d6c6 / 8417c8b0` |
| P. Match Cell.(2) | Prob Match Cellar | 6 | 2 | 10 | `06c6de4b / 43b8a336 / 738ded62` |
| P. Match Cell.(3) | Prob Match Cellar | 12 | 3 | 10 | `06c6de4b / 453f1fe8 / f9c23b6a` |
| P. Match Cell.(4) | Prob Match Cellar | 20 | 4 | 10 | `06c6de4b / df7996bd / ff6066e9` |
| P. Match Cell.(5) | Prob Match Cellar | 30 | 5 | 10 | `06c6de4b / 82c74594 / af765510` |

## 3. 실행 결과 요약

| 구현 | 성공 | 계획 실패 | 시간 초과 | 실행 오류 | 합계 wall time(초) |
|---|---:|---:|---:|---:|---:|
| 00_changmin | 19 | 5 | 1 | 0 | 103.44 |
| 01_TP_MCTS | 21 | 4 | 0 | 0 | 92.03 |
| 02_HOPS | 10 | 15 | 0 | 0 | 15.27 |
| 03_OnPlan | 19 | 5 | 1 | 0 | 113.67 |
| 04_RAE_UPOM | 0 | 25 | 0 | 0 | 5.32 |

각 칸의 `성공 t=…`는 해당 구현이 보고한 목표 달성 시각이다. 실패·시간 초과의 시각은 마지막으로 기록한 모델 시각이며 makespan으로 해석하지 않는다.

| 인스턴스 | 00_changmin | 01_TP_MCTS | 02_HOPS | 03_OnPlan | 04_RAE_UPOM |
|---|---|---|---|---|---|
| Stuck Car(1) | 계획 실패 t=15 | 성공 t=11 | 계획 실패 t=15 | 성공 t=9 | 계획 실패 t=15 |
| Stuck Car(2) | 성공 t=6 | 성공 t=13 | 계획 실패 t=20 | 계획 실패 t=20 | 계획 실패 t=20 |
| Hosting-1 | 성공 t=10 | 성공 t=10 | 성공 t=10 | 성공 t=10 | 계획 실패 t=10 |
| Nasa Rover(1) | 성공 t=33 | 성공 t=24 | 계획 실패 t=22 | 성공 t=35 | 계획 실패 t=35 |
| Nasa Rover(2) | 성공 t=30 | 성공 t=23 | 계획 실패 t=35 | 계획 실패 t=35 | 계획 실패 t=35 |
| Nasa Rover(3) | 시간 초과 t=35 | 계획 실패 t=35 | 계획 실패 t=35 | 시간 초과 t=26 | 계획 실패 t=35 |
| Machine Shop(2) | 계획 실패 t=27 | 성공 t=25 | 계획 실패 t=27 | 성공 t=27 | 계획 실패 t=27 |
| Machine Shop(3) | 계획 실패 t=27 | 계획 실패 t=27 | 계획 실패 t=27 | 성공 t=27 | 계획 실패 t=27 |
| Machine Shop(4) | 계획 실패 t=27 | 계획 실패 t=27 | 계획 실패 t=27 | 계획 실패 t=27 | 계획 실패 t=27 |
| Simple-10 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 계획 실패 t=15 |
| Simple-11 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 계획 실패 t=15 |
| Simple-12 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 계획 실패 t=15 |
| Simple-13 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 계획 실패 t=15 |
| Simple-15 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 성공 t=4 | 계획 실패 t=15 |
| Conc | 성공 t=15 | 성공 t=15 | 성공 t=12 | 성공 t=14 | 계획 실패 t=15 |
| Prob Conc+7 | 성공 t=13 | 성공 t=8 | 계획 실패 t=15 | 성공 t=15 | 계획 실패 t=15 |
| Prob Conc+8 | 성공 t=8 | 성공 t=11 | 계획 실패 t=15 | 성공 t=13 | 계획 실패 t=15 |
| Prob Conc+9 | 성공 t=9 | 성공 t=8 | 계획 실패 t=15 | 성공 t=9 | 계획 실패 t=15 |
| Prob Conc+10 | 성공 t=8 | 계획 실패 t=13 | 계획 실패 t=15 | 성공 t=9 | 계획 실패 t=15 |
| Hosting-2 | 성공 t=10 | 성공 t=10 | 계획 실패 t=10 | 계획 실패 t=10 | 계획 실패 t=10 |
| P. Match Cell.(1) | 성공 t=2 | 성공 t=4 | 계획 실패 t=5 | 계획 실패 t=10 | 계획 실패 t=10 |
| P. Match Cell.(2) | 성공 t=5 | 성공 t=2 | 성공 t=5 | 성공 t=8 | 계획 실패 t=10 |
| P. Match Cell.(3) | 성공 t=2 | 성공 t=4 | 성공 t=5 | 성공 t=5 | 계획 실패 t=10 |
| P. Match Cell.(4) | 성공 t=4 | 성공 t=4 | 성공 t=5 | 성공 t=5 | 계획 실패 t=10 |
| P. Match Cell.(5) | 계획 실패 t=5 | 성공 t=4 | 계획 실패 t=5 | 성공 t=5 | 계획 실패 t=10 |

## 4. 도메인별 실제 plan

### 먼저 보는 예: Hosting-1의 병렬 실행

| 구현 | 실제 행동 구간 | 결과 |
|---|---|---|
| 00_changmin | `cook` [0→10], `clean` [5→10] | 성공 |
| 01_TP_MCTS | `cook` [0→10], `clean` [5→10] | 성공 |
| 02_HOPS | `cook` [0→10], `clean` [5→10] | 성공 |
| 03_OnPlan | `cook` [0→10], `clean` [5→10] | 성공 |
| 04_RAE_UPOM | `cook` [0→10] | 계획 실패 |

요리와 청소를 실제로 얼마나 겹쳤는지 위 구간으로 확인할 수 있다. RAE의 자동 root method는 요리 완료 후 다음 목표로 넘어간다. 요리를 끝낸 시각이 이미 청소 마감이면 다음 작업을 시작하지 못하며, 이는 입력 파일을 못 읽은 경우와 다르다.

행동 구간 `action[start→end]`는 채택한 시작·종료 이벤트를 연결한 것이다. `미완료`는 종료 이벤트가 기록되지 않았다는 뜻이다. 세 새 변형의 `end:`는 실제 환경에서 완료된 행동이며, `state` 행의 `+/-`는 관측 상태 변화다. `outcome action:index`는 확률 결과의 index로 성공/실패 의미는 입력의 해당 효과표에서 정한다. 효과 없는 tick 단위 wait는 표에서 생략했다. 마지막 시각·미달성 목표로 끝까지 대기한 경우를 확인할 수 있다.

01의 실행 observer는 원본이 실행에 사용한 `update_stn` 호출만 기록한다. 원본 solver 코드는 수정하지 않았다. 01의 실패 최종 명제 상태는 별도 snapshot이 없어 미달성 목표 목록을 추정해 채우지 않는다. 00의 최종 상태는 recorder, 새 세 변형의 최종 상태는 실제 World 관측을 사용한다.

### Stuck Car

가속 페달·돌 배치·밀기·휴식을 조합해 제한 시간 안에 자동차를 꺼낸다. 손·다리 사용 조건과 확률적 결과를 포함한다.

#### Stuck Car(1) — `01_stuck_car_1`

입력: [problem.pddl](../../code/data/paper/01_stuck_car_1/problem.pddl) · 마감 15 · 목표: `car_out`.

<details><summary>00_changmin — 계획 실패 · 마지막 모델 시각 15 · wall 2.08초</summary>

종료 이유: `no_feasible_action`.

최종 미달성 목표: `car_out`.

행동 구간(시작을 선택한 순서):

- `search` `0 → 2`
- `push_gas` `2 → 4`
- `push_car` `4 → 6`
- `push_gas` `6 → 8`
- `place_rock_bad` `8 → 10`
- `rest` `10 → 11`
- `push_car_gas` `11 → 15`
- `rest` `15 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_search` |  |
| 2 | `end_search` |  |
| 2 | `start_push_gas` |  |
| 4 | `end_push_gas` |  |
| 4 | `start_push_car` |  |
| 6 | `end_push_car` |  |
| 6 | `start_push_gas` |  |
| 8 | `end_push_gas` |  |
| 8 | `start_place_rock_bad` |  |
| 10 | `end_place_rock_bad` |  |
| 10 | `start_rest` |  |
| 11 | `end_rest` |  |
| 11 | `start_push_car_gas` |  |
| 15 | `end_push_car_gas` |  |
| 15 | `start_rest` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/01_stuck_car_1/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/01_stuck_car_1/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/01_stuck_car_1/changmin/native/20261027_082931_01_stuck_car_1_83ffab03/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 11 · wall 1.42초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `search` `0 → 2`
- `push_gas` `2 → 4`
- `place_rock_good` `4 → 6`
- `rest` `6 → 7`
- `push_car_gas` `7 → 11`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_search` |  |
| 2 | `end_search` |  |
| 2 | `start_push_gas` |  |
| 4 | `end_push_gas` |  |
| 4 | `start_place_rock_good` |  |
| 6 | `end_place_rock_good` |  |
| 6 | `start_rest` |  |
| 7 | `end_rest` |  |
| 7 | `start_push_car_gas` |  |
| 11 | `end_push_car_gas` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/01_stuck_car_1/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/01_stuck_car_1/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/01_stuck_car_1/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:car_out`.

최종 미달성 목표: `car_out`.

행동 구간(시작을 선택한 순서):

- `push_car` `0 → 2`
- `push_car_gas` `2 → 6`
- `rest` `6 → 7`
- `push_gas` `7 → 9`
- `push_gas` `9 → 11`
- `push_gas` `11 → 13`
- `rest` `13 → 14`
- `rest` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:push_car` |  |
| 0 | `state` | `- free hands` |
| 2 | `end:push_car` |  |
| 2 | `state` | `outcome push_car:1, push_car:1; + free hands` |
| 2 | `start:push_car_gas` |  |
| 2 | `state` | `- free hands, free legs` |
| 6 | `end:push_car_gas` |  |
| 6 | `state` | `outcome push_car_gas:1, push_car_gas:0; + free hands, free legs, tired` |
| 6 | `start:rest` |  |
| 7 | `end:rest` |  |
| 7 | `state` | `- tired` |
| 7 | `start:push_gas` |  |
| 7 | `state` | `- free legs` |
| 9 | `end:push_gas` |  |
| 9 | `state` | `outcome push_gas:1; + free legs` |
| 9 | `start:push_gas` |  |
| 9 | `state` | `- free legs` |
| 11 | `end:push_gas` |  |
| 11 | `state` | `outcome push_gas:1; + free legs` |
| 11 | `start:push_gas` |  |
| 11 | `state` | `- free legs` |
| 13 | `end:push_gas` |  |
| 13 | `state` | `outcome push_gas:1; + free legs` |
| 13 | `start:rest` |  |
| 14 | `end:rest` |  |
| 14 | `start:rest` |  |
| 15 | `end:rest` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/01_stuck_car_1/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/01_stuck_car_1/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/01_stuck_car_1/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 9 · wall 0.68초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `push_gas` `0 → 2`
- `search` `0 → 2`
- `place_rock_good` `2 → 4`
- `push_car_gas` `5 → 9`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:push_gas` |  |
| 0 | `state` | `- free legs` |
| 0 | `start:search` |  |
| 0 | `state` | `- free hands` |
| 2 | `end:push_gas` |  |
| 2 | `end:search` |  |
| 2 | `state` | `outcome push_gas:1, search:1; + free hands, free legs, got_rock good` |
| 2 | `start:place_rock_good` |  |
| 2 | `state` | `- free hands, free legs` |
| 4 | `end:place_rock_good` |  |
| 4 | `state` | `outcome place_rock_good:1; + free hands, free legs, rock_under_car good; - got_rock good` |
| 5 | `start:push_car_gas` |  |
| 5 | `state` | `- free hands, free legs` |
| 9 | `end:push_car_gas` |  |
| 9 | `state` | `outcome push_car_gas:0, push_car_gas:1; + car_out, free hands, free legs` |

원자료: [run.json](../../code/results/benchmark_20261027_all/01_stuck_car_1/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/01_stuck_car_1/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/01_stuck_car_1/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.22초</summary>

종료 이유: `goal_deadline:car_out`.

최종 미달성 목표: `car_out`.

행동 구간(시작을 선택한 순서):

- `push_car_gas` `0 → 4`
- `push_car` `4 → 6`
- `rest` `6 → 7`
- `push_car_gas` `7 → 11`
- `push_car_gas` `11 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:push_car_gas` |  |
| 0 | `state` | `- free hands, free legs` |
| 4 | `end:push_car_gas` |  |
| 4 | `state` | `outcome push_car_gas:1, push_car_gas:1; + free hands, free legs` |
| 4 | `start:push_car` |  |
| 4 | `state` | `- free hands` |
| 6 | `end:push_car` |  |
| 6 | `state` | `outcome push_car:1, push_car:0; + free hands, tired` |
| 6 | `start:rest` |  |
| 7 | `end:rest` |  |
| 7 | `state` | `- tired` |
| 7 | `start:push_car_gas` |  |
| 7 | `state` | `- free hands, free legs` |
| 11 | `end:push_car_gas` |  |
| 11 | `state` | `outcome push_car_gas:1, push_car_gas:1; + free hands, free legs` |
| 11 | `start:push_car_gas` |  |
| 11 | `state` | `- free hands, free legs` |
| 15 | `end:push_car_gas` |  |
| 15 | `state` | `outcome push_car_gas:1, push_car_gas:0; + free hands, free legs, tired` |

원자료: [run.json](../../code/results/benchmark_20261027_all/01_stuck_car_1/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/01_stuck_car_1/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/01_stuck_car_1/rae_upom/accepted.jsonl).

</details>

#### Stuck Car(2) — `02_stuck_car_2`

입력: [problem.pddl](../../code/data/paper/02_stuck_car_2/problem.pddl) · 마감 20 · 목표: `car_out c0`, `car_out c1`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 6 · wall 1.87초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `search_r1` `0 → 2`
- `push_gas_r1_c0` `0 → 2`
- `search_r0` `0 → 2`
- `place_rock_r1_c0_good` `2 → 4`
- `push_gas_r0_c0` `2 → 4`
- `search_r0` `2 → 4`
- `push_car_r0_c1` `4 → 6`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_search_r1` |  |
| 0 | `start_push_gas_r1_c0` |  |
| 0 | `start_search_r0` |  |
| 2 | `end_search_r0` |  |
| 2 | `end_search_r1` |  |
| 2 | `end_push_gas_r1_c0` |  |
| 2 | `start_place_rock_r1_c0_good` |  |
| 2 | `start_push_gas_r0_c0` |  |
| 2 | `start_search_r0` |  |
| 4 | `end_place_rock_r1_c0_good` |  |
| 4 | `end_push_gas_r0_c0` |  |
| 4 | `end_search_r0` |  |
| 4 | `start_push_car_r0_c1` |  |
| 6 | `end_push_car_r0_c1` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/02_stuck_car_2/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/02_stuck_car_2/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/02_stuck_car_2/changmin/native/20261027_082936_02_stuck_car_2_47604fdf/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 13 · wall 2.87초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `search_r1` `0 → 2`
- `search_r0` `0 → 2`
- `push_gas_r0_c0` `2 → 4`
- `search_r0` `2 → 4`
- `place_rock_r1_c0_good` `2 → 4`
- `rest_r1` `4 → 5`
- `place_rock_r0_c1_good` `5 → 7`
- `push_car_r1_c1` `5 → 7`
- `push_car_r1_c0` `7 → 9`
- `push_car_r0_c0` `9 → 11`
- `push_car_r0_c0` `11 → 13`
- `push_car_r1_c1` `11 → 13`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_search_r1` |  |
| 0 | `start_search_r0` |  |
| 2 | `end_search_r0` |  |
| 2 | `start_push_gas_r0_c0` |  |
| 2 | `end_search_r1` |  |
| 2 | `start_search_r0` |  |
| 2 | `start_place_rock_r1_c0_good` |  |
| 4 | `end_place_rock_r1_c0_good` |  |
| 4 | `end_push_gas_r0_c0` |  |
| 4 | `end_search_r0` |  |
| 4 | `start_rest_r1` |  |
| 5 | `end_rest_r1` |  |
| 5 | `start_place_rock_r0_c1_good` |  |
| 5 | `start_push_car_r1_c1` |  |
| 7 | `end_place_rock_r0_c1_good` |  |
| 7 | `end_push_car_r1_c1` |  |
| 7 | `start_push_car_r1_c0` |  |
| 9 | `end_push_car_r1_c0` |  |
| 9 | `start_push_car_r0_c0` |  |
| 11 | `end_push_car_r0_c0` |  |
| 11 | `start_push_car_r0_c0` |  |
| 11 | `start_push_car_r1_c1` |  |
| 13 | `end_push_car_r1_c1` |  |
| 13 | `end_push_car_r0_c0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/02_stuck_car_2/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/02_stuck_car_2/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/02_stuck_car_2/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 20 · wall 0.27초</summary>

종료 이유: `goal_deadline:car_out c1`.

최종 미달성 목표: `car_out c0`, `car_out c1`.

행동 구간(시작을 선택한 순서):

- `push_car_r0_c0` `0 → 2`
- `push_gas_r0_c1` `0 → 2`
- `push_car_r0_c0` `2 → 4`
- `push_car_r1_c1` `2 → 4`
- `push_car_r0_c1` `4 → 6`
- `push_car_r1_c0` `4 → 6`
- `push_gas_r0_c0` `6 → 8`
- `push_car_gas_r1_c1` `6 → 10`
- `push_car_gas_r0_c0` `8 → 12`
- `push_gas_r1_c1` `10 → 12`
- `rest_r0` `12 → 13`
- `push_gas_r1_c1` `12 → 14`
- `push_gas_r0_c0` `13 → 15`
- `push_gas_r1_c0` `14 → 16`
- `push_car_gas_r0_c1` `15 → 19`
- `push_car_gas_r1_c0` `16 → 20`
- `rest_r0` `19 → 20`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:push_car_r0_c0` |  |
| 0 | `state` | `- free r0 hands` |
| 0 | `start:push_gas_r0_c1` |  |
| 0 | `state` | `- free r0 legs` |
| 2 | `end:push_car_r0_c0` |  |
| 2 | `end:push_gas_r0_c1` |  |
| 2 | `state` | `outcome push_car_r0_c0:1, push_car_r0_c0:1, push_gas_r0_c1:1; + free r0 hands, free r0 legs` |
| 2 | `start:push_car_r0_c0` |  |
| 2 | `state` | `- free r0 hands` |
| 2 | `start:push_car_r1_c1` |  |
| 2 | `state` | `- free r1 hands` |
| 4 | `end:push_car_r0_c0` |  |
| 4 | `end:push_car_r1_c1` |  |
| 4 | `state` | `outcome push_car_r0_c0:1, push_car_r0_c0:1, push_car_r1_c1:1, push_car_r1_c1:1; + free r0 hands, free r1 hands` |
| 4 | `start:push_car_r0_c1` |  |
| 4 | `state` | `- free r0 hands` |
| 4 | `start:push_car_r1_c0` |  |
| 4 | `state` | `- free r1 hands` |
| 6 | `end:push_car_r0_c1` |  |
| 6 | `end:push_car_r1_c0` |  |
| 6 | `state` | `outcome push_car_r0_c1:1, push_car_r0_c1:1, push_car_r1_c0:1, push_car_r1_c0:1; + free r0 hands, free r1 hands` |
| 6 | `start:push_gas_r0_c0` |  |
| 6 | `state` | `- free r0 legs` |
| 6 | `start:push_car_gas_r1_c1` |  |
| 6 | `state` | `- free r1 hands, free r1 legs` |
| 8 | `end:push_gas_r0_c0` |  |
| 8 | `state` | `outcome push_gas_r0_c0:1; + free r0 legs` |
| 8 | `start:push_car_gas_r0_c0` |  |
| 8 | `state` | `- free r0 hands, free r0 legs` |
| 10 | `end:push_car_gas_r1_c1` |  |
| 10 | `state` | `outcome push_car_gas_r1_c1:1, push_car_gas_r1_c1:1; + free r1 hands, free r1 legs` |
| 10 | `start:push_gas_r1_c1` |  |
| 10 | `state` | `- free r1 legs` |
| 12 | `end:push_car_gas_r0_c0` |  |
| 12 | `end:push_gas_r1_c1` |  |
| 12 | `state` | `outcome push_car_gas_r0_c0:1, push_car_gas_r0_c0:0, push_gas_r1_c1:1; + free r0 hands, free r0 legs, free r1 legs, tired r0` |
| 12 | `start:rest_r0` |  |
| 12 | `start:push_gas_r1_c1` |  |
| 12 | `state` | `- free r1 legs` |
| 13 | `end:rest_r0` |  |
| 13 | `state` | `- tired r0` |
| 13 | `start:push_gas_r0_c0` |  |
| 13 | `state` | `- free r0 legs` |
| 14 | `end:push_gas_r1_c1` |  |
| 14 | `state` | `outcome push_gas_r1_c1:1; + free r1 legs` |
| 14 | `start:push_gas_r1_c0` |  |
| 14 | `state` | `- free r1 legs` |
| 15 | `end:push_gas_r0_c0` |  |
| 15 | `state` | `outcome push_gas_r0_c0:1; + free r0 legs` |
| 15 | `start:push_car_gas_r0_c1` |  |
| 15 | `state` | `- free r0 hands, free r0 legs` |
| 16 | `end:push_gas_r1_c0` |  |
| 16 | `state` | `outcome push_gas_r1_c0:1; + free r1 legs` |
| 16 | `start:push_car_gas_r1_c0` |  |
| 16 | `state` | `- free r1 hands, free r1 legs` |
| 19 | `end:push_car_gas_r0_c1` |  |
| 19 | `state` | `outcome push_car_gas_r0_c1:1, push_car_gas_r0_c1:1; + free r0 hands, free r0 legs` |
| 19 | `start:rest_r0` |  |
| 20 | `end:push_car_gas_r1_c0` |  |
| 20 | `end:rest_r0` |  |
| 20 | `state` | `outcome push_car_gas_r1_c0:1, push_car_gas_r1_c0:1; + free r1 hands, free r1 legs` |

원자료: [run.json](../../code/results/benchmark_20261027_all/02_stuck_car_2/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/02_stuck_car_2/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/02_stuck_car_2/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 계획 실패 · 마지막 모델 시각 20 · wall 3.59초</summary>

종료 이유: `goal_deadline:car_out c0`.

최종 미달성 목표: `car_out c0`.

행동 구간(시작을 선택한 순서):

- `push_car_r0_c0` `0 → 2`
- `search_r1` `1 → 3`
- `push_gas_r0_c0` `1 → 3`
- `push_gas_r1_c1` `1 → 3`
- `push_car_gas_r0_c1` `3 → 7`
- `place_rock_r1_c0_good` `3 → 5`
- `push_car_r1_c1` `5 → 7`
- `push_gas_r1_c0` `6 → 8`
- `rest_r0` `8 → 9`
- `push_car_r1_c1` `8 → 10`
- `push_gas_r1_c1` `8 → 10`
- `rest_r1` `10 → 11`
- `push_gas_r0_c1` `10 → 12`
- `search_r0` `10 → 12`
- `push_car_gas_r1_c1` `11 → 15`
- `place_rock_r0_c1_good` `12 → 14`
- `push_car_gas_r0_c0` `14 → 18`
- `push_car_gas_r1_c1` `15 → 19`
- `rest_r1` `19 → 20`
- `rest_r0` `19 → 20`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:push_car_r0_c0` |  |
| 0 | `state` | `- free r0 hands` |
| 1 | `start:search_r1` |  |
| 1 | `state` | `- free r1 hands` |
| 1 | `start:push_gas_r0_c0` |  |
| 1 | `state` | `- free r0 legs` |
| 1 | `start:push_gas_r1_c1` |  |
| 1 | `state` | `- free r1 legs` |
| 2 | `end:push_car_r0_c0` |  |
| 2 | `state` | `outcome push_car_r0_c0:1, push_car_r0_c0:1; + free r0 hands` |
| 3 | `end:search_r1` |  |
| 3 | `end:push_gas_r0_c0` |  |
| 3 | `end:push_gas_r1_c1` |  |
| 3 | `state` | `outcome push_gas_r0_c0:1, push_gas_r1_c1:1, search_r1:1; + free r0 legs, free r1 hands, free r1 legs, got_rock r1 good` |
| 3 | `start:push_car_gas_r0_c1` |  |
| 3 | `state` | `- free r0 hands, free r0 legs` |
| 3 | `start:place_rock_r1_c0_good` |  |
| 3 | `state` | `- free r1 hands, free r1 legs` |
| 5 | `end:place_rock_r1_c0_good` |  |
| 5 | `state` | `outcome place_rock_r1_c0_good:1; + free r1 hands, free r1 legs, rock_under_car c0 good; - got_rock r1 good` |
| 5 | `start:push_car_r1_c1` |  |
| 5 | `state` | `- free r1 hands` |
| 6 | `start:push_gas_r1_c0` |  |
| 6 | `state` | `- free r1 legs` |
| 7 | `end:push_car_gas_r0_c1` |  |
| 7 | `end:push_car_r1_c1` |  |
| 7 | `state` | `outcome push_car_gas_r0_c1:1, push_car_gas_r0_c1:0, push_car_r1_c1:1, push_car_r1_c1:1; + free r0 hands, free r0 legs, free r1 hands, tired r0` |
| 8 | `end:push_gas_r1_c0` |  |
| 8 | `state` | `outcome push_gas_r1_c0:1; + free r1 legs` |
| 8 | `start:rest_r0` |  |
| 8 | `start:push_car_r1_c1` |  |
| 8 | `state` | `- free r1 hands` |
| 8 | `start:push_gas_r1_c1` |  |
| 8 | `state` | `- free r1 legs` |
| 9 | `end:rest_r0` |  |
| 9 | `state` | `- tired r0` |
| 10 | `end:push_car_r1_c1` |  |
| 10 | `end:push_gas_r1_c1` |  |
| 10 | `state` | `outcome push_car_r1_c1:1, push_car_r1_c1:0, push_gas_r1_c1:1; + free r1 hands, free r1 legs, tired r1` |
| 10 | `start:rest_r1` |  |
| 10 | `start:push_gas_r0_c1` |  |
| 10 | `state` | `- free r0 legs` |
| 10 | `start:search_r0` |  |
| 10 | `state` | `- free r0 hands` |
| 11 | `end:rest_r1` |  |
| 11 | `state` | `- tired r1` |
| 11 | `start:push_car_gas_r1_c1` |  |
| 11 | `state` | `- free r1 hands, free r1 legs` |
| 12 | `end:push_gas_r0_c1` |  |
| 12 | `end:search_r0` |  |
| 12 | `state` | `outcome push_gas_r0_c1:1, search_r0:1; + free r0 hands, free r0 legs, got_rock r0 good` |
| 12 | `start:place_rock_r0_c1_good` |  |
| 12 | `state` | `- free r0 hands, free r0 legs` |
| 14 | `end:place_rock_r0_c1_good` |  |
| 14 | `state` | `outcome place_rock_r0_c1_good:1; + free r0 hands, free r0 legs, rock_under_car c1 good; - got_rock r0 good` |
| 14 | `start:push_car_gas_r0_c0` |  |
| 14 | `state` | `- free r0 hands, free r0 legs` |
| 15 | `end:push_car_gas_r1_c1` |  |
| 15 | `state` | `outcome push_car_gas_r1_c1:1, push_car_gas_r1_c1:1; + free r1 hands, free r1 legs` |
| 15 | `start:push_car_gas_r1_c1` |  |
| 15 | `state` | `- free r1 hands, free r1 legs` |
| 18 | `end:push_car_gas_r0_c0` |  |
| 18 | `state` | `outcome push_car_gas_r0_c0:1, push_car_gas_r0_c0:0; + free r0 hands, free r0 legs, tired r0` |
| 19 | `end:push_car_gas_r1_c1` |  |
| 19 | `state` | `outcome push_car_gas_r1_c1:0, push_car_gas_r1_c1:1; + car_out c1, free r1 hands, free r1 legs` |
| 19 | `start:rest_r1` |  |
| 19 | `start:rest_r0` |  |
| 20 | `end:rest_r1` |  |
| 20 | `end:rest_r0` |  |
| 20 | `state` | `- tired r0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/02_stuck_car_2/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/02_stuck_car_2/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/02_stuck_car_2/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 20 · wall 0.73초</summary>

종료 이유: `goal_deadline:car_out c1`.

최종 미달성 목표: `car_out c0`, `car_out c1`.

행동 구간(시작을 선택한 순서):

- `push_car_gas_r1_c0` `0 → 4`
- `push_car_gas_r0_c0` `4 → 8`
- `push_car_gas_r1_c0` `8 → 12`
- `rest_r0` `12 → 13`
- `push_car_r0_c1` `13 → 15`
- `rest_r0` `16 → 17`
- `push_car_r0_c0` `17 → 19`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:push_car_gas_r1_c0` |  |
| 0 | `state` | `- free r1 hands, free r1 legs` |
| 4 | `end:push_car_gas_r1_c0` |  |
| 4 | `state` | `outcome push_car_gas_r1_c0:1, push_car_gas_r1_c0:1; + free r1 hands, free r1 legs` |
| 4 | `start:push_car_gas_r0_c0` |  |
| 4 | `state` | `- free r0 hands, free r0 legs` |
| 8 | `end:push_car_gas_r0_c0` |  |
| 8 | `state` | `outcome push_car_gas_r0_c0:1, push_car_gas_r0_c0:0; + free r0 hands, free r0 legs, tired r0` |
| 8 | `start:push_car_gas_r1_c0` |  |
| 8 | `state` | `- free r1 hands, free r1 legs` |
| 12 | `end:push_car_gas_r1_c0` |  |
| 12 | `state` | `outcome push_car_gas_r1_c0:1, push_car_gas_r1_c0:1; + free r1 hands, free r1 legs` |
| 12 | `start:rest_r0` |  |
| 13 | `end:rest_r0` |  |
| 13 | `state` | `- tired r0` |
| 13 | `start:push_car_r0_c1` |  |
| 13 | `state` | `- free r0 hands` |
| 15 | `end:push_car_r0_c1` |  |
| 15 | `state` | `outcome push_car_r0_c1:1, push_car_r0_c1:0; + free r0 hands, tired r0` |
| 16 | `start:rest_r0` |  |
| 17 | `end:rest_r0` |  |
| 17 | `state` | `- tired r0` |
| 17 | `start:push_car_r0_c0` |  |
| 17 | `state` | `- free r0 hands` |
| 19 | `end:push_car_r0_c0` |  |
| 19 | `state` | `outcome push_car_r0_c0:1, push_car_r0_c0:1; + free r0 hands` |

원자료: [run.json](../../code/results/benchmark_20261027_all/02_stuck_car_2/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/02_stuck_car_2/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/02_stuck_car_2/rae_upom/accepted.jsonl).

</details>

### Hosting

손님 도착 전 음식 준비와 청소를 끝낸다. 마감 안에 끝내려면 작업의 동시 실행이 필요할 수 있다.

#### Hosting-1 — `03_hosting_1`

입력: [problem.pddl](../../code/data/paper/03_hosting_1/problem.pddl) · 마감 10 · 목표: `foodready`, `houseclean`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 10 · wall 0.82초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`
- `clean` `5 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_cook` |  |
| 5 | `start_clean` |  |
| 10 | `end_cook` |  |
| 10 | `end_clean` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/03_hosting_1/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/03_hosting_1/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/03_hosting_1/changmin/native/20261027_082945_03_hosting_1_e7d2e21b/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 10 · wall 0.77초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`
- `clean` `5 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_cook` |  |
| 5 | `start_clean` |  |
| 10 | `end_cook` |  |
| 10 | `end_clean` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/03_hosting_1/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/03_hosting_1/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/03_hosting_1/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 10 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`
- `clean` `5 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:cook` |  |
| 5 | `start:clean` |  |
| 10 | `end:cook` |  |
| 10 | `end:clean` |  |
| 10 | `state` | `+ foodready, houseclean` |

원자료: [run.json](../../code/results/benchmark_20261027_all/03_hosting_1/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/03_hosting_1/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/03_hosting_1/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 10 · wall 0.32초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`
- `clean` `5 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:cook` |  |
| 5 | `start:clean` |  |
| 10 | `end:cook` |  |
| 10 | `end:clean` |  |
| 10 | `state` | `+ foodready, houseclean` |

원자료: [run.json](../../code/results/benchmark_20261027_all/03_hosting_1/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/03_hosting_1/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/03_hosting_1/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.17초</summary>

종료 이유: `goal_deadline:houseclean`.

최종 미달성 목표: `houseclean`.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:cook` |  |
| 10 | `end:cook` |  |
| 10 | `state` | `+ foodready` |

원자료: [run.json](../../code/results/benchmark_20261027_all/03_hosting_1/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/03_hosting_1/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/03_hosting_1/rae_upom/accepted.jsonl).

</details>

#### Hosting-2 — `20_hosting_2`

입력: [problem.pddl](../../code/data/paper/20_hosting_2/problem.pddl) · 마감 10 · 목표: `foodready`, `houseclean`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 10 · wall 1.47초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_light` `0 → 8`
- `cook` `0 → 10`
- `find_broom` `0 → 2`
- `find_broom` `2 → 4`
- `clean` `5 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_turn_on_light` |  |
| 0 | `start_cook` |  |
| 0 | `start_find_broom` |  |
| 2 | `end_find_broom` |  |
| 2 | `start_find_broom` |  |
| 4 | `end_find_broom` |  |
| 5 | `start_clean` |  |
| 8 | `end_turn_on_light` |  |
| 10 | `end_cook` |  |
| 10 | `end_clean` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/20_hosting_2/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/20_hosting_2/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/20_hosting_2/changmin/native/20261027_083434_20_hosting_2_9c50b4c4/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 10 · wall 1.22초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_light` `0 → 8`
- `find_broom` `0 → 2`
- `cook` `0 → 10`
- `clean` `5 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_turn_on_light` |  |
| 0 | `start_find_broom` |  |
| 0 | `start_cook` |  |
| 2 | `end_find_broom` |  |
| 5 | `start_clean` |  |
| 8 | `end_turn_on_light` |  |
| 10 | `end_cook` |  |
| 10 | `end_clean` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/20_hosting_2/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/20_hosting_2/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/20_hosting_2/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 10 · wall 0.17초</summary>

종료 이유: `goal_deadline:houseclean`.

최종 미달성 목표: `houseclean`.

행동 구간(시작을 선택한 순서):

- `turn_on_light` `0 → 8`
- `find_broom` `0 → 2`
- `cook` `0 → 10`
- `find_broom` `2 → 4`
- `find_broom` `4 → 6`
- `find_broom` `6 → 8`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:turn_on_light` |  |
| 0 | `state` | `+ lighton` |
| 0 | `start:find_broom` |  |
| 0 | `start:cook` |  |
| 2 | `end:find_broom` |  |
| 2 | `state` | `outcome find_broom:1` |
| 2 | `start:find_broom` |  |
| 4 | `end:find_broom` |  |
| 4 | `state` | `outcome find_broom:1` |
| 4 | `start:find_broom` |  |
| 6 | `end:find_broom` |  |
| 6 | `state` | `outcome find_broom:0; + found_broom` |
| 6 | `start:find_broom` |  |
| 8 | `end:turn_on_light` |  |
| 8 | `end:find_broom` |  |
| 8 | `state` | `outcome find_broom:0; - lighton` |
| 10 | `end:cook` |  |
| 10 | `state` | `+ foodready` |

원자료: [run.json](../../code/results/benchmark_20261027_all/20_hosting_2/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/20_hosting_2/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/20_hosting_2/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 계획 실패 · 마지막 모델 시각 10 · wall 0.47초</summary>

종료 이유: `goal_deadline:houseclean`.

최종 미달성 목표: `houseclean`.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`
- `turn_on_light` `0 → 8`
- `find_broom` `2 → 4`
- `find_broom` `6 → 8`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:cook` |  |
| 0 | `start:turn_on_light` |  |
| 0 | `state` | `+ lighton` |
| 2 | `start:find_broom` |  |
| 4 | `end:find_broom` |  |
| 4 | `state` | `outcome find_broom:1` |
| 6 | `start:find_broom` |  |
| 8 | `end:turn_on_light` |  |
| 8 | `end:find_broom` |  |
| 8 | `state` | `outcome find_broom:1; - lighton` |
| 10 | `end:cook` |  |
| 10 | `state` | `+ foodready` |

원자료: [run.json](../../code/results/benchmark_20261027_all/20_hosting_2/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/20_hosting_2/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/20_hosting_2/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.17초</summary>

종료 이유: `goal_deadline:houseclean`.

최종 미달성 목표: `houseclean`.

행동 구간(시작을 선택한 순서):

- `cook` `0 → 10`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:cook` |  |
| 10 | `end:cook` |  |
| 10 | `state` | `+ foodready` |

원자료: [run.json](../../code/results/benchmark_20261027_all/20_hosting_2/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/20_hosting_2/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/20_hosting_2/rae_upom/accepted.jsonl).

</details>

### NASA Rover

로버의 이동·채취·분석·촬영·통신을 연결해 수집 정보를 전송한다. 로버 수에 따라 행동·조건 수가 증가한다.

#### Nasa Rover(1) — `04_nasa_rover_1`

입력: [problem.pddl](../../code/data/paper/04_nasa_rover_1/problem.pddl) · 마감 35 · 목표: `communicated_image_data o0`, `communicated_rock_data x0`, `communicated_rock_data x1`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 33 · wall 6.74초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_dropping_s1` `0 → 1`
- `turn_on_good_hand_h0_x0` `0 → 1`
- `calibrate_c0_o0` `0 → 4`
- `turn_on_hand_h1_x1` `0 → 0`
- `turn_on_hand_h1_x1` `0 → 0`
- `turn_on_dropping_s0` `0 → 1`
- `drop_s0` `1 → 4`
- `take_image_r0_o0_c0` `4 → 10`
- `turn_on_dropping_s0` `9 → 10`
- `drop_s0` `10 → 13`
- `turn_on_dropping_s0` `13 → 14`
- `drop_s1` `13 → 16`
- `calibrate_c0_o0` `13 → 17`
- `sample_rock_good_r0_s1_x0_h0` `16 → 21`
- `drop_s0` `18 → 21`
- `take_image_r0_o0_c0` `18 → 24`
- `turn_on_dropping_s1` `21 → 22`
- `turn_on_good_hand_h0_x1` `21 → 22`
- `turn_on_dropping_s0` `22 → 23`
- `communicate_rock_data_r0_x0` `22 → 24`
- `drop_s1` `22 → 25`
- `drop_s0` `23 → 26`
- `communicate_image_data_r0_o0` `24 → 26`
- `calibrate_c0_o0` `24 → 28`
- `turn_on_dropping_s1` `25 → 26`
- `drop_s1` `26 → 29`
- `sample_rock_good_r0_s0_x1_h0` `26 → 31`
- `turn_on_dropping_s0` `31 → 32`
- `communicate_rock_data_r0_x1` `31 → 33`
- `turn_on_good_hand_h0_x1` `31 → 32`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_turn_on_dropping_s1` |  |
| 0 | `start_turn_on_good_hand_h0_x0` |  |
| 0 | `start_calibrate_c0_o0` |  |
| 0 | `turn_on_hand_h1_x1` |  |
| 0 | `turn_on_hand_h1_x1` |  |
| 0 | `start_turn_on_dropping_s0` |  |
| 1 | `end_turn_on_dropping_s1` |  |
| 1 | `end_turn_on_dropping_s0` |  |
| 1 | `end_turn_on_good_hand_h0_x0` |  |
| 1 | `start_drop_s0` |  |
| 4 | `end_calibrate_c0_o0` |  |
| 4 | `end_drop_s0` |  |
| 4 | `start_take_image_r0_o0_c0` |  |
| 9 | `start_turn_on_dropping_s0` |  |
| 10 | `end_turn_on_dropping_s0` |  |
| 10 | `end_take_image_r0_o0_c0` |  |
| 10 | `start_drop_s0` |  |
| 13 | `end_drop_s0` |  |
| 13 | `start_turn_on_dropping_s0` |  |
| 13 | `start_drop_s1` |  |
| 13 | `start_calibrate_c0_o0` |  |
| 14 | `end_turn_on_dropping_s0` |  |
| 16 | `end_drop_s1` |  |
| 16 | `start_sample_rock_good_r0_s1_x0_h0` |  |
| 17 | `end_calibrate_c0_o0` |  |
| 18 | `start_drop_s0` |  |
| 18 | `start_take_image_r0_o0_c0` |  |
| 21 | `end_sample_rock_good_r0_s1_x0_h0` |  |
| 21 | `start_turn_on_dropping_s1` |  |
| 21 | `start_turn_on_good_hand_h0_x1` |  |
| 21 | `end_drop_s0` |  |
| 22 | `end_turn_on_dropping_s1` |  |
| 22 | `start_turn_on_dropping_s0` |  |
| 22 | `end_turn_on_good_hand_h0_x1` |  |
| 22 | `start_communicate_rock_data_r0_x0` |  |
| 22 | `start_drop_s1` |  |
| 23 | `end_turn_on_dropping_s0` |  |
| 23 | `start_drop_s0` |  |
| 24 | `end_communicate_rock_data_r0_x0` |  |
| 24 | `end_take_image_r0_o0_c0` |  |
| 24 | `start_communicate_image_data_r0_o0` |  |
| 24 | `start_calibrate_c0_o0` |  |
| 25 | `end_drop_s1` |  |
| 25 | `start_turn_on_dropping_s1` |  |
| 26 | `end_communicate_image_data_r0_o0` |  |
| 26 | `end_turn_on_dropping_s1` |  |
| 26 | `start_drop_s1` |  |
| 26 | `end_drop_s0` |  |
| 26 | `start_sample_rock_good_r0_s0_x1_h0` |  |
| 28 | `end_calibrate_c0_o0` |  |
| 29 | `end_drop_s1` |  |
| 31 | `end_sample_rock_good_r0_s0_x1_h0` |  |
| 31 | `start_turn_on_dropping_s0` |  |
| 31 | `start_communicate_rock_data_r0_x1` |  |
| 31 | `start_turn_on_good_hand_h0_x1` |  |
| 32 | `end_turn_on_dropping_s0` |  |
| 32 | `end_turn_on_good_hand_h0_x1` |  |
| 33 | `end_communicate_rock_data_r0_x1` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/04_nasa_rover_1/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/04_nasa_rover_1/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/04_nasa_rover_1/changmin/native/20261027_082947_04_nasa_rover_1_6bb328fd/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 24 · wall 4.90초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_hand_h1_x0` `0 → 0`
- `turn_on_good_hand_h0_x1` `0 → 1`
- `sample_rock_r0_s0_x0_h1` `0 → 10`
- `turn_on_dropping_s1` `0 → 1`
- `calibrate_c0_o0` `0 → 4`
- `drop_s1` `1 → 4`
- `turn_on_dropping_s1` `9 → 10`
- `sample_rock_good_r0_s0_x1_h0` `10 → 15`
- `take_image_r0_o0_c0` `10 → 16`
- `drop_s1` `12 → 15`
- `turn_on_good_hand_h0_x0` `15 → 16`
- `turn_on_dropping_s0` `15 → 16`
- `communicate_rock_data_r0_x1` `15 → 17`
- `sample_rock_good_r0_s1_x0_h0` `16 → 21`
- `drop_s0` `16 → 19`
- `calibrate_c0_o0` `16 → 20`
- `communicate_rock_data_r0_x1` `20 → 22`
- `turn_on_good_hand_h0_x0` `21 → 22`
- `communicate_image_data_r0_o0` `21 → 23`
- `turn_on_dropping_s1` `22 → 23`
- `communicate_rock_data_r0_x0` `22 → 24`
- `sample_rock_r0_s0_x0_h1` `23 → 미완료`
- `drop_s1` `23 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `turn_on_hand_h1_x0` |  |
| 0 | `start_turn_on_good_hand_h0_x1` |  |
| 0 | `start_sample_rock_r0_s0_x0_h1` |  |
| 0 | `start_turn_on_dropping_s1` |  |
| 0 | `start_calibrate_c0_o0` |  |
| 1 | `end_turn_on_dropping_s1` |  |
| 1 | `start_drop_s1` |  |
| 1 | `end_turn_on_good_hand_h0_x1` |  |
| 4 | `end_calibrate_c0_o0` |  |
| 4 | `end_drop_s1` |  |
| 9 | `start_turn_on_dropping_s1` |  |
| 10 | `end_sample_rock_r0_s0_x0_h1` |  |
| 10 | `end_turn_on_dropping_s1` |  |
| 10 | `start_sample_rock_good_r0_s0_x1_h0` |  |
| 10 | `start_take_image_r0_o0_c0` |  |
| 12 | `start_drop_s1` |  |
| 15 | `end_sample_rock_good_r0_s0_x1_h0` |  |
| 15 | `start_turn_on_good_hand_h0_x0` |  |
| 15 | `end_drop_s1` |  |
| 15 | `start_turn_on_dropping_s0` |  |
| 15 | `start_communicate_rock_data_r0_x1` |  |
| 16 | `end_turn_on_good_hand_h0_x0` |  |
| 16 | `start_sample_rock_good_r0_s1_x0_h0` |  |
| 16 | `end_turn_on_dropping_s0` |  |
| 16 | `start_drop_s0` |  |
| 16 | `end_take_image_r0_o0_c0` |  |
| 16 | `start_calibrate_c0_o0` |  |
| 17 | `end_communicate_rock_data_r0_x1` |  |
| 19 | `end_drop_s0` |  |
| 20 | `end_calibrate_c0_o0` |  |
| 20 | `start_communicate_rock_data_r0_x1` |  |
| 21 | `end_sample_rock_good_r0_s1_x0_h0` |  |
| 21 | `start_turn_on_good_hand_h0_x0` |  |
| 21 | `start_communicate_image_data_r0_o0` |  |
| 22 | `end_communicate_rock_data_r0_x1` |  |
| 22 | `start_turn_on_dropping_s1` |  |
| 22 | `start_communicate_rock_data_r0_x0` |  |
| 22 | `end_turn_on_good_hand_h0_x0` |  |
| 23 | `end_communicate_image_data_r0_o0` |  |
| 23 | `start_sample_rock_r0_s0_x0_h1` |  |
| 23 | `end_turn_on_dropping_s1` |  |
| 23 | `start_drop_s1` |  |
| 24 | `end_communicate_rock_data_r0_x0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/04_nasa_rover_1/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/04_nasa_rover_1/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/04_nasa_rover_1/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 22 · wall 1.25초</summary>

종료 이유: `invariant_violation:sample_rock_good_r0_s1_x0_h0`.

최종 미달성 목표: `communicated_image_data o0`, `communicated_rock_data x0`, `communicated_rock_data x1`.

행동 구간(시작을 선택한 순서):

- `calibrate_c0_o0` `0 → 4`
- `turn_on_dropping_s0` `1 → 2`
- `drop_s0` `4 → 7`
- `calibrate_c0_o0` `4 → 8`
- `turn_on_dropping_s0` `5 → 6`
- `turn_on_dropping_s0` `7 → 8`
- `drop_s0` `8 → 11`
- `calibrate_c0_o0` `10 → 14`
- `turn_on_dropping_s0` `12 → 13`
- `turn_on_dropping_s1` `12 → 13`
- `turn_on_good_hand_h0_x0` `12 → 13`
- `drop_s0` `14 → 17`
- `drop_s1` `14 → 17`
- `sample_rock_good_r0_s0_x0_h0` `17 → 22`
- `sample_rock_good_r0_s1_x0_h0` `20 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:calibrate_c0_o0` |  |
| 1 | `start:turn_on_dropping_s0` |  |
| 1 | `state` | `- free_s s0` |
| 2 | `end:turn_on_dropping_s0` |  |
| 2 | `state` | `+ free_s s0, ready_to_drop s0` |
| 4 | `end:calibrate_c0_o0` |  |
| 4 | `state` | `+ calibrated c0 o0` |
| 4 | `start:drop_s0` |  |
| 4 | `start:calibrate_c0_o0` |  |
| 5 | `start:turn_on_dropping_s0` |  |
| 5 | `state` | `- free_s s0` |
| 6 | `end:turn_on_dropping_s0` |  |
| 6 | `state` | `+ free_s s0` |
| 7 | `end:drop_s0` |  |
| 7 | `state` | `- ready_to_drop s0` |
| 7 | `start:turn_on_dropping_s0` |  |
| 7 | `state` | `- free_s s0` |
| 8 | `end:calibrate_c0_o0` |  |
| 8 | `end:turn_on_dropping_s0` |  |
| 8 | `state` | `+ free_s s0, ready_to_drop s0` |
| 8 | `start:drop_s0` |  |
| 10 | `start:calibrate_c0_o0` |  |
| 11 | `end:drop_s0` |  |
| 11 | `state` | `- ready_to_drop s0` |
| 12 | `start:turn_on_dropping_s0` |  |
| 12 | `state` | `- free_s s0` |
| 12 | `start:turn_on_dropping_s1` |  |
| 12 | `state` | `- free_s s1` |
| 12 | `start:turn_on_good_hand_h0_x0` |  |
| 12 | `state` | `- free_h h0` |
| 13 | `end:turn_on_dropping_s0` |  |
| 13 | `end:turn_on_dropping_s1` |  |
| 13 | `end:turn_on_good_hand_h0_x0` |  |
| 13 | `state` | `+ free_s s0, free_s s1, ready h0 x0, ready_to_drop s0, ready_to_drop s1` |
| 14 | `end:calibrate_c0_o0` |  |
| 14 | `start:drop_s0` |  |
| 14 | `start:drop_s1` |  |
| 17 | `end:drop_s0` |  |
| 17 | `end:drop_s1` |  |
| 17 | `state` | `- ready_to_drop s0, ready_to_drop s1` |
| 17 | `start:sample_rock_good_r0_s0_x0_h0` |  |
| 17 | `state` | `- free_s s0` |
| 20 | `start:sample_rock_good_r0_s1_x0_h0` |  |
| 20 | `state` | `- free_s s1` |
| 22 | `end:sample_rock_good_r0_s0_x0_h0` |  |
| 22 | `state` | `outcome sample_rock_good_r0_s0_x0_h0:0; + free_h h0, free_s s0, full s0, have_rock_analysis r0 x0; - ready h0 x0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/04_nasa_rover_1/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/04_nasa_rover_1/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/04_nasa_rover_1/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 35 · wall 9.81초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_good_hand_h0_x0` `0 → 1`
- `sample_rock_good_r0_s0_x0_h0` `1 → 6`
- `turn_on_hand_h1_x1` `1 → 1`
- `sample_rock_good_r0_s1_x0_h0` `1 → 6`
- `calibrate_c0_o0` `1 → 5`
- `turn_on_hand_h1_x1` `2 → 2`
- `turn_on_good_hand_h0_x1` `6 → 7`
- `turn_on_dropping_s1` `6 → 7`
- `communicate_rock_data_r0_x0` `6 → 8`
- `take_image_r0_o0_c0` `6 → 12`
- `turn_on_dropping_s0` `6 → 7`
- `calibrate_c0_o0` `6 → 10`
- `drop_s0` `7 → 10`
- `drop_s1` `9 → 12`
- `turn_on_dropping_s1` `9 → 10`
- `turn_on_dropping_s0` `9 → 10`
- `communicate_rock_data_r0_x0` `9 → 11`
- `turn_on_dropping_s0` `10 → 11`
- `calibrate_c0_o0` `11 → 15`
- `turn_on_dropping_s0` `11 → 12`
- `communicate_rock_data_r0_x0` `11 → 13`
- `turn_on_dropping_s1` `11 → 12`
- `drop_s0` `11 → 14`
- `turn_on_dropping_s1` `12 → 13`
- `turn_on_dropping_s0` `13 → 14`
- `turn_on_dropping_s1` `13 → 14`
- `communicate_rock_data_r0_x0` `13 → 15`
- `drop_s1` `13 → 16`
- `communicate_image_data_r0_o0` `13 → 15`
- `drop_s0` `14 → 17`
- `communicate_rock_data_r0_x0` `15 → 17`
- `sample_rock_good_r0_s1_x1_h0` `16 → 21`
- `turn_on_dropping_s0` `16 → 17`
- `communicate_image_data_r0_o0` `17 → 19`
- `communicate_rock_data_r0_x0` `17 → 19`
- `calibrate_c0_o0` `17 → 21`
- `take_image_r0_o0_c0` `18 → 24`
- `turn_on_dropping_s0` `18 → 19`
- `drop_s0` `20 → 23`
- `communicate_rock_data_r0_x0` `20 → 22`
- `communicate_image_data_r0_o0` `20 → 22`
- `communicate_rock_data_r0_x1` `22 → 24`
- `turn_on_dropping_s1` `22 → 23`
- `turn_on_good_hand_h0_x0` `22 → 23`
- `communicate_image_data_r0_o0` `22 → 24`
- `turn_on_dropping_s0` `22 → 23`
- `drop_s1` `25 → 28`
- `turn_on_dropping_s0` `25 → 26`
- `communicate_rock_data_r0_x1` `25 → 27`
- `calibrate_c0_o0` `25 → 29`
- `communicate_image_data_r0_o0` `27 → 29`
- `turn_on_dropping_s1` `27 → 28`
- `drop_s0` `27 → 30`
- `communicate_rock_data_r0_x1` `27 → 29`
- `turn_on_dropping_s0` `28 → 29`
- `turn_on_dropping_s1` `29 → 30`
- `calibrate_c0_o0` `29 → 33`
- `turn_on_dropping_s0` `30 → 31`
- `communicate_image_data_r0_o0` `30 → 32`
- `communicate_rock_data_r0_x1` `31 → 33`
- `turn_on_dropping_s0` `31 → 32`
- `communicate_image_data_r0_o0` `32 → 34`
- `communicate_rock_data_r0_x1` `33 → 35`
- `turn_on_dropping_s1` `34 → 35`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:turn_on_good_hand_h0_x0` |  |
| 0 | `state` | `- free_h h0` |
| 1 | `end:turn_on_good_hand_h0_x0` |  |
| 1 | `state` | `+ ready h0 x0` |
| 1 | `start:sample_rock_good_r0_s0_x0_h0` |  |
| 1 | `state` | `- free_s s0` |
| 1 | `start:turn_on_hand_h1_x1` |  |
| 1 | `state` | `outcome turn_on_hand_h1_x1:1` |
| 1 | `start:sample_rock_good_r0_s1_x0_h0` |  |
| 1 | `state` | `- free_s s1` |
| 1 | `start:calibrate_c0_o0` |  |
| 2 | `start:turn_on_hand_h1_x1` |  |
| 2 | `state` | `outcome turn_on_hand_h1_x1:0; + ready h1 x1; - free_h h1` |
| 5 | `end:calibrate_c0_o0` |  |
| 5 | `state` | `+ calibrated c0 o0` |
| 6 | `end:sample_rock_good_r0_s0_x0_h0` |  |
| 6 | `end:sample_rock_good_r0_s1_x0_h0` |  |
| 6 | `state` | `outcome sample_rock_good_r0_s0_x0_h0:0, sample_rock_good_r0_s1_x0_h0:0; + free_h h0, free_s s0, free_s s1, full s0, full s1, have_rock_analysis r0 x0; - ready h0 x0` |
| 6 | `start:turn_on_good_hand_h0_x1` |  |
| 6 | `state` | `- free_h h0` |
| 6 | `start:turn_on_dropping_s1` |  |
| 6 | `state` | `- free_s s1` |
| 6 | `start:communicate_rock_data_r0_x0` |  |
| 6 | `start:take_image_r0_o0_c0` |  |
| 6 | `start:turn_on_dropping_s0` |  |
| 6 | `state` | `- free_s s0` |
| 6 | `start:calibrate_c0_o0` |  |
| 7 | `end:turn_on_good_hand_h0_x1` |  |
| 7 | `end:turn_on_dropping_s1` |  |
| 7 | `end:turn_on_dropping_s0` |  |
| 7 | `state` | `+ free_s s0, free_s s1, ready h0 x1, ready_to_drop s0, ready_to_drop s1` |
| 7 | `start:drop_s0` |  |
| 8 | `end:communicate_rock_data_r0_x0` |  |
| 8 | `state` | `outcome communicate_rock_data_r0_x0:0; + communicated_rock_data x0` |
| 9 | `start:drop_s1` |  |
| 9 | `start:turn_on_dropping_s1` |  |
| 9 | `state` | `- free_s s1` |
| 9 | `start:turn_on_dropping_s0` |  |
| 9 | `state` | `- free_s s0` |
| 9 | `start:communicate_rock_data_r0_x0` |  |
| 10 | `end:calibrate_c0_o0` |  |
| 10 | `end:drop_s0` |  |
| 10 | `end:turn_on_dropping_s1` |  |
| 10 | `end:turn_on_dropping_s0` |  |
| 10 | `state` | `+ free_s s0, free_s s1; - full s0` |
| 10 | `start:turn_on_dropping_s0` |  |
| 10 | `state` | `- free_s s0` |
| 11 | `end:communicate_rock_data_r0_x0` |  |
| 11 | `end:turn_on_dropping_s0` |  |
| 11 | `state` | `outcome communicate_rock_data_r0_x0:0; + free_s s0` |
| 11 | `start:calibrate_c0_o0` |  |
| 11 | `start:turn_on_dropping_s0` |  |
| 11 | `state` | `- free_s s0` |
| 11 | `start:communicate_rock_data_r0_x0` |  |
| 11 | `start:turn_on_dropping_s1` |  |
| 11 | `state` | `- free_s s1` |
| 11 | `start:drop_s0` |  |
| 12 | `end:take_image_r0_o0_c0` |  |
| 12 | `end:drop_s1` |  |
| 12 | `end:turn_on_dropping_s0` |  |
| 12 | `end:turn_on_dropping_s1` |  |
| 12 | `state` | `outcome take_image_r0_o0_c0:0; + free_s s0, free_s s1, have_image r0 o0; - calibrated c0 o0, full s1` |
| 12 | `start:turn_on_dropping_s1` |  |
| 12 | `state` | `- free_s s1` |
| 13 | `end:communicate_rock_data_r0_x0` |  |
| 13 | `end:turn_on_dropping_s1` |  |
| 13 | `state` | `outcome communicate_rock_data_r0_x0:0; + free_s s1` |
| 13 | `start:turn_on_dropping_s0` |  |
| 13 | `state` | `- free_s s0` |
| 13 | `start:turn_on_dropping_s1` |  |
| 13 | `state` | `- free_s s1` |
| 13 | `start:communicate_rock_data_r0_x0` |  |
| 13 | `start:drop_s1` |  |
| 13 | `start:communicate_image_data_r0_o0` |  |
| 14 | `end:drop_s0` |  |
| 14 | `end:turn_on_dropping_s0` |  |
| 14 | `end:turn_on_dropping_s1` |  |
| 14 | `state` | `+ free_s s0, free_s s1` |
| 14 | `start:drop_s0` |  |
| 15 | `end:calibrate_c0_o0` |  |
| 15 | `end:communicate_rock_data_r0_x0` |  |
| 15 | `end:communicate_image_data_r0_o0` |  |
| 15 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_rock_data_r0_x0:0; + calibrated c0 o0, communicated_image_data o0` |
| 15 | `start:communicate_rock_data_r0_x0` |  |
| 16 | `end:drop_s1` |  |
| 16 | `state` | `- ready_to_drop s1` |
| 16 | `start:sample_rock_good_r0_s1_x1_h0` |  |
| 16 | `state` | `- free_s s1` |
| 16 | `start:turn_on_dropping_s0` |  |
| 16 | `state` | `- free_s s0` |
| 17 | `end:drop_s0` |  |
| 17 | `end:communicate_rock_data_r0_x0` |  |
| 17 | `end:turn_on_dropping_s0` |  |
| 17 | `state` | `outcome communicate_rock_data_r0_x0:1; + free_s s0; - communicated_rock_data x0` |
| 17 | `start:communicate_image_data_r0_o0` |  |
| 17 | `start:communicate_rock_data_r0_x0` |  |
| 17 | `start:calibrate_c0_o0` |  |
| 18 | `start:take_image_r0_o0_c0` |  |
| 18 | `start:turn_on_dropping_s0` |  |
| 18 | `state` | `- free_s s0` |
| 19 | `end:communicate_image_data_r0_o0` |  |
| 19 | `end:communicate_rock_data_r0_x0` |  |
| 19 | `end:turn_on_dropping_s0` |  |
| 19 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_rock_data_r0_x0:0; + communicated_rock_data x0, free_s s0` |
| 20 | `start:drop_s0` |  |
| 20 | `start:communicate_rock_data_r0_x0` |  |
| 20 | `start:communicate_image_data_r0_o0` |  |
| 21 | `end:sample_rock_good_r0_s1_x1_h0` |  |
| 21 | `end:calibrate_c0_o0` |  |
| 21 | `state` | `outcome sample_rock_good_r0_s1_x1_h0:0; + free_h h0, free_s s1, full s1, have_rock_analysis r0 x1; - ready h0 x1` |
| 22 | `end:communicate_rock_data_r0_x0` |  |
| 22 | `end:communicate_image_data_r0_o0` |  |
| 22 | `state` | `outcome communicate_image_data_r0_o0:1, communicate_rock_data_r0_x0:0; - communicated_image_data o0` |
| 22 | `start:communicate_rock_data_r0_x1` |  |
| 22 | `start:turn_on_dropping_s1` |  |
| 22 | `state` | `- free_s s1` |
| 22 | `start:turn_on_good_hand_h0_x0` |  |
| 22 | `state` | `- free_h h0` |
| 22 | `start:communicate_image_data_r0_o0` |  |
| 22 | `start:turn_on_dropping_s0` |  |
| 22 | `state` | `- free_s s0` |
| 23 | `end:drop_s0` |  |
| 23 | `end:turn_on_dropping_s1` |  |
| 23 | `end:turn_on_good_hand_h0_x0` |  |
| 23 | `end:turn_on_dropping_s0` |  |
| 23 | `state` | `+ free_s s0, free_s s1, ready h0 x0, ready_to_drop s1` |
| 24 | `end:take_image_r0_o0_c0` |  |
| 24 | `end:communicate_rock_data_r0_x1` |  |
| 24 | `end:communicate_image_data_r0_o0` |  |
| 24 | `state` | `outcome communicate_image_data_r0_o0:1, communicate_rock_data_r0_x1:1, take_image_r0_o0_c0:0; - calibrated c0 o0` |
| 25 | `start:drop_s1` |  |
| 25 | `start:turn_on_dropping_s0` |  |
| 25 | `state` | `- free_s s0` |
| 25 | `start:communicate_rock_data_r0_x1` |  |
| 25 | `start:calibrate_c0_o0` |  |
| 26 | `end:turn_on_dropping_s0` |  |
| 26 | `state` | `+ free_s s0` |
| 27 | `end:communicate_rock_data_r0_x1` |  |
| 27 | `state` | `outcome communicate_rock_data_r0_x1:1` |
| 27 | `start:communicate_image_data_r0_o0` |  |
| 27 | `start:turn_on_dropping_s1` |  |
| 27 | `state` | `- free_s s1` |
| 27 | `start:drop_s0` |  |
| 27 | `start:communicate_rock_data_r0_x1` |  |
| 28 | `end:drop_s1` |  |
| 28 | `end:turn_on_dropping_s1` |  |
| 28 | `state` | `+ free_s s1; - full s1` |
| 28 | `start:turn_on_dropping_s0` |  |
| 28 | `state` | `- free_s s0` |
| 29 | `end:calibrate_c0_o0` |  |
| 29 | `end:communicate_image_data_r0_o0` |  |
| 29 | `end:communicate_rock_data_r0_x1` |  |
| 29 | `end:turn_on_dropping_s0` |  |
| 29 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_rock_data_r0_x1:1; + calibrated c0 o0, communicated_image_data o0, free_s s0` |
| 29 | `start:turn_on_dropping_s1` |  |
| 29 | `state` | `- free_s s1` |
| 29 | `start:calibrate_c0_o0` |  |
| 30 | `end:drop_s0` |  |
| 30 | `end:turn_on_dropping_s1` |  |
| 30 | `state` | `+ free_s s1; - ready_to_drop s0` |
| 30 | `start:turn_on_dropping_s0` |  |
| 30 | `state` | `- free_s s0` |
| 30 | `start:communicate_image_data_r0_o0` |  |
| 31 | `end:turn_on_dropping_s0` |  |
| 31 | `state` | `+ free_s s0, ready_to_drop s0` |
| 31 | `start:communicate_rock_data_r0_x1` |  |
| 31 | `start:turn_on_dropping_s0` |  |
| 31 | `state` | `- free_s s0` |
| 32 | `end:communicate_image_data_r0_o0` |  |
| 32 | `end:turn_on_dropping_s0` |  |
| 32 | `state` | `outcome communicate_image_data_r0_o0:1; + free_s s0; - communicated_image_data o0` |
| 32 | `start:communicate_image_data_r0_o0` |  |
| 33 | `end:calibrate_c0_o0` |  |
| 33 | `end:communicate_rock_data_r0_x1` |  |
| 33 | `state` | `outcome communicate_rock_data_r0_x1:1` |
| 33 | `start:communicate_rock_data_r0_x1` |  |
| 34 | `end:communicate_image_data_r0_o0` |  |
| 34 | `state` | `outcome communicate_image_data_r0_o0:0; + communicated_image_data o0` |
| 34 | `start:turn_on_dropping_s1` |  |
| 34 | `state` | `- free_s s1` |
| 35 | `end:communicate_rock_data_r0_x1` |  |
| 35 | `end:turn_on_dropping_s1` |  |
| 35 | `state` | `outcome communicate_rock_data_r0_x1:0; + communicated_rock_data x1, free_s s1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/04_nasa_rover_1/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/04_nasa_rover_1/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/04_nasa_rover_1/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 35 · wall 0.17초</summary>

종료 이유: `goal_deadline:communicated_rock_data x1`.

최종 미달성 목표: `communicated_image_data o0`, `communicated_rock_data x0`, `communicated_rock_data x1`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 35 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/04_nasa_rover_1/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/04_nasa_rover_1/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/04_nasa_rover_1/rae_upom/accepted.jsonl).

</details>

#### Nasa Rover(2) — `05_nasa_rover_2`

입력: [problem.pddl](../../code/data/paper/05_nasa_rover_2/problem.pddl) · 마감 35 · 목표: `communicated_image_data o0`, `communicated_image_data o1`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 30 · wall 16.21초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_dropping_s3` `0 → 1`
- `calibrate_c0_o0` `0 → 4`
- `calibrate_c1_o1` `0 → 4`
- `turn_on_dropping_s0` `0 → 1`
- `turn_on_good_hand_h0_x1` `1 → 2`
- `turn_on_dropping_s1` `1 → 2`
- `turn_on_dropping_s2` `1 → 2`
- `drop_s0` `1 → 4`
- `drop_s1` `2 → 5`
- `drop_s3` `2 → 5`
- `turn_on_good_hand_h2_x2` `2 → 3`
- `turn_on_hand_h1_x1` `2 → 2`
- `turn_on_hand_h1_x0` `2 → 2`
- `turn_on_hand_h3_x3` `2 → 2`
- `drop_s2` `2 → 5`
- `sample_rock_good_r0_s0_x1_h0` `4 → 9`
- `take_image_r0_o0_c0` `4 → 10`
- `turn_on_dropping_s1` `5 → 6`
- `sample_rock_r1_s3_x3_h3` `5 → 15`
- `take_image_r1_o1_c1` `5 → 11`
- `turn_on_dropping_s2` `6 → 7`
- `drop_s2` `7 → 10`
- `drop_s1` `7 → 10`
- `turn_on_dropping_s0` `9 → 10`
- `turn_on_good_hand_h0_x0` `9 → 10`
- `turn_on_dropping_s2` `10 → 11`
- `calibrate_c0_o0` `10 → 14`
- `turn_on_dropping_s1` `10 → 11`
- `communicate_image_data_r0_o0` `10 → 12`
- `communicate_rock_data_r0_x1` `10 → 12`
- `drop_s0` `10 → 13`
- `calibrate_c1_o1` `11 → 15`
- `communicate_image_data_r1_o1` `11 → 13`
- `drop_s1` `11 → 14`
- `drop_s2` `12 → 15`
- `sample_rock_good_r0_s0_x0_h0` `13 → 18`
- `turn_on_dropping_s2` `15 → 16`
- `turn_on_dropping_s3` `15 → 16`
- `turn_on_hand_h3_x3` `15 → 15`
- `turn_on_hand_h3_x3` `15 → 15`
- `communicate_rock_data_r1_x3` `15 → 17`
- `turn_on_hand_h3_x2` `15 → 15`
- `drop_s3` `16 → 19`
- `turn_on_dropping_s1` `16 → 17`
- `drop_s2` `16 → 19`
- `drop_s1` `17 → 20`
- `sample_rock_good_r1_s3_x2_h2` `19 → 24`
- `turn_on_dropping_s0` `19 → 20`
- `drop_s0` `20 → 23`
- `turn_on_dropping_s1` `20 → 21`
- `turn_on_good_hand_h0_x0` `20 → 21`
- `turn_on_dropping_s2` `22 → 23`
- `drop_s1` `23 → 26`
- `sample_rock_good_r0_s0_x0_h0` `23 → 28`
- `drop_s2` `24 → 27`
- `turn_on_good_hand_h2_x2` `24 → 25`
- `communicate_rock_data_r1_x2` `24 → 26`
- `turn_on_dropping_s3` `24 → 25`
- `drop_s3` `26 → 29`
- `turn_on_dropping_s2` `27 → 28`
- `turn_on_dropping_s1` `27 → 28`
- `drop_s2` `28 → 미완료`
- `turn_on_dropping_s0` `28 → 29`
- `turn_on_good_hand_h0_x0` `28 → 29`
- `communicate_rock_data_r0_x0` `28 → 30`
- `drop_s0` `29 → 미완료`
- `turn_on_dropping_s3` `29 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_turn_on_dropping_s3` |  |
| 0 | `start_calibrate_c0_o0` |  |
| 0 | `start_calibrate_c1_o1` |  |
| 0 | `start_turn_on_dropping_s0` |  |
| 1 | `end_turn_on_dropping_s0` |  |
| 1 | `start_turn_on_good_hand_h0_x1` |  |
| 1 | `start_turn_on_dropping_s1` |  |
| 1 | `start_turn_on_dropping_s2` |  |
| 1 | `end_turn_on_dropping_s3` |  |
| 1 | `start_drop_s0` |  |
| 2 | `end_turn_on_dropping_s1` |  |
| 2 | `start_drop_s1` |  |
| 2 | `start_drop_s3` |  |
| 2 | `end_turn_on_good_hand_h0_x1` |  |
| 2 | `start_turn_on_good_hand_h2_x2` |  |
| 2 | `turn_on_hand_h1_x1` |  |
| 2 | `turn_on_hand_h1_x0` |  |
| 2 | `turn_on_hand_h3_x3` |  |
| 2 | `end_turn_on_dropping_s2` |  |
| 2 | `start_drop_s2` |  |
| 3 | `end_turn_on_good_hand_h2_x2` |  |
| 4 | `end_drop_s0` |  |
| 4 | `end_calibrate_c0_o0` |  |
| 4 | `start_sample_rock_good_r0_s0_x1_h0` |  |
| 4 | `end_calibrate_c1_o1` |  |
| 4 | `start_take_image_r0_o0_c0` |  |
| 5 | `end_drop_s1` |  |
| 5 | `start_turn_on_dropping_s1` |  |
| 5 | `end_drop_s3` |  |
| 5 | `start_sample_rock_r1_s3_x3_h3` |  |
| 5 | `start_take_image_r1_o1_c1` |  |
| 5 | `end_drop_s2` |  |
| 6 | `end_turn_on_dropping_s1` |  |
| 6 | `start_turn_on_dropping_s2` |  |
| 7 | `end_turn_on_dropping_s2` |  |
| 7 | `start_drop_s2` |  |
| 7 | `start_drop_s1` |  |
| 9 | `end_sample_rock_good_r0_s0_x1_h0` |  |
| 9 | `start_turn_on_dropping_s0` |  |
| 9 | `start_turn_on_good_hand_h0_x0` |  |
| 10 | `end_take_image_r0_o0_c0` |  |
| 10 | `end_drop_s2` |  |
| 10 | `start_turn_on_dropping_s2` |  |
| 10 | `end_drop_s1` |  |
| 10 | `start_calibrate_c0_o0` |  |
| 10 | `start_turn_on_dropping_s1` |  |
| 10 | `start_communicate_image_data_r0_o0` |  |
| 10 | `start_communicate_rock_data_r0_x1` |  |
| 10 | `end_turn_on_good_hand_h0_x0` |  |
| 10 | `end_turn_on_dropping_s0` |  |
| 10 | `start_drop_s0` |  |
| 11 | `end_take_image_r1_o1_c1` |  |
| 11 | `start_calibrate_c1_o1` |  |
| 11 | `start_communicate_image_data_r1_o1` |  |
| 11 | `end_turn_on_dropping_s1` |  |
| 11 | `start_drop_s1` |  |
| 11 | `end_turn_on_dropping_s2` |  |
| 12 | `end_communicate_rock_data_r0_x1` |  |
| 12 | `start_drop_s2` |  |
| 12 | `end_communicate_image_data_r0_o0` |  |
| 13 | `end_communicate_image_data_r1_o1` |  |
| 13 | `end_drop_s0` |  |
| 13 | `start_sample_rock_good_r0_s0_x0_h0` |  |
| 14 | `end_calibrate_c0_o0` |  |
| 14 | `end_drop_s1` |  |
| 15 | `end_drop_s2` |  |
| 15 | `start_turn_on_dropping_s2` |  |
| 15 | `end_sample_rock_r1_s3_x3_h3` |  |
| 15 | `start_turn_on_dropping_s3` |  |
| 15 | `turn_on_hand_h3_x3` |  |
| 15 | `turn_on_hand_h3_x3` |  |
| 15 | `start_communicate_rock_data_r1_x3` |  |
| 15 | `turn_on_hand_h3_x2` |  |
| 15 | `end_calibrate_c1_o1` |  |
| 16 | `end_turn_on_dropping_s3` |  |
| 16 | `start_drop_s3` |  |
| 16 | `start_turn_on_dropping_s1` |  |
| 16 | `end_turn_on_dropping_s2` |  |
| 16 | `start_drop_s2` |  |
| 17 | `end_communicate_rock_data_r1_x3` |  |
| 17 | `end_turn_on_dropping_s1` |  |
| 17 | `start_drop_s1` |  |
| 18 | `end_sample_rock_good_r0_s0_x0_h0` |  |
| 19 | `end_drop_s3` |  |
| 19 | `end_drop_s2` |  |
| 19 | `start_sample_rock_good_r1_s3_x2_h2` |  |
| 19 | `start_turn_on_dropping_s0` |  |
| 20 | `end_drop_s1` |  |
| 20 | `end_turn_on_dropping_s0` |  |
| 20 | `start_drop_s0` |  |
| 20 | `start_turn_on_dropping_s1` |  |
| 20 | `start_turn_on_good_hand_h0_x0` |  |
| 21 | `end_turn_on_dropping_s1` |  |
| 21 | `end_turn_on_good_hand_h0_x0` |  |
| 22 | `start_turn_on_dropping_s2` |  |
| 23 | `end_drop_s0` |  |
| 23 | `start_drop_s1` |  |
| 23 | `start_sample_rock_good_r0_s0_x0_h0` |  |
| 23 | `end_turn_on_dropping_s2` |  |
| 24 | `end_sample_rock_good_r1_s3_x2_h2` |  |
| 24 | `start_drop_s2` |  |
| 24 | `start_turn_on_good_hand_h2_x2` |  |
| 24 | `start_communicate_rock_data_r1_x2` |  |
| 24 | `start_turn_on_dropping_s3` |  |
| 25 | `end_turn_on_dropping_s3` |  |
| 25 | `end_turn_on_good_hand_h2_x2` |  |
| 26 | `end_drop_s1` |  |
| 26 | `start_drop_s3` |  |
| 26 | `end_communicate_rock_data_r1_x2` |  |
| 27 | `end_drop_s2` |  |
| 27 | `start_turn_on_dropping_s2` |  |
| 27 | `start_turn_on_dropping_s1` |  |
| 28 | `end_sample_rock_good_r0_s0_x0_h0` |  |
| 28 | `end_turn_on_dropping_s1` |  |
| 28 | `end_turn_on_dropping_s2` |  |
| 28 | `start_drop_s2` |  |
| 28 | `start_turn_on_dropping_s0` |  |
| 28 | `start_turn_on_good_hand_h0_x0` |  |
| 28 | `start_communicate_rock_data_r0_x0` |  |
| 29 | `end_turn_on_good_hand_h0_x0` |  |
| 29 | `end_turn_on_dropping_s0` |  |
| 29 | `start_drop_s0` |  |
| 29 | `end_drop_s3` |  |
| 29 | `start_turn_on_dropping_s3` |  |
| 30 | `end_communicate_rock_data_r0_x0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/05_nasa_rover_2/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/05_nasa_rover_2/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/05_nasa_rover_2/changmin/native/20261027_083010_05_nasa_rover_2_db29cf3a/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 23 · wall 13.07초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `turn_on_dropping_s3` `0 → 1`
- `calibrate_c1_o1` `0 → 4`
- `calibrate_c0_o0` `0 → 4`
- `turn_on_good_hand_h0_x0` `0 → 1`
- `turn_on_dropping_s0` `0 → 1`
- `turn_on_good_hand_h2_x2` `0 → 1`
- `drop_s3` `1 → 4`
- `turn_on_dropping_s2` `1 → 2`
- `turn_on_hand_h1_x0` `1 → 1`
- `turn_on_dropping_s1` `1 → 2`
- `turn_on_hand_h1_x1` `1 → 1`
- `turn_on_hand_h3_x2` `2 → 2`
- `turn_on_hand_h3_x3` `2 → 2`
- `drop_s2` `2 → 5`
- `drop_s1` `2 → 5`
- `take_image_r1_o1_c1` `4 → 10`
- `drop_s0` `4 → 7`
- `sample_rock_r0_s1_x1_h1` `5 → 15`
- `sample_rock_good_r1_s2_x2_h2` `5 → 10`
- `take_image_r0_o0_c0` `5 → 11`
- `turn_on_dropping_s3` `6 → 7`
- `sample_rock_good_r0_s0_x0_h0` `7 → 12`
- `drop_s3` `7 → 10`
- `turn_on_dropping_s2` `10 → 11`
- `calibrate_c1_o1` `10 → 14`
- `turn_on_dropping_s3` `10 → 11`
- `drop_s2` `11 → 14`
- `communicate_rock_data_r1_x2` `11 → 13`
- `communicate_image_data_r1_o1` `11 → 13`
- `turn_on_good_hand_h2_x3` `11 → 12`
- `calibrate_c0_o0` `11 → 15`
- `communicate_image_data_r0_o0` `11 → 13`
- `drop_s3` `12 → 15`
- `turn_on_dropping_s0` `12 → 13`
- `turn_on_good_hand_h0_x0` `12 → 13`
- `communicate_rock_data_r0_x0` `13 → 15`
- `drop_s0` `13 → 16`
- `communicate_rock_data_r1_x2` `13 → 15`
- `communicate_image_data_r0_o0` `13 → 15`
- `sample_rock_good_r1_s2_x3_h2` `14 → 19`
- `communicate_rock_data_r1_x2` `15 → 17`
- `turn_on_dropping_s3` `15 → 16`
- `communicate_rock_data_r0_x1` `15 → 17`
- `turn_on_hand_h1_x0` `15 → 15`
- `turn_on_dropping_s1` `16 → 17`
- `turn_on_hand_h1_x0` `16 → 16`
- `drop_s3` `16 → 19`
- `sample_rock_r0_s0_x0_h1` `16 → 미완료`
- `communicate_rock_data_r1_x2` `17 → 19`
- `drop_s1` `17 → 20`
- `communicate_rock_data_r0_x1` `17 → 19`
- `turn_on_dropping_s3` `19 → 20`
- `communicate_rock_data_r1_x3` `19 → 21`
- `turn_on_good_hand_h2_x2` `19 → 20`
- `turn_on_dropping_s2` `19 → 20`
- `turn_on_dropping_s1` `20 → 21`
- `drop_s2` `21 → 미완료`
- `communicate_rock_data_r1_x3` `21 → 23`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_turn_on_dropping_s3` |  |
| 0 | `start_calibrate_c1_o1` |  |
| 0 | `start_calibrate_c0_o0` |  |
| 0 | `start_turn_on_good_hand_h0_x0` |  |
| 0 | `start_turn_on_dropping_s0` |  |
| 0 | `start_turn_on_good_hand_h2_x2` |  |
| 1 | `end_turn_on_dropping_s3` |  |
| 1 | `start_drop_s3` |  |
| 1 | `end_turn_on_good_hand_h2_x2` |  |
| 1 | `end_turn_on_dropping_s0` |  |
| 1 | `start_turn_on_dropping_s2` |  |
| 1 | `turn_on_hand_h1_x0` |  |
| 1 | `start_turn_on_dropping_s1` |  |
| 1 | `turn_on_hand_h1_x1` |  |
| 1 | `end_turn_on_good_hand_h0_x0` |  |
| 2 | `end_turn_on_dropping_s2` |  |
| 2 | `turn_on_hand_h3_x2` |  |
| 2 | `turn_on_hand_h3_x3` |  |
| 2 | `start_drop_s2` |  |
| 2 | `end_turn_on_dropping_s1` |  |
| 2 | `start_drop_s1` |  |
| 4 | `end_calibrate_c1_o1` |  |
| 4 | `end_calibrate_c0_o0` |  |
| 4 | `start_take_image_r1_o1_c1` |  |
| 4 | `start_drop_s0` |  |
| 4 | `end_drop_s3` |  |
| 5 | `end_drop_s2` |  |
| 5 | `end_drop_s1` |  |
| 5 | `start_sample_rock_r0_s1_x1_h1` |  |
| 5 | `start_sample_rock_good_r1_s2_x2_h2` |  |
| 5 | `start_take_image_r0_o0_c0` |  |
| 6 | `start_turn_on_dropping_s3` |  |
| 7 | `end_drop_s0` |  |
| 7 | `start_sample_rock_good_r0_s0_x0_h0` |  |
| 7 | `end_turn_on_dropping_s3` |  |
| 7 | `start_drop_s3` |  |
| 10 | `end_drop_s3` |  |
| 10 | `end_sample_rock_good_r1_s2_x2_h2` |  |
| 10 | `start_turn_on_dropping_s2` |  |
| 10 | `end_take_image_r1_o1_c1` |  |
| 10 | `start_calibrate_c1_o1` |  |
| 10 | `start_turn_on_dropping_s3` |  |
| 11 | `end_turn_on_dropping_s2` |  |
| 11 | `start_drop_s2` |  |
| 11 | `start_communicate_rock_data_r1_x2` |  |
| 11 | `start_communicate_image_data_r1_o1` |  |
| 11 | `start_turn_on_good_hand_h2_x3` |  |
| 11 | `end_turn_on_dropping_s3` |  |
| 11 | `end_take_image_r0_o0_c0` |  |
| 11 | `start_calibrate_c0_o0` |  |
| 11 | `start_communicate_image_data_r0_o0` |  |
| 12 | `end_turn_on_good_hand_h2_x3` |  |
| 12 | `start_drop_s3` |  |
| 12 | `end_sample_rock_good_r0_s0_x0_h0` |  |
| 12 | `start_turn_on_dropping_s0` |  |
| 12 | `start_turn_on_good_hand_h0_x0` |  |
| 13 | `end_turn_on_dropping_s0` |  |
| 13 | `start_communicate_rock_data_r0_x0` |  |
| 13 | `start_drop_s0` |  |
| 13 | `end_turn_on_good_hand_h0_x0` |  |
| 13 | `end_communicate_rock_data_r1_x2` |  |
| 13 | `end_communicate_image_data_r1_o1` |  |
| 13 | `start_communicate_rock_data_r1_x2` |  |
| 13 | `end_communicate_image_data_r0_o0` |  |
| 13 | `start_communicate_image_data_r0_o0` |  |
| 14 | `end_calibrate_c1_o1` |  |
| 14 | `end_drop_s2` |  |
| 14 | `start_sample_rock_good_r1_s2_x3_h2` |  |
| 15 | `end_calibrate_c0_o0` |  |
| 15 | `end_communicate_rock_data_r1_x2` |  |
| 15 | `end_communicate_rock_data_r0_x0` |  |
| 15 | `start_communicate_rock_data_r1_x2` |  |
| 15 | `end_drop_s3` |  |
| 15 | `start_turn_on_dropping_s3` |  |
| 15 | `end_communicate_image_data_r0_o0` |  |
| 15 | `end_sample_rock_r0_s1_x1_h1` |  |
| 15 | `start_communicate_rock_data_r0_x1` |  |
| 15 | `turn_on_hand_h1_x0` |  |
| 16 | `end_turn_on_dropping_s3` |  |
| 16 | `start_turn_on_dropping_s1` |  |
| 16 | `turn_on_hand_h1_x0` |  |
| 16 | `start_drop_s3` |  |
| 16 | `end_drop_s0` |  |
| 16 | `start_sample_rock_r0_s0_x0_h1` |  |
| 17 | `end_communicate_rock_data_r1_x2` |  |
| 17 | `start_communicate_rock_data_r1_x2` |  |
| 17 | `end_turn_on_dropping_s1` |  |
| 17 | `start_drop_s1` |  |
| 17 | `end_communicate_rock_data_r0_x1` |  |
| 17 | `start_communicate_rock_data_r0_x1` |  |
| 19 | `end_drop_s3` |  |
| 19 | `end_communicate_rock_data_r0_x1` |  |
| 19 | `end_communicate_rock_data_r1_x2` |  |
| 19 | `start_turn_on_dropping_s3` |  |
| 19 | `end_sample_rock_good_r1_s2_x3_h2` |  |
| 19 | `start_communicate_rock_data_r1_x3` |  |
| 19 | `start_turn_on_good_hand_h2_x2` |  |
| 19 | `start_turn_on_dropping_s2` |  |
| 20 | `end_turn_on_dropping_s2` |  |
| 20 | `end_drop_s1` |  |
| 20 | `end_turn_on_good_hand_h2_x2` |  |
| 20 | `start_turn_on_dropping_s1` |  |
| 20 | `end_turn_on_dropping_s3` |  |
| 21 | `end_communicate_rock_data_r1_x3` |  |
| 21 | `start_drop_s2` |  |
| 21 | `start_communicate_rock_data_r1_x3` |  |
| 21 | `end_turn_on_dropping_s1` |  |
| 23 | `end_communicate_rock_data_r1_x3` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/05_nasa_rover_2/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/05_nasa_rover_2/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/05_nasa_rover_2/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 35 · wall 1.03초</summary>

종료 이유: `goal_deadline:communicated_rock_data x3`.

최종 미달성 목표: `communicated_image_data o0`, `communicated_image_data o1`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`.

행동 구간(시작을 선택한 순서):

- `calibrate_c0_o0` `0 → 4`
- `calibrate_c1_o1` `2 → 6`
- `turn_on_dropping_s0` `2 → 3`
- `drop_s0` `6 → 9`
- `calibrate_c0_o0` `7 → 11`
- `calibrate_c1_o1` `10 → 14`
- `calibrate_c0_o0` `14 → 18`
- `calibrate_c1_o1` `16 → 20`
- `calibrate_c0_o0` `20 → 24`
- `calibrate_c1_o1` `20 → 24`
- `calibrate_c0_o0` `24 → 28`
- `calibrate_c1_o1` `25 → 29`
- `calibrate_c0_o0` `29 → 33`
- `turn_on_dropping_s0` `33 → 34`
- `turn_on_dropping_s0` `34 → 35`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:calibrate_c0_o0` |  |
| 2 | `start:calibrate_c1_o1` |  |
| 2 | `start:turn_on_dropping_s0` |  |
| 2 | `state` | `- free_s s0` |
| 3 | `end:turn_on_dropping_s0` |  |
| 3 | `state` | `+ free_s s0, ready_to_drop s0` |
| 4 | `end:calibrate_c0_o0` |  |
| 4 | `state` | `+ calibrated c0 o0` |
| 6 | `end:calibrate_c1_o1` |  |
| 6 | `state` | `+ calibrated c1 o1` |
| 6 | `start:drop_s0` |  |
| 7 | `start:calibrate_c0_o0` |  |
| 9 | `end:drop_s0` |  |
| 9 | `state` | `- ready_to_drop s0` |
| 10 | `start:calibrate_c1_o1` |  |
| 11 | `end:calibrate_c0_o0` |  |
| 14 | `end:calibrate_c1_o1` |  |
| 14 | `start:calibrate_c0_o0` |  |
| 16 | `start:calibrate_c1_o1` |  |
| 18 | `end:calibrate_c0_o0` |  |
| 20 | `end:calibrate_c1_o1` |  |
| 20 | `start:calibrate_c0_o0` |  |
| 20 | `start:calibrate_c1_o1` |  |
| 24 | `end:calibrate_c0_o0` |  |
| 24 | `end:calibrate_c1_o1` |  |
| 24 | `start:calibrate_c0_o0` |  |
| 25 | `start:calibrate_c1_o1` |  |
| 28 | `end:calibrate_c0_o0` |  |
| 29 | `end:calibrate_c1_o1` |  |
| 29 | `start:calibrate_c0_o0` |  |
| 33 | `end:calibrate_c0_o0` |  |
| 33 | `start:turn_on_dropping_s0` |  |
| 33 | `state` | `- free_s s0` |
| 34 | `end:turn_on_dropping_s0` |  |
| 34 | `state` | `+ free_s s0, ready_to_drop s0` |
| 34 | `start:turn_on_dropping_s0` |  |
| 34 | `state` | `- free_s s0` |
| 35 | `end:turn_on_dropping_s0` |  |
| 35 | `state` | `+ free_s s0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/05_nasa_rover_2/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/05_nasa_rover_2/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/05_nasa_rover_2/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 계획 실패 · 마지막 모델 시각 35 · wall 17.22초</summary>

종료 이유: `goal_deadline:communicated_rock_data x3`.

최종 미달성 목표: `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`.

행동 구간(시작을 선택한 순서):

- `turn_on_dropping_s1` `0 → 1`
- `turn_on_dropping_s3` `1 → 2`
- `turn_on_dropping_s0` `1 → 2`
- `turn_on_hand_h3_x3` `1 → 1`
- `drop_s1` `1 → 4`
- `calibrate_c1_o1` `1 → 5`
- `turn_on_dropping_s1` `1 → 2`
- `calibrate_c0_o0` `1 → 5`
- `turn_on_hand_h1_x0` `1 → 1`
- `turn_on_good_hand_h2_x3` `1 → 2`
- `turn_on_dropping_s2` `1 → 2`
- `turn_on_good_hand_h0_x1` `1 → 2`
- `turn_on_hand_h3_x2` `1 → 1`
- `turn_on_dropping_s0` `2 → 3`
- `drop_s2` `2 → 5`
- `turn_on_dropping_s2` `2 → 3`
- `turn_on_dropping_s3` `2 → 3`
- `drop_s3` `2 → 5`
- `turn_on_dropping_s1` `2 → 3`
- `drop_s0` `2 → 5`
- `sample_rock_r0_s0_x0_h1` `5 → 15`
- `take_image_r1_o1_c1` `5 → 11`
- `take_image_r0_o0_c0` `5 → 11`
- `turn_on_dropping_s2` `5 → 6`
- `sample_rock_good_r1_s3_x3_h2` `6 → 11`
- `sample_rock_good_r0_s1_x1_h0` `6 → 11`
- `calibrate_c0_o0` `6 → 10`
- `calibrate_c1_o1` `6 → 10`
- `turn_on_dropping_s2` `6 → 7`
- `turn_on_dropping_s2` `8 → 9`
- `drop_s2` `10 → 13`
- `calibrate_c0_o0` `10 → 14`
- `calibrate_c1_o1` `10 → 14`
- `turn_on_dropping_s2` `10 → 11`
- `turn_on_dropping_s2` `11 → 12`
- `turn_on_dropping_s1` `11 → 12`
- `turn_on_good_hand_h0_x0` `11 → 12`
- `communicate_rock_data_r0_x1` `11 → 13`
- `turn_on_good_hand_h2_x3` `13 → 14`
- `communicate_image_data_r0_o0` `13 → 15`
- `sample_rock_r1_s2_x2_h3` `13 → 23`
- `turn_on_dropping_s3` `13 → 14`
- `communicate_rock_data_r0_x1` `13 → 15`
- `drop_s1` `13 → 16`
- `drop_s3` `14 → 17`
- `take_image_r1_o1_c1` `14 → 20`
- `take_image_r0_o0_c0` `14 → 20`
- `communicate_rock_data_r1_x3` `14 → 16`
- `turn_on_dropping_s1` `14 → 15`
- `calibrate_c0_o0` `14 → 18`
- `calibrate_c1_o1` `14 → 18`
- `sample_rock_r0_s0_x0_h1` `16 → 26`
- `communicate_image_data_r0_o0` `16 → 18`
- `sample_rock_r0_s1_x0_h1` `16 → 26`
- `communicate_image_data_r1_o1` `16 → 18`
- `turn_on_dropping_s3` `16 → 17`
- `communicate_rock_data_r1_x3` `17 → 19`
- `drop_s3` `17 → 20`
- `communicate_rock_data_r0_x1` `18 → 20`
- `turn_on_dropping_s3` `18 → 19`
- `calibrate_c0_o0` `18 → 22`
- `communicate_image_data_r0_o0` `18 → 20`
- `calibrate_c1_o1` `19 → 23`
- `communicate_image_data_r1_o1` `19 → 21`
- `turn_on_dropping_s3` `19 → 20`
- `communicate_rock_data_r0_x1` `20 → 22`
- `turn_on_dropping_s3` `21 → 22`
- `communicate_rock_data_r1_x3` `21 → 23`
- `drop_s3` `21 → 24`
- `turn_on_dropping_s3` `22 → 23`
- `communicate_rock_data_r0_x1` `22 → 24`
- `calibrate_c0_o0` `22 → 26`
- `communicate_image_data_r1_o1` `22 → 24`
- `take_image_r0_o0_c0` `22 → 28`
- `calibrate_c1_o1` `23 → 27`
- `turn_on_dropping_s3` `23 → 24`
- `take_image_r1_o1_c1` `23 → 29`
- `communicate_rock_data_r1_x3` `23 → 25`
- `sample_rock_good_r1_s2_x3_h2` `23 → 28`
- `communicate_image_data_r1_o1` `24 → 26`
- `turn_on_dropping_s3` `24 → 25`
- `communicate_rock_data_r0_x1` `24 → 26`
- `turn_on_dropping_s3` `25 → 26`
- `communicate_rock_data_r1_x3` `25 → 27`
- `turn_on_dropping_s0` `26 → 27`
- `sample_rock_good_r0_s1_x0_h0` `26 → 31`
- `calibrate_c0_o0` `26 → 30`
- `communicate_image_data_r1_o1` `26 → 28`
- `drop_s3` `26 → 29`
- `turn_on_dropping_s3` `26 → 27`
- `drop_s0` `27 → 30`
- `turn_on_dropping_s3` `27 → 28`
- `communicate_rock_data_r0_x1` `27 → 29`
- `calibrate_c1_o1` `27 → 31`
- `communicate_rock_data_r1_x3` `27 → 29`
- `turn_on_dropping_s0` `27 → 28`
- `turn_on_dropping_s2` `29 → 30`
- `communicate_rock_data_r1_x3` `29 → 31`
- `communicate_image_data_r1_o1` `29 → 31`
- `communicate_rock_data_r0_x1` `29 → 31`
- `turn_on_good_hand_h2_x2` `29 → 30`
- `communicate_image_data_r0_o0` `29 → 31`
- `turn_on_dropping_s0` `29 → 30`
- `turn_on_dropping_s3` `29 → 30`
- `turn_on_dropping_s3` `30 → 31`
- `turn_on_dropping_s2` `30 → 31`
- `calibrate_c0_o0` `30 → 34`
- `drop_s0` `30 → 33`
- `drop_s2` `30 → 33`
- `turn_on_dropping_s0` `30 → 31`
- `communicate_rock_data_r1_x3` `31 → 33`
- `turn_on_dropping_s1` `31 → 32`
- `drop_s3` `31 → 34`
- `turn_on_dropping_s3` `31 → 32`
- `communicate_rock_data_r0_x0` `31 → 33`
- `calibrate_c1_o1` `31 → 35`
- `communicate_rock_data_r0_x1` `31 → 33`
- `communicate_image_data_r0_o0` `31 → 33`
- `turn_on_dropping_s0` `31 → 32`
- `drop_s1` `32 → 35`
- `turn_on_dropping_s3` `32 → 33`
- `turn_on_dropping_s1` `32 → 33`
- `turn_on_dropping_s0` `32 → 33`
- `communicate_image_data_r1_o1` `32 → 34`
- `turn_on_dropping_s2` `32 → 33`
- `turn_on_good_hand_h0_x0` `32 → 33`
- `communicate_rock_data_r0_x0` `33 → 35`
- `turn_on_dropping_s0` `33 → 34`
- `communicate_rock_data_r1_x3` `33 → 35`
- `turn_on_dropping_s1` `33 → 34`
- `communicate_image_data_r0_o0` `33 → 35`
- `turn_on_dropping_s2` `33 → 34`
- `communicate_rock_data_r0_x1` `33 → 35`
- `turn_on_dropping_s3` `34 → 35`
- `turn_on_dropping_s1` `34 → 35`
- `turn_on_dropping_s2` `34 → 35`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:turn_on_dropping_s1` |  |
| 0 | `state` | `- free_s s1` |
| 1 | `end:turn_on_dropping_s1` |  |
| 1 | `state` | `+ free_s s1, ready_to_drop s1` |
| 1 | `start:turn_on_dropping_s3` |  |
| 1 | `state` | `- free_s s3` |
| 1 | `start:turn_on_dropping_s0` |  |
| 1 | `state` | `- free_s s0` |
| 1 | `start:turn_on_hand_h3_x3` |  |
| 1 | `state` | `outcome turn_on_hand_h3_x3:1` |
| 1 | `start:drop_s1` |  |
| 1 | `start:calibrate_c1_o1` |  |
| 1 | `start:turn_on_dropping_s1` |  |
| 1 | `state` | `- free_s s1` |
| 1 | `start:calibrate_c0_o0` |  |
| 1 | `start:turn_on_hand_h1_x0` |  |
| 1 | `state` | `outcome turn_on_hand_h1_x0:0; + ready h1 x0; - free_h h1` |
| 1 | `start:turn_on_good_hand_h2_x3` |  |
| 1 | `state` | `- free_h h2` |
| 1 | `start:turn_on_dropping_s2` |  |
| 1 | `state` | `- free_s s2` |
| 1 | `start:turn_on_good_hand_h0_x1` |  |
| 1 | `state` | `- free_h h0` |
| 1 | `start:turn_on_hand_h3_x2` |  |
| 1 | `state` | `outcome turn_on_hand_h3_x2:0; + ready h3 x2; - free_h h3` |
| 2 | `end:turn_on_dropping_s3` |  |
| 2 | `end:turn_on_dropping_s0` |  |
| 2 | `end:turn_on_dropping_s1` |  |
| 2 | `end:turn_on_good_hand_h2_x3` |  |
| 2 | `end:turn_on_dropping_s2` |  |
| 2 | `end:turn_on_good_hand_h0_x1` |  |
| 2 | `state` | `+ free_s s0, free_s s1, free_s s2, free_s s3, ready h0 x1, ready h2 x3, ready_to_drop s0, ready_to_drop s2, ready_to_drop s3` |
| 2 | `start:turn_on_dropping_s0` |  |
| 2 | `state` | `- free_s s0` |
| 2 | `start:drop_s2` |  |
| 2 | `start:turn_on_dropping_s2` |  |
| 2 | `state` | `- free_s s2` |
| 2 | `start:turn_on_dropping_s3` |  |
| 2 | `state` | `- free_s s3` |
| 2 | `start:drop_s3` |  |
| 2 | `start:turn_on_dropping_s1` |  |
| 2 | `state` | `- free_s s1` |
| 2 | `start:drop_s0` |  |
| 3 | `end:turn_on_dropping_s0` |  |
| 3 | `end:turn_on_dropping_s2` |  |
| 3 | `end:turn_on_dropping_s3` |  |
| 3 | `end:turn_on_dropping_s1` |  |
| 3 | `state` | `+ free_s s0, free_s s1, free_s s2, free_s s3` |
| 4 | `end:drop_s1` |  |
| 4 | `state` | `- ready_to_drop s1` |
| 5 | `end:calibrate_c1_o1` |  |
| 5 | `end:calibrate_c0_o0` |  |
| 5 | `end:drop_s2` |  |
| 5 | `end:drop_s3` |  |
| 5 | `end:drop_s0` |  |
| 5 | `state` | `+ calibrated c0 o0, calibrated c1 o1; - ready_to_drop s0, ready_to_drop s2, ready_to_drop s3` |
| 5 | `start:sample_rock_r0_s0_x0_h1` |  |
| 5 | `state` | `- free_s s0` |
| 5 | `start:take_image_r1_o1_c1` |  |
| 5 | `start:take_image_r0_o0_c0` |  |
| 5 | `start:turn_on_dropping_s2` |  |
| 5 | `state` | `- free_s s2` |
| 6 | `end:turn_on_dropping_s2` |  |
| 6 | `state` | `+ free_s s2, ready_to_drop s2` |
| 6 | `start:sample_rock_good_r1_s3_x3_h2` |  |
| 6 | `state` | `- free_s s3` |
| 6 | `start:sample_rock_good_r0_s1_x1_h0` |  |
| 6 | `state` | `- free_s s1` |
| 6 | `start:calibrate_c0_o0` |  |
| 6 | `start:calibrate_c1_o1` |  |
| 6 | `start:turn_on_dropping_s2` |  |
| 6 | `state` | `- free_s s2` |
| 7 | `end:turn_on_dropping_s2` |  |
| 7 | `state` | `+ free_s s2` |
| 8 | `start:turn_on_dropping_s2` |  |
| 8 | `state` | `- free_s s2` |
| 9 | `end:turn_on_dropping_s2` |  |
| 9 | `state` | `+ free_s s2` |
| 10 | `end:calibrate_c0_o0` |  |
| 10 | `end:calibrate_c1_o1` |  |
| 10 | `start:drop_s2` |  |
| 10 | `start:calibrate_c0_o0` |  |
| 10 | `start:calibrate_c1_o1` |  |
| 10 | `start:turn_on_dropping_s2` |  |
| 10 | `state` | `- free_s s2` |
| 11 | `end:take_image_r1_o1_c1` |  |
| 11 | `end:take_image_r0_o0_c0` |  |
| 11 | `end:sample_rock_good_r1_s3_x3_h2` |  |
| 11 | `end:sample_rock_good_r0_s1_x1_h0` |  |
| 11 | `end:turn_on_dropping_s2` |  |
| 11 | `state` | `outcome sample_rock_good_r0_s1_x1_h0:0, sample_rock_good_r1_s3_x3_h2:0, take_image_r0_o0_c0:0, take_image_r1_o1_c1:0; + free_h h0, free_h h2, free_s s1, free_s s2, free_s s3, full s1, full s3, have_image r0 o0, have_image r1 o1, have_rock_analysis r0 x1, have_rock_analysis r1 x3; - calibrated c0 o0, calibrated c1 o1, ready h0 x1, ready h2 x3` |
| 11 | `start:turn_on_dropping_s2` |  |
| 11 | `state` | `- free_s s2` |
| 11 | `start:turn_on_dropping_s1` |  |
| 11 | `state` | `- free_s s1` |
| 11 | `start:turn_on_good_hand_h0_x0` |  |
| 11 | `state` | `- free_h h0` |
| 11 | `start:communicate_rock_data_r0_x1` |  |
| 12 | `end:turn_on_dropping_s2` |  |
| 12 | `end:turn_on_dropping_s1` |  |
| 12 | `end:turn_on_good_hand_h0_x0` |  |
| 12 | `state` | `+ free_s s1, free_s s2, ready h0 x0, ready_to_drop s1` |
| 13 | `end:drop_s2` |  |
| 13 | `end:communicate_rock_data_r0_x1` |  |
| 13 | `state` | `outcome communicate_rock_data_r0_x1:0; + communicated_rock_data x1; - ready_to_drop s2` |
| 13 | `start:turn_on_good_hand_h2_x3` |  |
| 13 | `state` | `- free_h h2` |
| 13 | `start:communicate_image_data_r0_o0` |  |
| 13 | `start:sample_rock_r1_s2_x2_h3` |  |
| 13 | `state` | `- free_s s2` |
| 13 | `start:turn_on_dropping_s3` |  |
| 13 | `state` | `- free_s s3` |
| 13 | `start:communicate_rock_data_r0_x1` |  |
| 13 | `start:drop_s1` |  |
| 14 | `end:calibrate_c0_o0` |  |
| 14 | `end:calibrate_c1_o1` |  |
| 14 | `end:turn_on_good_hand_h2_x3` |  |
| 14 | `end:turn_on_dropping_s3` |  |
| 14 | `state` | `+ calibrated c0 o0, calibrated c1 o1, free_s s3, ready h2 x3, ready_to_drop s3` |
| 14 | `start:drop_s3` |  |
| 14 | `start:take_image_r1_o1_c1` |  |
| 14 | `start:take_image_r0_o0_c0` |  |
| 14 | `start:communicate_rock_data_r1_x3` |  |
| 14 | `start:turn_on_dropping_s1` |  |
| 14 | `state` | `- free_s s1` |
| 14 | `start:calibrate_c0_o0` |  |
| 14 | `start:calibrate_c1_o1` |  |
| 15 | `end:sample_rock_r0_s0_x0_h1` |  |
| 15 | `end:communicate_image_data_r0_o0` |  |
| 15 | `end:communicate_rock_data_r0_x1` |  |
| 15 | `end:turn_on_dropping_s1` |  |
| 15 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_rock_data_r0_x1:0, sample_rock_r0_s0_x0_h1:2; + communicated_image_data o0, free_s s0, free_s s1` |
| 16 | `end:drop_s1` |  |
| 16 | `end:communicate_rock_data_r1_x3` |  |
| 16 | `state` | `outcome communicate_rock_data_r1_x3:0; + communicated_rock_data x3; - full s1, ready_to_drop s1` |
| 16 | `start:sample_rock_r0_s0_x0_h1` |  |
| 16 | `state` | `- free_s s0` |
| 16 | `start:communicate_image_data_r0_o0` |  |
| 16 | `start:sample_rock_r0_s1_x0_h1` |  |
| 16 | `state` | `- free_s s1` |
| 16 | `start:communicate_image_data_r1_o1` |  |
| 16 | `start:turn_on_dropping_s3` |  |
| 16 | `state` | `- free_s s3` |
| 17 | `end:drop_s3` |  |
| 17 | `end:turn_on_dropping_s3` |  |
| 17 | `state` | `+ free_s s3; - full s3` |
| 17 | `start:communicate_rock_data_r1_x3` |  |
| 17 | `start:drop_s3` |  |
| 18 | `end:calibrate_c0_o0` |  |
| 18 | `end:calibrate_c1_o1` |  |
| 18 | `end:communicate_image_data_r0_o0` |  |
| 18 | `end:communicate_image_data_r1_o1` |  |
| 18 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_image_data_r1_o1:1` |
| 18 | `start:communicate_rock_data_r0_x1` |  |
| 18 | `start:turn_on_dropping_s3` |  |
| 18 | `state` | `- free_s s3` |
| 18 | `start:calibrate_c0_o0` |  |
| 18 | `start:communicate_image_data_r0_o0` |  |
| 19 | `end:communicate_rock_data_r1_x3` |  |
| 19 | `end:turn_on_dropping_s3` |  |
| 19 | `state` | `outcome communicate_rock_data_r1_x3:1; + free_s s3; - communicated_rock_data x3` |
| 19 | `start:calibrate_c1_o1` |  |
| 19 | `start:communicate_image_data_r1_o1` |  |
| 19 | `start:turn_on_dropping_s3` |  |
| 19 | `state` | `- free_s s3` |
| 20 | `end:take_image_r1_o1_c1` |  |
| 20 | `end:take_image_r0_o0_c0` |  |
| 20 | `end:drop_s3` |  |
| 20 | `end:communicate_rock_data_r0_x1` |  |
| 20 | `end:communicate_image_data_r0_o0` |  |
| 20 | `end:turn_on_dropping_s3` |  |
| 20 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_rock_data_r0_x1:1, take_image_r0_o0_c0:1, take_image_r1_o1_c1:0; + free_s s3; - calibrated c0 o0, calibrated c1 o1, communicated_rock_data x1, have_image r0 o0` |
| 20 | `start:communicate_rock_data_r0_x1` |  |
| 21 | `end:communicate_image_data_r1_o1` |  |
| 21 | `state` | `outcome communicate_image_data_r1_o1:1` |
| 21 | `start:turn_on_dropping_s3` |  |
| 21 | `state` | `- free_s s3` |
| 21 | `start:communicate_rock_data_r1_x3` |  |
| 21 | `start:drop_s3` |  |
| 22 | `end:calibrate_c0_o0` |  |
| 22 | `end:communicate_rock_data_r0_x1` |  |
| 22 | `end:turn_on_dropping_s3` |  |
| 22 | `state` | `outcome communicate_rock_data_r0_x1:0; + calibrated c0 o0, communicated_rock_data x1, free_s s3` |
| 22 | `start:turn_on_dropping_s3` |  |
| 22 | `state` | `- free_s s3` |
| 22 | `start:communicate_rock_data_r0_x1` |  |
| 22 | `start:calibrate_c0_o0` |  |
| 22 | `start:communicate_image_data_r1_o1` |  |
| 22 | `start:take_image_r0_o0_c0` |  |
| 23 | `end:sample_rock_r1_s2_x2_h3` |  |
| 23 | `end:calibrate_c1_o1` |  |
| 23 | `end:communicate_rock_data_r1_x3` |  |
| 23 | `end:turn_on_dropping_s3` |  |
| 23 | `state` | `outcome communicate_rock_data_r1_x3:1, sample_rock_r1_s2_x2_h3:2; + calibrated c1 o1, free_s s2, free_s s3` |
| 23 | `start:calibrate_c1_o1` |  |
| 23 | `start:turn_on_dropping_s3` |  |
| 23 | `state` | `- free_s s3` |
| 23 | `start:take_image_r1_o1_c1` |  |
| 23 | `start:communicate_rock_data_r1_x3` |  |
| 23 | `start:sample_rock_good_r1_s2_x3_h2` |  |
| 23 | `state` | `- free_s s2` |
| 24 | `end:drop_s3` |  |
| 24 | `end:communicate_rock_data_r0_x1` |  |
| 24 | `end:communicate_image_data_r1_o1` |  |
| 24 | `end:turn_on_dropping_s3` |  |
| 24 | `state` | `outcome communicate_image_data_r1_o1:1, communicate_rock_data_r0_x1:0; + free_s s3` |
| 24 | `start:communicate_image_data_r1_o1` |  |
| 24 | `start:turn_on_dropping_s3` |  |
| 24 | `state` | `- free_s s3` |
| 24 | `start:communicate_rock_data_r0_x1` |  |
| 25 | `end:communicate_rock_data_r1_x3` |  |
| 25 | `end:turn_on_dropping_s3` |  |
| 25 | `state` | `outcome communicate_rock_data_r1_x3:0; + communicated_rock_data x3, free_s s3` |
| 25 | `start:turn_on_dropping_s3` |  |
| 25 | `state` | `- free_s s3` |
| 25 | `start:communicate_rock_data_r1_x3` |  |
| 26 | `end:sample_rock_r0_s0_x0_h1` |  |
| 26 | `end:sample_rock_r0_s1_x0_h1` |  |
| 26 | `end:calibrate_c0_o0` |  |
| 26 | `end:communicate_image_data_r1_o1` |  |
| 26 | `end:communicate_rock_data_r0_x1` |  |
| 26 | `end:turn_on_dropping_s3` |  |
| 26 | `state` | `outcome communicate_image_data_r1_o1:0, communicate_rock_data_r0_x1:1, sample_rock_r0_s0_x0_h1:2, sample_rock_r0_s1_x0_h1:2; + communicated_image_data o1, free_s s0, free_s s1, free_s s3; - communicated_rock_data x1` |
| 26 | `start:turn_on_dropping_s0` |  |
| 26 | `state` | `- free_s s0` |
| 26 | `start:sample_rock_good_r0_s1_x0_h0` |  |
| 26 | `state` | `- free_s s1` |
| 26 | `start:calibrate_c0_o0` |  |
| 26 | `start:communicate_image_data_r1_o1` |  |
| 26 | `start:drop_s3` |  |
| 26 | `start:turn_on_dropping_s3` |  |
| 26 | `state` | `- free_s s3` |
| 27 | `end:calibrate_c1_o1` |  |
| 27 | `end:communicate_rock_data_r1_x3` |  |
| 27 | `end:turn_on_dropping_s0` |  |
| 27 | `end:turn_on_dropping_s3` |  |
| 27 | `state` | `outcome communicate_rock_data_r1_x3:0; + free_s s0, free_s s3, ready_to_drop s0` |
| 27 | `start:drop_s0` |  |
| 27 | `start:turn_on_dropping_s3` |  |
| 27 | `state` | `- free_s s3` |
| 27 | `start:communicate_rock_data_r0_x1` |  |
| 27 | `start:calibrate_c1_o1` |  |
| 27 | `start:communicate_rock_data_r1_x3` |  |
| 27 | `start:turn_on_dropping_s0` |  |
| 27 | `state` | `- free_s s0` |
| 28 | `end:take_image_r0_o0_c0` |  |
| 28 | `end:sample_rock_good_r1_s2_x3_h2` |  |
| 28 | `end:communicate_image_data_r1_o1` |  |
| 28 | `end:turn_on_dropping_s3` |  |
| 28 | `end:turn_on_dropping_s0` |  |
| 28 | `state` | `outcome communicate_image_data_r1_o1:1, sample_rock_good_r1_s2_x3_h2:0, take_image_r0_o0_c0:0; + free_h h2, free_s s0, free_s s2, free_s s3, full s2, have_image r0 o0; - calibrated c0 o0, communicated_image_data o1, ready h2 x3` |
| 29 | `end:take_image_r1_o1_c1` |  |
| 29 | `end:drop_s3` |  |
| 29 | `end:communicate_rock_data_r0_x1` |  |
| 29 | `end:communicate_rock_data_r1_x3` |  |
| 29 | `state` | `outcome communicate_rock_data_r0_x1:0, communicate_rock_data_r1_x3:0, take_image_r1_o1_c1:0; + communicated_rock_data x1; - calibrated c1 o1, ready_to_drop s3` |
| 29 | `start:turn_on_dropping_s2` |  |
| 29 | `state` | `- free_s s2` |
| 29 | `start:communicate_rock_data_r1_x3` |  |
| 29 | `start:communicate_image_data_r1_o1` |  |
| 29 | `start:communicate_rock_data_r0_x1` |  |
| 29 | `start:turn_on_good_hand_h2_x2` |  |
| 29 | `state` | `- free_h h2` |
| 29 | `start:communicate_image_data_r0_o0` |  |
| 29 | `start:turn_on_dropping_s0` |  |
| 29 | `state` | `- free_s s0` |
| 29 | `start:turn_on_dropping_s3` |  |
| 29 | `state` | `- free_s s3` |
| 30 | `end:calibrate_c0_o0` |  |
| 30 | `end:drop_s0` |  |
| 30 | `end:turn_on_dropping_s2` |  |
| 30 | `end:turn_on_good_hand_h2_x2` |  |
| 30 | `end:turn_on_dropping_s0` |  |
| 30 | `end:turn_on_dropping_s3` |  |
| 30 | `state` | `+ calibrated c0 o0, free_s s0, free_s s2, free_s s3, ready h2 x2, ready_to_drop s2, ready_to_drop s3` |
| 30 | `start:turn_on_dropping_s3` |  |
| 30 | `state` | `- free_s s3` |
| 30 | `start:turn_on_dropping_s2` |  |
| 30 | `state` | `- free_s s2` |
| 30 | `start:calibrate_c0_o0` |  |
| 30 | `start:drop_s0` |  |
| 30 | `start:drop_s2` |  |
| 30 | `start:turn_on_dropping_s0` |  |
| 30 | `state` | `- free_s s0` |
| 31 | `end:sample_rock_good_r0_s1_x0_h0` |  |
| 31 | `end:calibrate_c1_o1` |  |
| 31 | `end:communicate_rock_data_r1_x3` |  |
| 31 | `end:communicate_image_data_r1_o1` |  |
| 31 | `end:communicate_rock_data_r0_x1` |  |
| 31 | `end:communicate_image_data_r0_o0` |  |
| 31 | `end:turn_on_dropping_s3` |  |
| 31 | `end:turn_on_dropping_s2` |  |
| 31 | `end:turn_on_dropping_s0` |  |
| 31 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_image_data_r1_o1:1, communicate_rock_data_r0_x1:1, communicate_rock_data_r1_x3:0, sample_rock_good_r0_s1_x0_h0:0; + calibrated c1 o1, free_h h0, free_s s0, free_s s1, free_s s2, free_s s3, full s1, have_rock_analysis r0 x0; - communicated_rock_data x1, ready h0 x0` |
| 31 | `start:communicate_rock_data_r1_x3` |  |
| 31 | `start:turn_on_dropping_s1` |  |
| 31 | `state` | `- free_s s1` |
| 31 | `start:drop_s3` |  |
| 31 | `start:turn_on_dropping_s3` |  |
| 31 | `state` | `- free_s s3` |
| 31 | `start:communicate_rock_data_r0_x0` |  |
| 31 | `start:calibrate_c1_o1` |  |
| 31 | `start:communicate_rock_data_r0_x1` |  |
| 31 | `start:communicate_image_data_r0_o0` |  |
| 31 | `start:turn_on_dropping_s0` |  |
| 31 | `state` | `- free_s s0` |
| 32 | `end:turn_on_dropping_s1` |  |
| 32 | `end:turn_on_dropping_s3` |  |
| 32 | `end:turn_on_dropping_s0` |  |
| 32 | `state` | `+ free_s s0, free_s s1, free_s s3, ready_to_drop s1` |
| 32 | `start:drop_s1` |  |
| 32 | `start:turn_on_dropping_s3` |  |
| 32 | `state` | `- free_s s3` |
| 32 | `start:turn_on_dropping_s1` |  |
| 32 | `state` | `- free_s s1` |
| 32 | `start:turn_on_dropping_s0` |  |
| 32 | `state` | `- free_s s0` |
| 32 | `start:communicate_image_data_r1_o1` |  |
| 32 | `start:turn_on_dropping_s2` |  |
| 32 | `state` | `- free_s s2` |
| 32 | `start:turn_on_good_hand_h0_x0` |  |
| 32 | `state` | `- free_h h0` |
| 33 | `end:drop_s0` |  |
| 33 | `end:drop_s2` |  |
| 33 | `end:communicate_rock_data_r1_x3` |  |
| 33 | `end:communicate_rock_data_r0_x0` |  |
| 33 | `end:communicate_rock_data_r0_x1` |  |
| 33 | `end:communicate_image_data_r0_o0` |  |
| 33 | `end:turn_on_dropping_s3` |  |
| 33 | `end:turn_on_dropping_s1` |  |
| 33 | `end:turn_on_dropping_s0` |  |
| 33 | `end:turn_on_dropping_s2` |  |
| 33 | `end:turn_on_good_hand_h0_x0` |  |
| 33 | `state` | `outcome communicate_image_data_r0_o0:1, communicate_rock_data_r0_x0:0, communicate_rock_data_r0_x1:0, communicate_rock_data_r1_x3:1; + communicated_rock_data x0, communicated_rock_data x1, free_s s0, free_s s1, free_s s2, free_s s3, ready h0 x0; - communicated_image_data o0, communicated_rock_data x3, full s2` |
| 33 | `start:communicate_rock_data_r0_x0` |  |
| 33 | `start:turn_on_dropping_s0` |  |
| 33 | `state` | `- free_s s0` |
| 33 | `start:communicate_rock_data_r1_x3` |  |
| 33 | `start:turn_on_dropping_s1` |  |
| 33 | `state` | `- free_s s1` |
| 33 | `start:communicate_image_data_r0_o0` |  |
| 33 | `start:turn_on_dropping_s2` |  |
| 33 | `state` | `- free_s s2` |
| 33 | `start:communicate_rock_data_r0_x1` |  |
| 34 | `end:calibrate_c0_o0` |  |
| 34 | `end:drop_s3` |  |
| 34 | `end:communicate_image_data_r1_o1` |  |
| 34 | `end:turn_on_dropping_s0` |  |
| 34 | `end:turn_on_dropping_s1` |  |
| 34 | `end:turn_on_dropping_s2` |  |
| 34 | `state` | `outcome communicate_image_data_r1_o1:0; + communicated_image_data o1, free_s s0, free_s s1, free_s s2; - ready_to_drop s3` |
| 34 | `start:turn_on_dropping_s3` |  |
| 34 | `state` | `- free_s s3` |
| 34 | `start:turn_on_dropping_s1` |  |
| 34 | `state` | `- free_s s1` |
| 34 | `start:turn_on_dropping_s2` |  |
| 34 | `state` | `- free_s s2` |
| 35 | `end:calibrate_c1_o1` |  |
| 35 | `end:drop_s1` |  |
| 35 | `end:communicate_rock_data_r0_x0` |  |
| 35 | `end:communicate_rock_data_r1_x3` |  |
| 35 | `end:communicate_image_data_r0_o0` |  |
| 35 | `end:communicate_rock_data_r0_x1` |  |
| 35 | `end:turn_on_dropping_s3` |  |
| 35 | `end:turn_on_dropping_s1` |  |
| 35 | `end:turn_on_dropping_s2` |  |
| 35 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_rock_data_r0_x0:0, communicate_rock_data_r0_x1:1, communicate_rock_data_r1_x3:1; + communicated_image_data o0, free_s s1, free_s s2, free_s s3, ready_to_drop s3; - communicated_rock_data x1, full s1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/05_nasa_rover_2/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/05_nasa_rover_2/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/05_nasa_rover_2/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 35 · wall 0.17초</summary>

종료 이유: `goal_deadline:communicated_rock_data x3`.

최종 미달성 목표: `communicated_image_data o0`, `communicated_image_data o1`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 35 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/05_nasa_rover_2/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/05_nasa_rover_2/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/05_nasa_rover_2/rae_upom/accepted.jsonl).

</details>

#### Nasa Rover(3) — `06_nasa_rover_3`

입력: [problem.pddl](../../code/data/paper/06_nasa_rover_3/problem.pddl) · 마감 35 · 목표: `communicated_image_data o0`, `communicated_image_data o1`, `communicated_image_data o2`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`, `communicated_rock_data x4`, `communicated_rock_data x5`.

<details><summary>00_changmin — 시간 초과 · 마지막 모델 시각 35 · wall 20.00초</summary>

종료 이유: `프로세스 실행시간 상한 도달; 불가능 판정 아님`.

최종 미달성 목표: `communicated_image_data(o0)`, `communicated_image_data(o1)`, `communicated_image_data(o2)`, `communicated_rock_data(x0)`, `communicated_rock_data(x1)`, `communicated_rock_data(x2)`, `communicated_rock_data(x3)`, `communicated_rock_data(x4)`, `communicated_rock_data(x5)`.

행동 구간(시작을 선택한 순서):

- `calibrate_c0_o0` `0 → 4`
- `turn_on_dropping_s0` `0 → 1`
- `calibrate_c1_o1` `0 → 4`
- `calibrate_c2_o2` `0 → 4`
- `turn_on_dropping_s2` `0 → 1`
- `turn_on_dropping_s1` `0 → 1`
- `drop_s2` `1 → 4`
- `drop_s0` `4 → 7`
- `drop_s1` `4 → 7`
- `turn_on_dropping_s2` `4 → 5`
- `turn_on_dropping_s3` `4 → 5`
- `turn_on_dropping_s4` `4 → 5`
- `turn_on_dropping_s5` `4 → 5`
- `drop_s4` `5 → 8`
- `drop_s3` `5 → 8`
- `drop_s5` `5 → 8`
- `turn_on_good_hand_h0_x1` `5 → 6`
- `turn_on_good_hand_h2_x2` `5 → 6`
- `drop_s2` `5 → 8`
- `sample_rock_good_r0_s1_x1_h0` `7 → 12`
- `sample_rock_good_r1_s3_x2_h2` `8 → 13`
- `turn_on_dropping_s1` `12 → 13`
- `turn_on_dropping_s2` `13 → 14`
- `turn_on_dropping_s0` `13 → 14`
- `drop_s1` `13 → 16`
- `drop_s0` `14 → 17`
- `turn_on_dropping_s3` `14 → 15`
- `turn_on_dropping_s5` `14 → 15`
- `drop_s2` `14 → 17`
- `drop_s5` `15 → 18`
- `turn_on_good_hand_h0_x0` `15 → 16`
- `turn_on_dropping_s1` `16 → 17`
- `drop_s3` `16 → 19`
- `turn_on_good_hand_h2_x2` `16 → 17`
- `sample_rock_good_r0_s0_x0_h0` `17 → 22`
- `drop_s1` `17 → 20`
- `sample_rock_good_r1_s2_x2_h2` `17 → 22`
- `turn_on_dropping_s4` `18 → 19`
- `turn_on_dropping_s5` `18 → 19`
- `drop_s4` `19 → 22`
- `turn_on_dropping_s3` `19 → 20`
- `drop_s3` `22 → 25`
- `drop_s5` `25 → 28`
- `turn_on_dropping_s1` `25 → 26`
- `turn_on_dropping_s2` `25 → 26`
- `turn_on_dropping_s0` `25 → 26`
- `drop_s0` `26 → 29`
- `drop_s1` `26 → 29`
- `drop_s2` `26 → 29`
- `turn_on_dropping_s0` `29 → 30`
- `drop_s0` `30 → 33`
- `turn_on_dropping_s0` `33 → 34`
- `drop_s0` `34 → 미완료`
- `turn_on_dropping_s1` `34 → 35`
- `drop_s1` `35 → 미완료`
- `turn_on_dropping_s2` `35 → 미완료`
- `turn_on_dropping_s3` `35 → 미완료`
- `turn_on_dropping_s4` `35 → 미완료`
- `turn_on_dropping_s5` `35 → 미완료`
- `turn_on_good_hand_h0_x0` `35 → 미완료`
- `turn_on_good_hand_h2_x2` `35 → 미완료`
- `turn_on_good_hand_h4_x4` `35 → 미완료`
- `take_image_r0_o0_c0` `35 → 미완료`
- `take_image_r1_o1_c1` `35 → 미완료`
- `take_image_r2_o2_c2` `35 → 미완료`
- `communicate_rock_data_r0_x0` `35 → 미완료`
- `communicate_rock_data_r0_x1` `35 → 미완료`
- `communicate_rock_data_r1_x2` `35 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_calibrate_c0_o0` |  |
| 0 | `start_turn_on_dropping_s0` |  |
| 0 | `start_calibrate_c1_o1` |  |
| 0 | `start_calibrate_c2_o2` |  |
| 0 | `start_turn_on_dropping_s2` |  |
| 0 | `start_turn_on_dropping_s1` |  |
| 1 | `end_turn_on_dropping_s0` |  |
| 1 | `end_turn_on_dropping_s2` |  |
| 1 | `end_turn_on_dropping_s1` |  |
| 1 | `start_drop_s2` |  |
| 4 | `end_drop_s2` |  |
| 4 | `start_drop_s0` |  |
| 4 | `start_drop_s1` |  |
| 4 | `start_turn_on_dropping_s2` |  |
| 4 | `end_calibrate_c2_o2` |  |
| 4 | `start_turn_on_dropping_s3` |  |
| 4 | `end_calibrate_c0_o0` |  |
| 4 | `start_turn_on_dropping_s4` |  |
| 4 | `start_turn_on_dropping_s5` |  |
| 4 | `end_calibrate_c1_o1` |  |
| 5 | `end_turn_on_dropping_s4` |  |
| 5 | `start_drop_s4` |  |
| 5 | `end_turn_on_dropping_s3` |  |
| 5 | `end_turn_on_dropping_s5` |  |
| 5 | `start_drop_s3` |  |
| 5 | `start_drop_s5` |  |
| 5 | `start_turn_on_good_hand_h0_x1` |  |
| 5 | `end_turn_on_dropping_s2` |  |
| 5 | `start_turn_on_good_hand_h2_x2` |  |
| 5 | `start_drop_s2` |  |
| 6 | `end_turn_on_good_hand_h0_x1` |  |
| 6 | `end_turn_on_good_hand_h2_x2` |  |
| 7 | `end_drop_s1` |  |
| 7 | `end_drop_s0` |  |
| 7 | `start_sample_rock_good_r0_s1_x1_h0` |  |
| 8 | `end_drop_s2` |  |
| 8 | `end_drop_s3` |  |
| 8 | `start_sample_rock_good_r1_s3_x2_h2` |  |
| 8 | `end_drop_s5` |  |
| 8 | `end_drop_s4` |  |
| 12 | `end_sample_rock_good_r0_s1_x1_h0` |  |
| 12 | `start_turn_on_dropping_s1` |  |
| 13 | `end_turn_on_dropping_s1` |  |
| 13 | `end_sample_rock_good_r1_s3_x2_h2` |  |
| 13 | `start_turn_on_dropping_s2` |  |
| 13 | `start_turn_on_dropping_s0` |  |
| 13 | `start_drop_s1` |  |
| 14 | `end_turn_on_dropping_s0` |  |
| 14 | `start_drop_s0` |  |
| 14 | `start_turn_on_dropping_s3` |  |
| 14 | `start_turn_on_dropping_s5` |  |
| 14 | `end_turn_on_dropping_s2` |  |
| 14 | `start_drop_s2` |  |
| 15 | `end_turn_on_dropping_s5` |  |
| 15 | `start_drop_s5` |  |
| 15 | `start_turn_on_good_hand_h0_x0` |  |
| 15 | `end_turn_on_dropping_s3` |  |
| 16 | `end_drop_s1` |  |
| 16 | `start_turn_on_dropping_s1` |  |
| 16 | `start_drop_s3` |  |
| 16 | `start_turn_on_good_hand_h2_x2` |  |
| 16 | `end_turn_on_good_hand_h0_x0` |  |
| 17 | `end_drop_s0` |  |
| 17 | `start_sample_rock_good_r0_s0_x0_h0` |  |
| 17 | `end_turn_on_dropping_s1` |  |
| 17 | `start_drop_s1` |  |
| 17 | `end_drop_s2` |  |
| 17 | `end_turn_on_good_hand_h2_x2` |  |
| 17 | `start_sample_rock_good_r1_s2_x2_h2` |  |
| 18 | `end_drop_s5` |  |
| 18 | `start_turn_on_dropping_s4` |  |
| 18 | `start_turn_on_dropping_s5` |  |
| 19 | `end_turn_on_dropping_s4` |  |
| 19 | `end_drop_s3` |  |
| 19 | `start_drop_s4` |  |
| 19 | `start_turn_on_dropping_s3` |  |
| 19 | `end_turn_on_dropping_s5` |  |
| 20 | `end_drop_s1` |  |
| 20 | `end_turn_on_dropping_s3` |  |
| 22 | `end_sample_rock_good_r1_s2_x2_h2` |  |
| 22 | `start_drop_s3` |  |
| 22 | `end_sample_rock_good_r0_s0_x0_h0` |  |
| 22 | `end_drop_s4` |  |
| 25 | `end_drop_s3` |  |
| 25 | `start_drop_s5` |  |
| 25 | `start_turn_on_dropping_s1` |  |
| 25 | `start_turn_on_dropping_s2` |  |
| 25 | `start_turn_on_dropping_s0` |  |
| 26 | `end_turn_on_dropping_s0` |  |
| 26 | `start_drop_s0` |  |
| 26 | `end_turn_on_dropping_s1` |  |
| 26 | `start_drop_s1` |  |
| 26 | `end_turn_on_dropping_s2` |  |
| 26 | `start_drop_s2` |  |
| 28 | `end_drop_s5` |  |
| 29 | `end_drop_s0` |  |
| 29 | `end_drop_s1` |  |
| 29 | `end_drop_s2` |  |
| 29 | `start_turn_on_dropping_s0` |  |
| 30 | `end_turn_on_dropping_s0` |  |
| 30 | `start_drop_s0` |  |
| 33 | `end_drop_s0` |  |
| 33 | `start_turn_on_dropping_s0` |  |
| 34 | `end_turn_on_dropping_s0` |  |
| 34 | `start_drop_s0` |  |
| 34 | `start_turn_on_dropping_s1` |  |
| 35 | `end_turn_on_dropping_s1` |  |
| 35 | `start_drop_s1` |  |
| 35 | `start_turn_on_dropping_s2` |  |
| 35 | `start_turn_on_dropping_s3` |  |
| 35 | `start_turn_on_dropping_s4` |  |
| 35 | `start_turn_on_dropping_s5` |  |
| 35 | `start_turn_on_good_hand_h0_x0` |  |
| 35 | `start_turn_on_good_hand_h2_x2` |  |
| 35 | `start_turn_on_good_hand_h4_x4` |  |
| 35 | `start_take_image_r0_o0_c0` |  |
| 35 | `start_take_image_r1_o1_c1` |  |
| 35 | `start_take_image_r2_o2_c2` |  |
| 35 | `start_communicate_rock_data_r0_x0` |  |
| 35 | `start_communicate_rock_data_r0_x1` |  |
| 35 | `start_communicate_rock_data_r1_x2` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/06_nasa_rover_3/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/06_nasa_rover_3/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/06_nasa_rover_3/changmin/native/20261027_083058_06_nasa_rover_3_0dcd2138/plan.json).

</details>

<details><summary>01_TP_MCTS — 계획 실패 · 마지막 모델 시각 35 · wall 15.12초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 별도 상태 snapshot 없음.

행동 구간(시작을 선택한 순서):

- `calibrate_c0_o0` `0 → 4`
- `turn_on_dropping_s0` `0 → 1`
- `calibrate_c1_o1` `0 → 4`
- `calibrate_c2_o2` `0 → 4`
- `turn_on_dropping_s2` `0 → 1`
- `turn_on_dropping_s1` `0 → 1`
- `drop_s0` `1 → 4`
- `drop_s1` `1 → 4`
- `drop_s2` `4 → 7`
- `turn_on_dropping_s1` `4 → 5`
- `turn_on_dropping_s3` `4 → 5`
- `turn_on_dropping_s4` `4 → 5`
- `turn_on_dropping_s5` `4 → 5`
- `turn_on_dropping_s0` `4 → 5`
- `drop_s1` `5 → 8`
- `drop_s0` `5 → 8`
- `drop_s3` `5 → 8`
- `drop_s5` `5 → 8`
- `drop_s4` `5 → 8`
- `turn_on_dropping_s1` `8 → 9`
- `turn_on_dropping_s0` `8 → 9`
- `turn_on_dropping_s2` `8 → 9`
- `drop_s0` `9 → 12`
- `turn_on_dropping_s3` `9 → 10`
- `turn_on_dropping_s4` `9 → 10`
- `drop_s2` `9 → 12`
- `turn_on_dropping_s5` `9 → 10`
- `drop_s1` `10 → 13`
- `drop_s3` `10 → 13`
- `drop_s5` `12 → 15`
- `drop_s4` `12 → 15`
- `turn_on_dropping_s0` `15 → 16`
- `turn_on_dropping_s2` `15 → 16`
- `drop_s2` `16 → 19`
- `drop_s0` `16 → 19`
- `turn_on_dropping_s1` `16 → 17`
- `turn_on_dropping_s3` `16 → 17`
- `drop_s1` `19 → 22`
- `drop_s3` `19 → 22`
- `turn_on_dropping_s3` `22 → 23`
- `turn_on_dropping_s0` `22 → 23`
- `turn_on_dropping_s1` `22 → 23`
- `turn_on_dropping_s2` `22 → 23`
- `drop_s0` `23 → 26`
- `drop_s1` `23 → 26`
- `drop_s2` `26 → 29`
- `drop_s3` `29 → 32`
- `turn_on_dropping_s0` `32 → 33`
- `drop_s0` `33 → 미완료`
- `turn_on_dropping_s1` `33 → 34`
- `drop_s1` `34 → 미완료`
- `turn_on_dropping_s2` `34 → 35`
- `drop_s2` `35 → 미완료`
- `turn_on_dropping_s3` `35 → 미완료`
- `turn_on_dropping_s4` `35 → 미완료`
- `turn_on_dropping_s5` `35 → 미완료`
- `turn_on_good_hand_h0_x0` `35 → 미완료`
- `turn_on_good_hand_h2_x2` `35 → 미완료`
- `turn_on_good_hand_h4_x4` `35 → 미완료`
- `take_image_r0_o0_c0` `35 → 미완료`
- `take_image_r1_o1_c1` `35 → 미완료`
- `take_image_r2_o2_c2` `35 → 미완료`
- `turn_on_hand_h1_x0` `35 → 35`
- `turn_on_hand_h1_x0` `35 → 35`
- `turn_on_hand_h3_x2` `35 → 35`
- `turn_on_hand_h5_x4` `35 → 35`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_calibrate_c0_o0` |  |
| 0 | `start_turn_on_dropping_s0` |  |
| 0 | `start_calibrate_c1_o1` |  |
| 0 | `start_calibrate_c2_o2` |  |
| 0 | `start_turn_on_dropping_s2` |  |
| 0 | `start_turn_on_dropping_s1` |  |
| 1 | `end_turn_on_dropping_s0` |  |
| 1 | `start_drop_s0` |  |
| 1 | `end_turn_on_dropping_s1` |  |
| 1 | `start_drop_s1` |  |
| 1 | `end_turn_on_dropping_s2` |  |
| 4 | `end_drop_s0` |  |
| 4 | `end_calibrate_c0_o0` |  |
| 4 | `start_drop_s2` |  |
| 4 | `end_drop_s1` |  |
| 4 | `start_turn_on_dropping_s1` |  |
| 4 | `start_turn_on_dropping_s3` |  |
| 4 | `end_calibrate_c2_o2` |  |
| 4 | `start_turn_on_dropping_s4` |  |
| 4 | `start_turn_on_dropping_s5` |  |
| 4 | `start_turn_on_dropping_s0` |  |
| 4 | `end_calibrate_c1_o1` |  |
| 5 | `end_turn_on_dropping_s1` |  |
| 5 | `end_turn_on_dropping_s3` |  |
| 5 | `start_drop_s1` |  |
| 5 | `end_turn_on_dropping_s0` |  |
| 5 | `start_drop_s0` |  |
| 5 | `end_turn_on_dropping_s4` |  |
| 5 | `start_drop_s3` |  |
| 5 | `end_turn_on_dropping_s5` |  |
| 5 | `start_drop_s5` |  |
| 5 | `start_drop_s4` |  |
| 7 | `end_drop_s2` |  |
| 8 | `end_drop_s4` |  |
| 8 | `end_drop_s1` |  |
| 8 | `end_drop_s3` |  |
| 8 | `start_turn_on_dropping_s1` |  |
| 8 | `end_drop_s0` |  |
| 8 | `start_turn_on_dropping_s0` |  |
| 8 | `end_drop_s5` |  |
| 8 | `start_turn_on_dropping_s2` |  |
| 9 | `end_turn_on_dropping_s0` |  |
| 9 | `start_drop_s0` |  |
| 9 | `start_turn_on_dropping_s3` |  |
| 9 | `start_turn_on_dropping_s4` |  |
| 9 | `end_turn_on_dropping_s2` |  |
| 9 | `start_drop_s2` |  |
| 9 | `start_turn_on_dropping_s5` |  |
| 9 | `end_turn_on_dropping_s1` |  |
| 10 | `end_turn_on_dropping_s3` |  |
| 10 | `end_turn_on_dropping_s4` |  |
| 10 | `start_drop_s1` |  |
| 10 | `end_turn_on_dropping_s5` |  |
| 10 | `start_drop_s3` |  |
| 12 | `end_drop_s2` |  |
| 12 | `start_drop_s5` |  |
| 12 | `end_drop_s0` |  |
| 12 | `start_drop_s4` |  |
| 13 | `end_drop_s3` |  |
| 13 | `end_drop_s1` |  |
| 15 | `end_drop_s5` |  |
| 15 | `end_drop_s4` |  |
| 15 | `start_turn_on_dropping_s0` |  |
| 15 | `start_turn_on_dropping_s2` |  |
| 16 | `end_turn_on_dropping_s2` |  |
| 16 | `start_drop_s2` |  |
| 16 | `end_turn_on_dropping_s0` |  |
| 16 | `start_drop_s0` |  |
| 16 | `start_turn_on_dropping_s1` |  |
| 16 | `start_turn_on_dropping_s3` |  |
| 17 | `end_turn_on_dropping_s1` |  |
| 17 | `end_turn_on_dropping_s3` |  |
| 19 | `end_drop_s0` |  |
| 19 | `start_drop_s1` |  |
| 19 | `end_drop_s2` |  |
| 19 | `start_drop_s3` |  |
| 22 | `end_drop_s1` |  |
| 22 | `end_drop_s3` |  |
| 22 | `start_turn_on_dropping_s3` |  |
| 22 | `start_turn_on_dropping_s0` |  |
| 22 | `start_turn_on_dropping_s1` |  |
| 22 | `start_turn_on_dropping_s2` |  |
| 23 | `end_turn_on_dropping_s0` |  |
| 23 | `end_turn_on_dropping_s1` |  |
| 23 | `start_drop_s0` |  |
| 23 | `start_drop_s1` |  |
| 23 | `end_turn_on_dropping_s2` |  |
| 23 | `end_turn_on_dropping_s3` |  |
| 26 | `end_drop_s0` |  |
| 26 | `end_drop_s1` |  |
| 26 | `start_drop_s2` |  |
| 29 | `end_drop_s2` |  |
| 29 | `start_drop_s3` |  |
| 32 | `end_drop_s3` |  |
| 32 | `start_turn_on_dropping_s0` |  |
| 33 | `end_turn_on_dropping_s0` |  |
| 33 | `start_drop_s0` |  |
| 33 | `start_turn_on_dropping_s1` |  |
| 34 | `end_turn_on_dropping_s1` |  |
| 34 | `start_drop_s1` |  |
| 34 | `start_turn_on_dropping_s2` |  |
| 35 | `end_turn_on_dropping_s2` |  |
| 35 | `start_drop_s2` |  |
| 35 | `start_turn_on_dropping_s3` |  |
| 35 | `start_turn_on_dropping_s4` |  |
| 35 | `start_turn_on_dropping_s5` |  |
| 35 | `start_turn_on_good_hand_h0_x0` |  |
| 35 | `start_turn_on_good_hand_h2_x2` |  |
| 35 | `start_turn_on_good_hand_h4_x4` |  |
| 35 | `start_take_image_r0_o0_c0` |  |
| 35 | `start_take_image_r1_o1_c1` |  |
| 35 | `start_take_image_r2_o2_c2` |  |
| 35 | `turn_on_hand_h1_x0` |  |
| 35 | `turn_on_hand_h1_x0` |  |
| 35 | `turn_on_hand_h3_x2` |  |
| 35 | `turn_on_hand_h5_x4` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/06_nasa_rover_3/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/06_nasa_rover_3/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/06_nasa_rover_3/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 35 · wall 0.72초</summary>

종료 이유: `goal_deadline:communicated_rock_data x5`.

최종 미달성 목표: `communicated_image_data o0`, `communicated_image_data o1`, `communicated_image_data o2`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`, `communicated_rock_data x4`, `communicated_rock_data x5`.

행동 구간(시작을 선택한 순서):

- `calibrate_c0_o0` `0 → 4`
- `calibrate_c0_o0` `4 → 8`
- `calibrate_c1_o1` `5 → 9`
- `calibrate_c2_o2` `5 → 9`
- `calibrate_c0_o0` `9 → 13`
- `calibrate_c0_o0` `13 → 17`
- `calibrate_c1_o1` `13 → 17`
- `calibrate_c0_o0` `17 → 21`
- `calibrate_c0_o0` `21 → 25`
- `calibrate_c1_o1` `24 → 28`
- `calibrate_c0_o0` `26 → 30`
- `calibrate_c0_o0` `30 → 34`
- `turn_on_dropping_s0` `34 → 35`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:calibrate_c0_o0` |  |
| 4 | `end:calibrate_c0_o0` |  |
| 4 | `state` | `+ calibrated c0 o0` |
| 4 | `start:calibrate_c0_o0` |  |
| 5 | `start:calibrate_c1_o1` |  |
| 5 | `start:calibrate_c2_o2` |  |
| 8 | `end:calibrate_c0_o0` |  |
| 9 | `end:calibrate_c1_o1` |  |
| 9 | `end:calibrate_c2_o2` |  |
| 9 | `state` | `+ calibrated c1 o1, calibrated c2 o2` |
| 9 | `start:calibrate_c0_o0` |  |
| 13 | `end:calibrate_c0_o0` |  |
| 13 | `start:calibrate_c0_o0` |  |
| 13 | `start:calibrate_c1_o1` |  |
| 17 | `end:calibrate_c0_o0` |  |
| 17 | `end:calibrate_c1_o1` |  |
| 17 | `start:calibrate_c0_o0` |  |
| 21 | `end:calibrate_c0_o0` |  |
| 21 | `start:calibrate_c0_o0` |  |
| 24 | `start:calibrate_c1_o1` |  |
| 25 | `end:calibrate_c0_o0` |  |
| 26 | `start:calibrate_c0_o0` |  |
| 28 | `end:calibrate_c1_o1` |  |
| 30 | `end:calibrate_c0_o0` |  |
| 30 | `start:calibrate_c0_o0` |  |
| 34 | `end:calibrate_c0_o0` |  |
| 34 | `start:turn_on_dropping_s0` |  |
| 34 | `state` | `- free_s s0` |
| 35 | `end:turn_on_dropping_s0` |  |
| 35 | `state` | `+ free_s s0, ready_to_drop s0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/06_nasa_rover_3/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/06_nasa_rover_3/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/06_nasa_rover_3/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 시간 초과 · 마지막 모델 시각 26 · wall 20.00초</summary>

종료 이유: `프로세스 실행시간 상한 도달; 불가능 판정 아님`.

최종 미달성 목표: `communicated_image_data o1`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`.

행동 구간(시작을 선택한 순서):

- `turn_on_dropping_s3` `0 → 1`
- `turn_on_good_hand_h4_x5` `1 → 2`
- `turn_on_dropping_s2` `1 → 2`
- `turn_on_dropping_s5` `1 → 2`
- `calibrate_c2_o2` `1 → 5`
- `turn_on_hand_h1_x1` `1 → 1`
- `drop_s3` `1 → 4`
- `calibrate_c0_o0` `1 → 5`
- `calibrate_c1_o1` `1 → 5`
- `turn_on_dropping_s1` `1 → 2`
- `turn_on_dropping_s3` `1 → 2`
- `turn_on_good_hand_h0_x0` `1 → 2`
- `turn_on_hand_h1_x0` `1 → 1`
- `turn_on_good_hand_h2_x3` `1 → 2`
- `turn_on_dropping_s0` `1 → 2`
- `turn_on_hand_h3_x2` `1 → 1`
- `turn_on_hand_h5_x4` `1 → 1`
- `turn_on_dropping_s4` `1 → 2`
- `drop_s4` `2 → 5`
- `turn_on_dropping_s1` `2 → 3`
- `drop_s0` `2 → 5`
- `turn_on_dropping_s3` `2 → 3`
- `drop_s1` `2 → 5`
- `drop_s5` `2 → 5`
- `turn_on_dropping_s4` `2 → 3`
- `turn_on_dropping_s2` `2 → 3`
- `turn_on_dropping_s0` `2 → 3`
- `drop_s2` `2 → 5`
- `turn_on_dropping_s5` `2 → 3`
- `turn_on_dropping_s3` `3 → 4`
- `turn_on_dropping_s1` `3 → 4`
- `turn_on_dropping_s4` `3 → 4`
- `turn_on_dropping_s0` `3 → 4`
- `turn_on_dropping_s5` `3 → 4`
- `turn_on_dropping_s2` `3 → 4`
- `turn_on_dropping_s3` `4 → 5`
- `turn_on_dropping_s2` `4 → 5`
- `turn_on_dropping_s5` `4 → 5`
- `turn_on_dropping_s0` `4 → 5`
- `drop_s3` `4 → 7`
- `turn_on_dropping_s1` `4 → 5`
- `turn_on_dropping_s4` `4 → 5`
- `turn_on_dropping_s5` `5 → 6`
- `drop_s2` `5 → 8`
- `drop_s0` `5 → 8`
- `drop_s1` `5 → 8`
- `drop_s4` `5 → 8`
- `drop_s5` `5 → 8`
- `calibrate_c0_o0` `5 → 9`
- `turn_on_dropping_s0` `5 → 6`
- `calibrate_c1_o1` `5 → 9`
- `turn_on_dropping_s3` `5 → 6`
- `turn_on_dropping_s1` `5 → 6`
- `take_image_r0_o0_c0` `5 → 11`
- `take_image_r2_o2_c2` `5 → 11`
- `calibrate_c2_o2` `5 → 9`
- `take_image_r1_o1_c1` `5 → 11`
- `turn_on_dropping_s0` `6 → 7`
- `turn_on_dropping_s5` `6 → 7`
- `turn_on_dropping_s2` `6 → 7`
- `turn_on_dropping_s4` `6 → 7`
- `turn_on_dropping_s1` `6 → 7`
- `sample_rock_good_r1_s3_x3_h2` `7 → 12`
- `turn_on_dropping_s2` `7 → 8`
- `turn_on_dropping_s1` `7 → 8`
- `drop_s2` `8 → 11`
- `sample_rock_good_r2_s5_x5_h4` `8 → 13`
- `sample_rock_r0_s0_x0_h1` `8 → 18`
- `turn_on_dropping_s4` `8 → 9`
- `drop_s1` `8 → 11`
- `calibrate_c1_o1` `9 → 13`
- `calibrate_c0_o0` `9 → 13`
- `drop_s4` `9 → 12`
- `turn_on_dropping_s4` `10 → 11`
- `sample_rock_good_r0_s1_x0_h0` `11 → 16`
- `turn_on_dropping_s2` `11 → 12`
- `calibrate_c2_o2` `12 → 16`
- `communicate_image_data_r1_o1` `12 → 14`
- `communicate_image_data_r2_o2` `12 → 14`
- `sample_rock_r2_s4_x4_h5` `12 → 22`
- `communicate_image_data_r0_o0` `12 → 14`
- `turn_on_dropping_s3` `12 → 13`
- `communicate_rock_data_r1_x3` `13 → 15`
- `calibrate_c0_o0` `13 → 17`
- `turn_on_good_hand_h4_x5` `13 → 14`
- `turn_on_dropping_s2` `13 → 14`
- `take_image_r1_o1_c1` `15 → 21`
- `take_image_r0_o0_c0` `16 → 22`
- `communicate_rock_data_r0_x0` `16 → 18`
- `turn_on_dropping_s2` `16 → 17`
- `turn_on_good_hand_h0_x1` `16 → 17`
- `turn_on_good_hand_h2_x2` `16 → 17`
- `take_image_r2_o2_c2` `16 → 22`
- `communicate_image_data_r2_o2` `16 → 18`
- `calibrate_c2_o2` `16 → 20`
- `turn_on_dropping_s5` `16 → 17`
- `communicate_image_data_r1_o1` `16 → 18`
- `communicate_rock_data_r1_x3` `16 → 18`
- `turn_on_dropping_s3` `16 → 17`
- `turn_on_dropping_s1` `16 → 17`
- `communicate_rock_data_r2_x5` `16 → 18`
- `drop_s2` `16 → 19`
- `turn_on_dropping_s2` `17 → 18`
- `communicate_image_data_r0_o0` `17 → 19`
- `drop_s5` `17 → 20`
- `calibrate_c1_o1` `17 → 21`
- `drop_s3` `17 → 20`
- `drop_s1` `18 → 21`
- `turn_on_dropping_s5` `18 → 19`
- `communicate_rock_data_r2_x5` `18 → 20`
- `communicate_rock_data_r0_x0` `18 → 20`
- `turn_on_dropping_s0` `18 → 19`
- `turn_on_dropping_s1` `18 → 19`
- `communicate_image_data_r1_o1` `18 → 20`
- `turn_on_dropping_s2` `18 → 19`
- `calibrate_c0_o0` `18 → 22`
- `turn_on_dropping_s3` `18 → 19`
- `drop_s0` `19 → 22`
- `communicate_image_data_r2_o2` `19 → 21`
- `drop_s2` `19 → 22`
- `turn_on_dropping_s1` `19 → 20`
- `communicate_rock_data_r1_x3` `19 → 21`
- `communicate_image_data_r0_o0` `19 → 21`
- `turn_on_dropping_s0` `20 → 21`
- `turn_on_dropping_s5` `20 → 21`
- `communicate_rock_data_r2_x5` `20 → 22`
- `sample_rock_r1_s3_x2_h3` `20 → 미완료`
- `communicate_rock_data_r0_x0` `20 → 22`
- `sample_rock_r0_s1_x0_h1` `21 → 미완료`
- `turn_on_dropping_s2` `21 → 22`
- `communicate_image_data_r2_o2` `21 → 23`
- `communicate_image_data_r1_o1` `21 → 23`
- `communicate_image_data_r0_o0` `21 → 23`
- `drop_s5` `21 → 24`
- `communicate_rock_data_r1_x3` `21 → 23`
- `calibrate_c2_o2` `21 → 25`
- `turn_on_dropping_s5` `21 → 22`
- `sample_rock_r0_s0_x0_h1` `22 → 미완료`
- `communicate_rock_data_r2_x5` `22 → 24`
- `turn_on_dropping_s4` `22 → 23`
- `turn_on_hand_h5_x5` `22 → 22`
- `communicate_rock_data_r0_x0` `22 → 24`
- `drop_s2` `22 → 25`
- `calibrate_c0_o0` `22 → 26`
- `turn_on_hand_h5_x5` `22 → 22`
- `communicate_rock_data_r2_x4` `22 → 24`
- `turn_on_dropping_s2` `23 → 24`
- `communicate_image_data_r1_o1` `23 → 25`
- `calibrate_c1_o1` `23 → 미완료`
- `communicate_image_data_r2_o2` `23 → 25`
- `communicate_rock_data_r1_x3` `23 → 25`
- `turn_on_dropping_s5` `23 → 24`
- `communicate_image_data_r2_o2` `25 → 미완료`
- `turn_on_dropping_s4` `25 → 26`
- `sample_rock_good_r1_s2_x2_h2` `25 → 미완료`
- `communicate_image_data_r1_o1` `25 → 미완료`
- `communicate_rock_data_r1_x3` `25 → 미완료`
- `drop_s5` `25 → 미완료`
- `drop_s4` `25 → 미완료`
- `turn_on_dropping_s5` `25 → 26`
- `take_image_r2_o2_c2` `25 → 미완료`
- `calibrate_c2_o2` `25 → 미완료`
- `communicate_image_data_r0_o0` `25 → 미완료`
- `communicate_rock_data_r2_x4` `25 → 미완료`
- `communicate_rock_data_r2_x5` `25 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:turn_on_dropping_s3` |  |
| 0 | `state` | `- free_s s3` |
| 1 | `end:turn_on_dropping_s3` |  |
| 1 | `state` | `+ free_s s3, ready_to_drop s3` |
| 1 | `start:turn_on_good_hand_h4_x5` |  |
| 1 | `state` | `- free_h h4` |
| 1 | `start:turn_on_dropping_s2` |  |
| 1 | `state` | `- free_s s2` |
| 1 | `start:turn_on_dropping_s5` |  |
| 1 | `state` | `- free_s s5` |
| 1 | `start:calibrate_c2_o2` |  |
| 1 | `start:turn_on_hand_h1_x1` |  |
| 1 | `state` | `outcome turn_on_hand_h1_x1:1` |
| 1 | `start:drop_s3` |  |
| 1 | `start:calibrate_c0_o0` |  |
| 1 | `start:calibrate_c1_o1` |  |
| 1 | `start:turn_on_dropping_s1` |  |
| 1 | `state` | `- free_s s1` |
| 1 | `start:turn_on_dropping_s3` |  |
| 1 | `state` | `- free_s s3` |
| 1 | `start:turn_on_good_hand_h0_x0` |  |
| 1 | `state` | `- free_h h0` |
| 1 | `start:turn_on_hand_h1_x0` |  |
| 1 | `state` | `outcome turn_on_hand_h1_x0:0; + ready h1 x0; - free_h h1` |
| 1 | `start:turn_on_good_hand_h2_x3` |  |
| 1 | `state` | `- free_h h2` |
| 1 | `start:turn_on_dropping_s0` |  |
| 1 | `state` | `- free_s s0` |
| 1 | `start:turn_on_hand_h3_x2` |  |
| 1 | `state` | `outcome turn_on_hand_h3_x2:0; + ready h3 x2; - free_h h3` |
| 1 | `start:turn_on_hand_h5_x4` |  |
| 1 | `state` | `outcome turn_on_hand_h5_x4:0; + ready h5 x4; - free_h h5` |
| 1 | `start:turn_on_dropping_s4` |  |
| 1 | `state` | `- free_s s4` |
| 2 | `end:turn_on_good_hand_h4_x5` |  |
| 2 | `end:turn_on_dropping_s2` |  |
| 2 | `end:turn_on_dropping_s5` |  |
| 2 | `end:turn_on_dropping_s1` |  |
| 2 | `end:turn_on_dropping_s3` |  |
| 2 | `end:turn_on_good_hand_h0_x0` |  |
| 2 | `end:turn_on_good_hand_h2_x3` |  |
| 2 | `end:turn_on_dropping_s0` |  |
| 2 | `end:turn_on_dropping_s4` |  |
| 2 | `state` | `+ free_s s0, free_s s1, free_s s2, free_s s3, free_s s4, free_s s5, ready h0 x0, ready h2 x3, ready h4 x5, ready_to_drop s0, ready_to_drop s1, ready_to_drop s2, ready_to_drop s4, ready_to_drop s5` |
| 2 | `start:drop_s4` |  |
| 2 | `start:turn_on_dropping_s1` |  |
| 2 | `state` | `- free_s s1` |
| 2 | `start:drop_s0` |  |
| 2 | `start:turn_on_dropping_s3` |  |
| 2 | `state` | `- free_s s3` |
| 2 | `start:drop_s1` |  |
| 2 | `start:drop_s5` |  |
| 2 | `start:turn_on_dropping_s4` |  |
| 2 | `state` | `- free_s s4` |
| 2 | `start:turn_on_dropping_s2` |  |
| 2 | `state` | `- free_s s2` |
| 2 | `start:turn_on_dropping_s0` |  |
| 2 | `state` | `- free_s s0` |
| 2 | `start:drop_s2` |  |
| 2 | `start:turn_on_dropping_s5` |  |
| 2 | `state` | `- free_s s5` |
| 3 | `end:turn_on_dropping_s1` |  |
| 3 | `end:turn_on_dropping_s3` |  |
| 3 | `end:turn_on_dropping_s4` |  |
| 3 | `end:turn_on_dropping_s2` |  |
| 3 | `end:turn_on_dropping_s0` |  |
| 3 | `end:turn_on_dropping_s5` |  |
| 3 | `state` | `+ free_s s0, free_s s1, free_s s2, free_s s3, free_s s4, free_s s5` |
| 3 | `start:turn_on_dropping_s3` |  |
| 3 | `state` | `- free_s s3` |
| 3 | `start:turn_on_dropping_s1` |  |
| 3 | `state` | `- free_s s1` |
| 3 | `start:turn_on_dropping_s4` |  |
| 3 | `state` | `- free_s s4` |
| 3 | `start:turn_on_dropping_s0` |  |
| 3 | `state` | `- free_s s0` |
| 3 | `start:turn_on_dropping_s5` |  |
| 3 | `state` | `- free_s s5` |
| 3 | `start:turn_on_dropping_s2` |  |
| 3 | `state` | `- free_s s2` |
| 4 | `end:drop_s3` |  |
| 4 | `end:turn_on_dropping_s3` |  |
| 4 | `end:turn_on_dropping_s1` |  |
| 4 | `end:turn_on_dropping_s4` |  |
| 4 | `end:turn_on_dropping_s0` |  |
| 4 | `end:turn_on_dropping_s5` |  |
| 4 | `end:turn_on_dropping_s2` |  |
| 4 | `state` | `+ free_s s0, free_s s1, free_s s2, free_s s3, free_s s4, free_s s5` |
| 4 | `start:turn_on_dropping_s3` |  |
| 4 | `state` | `- free_s s3` |
| 4 | `start:turn_on_dropping_s2` |  |
| 4 | `state` | `- free_s s2` |
| 4 | `start:turn_on_dropping_s5` |  |
| 4 | `state` | `- free_s s5` |
| 4 | `start:turn_on_dropping_s0` |  |
| 4 | `state` | `- free_s s0` |
| 4 | `start:drop_s3` |  |
| 4 | `start:turn_on_dropping_s1` |  |
| 4 | `state` | `- free_s s1` |
| 4 | `start:turn_on_dropping_s4` |  |
| 4 | `state` | `- free_s s4` |
| 5 | `end:calibrate_c2_o2` |  |
| 5 | `end:calibrate_c0_o0` |  |
| 5 | `end:calibrate_c1_o1` |  |
| 5 | `end:drop_s4` |  |
| 5 | `end:drop_s0` |  |
| 5 | `end:drop_s1` |  |
| 5 | `end:drop_s5` |  |
| 5 | `end:drop_s2` |  |
| 5 | `end:turn_on_dropping_s3` |  |
| 5 | `end:turn_on_dropping_s2` |  |
| 5 | `end:turn_on_dropping_s5` |  |
| 5 | `end:turn_on_dropping_s0` |  |
| 5 | `end:turn_on_dropping_s1` |  |
| 5 | `end:turn_on_dropping_s4` |  |
| 5 | `state` | `+ calibrated c0 o0, calibrated c1 o1, calibrated c2 o2, free_s s0, free_s s1, free_s s2, free_s s3, free_s s4, free_s s5` |
| 5 | `start:turn_on_dropping_s5` |  |
| 5 | `state` | `- free_s s5` |
| 5 | `start:drop_s2` |  |
| 5 | `start:drop_s0` |  |
| 5 | `start:drop_s1` |  |
| 5 | `start:drop_s4` |  |
| 5 | `start:drop_s5` |  |
| 5 | `start:calibrate_c0_o0` |  |
| 5 | `start:turn_on_dropping_s0` |  |
| 5 | `state` | `- free_s s0` |
| 5 | `start:calibrate_c1_o1` |  |
| 5 | `start:turn_on_dropping_s3` |  |
| 5 | `state` | `- free_s s3` |
| 5 | `start:turn_on_dropping_s1` |  |
| 5 | `state` | `- free_s s1` |
| 5 | `start:take_image_r0_o0_c0` |  |
| 5 | `start:take_image_r2_o2_c2` |  |
| 5 | `start:calibrate_c2_o2` |  |
| 5 | `start:take_image_r1_o1_c1` |  |
| 6 | `end:turn_on_dropping_s5` |  |
| 6 | `end:turn_on_dropping_s0` |  |
| 6 | `end:turn_on_dropping_s3` |  |
| 6 | `end:turn_on_dropping_s1` |  |
| 6 | `state` | `+ free_s s0, free_s s1, free_s s3, free_s s5` |
| 6 | `start:turn_on_dropping_s0` |  |
| 6 | `state` | `- free_s s0` |
| 6 | `start:turn_on_dropping_s5` |  |
| 6 | `state` | `- free_s s5` |
| 6 | `start:turn_on_dropping_s2` |  |
| 6 | `state` | `- free_s s2` |
| 6 | `start:turn_on_dropping_s4` |  |
| 6 | `state` | `- free_s s4` |
| 6 | `start:turn_on_dropping_s1` |  |
| 6 | `state` | `- free_s s1` |
| 7 | `end:drop_s3` |  |
| 7 | `end:turn_on_dropping_s0` |  |
| 7 | `end:turn_on_dropping_s5` |  |
| 7 | `end:turn_on_dropping_s2` |  |
| 7 | `end:turn_on_dropping_s4` |  |
| 7 | `end:turn_on_dropping_s1` |  |
| 7 | `state` | `+ free_s s0, free_s s1, free_s s2, free_s s4, free_s s5; - ready_to_drop s3` |
| 7 | `start:sample_rock_good_r1_s3_x3_h2` |  |
| 7 | `state` | `- free_s s3` |
| 7 | `start:turn_on_dropping_s2` |  |
| 7 | `state` | `- free_s s2` |
| 7 | `start:turn_on_dropping_s1` |  |
| 7 | `state` | `- free_s s1` |
| 8 | `end:drop_s2` |  |
| 8 | `end:drop_s0` |  |
| 8 | `end:drop_s1` |  |
| 8 | `end:drop_s4` |  |
| 8 | `end:drop_s5` |  |
| 8 | `end:turn_on_dropping_s2` |  |
| 8 | `end:turn_on_dropping_s1` |  |
| 8 | `state` | `+ free_s s1, free_s s2; - ready_to_drop s0, ready_to_drop s4, ready_to_drop s5` |
| 8 | `start:drop_s2` |  |
| 8 | `start:sample_rock_good_r2_s5_x5_h4` |  |
| 8 | `state` | `- free_s s5` |
| 8 | `start:sample_rock_r0_s0_x0_h1` |  |
| 8 | `state` | `- free_s s0` |
| 8 | `start:turn_on_dropping_s4` |  |
| 8 | `state` | `- free_s s4` |
| 8 | `start:drop_s1` |  |
| 9 | `end:calibrate_c0_o0` |  |
| 9 | `end:calibrate_c1_o1` |  |
| 9 | `end:calibrate_c2_o2` |  |
| 9 | `end:turn_on_dropping_s4` |  |
| 9 | `state` | `+ free_s s4, ready_to_drop s4` |
| 9 | `start:calibrate_c1_o1` |  |
| 9 | `start:calibrate_c0_o0` |  |
| 9 | `start:drop_s4` |  |
| 10 | `start:turn_on_dropping_s4` |  |
| 10 | `state` | `- free_s s4` |
| 11 | `end:take_image_r0_o0_c0` |  |
| 11 | `end:take_image_r2_o2_c2` |  |
| 11 | `end:take_image_r1_o1_c1` |  |
| 11 | `end:drop_s2` |  |
| 11 | `end:drop_s1` |  |
| 11 | `end:turn_on_dropping_s4` |  |
| 11 | `state` | `outcome take_image_r0_o0_c0:0, take_image_r1_o1_c1:0, take_image_r2_o2_c2:0; + free_s s4, have_image r0 o0, have_image r1 o1, have_image r2 o2; - calibrated c0 o0, calibrated c1 o1, calibrated c2 o2, ready_to_drop s1, ready_to_drop s2` |
| 11 | `start:sample_rock_good_r0_s1_x0_h0` |  |
| 11 | `state` | `- free_s s1` |
| 11 | `start:turn_on_dropping_s2` |  |
| 11 | `state` | `- free_s s2` |
| 12 | `end:sample_rock_good_r1_s3_x3_h2` |  |
| 12 | `end:drop_s4` |  |
| 12 | `end:turn_on_dropping_s2` |  |
| 12 | `state` | `outcome sample_rock_good_r1_s3_x3_h2:0; + free_h h2, free_s s2, free_s s3, full s3, have_rock_analysis r1 x3, ready_to_drop s2; - ready h2 x3, ready_to_drop s4` |
| 12 | `start:calibrate_c2_o2` |  |
| 12 | `start:communicate_image_data_r1_o1` |  |
| 12 | `start:communicate_image_data_r2_o2` |  |
| 12 | `start:sample_rock_r2_s4_x4_h5` |  |
| 12 | `state` | `- free_s s4` |
| 12 | `start:communicate_image_data_r0_o0` |  |
| 12 | `start:turn_on_dropping_s3` |  |
| 12 | `state` | `- free_s s3` |
| 13 | `end:sample_rock_good_r2_s5_x5_h4` |  |
| 13 | `end:calibrate_c1_o1` |  |
| 13 | `end:calibrate_c0_o0` |  |
| 13 | `end:turn_on_dropping_s3` |  |
| 13 | `state` | `outcome sample_rock_good_r2_s5_x5_h4:0; + calibrated c0 o0, calibrated c1 o1, free_h h4, free_s s3, free_s s5, full s5, have_rock_analysis r2 x5, ready_to_drop s3; - ready h4 x5` |
| 13 | `start:communicate_rock_data_r1_x3` |  |
| 13 | `start:calibrate_c0_o0` |  |
| 13 | `start:turn_on_good_hand_h4_x5` |  |
| 13 | `state` | `- free_h h4` |
| 13 | `start:turn_on_dropping_s2` |  |
| 13 | `state` | `- free_s s2` |
| 14 | `end:communicate_image_data_r1_o1` |  |
| 14 | `end:communicate_image_data_r2_o2` |  |
| 14 | `end:communicate_image_data_r0_o0` |  |
| 14 | `end:turn_on_good_hand_h4_x5` |  |
| 14 | `end:turn_on_dropping_s2` |  |
| 14 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_image_data_r1_o1:1, communicate_image_data_r2_o2:0; + communicated_image_data o0, communicated_image_data o2, free_s s2, ready h4 x5` |
| 15 | `end:communicate_rock_data_r1_x3` |  |
| 15 | `state` | `outcome communicate_rock_data_r1_x3:0; + communicated_rock_data x3` |
| 15 | `start:take_image_r1_o1_c1` |  |
| 16 | `end:sample_rock_good_r0_s1_x0_h0` |  |
| 16 | `end:calibrate_c2_o2` |  |
| 16 | `state` | `outcome sample_rock_good_r0_s1_x0_h0:0; + calibrated c2 o2, free_h h0, free_s s1, full s1, have_rock_analysis r0 x0; - ready h0 x0` |
| 16 | `start:take_image_r0_o0_c0` |  |
| 16 | `start:communicate_rock_data_r0_x0` |  |
| 16 | `start:turn_on_dropping_s2` |  |
| 16 | `state` | `- free_s s2` |
| 16 | `start:turn_on_good_hand_h0_x1` |  |
| 16 | `state` | `- free_h h0` |
| 16 | `start:turn_on_good_hand_h2_x2` |  |
| 16 | `state` | `- free_h h2` |
| 16 | `start:take_image_r2_o2_c2` |  |
| 16 | `start:communicate_image_data_r2_o2` |  |
| 16 | `start:calibrate_c2_o2` |  |
| 16 | `start:turn_on_dropping_s5` |  |
| 16 | `state` | `- free_s s5` |
| 16 | `start:communicate_image_data_r1_o1` |  |
| 16 | `start:communicate_rock_data_r1_x3` |  |
| 16 | `start:turn_on_dropping_s3` |  |
| 16 | `state` | `- free_s s3` |
| 16 | `start:turn_on_dropping_s1` |  |
| 16 | `state` | `- free_s s1` |
| 16 | `start:communicate_rock_data_r2_x5` |  |
| 16 | `start:drop_s2` |  |
| 17 | `end:calibrate_c0_o0` |  |
| 17 | `end:turn_on_dropping_s2` |  |
| 17 | `end:turn_on_good_hand_h0_x1` |  |
| 17 | `end:turn_on_good_hand_h2_x2` |  |
| 17 | `end:turn_on_dropping_s5` |  |
| 17 | `end:turn_on_dropping_s3` |  |
| 17 | `end:turn_on_dropping_s1` |  |
| 17 | `state` | `+ free_s s1, free_s s2, free_s s3, free_s s5, ready h0 x1, ready h2 x2, ready_to_drop s1, ready_to_drop s5` |
| 17 | `start:turn_on_dropping_s2` |  |
| 17 | `state` | `- free_s s2` |
| 17 | `start:communicate_image_data_r0_o0` |  |
| 17 | `start:drop_s5` |  |
| 17 | `start:calibrate_c1_o1` |  |
| 17 | `start:drop_s3` |  |
| 18 | `end:sample_rock_r0_s0_x0_h1` |  |
| 18 | `end:communicate_rock_data_r0_x0` |  |
| 18 | `end:communicate_image_data_r2_o2` |  |
| 18 | `end:communicate_image_data_r1_o1` |  |
| 18 | `end:communicate_rock_data_r1_x3` |  |
| 18 | `end:communicate_rock_data_r2_x5` |  |
| 18 | `end:turn_on_dropping_s2` |  |
| 18 | `state` | `outcome communicate_image_data_r1_o1:1, communicate_image_data_r2_o2:0, communicate_rock_data_r0_x0:1, communicate_rock_data_r1_x3:1, communicate_rock_data_r2_x5:1, sample_rock_r0_s0_x0_h1:2; + free_s s0, free_s s2; - communicated_rock_data x3` |
| 18 | `start:drop_s1` |  |
| 18 | `start:turn_on_dropping_s5` |  |
| 18 | `state` | `- free_s s5` |
| 18 | `start:communicate_rock_data_r2_x5` |  |
| 18 | `start:communicate_rock_data_r0_x0` |  |
| 18 | `start:turn_on_dropping_s0` |  |
| 18 | `state` | `- free_s s0` |
| 18 | `start:turn_on_dropping_s1` |  |
| 18 | `state` | `- free_s s1` |
| 18 | `start:communicate_image_data_r1_o1` |  |
| 18 | `start:turn_on_dropping_s2` |  |
| 18 | `state` | `- free_s s2` |
| 18 | `start:calibrate_c0_o0` |  |
| 18 | `start:turn_on_dropping_s3` |  |
| 18 | `state` | `- free_s s3` |
| 19 | `end:drop_s2` |  |
| 19 | `end:communicate_image_data_r0_o0` |  |
| 19 | `end:turn_on_dropping_s5` |  |
| 19 | `end:turn_on_dropping_s0` |  |
| 19 | `end:turn_on_dropping_s1` |  |
| 19 | `end:turn_on_dropping_s2` |  |
| 19 | `end:turn_on_dropping_s3` |  |
| 19 | `state` | `outcome communicate_image_data_r0_o0:0; + free_s s0, free_s s1, free_s s2, free_s s3, free_s s5, ready_to_drop s0` |
| 19 | `start:drop_s0` |  |
| 19 | `start:communicate_image_data_r2_o2` |  |
| 19 | `start:drop_s2` |  |
| 19 | `start:turn_on_dropping_s1` |  |
| 19 | `state` | `- free_s s1` |
| 19 | `start:communicate_rock_data_r1_x3` |  |
| 19 | `start:communicate_image_data_r0_o0` |  |
| 20 | `end:calibrate_c2_o2` |  |
| 20 | `end:drop_s5` |  |
| 20 | `end:drop_s3` |  |
| 20 | `end:communicate_rock_data_r2_x5` |  |
| 20 | `end:communicate_rock_data_r0_x0` |  |
| 20 | `end:communicate_image_data_r1_o1` |  |
| 20 | `end:turn_on_dropping_s1` |  |
| 20 | `state` | `outcome communicate_image_data_r1_o1:1, communicate_rock_data_r0_x0:1, communicate_rock_data_r2_x5:1; + free_s s1; - full s3, full s5, ready_to_drop s3, ready_to_drop s5` |
| 20 | `start:turn_on_dropping_s0` |  |
| 20 | `state` | `- free_s s0` |
| 20 | `start:turn_on_dropping_s5` |  |
| 20 | `state` | `- free_s s5` |
| 20 | `start:communicate_rock_data_r2_x5` |  |
| 20 | `start:sample_rock_r1_s3_x2_h3` |  |
| 20 | `state` | `- free_s s3` |
| 20 | `start:communicate_rock_data_r0_x0` |  |
| 21 | `end:take_image_r1_o1_c1` |  |
| 21 | `end:calibrate_c1_o1` |  |
| 21 | `end:drop_s1` |  |
| 21 | `end:communicate_image_data_r2_o2` |  |
| 21 | `end:communicate_rock_data_r1_x3` |  |
| 21 | `end:communicate_image_data_r0_o0` |  |
| 21 | `end:turn_on_dropping_s0` |  |
| 21 | `end:turn_on_dropping_s5` |  |
| 21 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_image_data_r2_o2:0, communicate_rock_data_r1_x3:0, take_image_r1_o1_c1:0; + communicated_rock_data x3, free_s s0, free_s s5, ready_to_drop s5; - calibrated c1 o1, full s1, ready_to_drop s1` |
| 21 | `start:sample_rock_r0_s1_x0_h1` |  |
| 21 | `state` | `- free_s s1` |
| 21 | `start:turn_on_dropping_s2` |  |
| 21 | `state` | `- free_s s2` |
| 21 | `start:communicate_image_data_r2_o2` |  |
| 21 | `start:communicate_image_data_r1_o1` |  |
| 21 | `start:communicate_image_data_r0_o0` |  |
| 21 | `start:drop_s5` |  |
| 21 | `start:communicate_rock_data_r1_x3` |  |
| 21 | `start:calibrate_c2_o2` |  |
| 21 | `start:turn_on_dropping_s5` |  |
| 21 | `state` | `- free_s s5` |
| 22 | `end:sample_rock_r2_s4_x4_h5` |  |
| 22 | `end:take_image_r0_o0_c0` |  |
| 22 | `end:take_image_r2_o2_c2` |  |
| 22 | `end:calibrate_c0_o0` |  |
| 22 | `end:drop_s0` |  |
| 22 | `end:drop_s2` |  |
| 22 | `end:communicate_rock_data_r2_x5` |  |
| 22 | `end:communicate_rock_data_r0_x0` |  |
| 22 | `end:turn_on_dropping_s2` |  |
| 22 | `end:turn_on_dropping_s5` |  |
| 22 | `state` | `outcome communicate_rock_data_r0_x0:1, communicate_rock_data_r2_x5:1, sample_rock_r2_s4_x4_h5:0, take_image_r0_o0_c0:0, take_image_r2_o2_c2:0; + free_h h5, free_s s2, free_s s4, free_s s5, full s4, have_rock_analysis r2 x4; - calibrated c0 o0, calibrated c2 o2, ready h5 x4, ready_to_drop s0` |
| 22 | `start:sample_rock_r0_s0_x0_h1` |  |
| 22 | `state` | `- free_s s0` |
| 22 | `start:communicate_rock_data_r2_x5` |  |
| 22 | `start:turn_on_dropping_s4` |  |
| 22 | `state` | `- free_s s4` |
| 22 | `start:turn_on_hand_h5_x5` |  |
| 22 | `state` | `outcome turn_on_hand_h5_x5:1` |
| 22 | `start:communicate_rock_data_r0_x0` |  |
| 22 | `start:drop_s2` |  |
| 22 | `start:calibrate_c0_o0` |  |
| 22 | `start:turn_on_hand_h5_x5` |  |
| 22 | `state` | `outcome turn_on_hand_h5_x5:0; + ready h5 x5; - free_h h5` |
| 22 | `start:communicate_rock_data_r2_x4` |  |
| 23 | `end:communicate_image_data_r2_o2` |  |
| 23 | `end:communicate_image_data_r1_o1` |  |
| 23 | `end:communicate_image_data_r0_o0` |  |
| 23 | `end:communicate_rock_data_r1_x3` |  |
| 23 | `end:turn_on_dropping_s4` |  |
| 23 | `state` | `outcome communicate_image_data_r0_o0:0, communicate_image_data_r1_o1:1, communicate_image_data_r2_o2:0, communicate_rock_data_r1_x3:1; + free_s s4, ready_to_drop s4; - communicated_rock_data x3` |
| 23 | `start:turn_on_dropping_s2` |  |
| 23 | `state` | `- free_s s2` |
| 23 | `start:communicate_image_data_r1_o1` |  |
| 23 | `start:calibrate_c1_o1` |  |
| 23 | `start:communicate_image_data_r2_o2` |  |
| 23 | `start:communicate_rock_data_r1_x3` |  |
| 23 | `start:turn_on_dropping_s5` |  |
| 23 | `state` | `- free_s s5` |
| 24 | `end:drop_s5` |  |
| 24 | `end:communicate_rock_data_r2_x5` |  |
| 24 | `end:communicate_rock_data_r0_x0` |  |
| 24 | `end:communicate_rock_data_r2_x4` |  |
| 24 | `end:turn_on_dropping_s2` |  |
| 24 | `end:turn_on_dropping_s5` |  |
| 24 | `state` | `outcome communicate_rock_data_r0_x0:1, communicate_rock_data_r2_x4:0, communicate_rock_data_r2_x5:0; + communicated_rock_data x4, communicated_rock_data x5, free_s s2, free_s s5` |
| 25 | `end:calibrate_c2_o2` |  |
| 25 | `end:drop_s2` |  |
| 25 | `end:communicate_image_data_r1_o1` |  |
| 25 | `end:communicate_image_data_r2_o2` |  |
| 25 | `end:communicate_rock_data_r1_x3` |  |
| 25 | `state` | `outcome communicate_image_data_r1_o1:1, communicate_image_data_r2_o2:0, communicate_rock_data_r1_x3:0; + calibrated c2 o2, communicated_rock_data x3; - ready_to_drop s2` |
| 25 | `start:communicate_image_data_r2_o2` |  |
| 25 | `start:turn_on_dropping_s4` |  |
| 25 | `state` | `- free_s s4` |
| 25 | `start:sample_rock_good_r1_s2_x2_h2` |  |
| 25 | `state` | `- free_s s2` |
| 25 | `start:communicate_image_data_r1_o1` |  |
| 25 | `start:communicate_rock_data_r1_x3` |  |
| 25 | `start:drop_s5` |  |
| 25 | `start:drop_s4` |  |
| 25 | `start:turn_on_dropping_s5` |  |
| 25 | `state` | `- free_s s5` |
| 25 | `start:take_image_r2_o2_c2` |  |
| 25 | `start:calibrate_c2_o2` |  |
| 25 | `start:communicate_image_data_r0_o0` |  |
| 25 | `start:communicate_rock_data_r2_x4` |  |
| 25 | `start:communicate_rock_data_r2_x5` |  |
| 26 | `end:calibrate_c0_o0` |  |
| 26 | `end:turn_on_dropping_s4` |  |
| 26 | `end:turn_on_dropping_s5` |  |
| 26 | `state` | `+ calibrated c0 o0, free_s s4, free_s s5` |

원자료: [run.json](../../code/results/benchmark_20261027_all/06_nasa_rover_3/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/06_nasa_rover_3/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/06_nasa_rover_3/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 35 · wall 0.17초</summary>

종료 이유: `goal_deadline:communicated_rock_data x5`.

최종 미달성 목표: `communicated_image_data o0`, `communicated_image_data o1`, `communicated_image_data o2`, `communicated_rock_data x0`, `communicated_rock_data x1`, `communicated_rock_data x2`, `communicated_rock_data x3`, `communicated_rock_data x4`, `communicated_rock_data x5`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 35 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/06_nasa_rover_3/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/06_nasa_rover_3/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/06_nasa_rover_3/rae_upom/accepted.jsonl).

</details>

### Machine Shop

부품을 기계 사이로 옮기며 성형·연마·도색 등의 목표를 만족한다. 기계 사용 가능 조건과 확률 효과가 있다.

#### Machine Shop(2) — `07_machine_shop_2`

입력: [problem.pddl](../../code/data/paper/07_machine_shop_2/problem.pddl) · 마감 27 · 목표: `free m0`, `free m1`, `painted x1`, `polished x1`, `shaped x0`, `smooth x0`.

<details><summary>00_changmin — 계획 실패 · 마지막 모델 시각 27 · wall 3.92초</summary>

종료 이유: `no_feasible_action`.

최종 미달성 목표: `free(m0)`, `free(m1)`, `smooth(x0)`.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `move_x1_m0_m1` `2 → 5`
- `buyimmersion_m1` `2 → 7`
- `place_x0_m0` `4 → 5`
- `grind_x0_m0` `5 → 8`
- `move_x1_m1_m0` `7 → 10`
- `lathe_x0_m0` `8 → 10`
- `grind_x0_m0` `10 → 13`
- `move_x1_m0_m1` `10 → 13`
- `lathe_x0_m0` `13 → 15`
- `place_x1_m1` `14 → 15`
- `spraypaint_x1_m1` `15 → 21`
- `grind_x0_m0` `15 → 18`
- `polish_x1_m1` `15 → 25`
- `lathe_x0_m0` `25 → 27`
- `grind_x0_m0` `27 → 미완료`
- `move_x1_m1_m0` `27 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_buyimmersion_m0` |  |
| 2 | `start_move_x1_m0_m1` |  |
| 2 | `start_buyimmersion_m1` |  |
| 4 | `start_place_x0_m0` |  |
| 5 | `end_place_x0_m0` |  |
| 5 | `end_move_x1_m0_m1` |  |
| 5 | `start_grind_x0_m0` |  |
| 5 | `end_buyimmersion_m0` |  |
| 7 | `end_buyimmersion_m1` |  |
| 7 | `start_move_x1_m1_m0` |  |
| 8 | `end_grind_x0_m0` |  |
| 8 | `start_lathe_x0_m0` |  |
| 10 | `end_lathe_x0_m0` |  |
| 10 | `start_grind_x0_m0` |  |
| 10 | `end_move_x1_m1_m0` |  |
| 10 | `start_move_x1_m0_m1` |  |
| 13 | `end_grind_x0_m0` |  |
| 13 | `start_lathe_x0_m0` |  |
| 13 | `end_move_x1_m0_m1` |  |
| 14 | `start_place_x1_m1` |  |
| 15 | `end_lathe_x0_m0` |  |
| 15 | `end_place_x1_m1` |  |
| 15 | `start_spraypaint_x1_m1` |  |
| 15 | `start_grind_x0_m0` |  |
| 15 | `start_polish_x1_m1` |  |
| 18 | `end_grind_x0_m0` |  |
| 21 | `end_spraypaint_x1_m1` |  |
| 25 | `end_polish_x1_m1` |  |
| 25 | `start_lathe_x0_m0` |  |
| 27 | `end_lathe_x0_m0` |  |
| 27 | `start_grind_x0_m0` |  |
| 27 | `start_move_x1_m1_m0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/07_machine_shop_2/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/07_machine_shop_2/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/07_machine_shop_2/changmin/native/20261027_083154_07_machine_shop_2_e406de9a/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 25 · wall 3.54초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `place_x0_m0` `4 → 5`
- `buyimmersion_m1` `4 → 9`
- `move_x1_m0_m1` `4 → 7`
- `grind_x0_m0` `6 → 9`
- `place_x1_m1` `8 → 9`
- `lathe_x0_m0` `9 → 11`
- `immersionpaint_x1_m1` `9 → 13`
- `polish_x1_m1` `9 → 19`
- `grind_x0_m0` `11 → 14`
- `lathe_x0_m0` `17 → 19`
- `buyimmersion_m1` `17 → 22`
- `grind_x0_m0` `19 → 22`
- `move_x1_m1_m0` `22 → 25`
- `move_x0_m0_m1` `22 → 25`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_buyimmersion_m0` |  |
| 4 | `start_place_x0_m0` |  |
| 4 | `start_buyimmersion_m1` |  |
| 4 | `start_move_x1_m0_m1` |  |
| 5 | `end_place_x0_m0` |  |
| 5 | `end_buyimmersion_m0` |  |
| 6 | `start_grind_x0_m0` |  |
| 7 | `end_move_x1_m0_m1` |  |
| 8 | `start_place_x1_m1` |  |
| 9 | `end_buyimmersion_m1` |  |
| 9 | `end_grind_x0_m0` |  |
| 9 | `start_lathe_x0_m0` |  |
| 9 | `end_place_x1_m1` |  |
| 9 | `start_immersionpaint_x1_m1` |  |
| 9 | `start_polish_x1_m1` |  |
| 11 | `end_lathe_x0_m0` |  |
| 11 | `start_grind_x0_m0` |  |
| 13 | `end_immersionpaint_x1_m1` |  |
| 14 | `end_grind_x0_m0` |  |
| 17 | `start_lathe_x0_m0` |  |
| 17 | `start_buyimmersion_m1` |  |
| 19 | `end_lathe_x0_m0` |  |
| 19 | `start_grind_x0_m0` |  |
| 19 | `end_polish_x1_m1` |  |
| 22 | `end_grind_x0_m0` |  |
| 22 | `start_move_x1_m1_m0` |  |
| 22 | `start_move_x0_m0_m1` |  |
| 22 | `end_buyimmersion_m1` |  |
| 25 | `end_move_x1_m1_m0` |  |
| 25 | `end_move_x0_m0_m1` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/07_machine_shop_2/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/07_machine_shop_2/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/07_machine_shop_2/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 27 · wall 1.39초</summary>

종료 이유: `goal_deadline:smooth x0`.

최종 미달성 목표: `painted x1`, `polished x1`, `shaped x0`, `smooth x0`.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `0 → 5`
- `move_x0_m0_m1` `0 → 3`
- `move_x1_m0_m1` `0 → 3`
- `move_x0_m1_m0` `3 → 6`
- `move_x1_m1_m0` `4 → 7`
- `buyimmersion_m0` `6 → 11`
- `buyimmersion_m1` `6 → 11`
- `move_x0_m0_m1` `7 → 10`
- `move_x0_m1_m0` `10 → 13`
- `move_x1_m0_m1` `10 → 13`
- `buyimmersion_m0` `11 → 16`
- `buyimmersion_m1` `11 → 16`
- `buyimmersion_m0` `16 → 21`
- `buyimmersion_m1` `16 → 21`
- `move_x0_m0_m1` `16 → 19`
- `move_x1_m1_m0` `16 → 19`
- `buyimmersion_m0` `21 → 26`
- `move_x0_m1_m0` `23 → 26`
- `move_x1_m0_m1` `24 → 27`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:buyimmersion_m0` |  |
| 0 | `start:buyimmersion_m1` |  |
| 0 | `start:move_x0_m0_m1` |  |
| 0 | `state` | `- at x0 m0` |
| 0 | `start:move_x1_m0_m1` |  |
| 0 | `state` | `- at x1 m0` |
| 3 | `end:move_x0_m0_m1` |  |
| 3 | `end:move_x1_m0_m1` |  |
| 3 | `state` | `outcome move_x0_m0_m1:0, move_x1_m0_m1:0; + at x0 m1, at x1 m1` |
| 3 | `start:move_x0_m1_m0` |  |
| 3 | `state` | `- at x0 m1` |
| 4 | `start:move_x1_m1_m0` |  |
| 4 | `state` | `- at x1 m1` |
| 5 | `end:buyimmersion_m0` |  |
| 5 | `end:buyimmersion_m1` |  |
| 5 | `state` | `+ hasimmersion m0, hasimmersion m1` |
| 6 | `end:move_x0_m1_m0` |  |
| 6 | `state` | `outcome move_x0_m1_m0:0; + at x0 m0` |
| 6 | `start:buyimmersion_m0` |  |
| 6 | `start:buyimmersion_m1` |  |
| 7 | `end:move_x1_m1_m0` |  |
| 7 | `state` | `outcome move_x1_m1_m0:0; + at x1 m0` |
| 7 | `start:move_x0_m0_m1` |  |
| 7 | `state` | `- at x0 m0` |
| 10 | `end:move_x0_m0_m1` |  |
| 10 | `state` | `outcome move_x0_m0_m1:0; + at x0 m1` |
| 10 | `start:move_x0_m1_m0` |  |
| 10 | `state` | `- at x0 m1` |
| 10 | `start:move_x1_m0_m1` |  |
| 10 | `state` | `- at x1 m0` |
| 11 | `end:buyimmersion_m0` |  |
| 11 | `end:buyimmersion_m1` |  |
| 11 | `start:buyimmersion_m0` |  |
| 11 | `start:buyimmersion_m1` |  |
| 13 | `end:move_x0_m1_m0` |  |
| 13 | `end:move_x1_m0_m1` |  |
| 13 | `state` | `outcome move_x0_m1_m0:0, move_x1_m0_m1:0; + at x0 m0, at x1 m1` |
| 16 | `end:buyimmersion_m0` |  |
| 16 | `end:buyimmersion_m1` |  |
| 16 | `start:buyimmersion_m0` |  |
| 16 | `start:buyimmersion_m1` |  |
| 16 | `start:move_x0_m0_m1` |  |
| 16 | `state` | `- at x0 m0` |
| 16 | `start:move_x1_m1_m0` |  |
| 16 | `state` | `- at x1 m1` |
| 19 | `end:move_x0_m0_m1` |  |
| 19 | `end:move_x1_m1_m0` |  |
| 19 | `state` | `outcome move_x0_m0_m1:0, move_x1_m1_m0:0; + at x0 m1, at x1 m0` |
| 21 | `end:buyimmersion_m0` |  |
| 21 | `end:buyimmersion_m1` |  |
| 21 | `start:buyimmersion_m0` |  |
| 23 | `start:move_x0_m1_m0` |  |
| 23 | `state` | `- at x0 m1` |
| 24 | `start:move_x1_m0_m1` |  |
| 24 | `state` | `- at x1 m0` |
| 26 | `end:buyimmersion_m0` |  |
| 26 | `end:move_x0_m1_m0` |  |
| 26 | `state` | `outcome move_x0_m1_m0:0; + at x0 m0` |
| 27 | `end:move_x1_m0_m1` |  |
| 27 | `state` | `outcome move_x1_m0_m1:1; + at x1 m0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/07_machine_shop_2/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/07_machine_shop_2/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/07_machine_shop_2/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 27 · wall 5.22초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `place_x0_m0` `0 → 1`
- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `0 → 5`
- `move_x1_m0_m1` `0 → 3`
- `lathe_x0_m0` `1 → 3`
- `grind_x0_m0` `1 → 4`
- `place_x1_m1` `3 → 4`
- `move_x0_m0_m1` `4 → 7`
- `polish_x1_m1` `4 → 14`
- `immersionpaint_x1_m1` `6 → 10`
- `buyimmersion_m1` `6 → 11`
- `buyimmersion_m0` `6 → 11`
- `spraypaint_x1_m1` `6 → 12`
- `move_x0_m1_m0` `7 → 10`
- `place_x0_m0` `10 → 11`
- `move_x0_m0_m1` `11 → 14`
- `buyimmersion_m1` `11 → 16`
- `immersionpaint_x1_m1` `12 → 16`
- `spraypaint_x1_m1` `12 → 18`
- `buyimmersion_m0` `14 → 19`
- `polish_x1_m1` `14 → 24`
- `move_x0_m1_m0` `15 → 18`
- `move_x0_m1_m0` `18 → 21`
- `spraypaint_x1_m1` `18 → 24`
- `buyimmersion_m0` `19 → 24`
- `buyimmersion_m1` `19 → 24`
- `move_x0_m0_m1` `21 → 24`
- `move_x1_m1_m0` `24 → 27`
- `move_x0_m1_m0` `24 → 27`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:place_x0_m0` |  |
| 0 | `state` | `- free m0` |
| 0 | `start:buyimmersion_m0` |  |
| 0 | `start:buyimmersion_m1` |  |
| 0 | `start:move_x1_m0_m1` |  |
| 0 | `state` | `- at x1 m0` |
| 1 | `end:place_x0_m0` |  |
| 1 | `state` | `+ on x0 m0` |
| 1 | `start:lathe_x0_m0` |  |
| 1 | `start:grind_x0_m0` |  |
| 3 | `end:move_x1_m0_m1` |  |
| 3 | `end:lathe_x0_m0` |  |
| 3 | `state` | `outcome lathe_x0_m0:0, move_x1_m0_m1:0; + at x1 m1, shaped x0` |
| 3 | `start:place_x1_m1` |  |
| 3 | `state` | `- free m1` |
| 4 | `end:grind_x0_m0` |  |
| 4 | `end:place_x1_m1` |  |
| 4 | `state` | `outcome grind_x0_m0:0; + on x1 m1, smooth x0` |
| 4 | `start:move_x0_m0_m1` |  |
| 4 | `state` | `- at x0 m0` |
| 4 | `start:polish_x1_m1` |  |
| 5 | `end:buyimmersion_m0` |  |
| 5 | `end:buyimmersion_m1` |  |
| 5 | `state` | `+ hasimmersion m0, hasimmersion m1` |
| 6 | `start:immersionpaint_x1_m1` |  |
| 6 | `state` | `- hasimmersion m1` |
| 6 | `start:buyimmersion_m1` |  |
| 6 | `start:buyimmersion_m0` |  |
| 6 | `start:spraypaint_x1_m1` |  |
| 7 | `end:move_x0_m0_m1` |  |
| 7 | `state` | `outcome move_x0_m0_m1:0; + at x0 m1, free m0; - on x0 m0` |
| 7 | `start:move_x0_m1_m0` |  |
| 7 | `state` | `- at x0 m1` |
| 10 | `end:immersionpaint_x1_m1` |  |
| 10 | `end:move_x0_m1_m0` |  |
| 10 | `state` | `outcome immersionpaint_x1_m1:0, move_x0_m1_m0:0; + at x0 m0, hasimmersion m1, painted x1` |
| 10 | `start:place_x0_m0` |  |
| 10 | `state` | `- free m0` |
| 11 | `end:buyimmersion_m1` |  |
| 11 | `end:buyimmersion_m0` |  |
| 11 | `end:place_x0_m0` |  |
| 11 | `state` | `+ on x0 m0` |
| 11 | `start:move_x0_m0_m1` |  |
| 11 | `state` | `- at x0 m0` |
| 11 | `start:buyimmersion_m1` |  |
| 12 | `end:spraypaint_x1_m1` |  |
| 12 | `state` | `outcome spraypaint_x1_m1:0` |
| 12 | `start:immersionpaint_x1_m1` |  |
| 12 | `state` | `- hasimmersion m1` |
| 12 | `start:spraypaint_x1_m1` |  |
| 14 | `end:polish_x1_m1` |  |
| 14 | `end:move_x0_m0_m1` |  |
| 14 | `state` | `outcome move_x0_m0_m1:0, polish_x1_m1:0; + at x0 m1, free m0, polished x1; - on x0 m0` |
| 14 | `start:buyimmersion_m0` |  |
| 14 | `start:polish_x1_m1` |  |
| 15 | `start:move_x0_m1_m0` |  |
| 15 | `state` | `- at x0 m1` |
| 16 | `end:buyimmersion_m1` |  |
| 16 | `end:immersionpaint_x1_m1` |  |
| 16 | `state` | `outcome immersionpaint_x1_m1:1` |
| 18 | `end:spraypaint_x1_m1` |  |
| 18 | `end:move_x0_m1_m0` |  |
| 18 | `state` | `outcome move_x0_m1_m0:1, spraypaint_x1_m1:0; + at x0 m1` |
| 18 | `start:move_x0_m1_m0` |  |
| 18 | `state` | `- at x0 m1` |
| 18 | `start:spraypaint_x1_m1` |  |
| 19 | `end:buyimmersion_m0` |  |
| 19 | `start:buyimmersion_m0` |  |
| 19 | `start:buyimmersion_m1` |  |
| 21 | `end:move_x0_m1_m0` |  |
| 21 | `state` | `outcome move_x0_m1_m0:0; + at x0 m0` |
| 21 | `start:move_x0_m0_m1` |  |
| 21 | `state` | `- at x0 m0` |
| 24 | `end:polish_x1_m1` |  |
| 24 | `end:spraypaint_x1_m1` |  |
| 24 | `end:buyimmersion_m0` |  |
| 24 | `end:buyimmersion_m1` |  |
| 24 | `end:move_x0_m0_m1` |  |
| 24 | `state` | `outcome move_x0_m0_m1:0, polish_x1_m1:0, spraypaint_x1_m1:0; + at x0 m1, hasimmersion m1` |
| 24 | `start:move_x1_m1_m0` |  |
| 24 | `state` | `- at x1 m1` |
| 24 | `start:move_x0_m1_m0` |  |
| 24 | `state` | `- at x0 m1` |
| 27 | `end:move_x1_m1_m0` |  |
| 27 | `end:move_x0_m1_m0` |  |
| 27 | `state` | `outcome move_x0_m1_m0:1, move_x1_m1_m0:1; + at x0 m1, at x1 m1, free m1; - on x1 m1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/07_machine_shop_2/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/07_machine_shop_2/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/07_machine_shop_2/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 27 · wall 0.22초</summary>

종료 이유: `goal_deadline:smooth x0`.

최종 미달성 목표: `painted x1`, `polished x1`, `shaped x0`, `smooth x0`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 27 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/07_machine_shop_2/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/07_machine_shop_2/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/07_machine_shop_2/rae_upom/accepted.jsonl).

</details>

#### Machine Shop(3) — `08_machine_shop_3`

입력: [problem.pddl](../../code/data/paper/08_machine_shop_3/problem.pddl) · 마감 27 · 목표: `free m0`, `free m1`, `free m2`, `painted x1`, `polished x1`, `shaped x0`, `shaped x2`, `smooth x0`, `smooth x2`.

<details><summary>00_changmin — 계획 실패 · 마지막 모델 시각 27 · wall 6.68초</summary>

종료 이유: `no_feasible_action`.

최종 미달성 목표: `free(m1)`, `free(m2)`.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `0 → 5`
- `buyimmersion_m2` `0 → 5`
- `place_x1_m0` `0 → 1`
- `lathe_x1_m0` `1 → 3`
- `place_x2_m2` `3 → 4`
- `lathe_x2_m2` `4 → 6`
- `move_x0_m0_m2` `5 → 8`
- `move_x1_m0_m1` `5 → 8`
- `grind_x2_m2` `8 → 11`
- `place_x1_m1` `8 → 9`
- `spraypaint_x1_m1` `9 → 15`
- `move_x0_m2_m0` `9 → 12`
- `polish_x1_m1` `9 → 19`
- `move_x2_m2_m1` `11 → 14`
- `move_x2_m1_m0` `14 → 17`
- `move_x0_m0_m2` `15 → 18`
- `move_x2_m0_m1` `17 → 20`
- `place_x0_m2` `19 → 20`
- `move_x1_m1_m0` `19 → 22`
- `lathe_x0_m2` `20 → 22`
- `move_x2_m1_m2` `20 → 23`
- `move_x1_m0_m1` `23 → 26`
- `grind_x0_m2` `23 → 26`
- `lathe_x0_m2` `26 → 미완료`
- `place_x1_m1` `26 → 27`
- `move_x1_m1_m0` `27 → 미완료`
- `move_x2_m2_m1` `27 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_buyimmersion_m0` |  |
| 0 | `start_buyimmersion_m1` |  |
| 0 | `start_buyimmersion_m2` |  |
| 0 | `start_place_x1_m0` |  |
| 1 | `end_place_x1_m0` |  |
| 1 | `start_lathe_x1_m0` |  |
| 3 | `end_lathe_x1_m0` |  |
| 3 | `start_place_x2_m2` |  |
| 4 | `end_place_x2_m2` |  |
| 4 | `start_lathe_x2_m2` |  |
| 5 | `end_buyimmersion_m0` |  |
| 5 | `end_buyimmersion_m2` |  |
| 5 | `end_buyimmersion_m1` |  |
| 5 | `start_move_x0_m0_m2` |  |
| 5 | `start_move_x1_m0_m1` |  |
| 6 | `end_lathe_x2_m2` |  |
| 8 | `end_move_x0_m0_m2` |  |
| 8 | `end_move_x1_m0_m1` |  |
| 8 | `start_grind_x2_m2` |  |
| 8 | `start_place_x1_m1` |  |
| 9 | `end_place_x1_m1` |  |
| 9 | `start_spraypaint_x1_m1` |  |
| 9 | `start_move_x0_m2_m0` |  |
| 9 | `start_polish_x1_m1` |  |
| 11 | `end_grind_x2_m2` |  |
| 11 | `start_move_x2_m2_m1` |  |
| 12 | `end_move_x0_m2_m0` |  |
| 14 | `end_move_x2_m2_m1` |  |
| 14 | `start_move_x2_m1_m0` |  |
| 15 | `end_spraypaint_x1_m1` |  |
| 15 | `start_move_x0_m0_m2` |  |
| 17 | `end_move_x2_m1_m0` |  |
| 17 | `start_move_x2_m0_m1` |  |
| 18 | `end_move_x0_m0_m2` |  |
| 19 | `end_polish_x1_m1` |  |
| 19 | `start_place_x0_m2` |  |
| 19 | `start_move_x1_m1_m0` |  |
| 20 | `end_place_x0_m2` |  |
| 20 | `start_lathe_x0_m2` |  |
| 20 | `end_move_x2_m0_m1` |  |
| 20 | `start_move_x2_m1_m2` |  |
| 22 | `end_move_x1_m1_m0` |  |
| 22 | `end_lathe_x0_m2` |  |
| 23 | `end_move_x2_m1_m2` |  |
| 23 | `start_move_x1_m0_m1` |  |
| 23 | `start_grind_x0_m2` |  |
| 26 | `end_grind_x0_m2` |  |
| 26 | `start_lathe_x0_m2` |  |
| 26 | `end_move_x1_m0_m1` |  |
| 26 | `start_place_x1_m1` |  |
| 27 | `end_place_x1_m1` |  |
| 27 | `start_move_x1_m1_m0` |  |
| 27 | `start_move_x2_m2_m1` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/08_machine_shop_3/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/08_machine_shop_3/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/08_machine_shop_3/changmin/native/20261027_083208_08_machine_shop_3_b10854ef/plan.json).

</details>

<details><summary>01_TP_MCTS — 계획 실패 · 마지막 모델 시각 27 · wall 6.18초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 별도 상태 snapshot 없음.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `0 → 5`
- `buyimmersion_m2` `0 → 5`
- `place_x1_m0` `0 → 1`
- `lathe_x1_m0` `1 → 3`
- `place_x2_m2` `3 → 4`
- `lathe_x2_m2` `4 → 6`
- `move_x0_m0_m2` `5 → 8`
- `grind_x1_m0` `5 → 8`
- `grind_x2_m2` `8 → 11`
- `move_x1_m0_m1` `8 → 11`
- `lathe_x2_m2` `11 → 13`
- `place_x1_m1` `11 → 12`
- `spraypaint_x1_m1` `12 → 18`
- `move_x0_m2_m0` `12 → 15`
- `polish_x1_m1` `12 → 22`
- `grind_x2_m2` `15 → 18`
- `move_x0_m0_m2` `15 → 18`
- `move_x0_m2_m0` `19 → 22`
- `place_x0_m0` `22 → 23`
- `move_x1_m1_m2` `22 → 25`
- `lathe_x2_m2` `22 → 24`
- `lathe_x0_m0` `24 → 26`
- `grind_x2_m2` `24 → 27`
- `grind_x0_m0` `26 → 미완료`
- `lathe_x2_m2` `27 → 미완료`
- `move_x1_m2_m0` `27 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_buyimmersion_m0` |  |
| 0 | `start_buyimmersion_m1` |  |
| 0 | `start_buyimmersion_m2` |  |
| 0 | `start_place_x1_m0` |  |
| 1 | `end_place_x1_m0` |  |
| 1 | `start_lathe_x1_m0` |  |
| 3 | `end_lathe_x1_m0` |  |
| 3 | `start_place_x2_m2` |  |
| 4 | `end_place_x2_m2` |  |
| 4 | `start_lathe_x2_m2` |  |
| 5 | `end_buyimmersion_m0` |  |
| 5 | `end_buyimmersion_m2` |  |
| 5 | `end_buyimmersion_m1` |  |
| 5 | `start_move_x0_m0_m2` |  |
| 5 | `start_grind_x1_m0` |  |
| 6 | `end_lathe_x2_m2` |  |
| 8 | `end_grind_x1_m0` |  |
| 8 | `start_grind_x2_m2` |  |
| 8 | `start_move_x1_m0_m1` |  |
| 8 | `end_move_x0_m0_m2` |  |
| 11 | `end_grind_x2_m2` |  |
| 11 | `end_move_x1_m0_m1` |  |
| 11 | `start_lathe_x2_m2` |  |
| 11 | `start_place_x1_m1` |  |
| 12 | `end_place_x1_m1` |  |
| 12 | `start_spraypaint_x1_m1` |  |
| 12 | `start_move_x0_m2_m0` |  |
| 12 | `start_polish_x1_m1` |  |
| 13 | `end_lathe_x2_m2` |  |
| 15 | `end_move_x0_m2_m0` |  |
| 15 | `start_grind_x2_m2` |  |
| 15 | `start_move_x0_m0_m2` |  |
| 18 | `end_spraypaint_x1_m1` |  |
| 18 | `end_move_x0_m0_m2` |  |
| 18 | `end_grind_x2_m2` |  |
| 19 | `start_move_x0_m2_m0` |  |
| 22 | `end_move_x0_m2_m0` |  |
| 22 | `start_place_x0_m0` |  |
| 22 | `end_polish_x1_m1` |  |
| 22 | `start_move_x1_m1_m2` |  |
| 22 | `start_lathe_x2_m2` |  |
| 23 | `end_place_x0_m0` |  |
| 24 | `end_lathe_x2_m2` |  |
| 24 | `start_lathe_x0_m0` |  |
| 24 | `start_grind_x2_m2` |  |
| 25 | `end_move_x1_m1_m2` |  |
| 26 | `end_lathe_x0_m0` |  |
| 26 | `start_grind_x0_m0` |  |
| 27 | `end_grind_x2_m2` |  |
| 27 | `start_lathe_x2_m2` |  |
| 27 | `start_move_x1_m2_m0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/08_machine_shop_3/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/08_machine_shop_3/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/08_machine_shop_3/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 27 · wall 2.75초</summary>

종료 이유: `goal_deadline:smooth x2`.

최종 미달성 목표: `free m0`, `painted x1`, `polished x1`, `shaped x0`, `shaped x2`, `smooth x0`, `smooth x2`.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `3 → 8`
- `buyimmersion_m2` `3 → 8`
- `move_x0_m0_m1` `4 → 7`
- `move_x1_m0_m1` `4 → 7`
- `move_x2_m2_m0` `4 → 7`
- `buyimmersion_m0` `7 → 12`
- `move_x0_m1_m0` `7 → 10`
- `buyimmersion_m1` `8 → 13`
- `buyimmersion_m2` `8 → 13`
- `move_x1_m1_m0` `8 → 11`
- `move_x2_m0_m1` `9 → 12`
- `move_x0_m0_m1` `11 → 14`
- `buyimmersion_m0` `14 → 19`
- `buyimmersion_m1` `17 → 22`
- `buyimmersion_m2` `17 → 22`
- `move_x0_m1_m0` `17 → 20`
- `buyimmersion_m0` `19 → 24`
- `move_x1_m0_m1` `19 → 22`
- `move_x0_m0_m1` `20 → 23`
- `move_x2_m1_m0` `20 → 23`
- `move_x0_m1_m0` `23 → 26`
- `move_x1_m1_m0` `23 → 26`
- `move_x2_m1_m0` `23 → 26`
- `place_x0_m0` `26 → 27`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:buyimmersion_m0` |  |
| 3 | `start:buyimmersion_m1` |  |
| 3 | `start:buyimmersion_m2` |  |
| 4 | `start:move_x0_m0_m1` |  |
| 4 | `state` | `- at x0 m0` |
| 4 | `start:move_x1_m0_m1` |  |
| 4 | `state` | `- at x1 m0` |
| 4 | `start:move_x2_m2_m0` |  |
| 4 | `state` | `- at x2 m2` |
| 5 | `end:buyimmersion_m0` |  |
| 5 | `state` | `+ hasimmersion m0` |
| 7 | `end:move_x0_m0_m1` |  |
| 7 | `end:move_x1_m0_m1` |  |
| 7 | `end:move_x2_m2_m0` |  |
| 7 | `state` | `outcome move_x0_m0_m1:0, move_x1_m0_m1:0, move_x2_m2_m0:0; + at x0 m1, at x1 m1, at x2 m0` |
| 7 | `start:buyimmersion_m0` |  |
| 7 | `start:move_x0_m1_m0` |  |
| 7 | `state` | `- at x0 m1` |
| 8 | `end:buyimmersion_m1` |  |
| 8 | `end:buyimmersion_m2` |  |
| 8 | `state` | `+ hasimmersion m1, hasimmersion m2` |
| 8 | `start:buyimmersion_m1` |  |
| 8 | `start:buyimmersion_m2` |  |
| 8 | `start:move_x1_m1_m0` |  |
| 8 | `state` | `- at x1 m1` |
| 9 | `start:move_x2_m0_m1` |  |
| 9 | `state` | `- at x2 m0` |
| 10 | `end:move_x0_m1_m0` |  |
| 10 | `state` | `outcome move_x0_m1_m0:0; + at x0 m0` |
| 11 | `end:move_x1_m1_m0` |  |
| 11 | `state` | `outcome move_x1_m1_m0:0; + at x1 m0` |
| 11 | `start:move_x0_m0_m1` |  |
| 11 | `state` | `- at x0 m0` |
| 12 | `end:buyimmersion_m0` |  |
| 12 | `end:move_x2_m0_m1` |  |
| 12 | `state` | `outcome move_x2_m0_m1:0; + at x2 m1` |
| 13 | `end:buyimmersion_m1` |  |
| 13 | `end:buyimmersion_m2` |  |
| 14 | `end:move_x0_m0_m1` |  |
| 14 | `state` | `outcome move_x0_m0_m1:0; + at x0 m1` |
| 14 | `start:buyimmersion_m0` |  |
| 17 | `start:buyimmersion_m1` |  |
| 17 | `start:buyimmersion_m2` |  |
| 17 | `start:move_x0_m1_m0` |  |
| 17 | `state` | `- at x0 m1` |
| 19 | `end:buyimmersion_m0` |  |
| 19 | `start:buyimmersion_m0` |  |
| 19 | `start:move_x1_m0_m1` |  |
| 19 | `state` | `- at x1 m0` |
| 20 | `end:move_x0_m1_m0` |  |
| 20 | `state` | `outcome move_x0_m1_m0:0; + at x0 m0` |
| 20 | `start:move_x0_m0_m1` |  |
| 20 | `state` | `- at x0 m0` |
| 20 | `start:move_x2_m1_m0` |  |
| 20 | `state` | `- at x2 m1` |
| 22 | `end:buyimmersion_m1` |  |
| 22 | `end:buyimmersion_m2` |  |
| 22 | `end:move_x1_m0_m1` |  |
| 22 | `state` | `outcome move_x1_m0_m1:0; + at x1 m1` |
| 23 | `end:move_x0_m0_m1` |  |
| 23 | `end:move_x2_m1_m0` |  |
| 23 | `state` | `outcome move_x0_m0_m1:0, move_x2_m1_m0:1; + at x0 m1, at x2 m1` |
| 23 | `start:move_x0_m1_m0` |  |
| 23 | `state` | `- at x0 m1` |
| 23 | `start:move_x1_m1_m0` |  |
| 23 | `state` | `- at x1 m1` |
| 23 | `start:move_x2_m1_m0` |  |
| 23 | `state` | `- at x2 m1` |
| 24 | `end:buyimmersion_m0` |  |
| 26 | `end:move_x0_m1_m0` |  |
| 26 | `end:move_x1_m1_m0` |  |
| 26 | `end:move_x2_m1_m0` |  |
| 26 | `state` | `outcome move_x0_m1_m0:0, move_x1_m1_m0:0, move_x2_m1_m0:0; + at x0 m0, at x1 m0, at x2 m0` |
| 26 | `start:place_x0_m0` |  |
| 26 | `state` | `- free m0` |
| 27 | `end:place_x0_m0` |  |
| 27 | `state` | `+ on x0 m0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/08_machine_shop_3/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/08_machine_shop_3/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/08_machine_shop_3/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 27 · wall 7.11초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `place_x0_m0` `0 → 1`
- `place_x2_m2` `0 → 1`
- `move_x1_m0_m1` `0 → 3`
- `lathe_x2_m2` `1 → 3`
- `grind_x2_m2` `1 → 4`
- `lathe_x0_m0` `1 → 3`
- `buyimmersion_m1` `1 → 6`
- `buyimmersion_m0` `1 → 6`
- `grind_x0_m0` `1 → 4`
- `place_x1_m1` `3 → 4`
- `spraypaint_x1_m1` `4 → 10`
- `polish_x1_m1` `4 → 14`
- `buyimmersion_m2` `4 → 9`
- `move_x2_m2_m1` `4 → 7`
- `move_x0_m0_m2` `4 → 7`
- `place_x0_m2` `7 → 8`
- `move_x2_m1_m0` `8 → 11`
- `buyimmersion_m0` `9 → 14`
- `move_x0_m2_m0` `9 → 12`
- `buyimmersion_m1` `9 → 14`
- `immersionpaint_x1_m1` `10 → 14`
- `buyimmersion_m2` `10 → 15`
- `move_x2_m0_m2` `11 → 14`
- `spraypaint_x1_m1` `11 → 17`
- `move_x0_m0_m2` `12 → 15`
- `place_x2_m2` `14 → 15`
- `polish_x1_m1` `14 → 24`
- `buyimmersion_m1` `14 → 19`
- `move_x0_m2_m1` `15 → 18`
- `buyimmersion_m2` `15 → 20`
- `move_x2_m2_m1` `15 → 18`
- `spraypaint_x1_m1` `17 → 23`
- `buyimmersion_m0` `17 → 22`
- `move_x0_m1_m0` `18 → 21`
- `move_x2_m2_m0` `18 → 21`
- `buyimmersion_m1` `20 → 25`
- `immersionpaint_x1_m1` `20 → 24`
- `buyimmersion_m2` `20 → 25`
- `move_x2_m0_m1` `21 → 24`
- `move_x0_m1_m2` `21 → 24`
- `buyimmersion_m0` `22 → 27`
- `move_x0_m2_m0` `24 → 27`
- `move_x1_m1_m0` `24 → 27`
- `move_x2_m1_m2` `24 → 27`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:place_x0_m0` |  |
| 0 | `state` | `- free m0` |
| 0 | `start:place_x2_m2` |  |
| 0 | `state` | `- free m2` |
| 0 | `start:move_x1_m0_m1` |  |
| 0 | `state` | `- at x1 m0` |
| 1 | `end:place_x0_m0` |  |
| 1 | `end:place_x2_m2` |  |
| 1 | `state` | `+ on x0 m0, on x2 m2` |
| 1 | `start:lathe_x2_m2` |  |
| 1 | `start:grind_x2_m2` |  |
| 1 | `start:lathe_x0_m0` |  |
| 1 | `start:buyimmersion_m1` |  |
| 1 | `start:buyimmersion_m0` |  |
| 1 | `start:grind_x0_m0` |  |
| 3 | `end:move_x1_m0_m1` |  |
| 3 | `end:lathe_x2_m2` |  |
| 3 | `end:lathe_x0_m0` |  |
| 3 | `state` | `outcome lathe_x0_m0:0, lathe_x2_m2:0, move_x1_m0_m1:0; + at x1 m1, shaped x0, shaped x2` |
| 3 | `start:place_x1_m1` |  |
| 3 | `state` | `- free m1` |
| 4 | `end:grind_x2_m2` |  |
| 4 | `end:grind_x0_m0` |  |
| 4 | `end:place_x1_m1` |  |
| 4 | `state` | `outcome grind_x0_m0:0, grind_x2_m2:0; + on x1 m1, smooth x0, smooth x2` |
| 4 | `start:spraypaint_x1_m1` |  |
| 4 | `start:polish_x1_m1` |  |
| 4 | `start:buyimmersion_m2` |  |
| 4 | `start:move_x2_m2_m1` |  |
| 4 | `state` | `- at x2 m2` |
| 4 | `start:move_x0_m0_m2` |  |
| 4 | `state` | `- at x0 m0` |
| 6 | `end:buyimmersion_m1` |  |
| 6 | `end:buyimmersion_m0` |  |
| 6 | `state` | `+ hasimmersion m0, hasimmersion m1` |
| 7 | `end:move_x2_m2_m1` |  |
| 7 | `end:move_x0_m0_m2` |  |
| 7 | `state` | `outcome move_x0_m0_m2:0, move_x2_m2_m1:0; + at x0 m2, at x2 m1, free m0, free m2; - on x0 m0, on x2 m2` |
| 7 | `start:place_x0_m2` |  |
| 7 | `state` | `- free m2` |
| 8 | `end:place_x0_m2` |  |
| 8 | `state` | `+ on x0 m2` |
| 8 | `start:move_x2_m1_m0` |  |
| 8 | `state` | `- at x2 m1` |
| 9 | `end:buyimmersion_m2` |  |
| 9 | `state` | `+ hasimmersion m2` |
| 9 | `start:buyimmersion_m0` |  |
| 9 | `start:move_x0_m2_m0` |  |
| 9 | `state` | `- at x0 m2` |
| 9 | `start:buyimmersion_m1` |  |
| 10 | `end:spraypaint_x1_m1` |  |
| 10 | `state` | `outcome spraypaint_x1_m1:0; + painted x1` |
| 10 | `start:immersionpaint_x1_m1` |  |
| 10 | `state` | `- hasimmersion m1` |
| 10 | `start:buyimmersion_m2` |  |
| 11 | `end:move_x2_m1_m0` |  |
| 11 | `state` | `outcome move_x2_m1_m0:0; + at x2 m0` |
| 11 | `start:move_x2_m0_m2` |  |
| 11 | `state` | `- at x2 m0` |
| 11 | `start:spraypaint_x1_m1` |  |
| 12 | `end:move_x0_m2_m0` |  |
| 12 | `state` | `outcome move_x0_m2_m0:0; + at x0 m0, free m2; - on x0 m2` |
| 12 | `start:move_x0_m0_m2` |  |
| 12 | `state` | `- at x0 m0` |
| 14 | `end:polish_x1_m1` |  |
| 14 | `end:buyimmersion_m0` |  |
| 14 | `end:buyimmersion_m1` |  |
| 14 | `end:immersionpaint_x1_m1` |  |
| 14 | `end:move_x2_m0_m2` |  |
| 14 | `state` | `outcome immersionpaint_x1_m1:1, move_x2_m0_m2:0, polish_x1_m1:0; + at x2 m2, polished x1` |
| 14 | `start:place_x2_m2` |  |
| 14 | `state` | `- free m2` |
| 14 | `start:polish_x1_m1` |  |
| 14 | `start:buyimmersion_m1` |  |
| 15 | `end:buyimmersion_m2` |  |
| 15 | `end:move_x0_m0_m2` |  |
| 15 | `end:place_x2_m2` |  |
| 15 | `state` | `outcome move_x0_m0_m2:0; + at x0 m2, on x2 m2` |
| 15 | `start:move_x0_m2_m1` |  |
| 15 | `state` | `- at x0 m2` |
| 15 | `start:buyimmersion_m2` |  |
| 15 | `start:move_x2_m2_m1` |  |
| 15 | `state` | `- at x2 m2` |
| 17 | `end:spraypaint_x1_m1` |  |
| 17 | `state` | `outcome spraypaint_x1_m1:0` |
| 17 | `start:spraypaint_x1_m1` |  |
| 17 | `start:buyimmersion_m0` |  |
| 18 | `end:move_x0_m2_m1` |  |
| 18 | `end:move_x2_m2_m1` |  |
| 18 | `state` | `outcome move_x0_m2_m1:0, move_x2_m2_m1:1; + at x0 m1, at x2 m2, free m2; - on x2 m2` |
| 18 | `start:move_x0_m1_m0` |  |
| 18 | `state` | `- at x0 m1` |
| 18 | `start:move_x2_m2_m0` |  |
| 18 | `state` | `- at x2 m2` |
| 19 | `end:buyimmersion_m1` |  |
| 19 | `state` | `+ hasimmersion m1` |
| 20 | `end:buyimmersion_m2` |  |
| 20 | `start:buyimmersion_m1` |  |
| 20 | `start:immersionpaint_x1_m1` |  |
| 20 | `state` | `- hasimmersion m1` |
| 20 | `start:buyimmersion_m2` |  |
| 21 | `end:move_x0_m1_m0` |  |
| 21 | `end:move_x2_m2_m0` |  |
| 21 | `state` | `outcome move_x0_m1_m0:1, move_x2_m2_m0:0; + at x0 m1, at x2 m0` |
| 21 | `start:move_x2_m0_m1` |  |
| 21 | `state` | `- at x2 m0` |
| 21 | `start:move_x0_m1_m2` |  |
| 21 | `state` | `- at x0 m1` |
| 22 | `end:buyimmersion_m0` |  |
| 22 | `start:buyimmersion_m0` |  |
| 23 | `end:spraypaint_x1_m1` |  |
| 23 | `state` | `outcome spraypaint_x1_m1:1` |
| 24 | `end:polish_x1_m1` |  |
| 24 | `end:immersionpaint_x1_m1` |  |
| 24 | `end:move_x2_m0_m1` |  |
| 24 | `end:move_x0_m1_m2` |  |
| 24 | `state` | `outcome immersionpaint_x1_m1:0, move_x0_m1_m2:0, move_x2_m0_m1:0, polish_x1_m1:0; + at x0 m2, at x2 m1, hasimmersion m1` |
| 24 | `start:move_x0_m2_m0` |  |
| 24 | `state` | `- at x0 m2` |
| 24 | `start:move_x1_m1_m0` |  |
| 24 | `state` | `- at x1 m1` |
| 24 | `start:move_x2_m1_m2` |  |
| 24 | `state` | `- at x2 m1` |
| 25 | `end:buyimmersion_m1` |  |
| 25 | `end:buyimmersion_m2` |  |
| 27 | `end:buyimmersion_m0` |  |
| 27 | `end:move_x0_m2_m0` |  |
| 27 | `end:move_x1_m1_m0` |  |
| 27 | `end:move_x2_m1_m2` |  |
| 27 | `state` | `outcome move_x0_m2_m0:0, move_x1_m1_m0:0, move_x2_m1_m2:0; + at x0 m0, at x1 m0, at x2 m2, free m1; - on x1 m1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/08_machine_shop_3/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/08_machine_shop_3/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/08_machine_shop_3/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 27 · wall 0.22초</summary>

종료 이유: `goal_deadline:smooth x2`.

최종 미달성 목표: `painted x1`, `polished x1`, `shaped x0`, `shaped x2`, `smooth x0`, `smooth x2`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 27 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/08_machine_shop_3/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/08_machine_shop_3/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/08_machine_shop_3/rae_upom/accepted.jsonl).

</details>

#### Machine Shop(4) — `09_machine_shop_4`

입력: [problem.pddl](../../code/data/paper/09_machine_shop_4/problem.pddl) · 마감 27 · 목표: `free m0`, `free m1`, `free m2`, `free m3`, `painted x1`, `painted x3`, `polished x1`, `polished x3`, `shaped x0`, `shaped x2`, `smooth x0`, `smooth x2`.

<details><summary>00_changmin — 계획 실패 · 마지막 모델 시각 27 · wall 6.13초</summary>

종료 이유: `no_feasible_action`.

최종 미달성 목표: `free(m0)`, `free(m1)`, `free(m2)`, `painted(x1)`, `painted(x3)`, `polished(x1)`, `polished(x3)`, `smooth(x2)`.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `0 → 5`
- `buyimmersion_m2` `5 → 10`
- `buyimmersion_m3` `10 → 15`
- `place_x0_m0` `10 → 11`
- `place_x2_m2` `10 → 11`
- `lathe_x0_m0` `11 → 13`
- `lathe_x2_m2` `11 → 13`
- `grind_x0_m0` `13 → 16`
- `grind_x2_m2` `13 → 16`
- `move_x1_m0_m1` `13 → 16`
- `lathe_x0_m0` `16 → 18`
- `lathe_x2_m2` `16 → 18`
- `grind_x0_m0` `18 → 21`
- `lathe_x0_m0` `21 → 23`
- `grind_x0_m0` `23 → 26`
- `lathe_x0_m0` `26 → 미완료`
- `grind_x2_m2` `26 → 미완료`
- `place_x1_m1` `26 → 27`
- `polish_x1_m1` `27 → 미완료`
- `spraypaint_x1_m1` `27 → 미완료`
- `move_x3_m2_m0` `27 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_buyimmersion_m0` |  |
| 0 | `start_buyimmersion_m1` |  |
| 5 | `end_buyimmersion_m0` |  |
| 5 | `end_buyimmersion_m1` |  |
| 5 | `start_buyimmersion_m2` |  |
| 10 | `end_buyimmersion_m2` |  |
| 10 | `start_buyimmersion_m3` |  |
| 10 | `start_place_x0_m0` |  |
| 10 | `start_place_x2_m2` |  |
| 11 | `end_place_x0_m0` |  |
| 11 | `start_lathe_x0_m0` |  |
| 11 | `end_place_x2_m2` |  |
| 11 | `start_lathe_x2_m2` |  |
| 13 | `end_lathe_x0_m0` |  |
| 13 | `end_lathe_x2_m2` |  |
| 13 | `start_grind_x0_m0` |  |
| 13 | `start_grind_x2_m2` |  |
| 13 | `start_move_x1_m0_m1` |  |
| 15 | `end_buyimmersion_m3` |  |
| 16 | `end_grind_x0_m0` |  |
| 16 | `start_lathe_x0_m0` |  |
| 16 | `end_grind_x2_m2` |  |
| 16 | `start_lathe_x2_m2` |  |
| 16 | `end_move_x1_m0_m1` |  |
| 18 | `end_lathe_x0_m0` |  |
| 18 | `end_lathe_x2_m2` |  |
| 18 | `start_grind_x0_m0` |  |
| 21 | `end_grind_x0_m0` |  |
| 21 | `start_lathe_x0_m0` |  |
| 23 | `end_lathe_x0_m0` |  |
| 23 | `start_grind_x0_m0` |  |
| 26 | `end_grind_x0_m0` |  |
| 26 | `start_lathe_x0_m0` |  |
| 26 | `start_grind_x2_m2` |  |
| 26 | `start_place_x1_m1` |  |
| 27 | `end_place_x1_m1` |  |
| 27 | `start_polish_x1_m1` |  |
| 27 | `start_spraypaint_x1_m1` |  |
| 27 | `start_move_x3_m2_m0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/09_machine_shop_4/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/09_machine_shop_4/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/09_machine_shop_4/changmin/native/20261027_083231_09_machine_shop_4_c71c517f/plan.json).

</details>

<details><summary>01_TP_MCTS — 계획 실패 · 마지막 모델 시각 27 · wall 5.88초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 별도 상태 snapshot 없음.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `0 → 5`
- `buyimmersion_m2` `5 → 10`
- `buyimmersion_m3` `10 → 15`
- `place_x0_m0` `10 → 11`
- `place_x2_m2` `10 → 11`
- `lathe_x0_m0` `11 → 13`
- `lathe_x2_m2` `11 → 13`
- `grind_x0_m0` `13 → 16`
- `grind_x2_m2` `13 → 16`
- `move_x1_m0_m1` `13 → 16`
- `lathe_x0_m0` `16 → 18`
- `lathe_x2_m2` `16 → 18`
- `grind_x0_m0` `18 → 21`
- `lathe_x0_m0` `21 → 23`
- `grind_x0_m0` `23 → 26`
- `lathe_x0_m0` `26 → 미완료`
- `grind_x2_m2` `26 → 미완료`
- `place_x1_m1` `26 → 27`
- `polish_x1_m1` `27 → 미완료`
- `spraypaint_x1_m1` `27 → 미완료`
- `move_x3_m2_m0` `27 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_buyimmersion_m0` |  |
| 0 | `start_buyimmersion_m1` |  |
| 5 | `end_buyimmersion_m0` |  |
| 5 | `end_buyimmersion_m1` |  |
| 5 | `start_buyimmersion_m2` |  |
| 10 | `end_buyimmersion_m2` |  |
| 10 | `start_buyimmersion_m3` |  |
| 10 | `start_place_x0_m0` |  |
| 10 | `start_place_x2_m2` |  |
| 11 | `end_place_x0_m0` |  |
| 11 | `start_lathe_x0_m0` |  |
| 11 | `end_place_x2_m2` |  |
| 11 | `start_lathe_x2_m2` |  |
| 13 | `end_lathe_x0_m0` |  |
| 13 | `end_lathe_x2_m2` |  |
| 13 | `start_grind_x0_m0` |  |
| 13 | `start_grind_x2_m2` |  |
| 13 | `start_move_x1_m0_m1` |  |
| 15 | `end_buyimmersion_m3` |  |
| 16 | `end_grind_x0_m0` |  |
| 16 | `start_lathe_x0_m0` |  |
| 16 | `end_grind_x2_m2` |  |
| 16 | `start_lathe_x2_m2` |  |
| 16 | `end_move_x1_m0_m1` |  |
| 18 | `end_lathe_x0_m0` |  |
| 18 | `end_lathe_x2_m2` |  |
| 18 | `start_grind_x0_m0` |  |
| 21 | `end_grind_x0_m0` |  |
| 21 | `start_lathe_x0_m0` |  |
| 23 | `end_lathe_x0_m0` |  |
| 23 | `start_grind_x0_m0` |  |
| 26 | `end_grind_x0_m0` |  |
| 26 | `start_lathe_x0_m0` |  |
| 26 | `start_grind_x2_m2` |  |
| 26 | `start_place_x1_m1` |  |
| 27 | `end_place_x1_m1` |  |
| 27 | `start_polish_x1_m1` |  |
| 27 | `start_spraypaint_x1_m1` |  |
| 27 | `start_move_x3_m2_m0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/09_machine_shop_4/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/09_machine_shop_4/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/09_machine_shop_4/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 27 · wall 3.46초</summary>

종료 이유: `goal_deadline:smooth x2`.

최종 미달성 목표: `painted x1`, `painted x3`, `polished x1`, `polished x3`, `shaped x0`, `shaped x2`, `smooth x0`, `smooth x2`.

행동 구간(시작을 선택한 순서):

- `buyimmersion_m0` `0 → 5`
- `buyimmersion_m1` `1 → 6`
- `buyimmersion_m2` `1 → 6`
- `buyimmersion_m3` `1 → 6`
- `move_x0_m0_m1` `4 → 7`
- `move_x1_m0_m1` `4 → 7`
- `move_x2_m2_m0` `4 → 7`
- `move_x3_m2_m0` `4 → 7`
- `buyimmersion_m0` `5 → 10`
- `buyimmersion_m0` `10 → 15`
- `buyimmersion_m1` `10 → 15`
- `buyimmersion_m2` `10 → 15`
- `buyimmersion_m3` `10 → 15`
- `move_x0_m1_m0` `12 → 15`
- `move_x1_m1_m0` `12 → 15`
- `move_x2_m0_m1` `13 → 16`
- `move_x3_m0_m1` `13 → 16`
- `buyimmersion_m0` `16 → 21`
- `buyimmersion_m1` `16 → 21`
- `buyimmersion_m2` `17 → 22`
- `buyimmersion_m3` `18 → 23`
- `move_x0_m0_m1` `19 → 22`
- `move_x1_m0_m1` `19 → 22`
- `move_x2_m1_m0` `19 → 22`
- `move_x3_m1_m0` `19 → 22`
- `buyimmersion_m0` `21 → 26`
- `buyimmersion_m1` `21 → 26`
- `buyimmersion_m2` `22 → 27`
- `move_x0_m1_m0` `22 → 25`
- `move_x1_m1_m0` `22 → 25`
- `move_x2_m1_m0` `24 → 27`
- `move_x3_m0_m1` `24 → 27`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:buyimmersion_m0` |  |
| 1 | `start:buyimmersion_m1` |  |
| 1 | `start:buyimmersion_m2` |  |
| 1 | `start:buyimmersion_m3` |  |
| 4 | `start:move_x0_m0_m1` |  |
| 4 | `state` | `- at x0 m0` |
| 4 | `start:move_x1_m0_m1` |  |
| 4 | `state` | `- at x1 m0` |
| 4 | `start:move_x2_m2_m0` |  |
| 4 | `state` | `- at x2 m2` |
| 4 | `start:move_x3_m2_m0` |  |
| 4 | `state` | `- at x3 m2` |
| 5 | `end:buyimmersion_m0` |  |
| 5 | `state` | `+ hasimmersion m0` |
| 5 | `start:buyimmersion_m0` |  |
| 6 | `end:buyimmersion_m1` |  |
| 6 | `end:buyimmersion_m2` |  |
| 6 | `end:buyimmersion_m3` |  |
| 6 | `state` | `+ hasimmersion m1, hasimmersion m2, hasimmersion m3` |
| 7 | `end:move_x0_m0_m1` |  |
| 7 | `end:move_x1_m0_m1` |  |
| 7 | `end:move_x2_m2_m0` |  |
| 7 | `end:move_x3_m2_m0` |  |
| 7 | `state` | `outcome move_x0_m0_m1:0, move_x1_m0_m1:0, move_x2_m2_m0:0, move_x3_m2_m0:0; + at x0 m1, at x1 m1, at x2 m0, at x3 m0` |
| 10 | `end:buyimmersion_m0` |  |
| 10 | `start:buyimmersion_m0` |  |
| 10 | `start:buyimmersion_m1` |  |
| 10 | `start:buyimmersion_m2` |  |
| 10 | `start:buyimmersion_m3` |  |
| 12 | `start:move_x0_m1_m0` |  |
| 12 | `state` | `- at x0 m1` |
| 12 | `start:move_x1_m1_m0` |  |
| 12 | `state` | `- at x1 m1` |
| 13 | `start:move_x2_m0_m1` |  |
| 13 | `state` | `- at x2 m0` |
| 13 | `start:move_x3_m0_m1` |  |
| 13 | `state` | `- at x3 m0` |
| 15 | `end:buyimmersion_m0` |  |
| 15 | `end:buyimmersion_m1` |  |
| 15 | `end:buyimmersion_m2` |  |
| 15 | `end:buyimmersion_m3` |  |
| 15 | `end:move_x0_m1_m0` |  |
| 15 | `end:move_x1_m1_m0` |  |
| 15 | `state` | `outcome move_x0_m1_m0:0, move_x1_m1_m0:0; + at x0 m0, at x1 m0` |
| 16 | `end:move_x2_m0_m1` |  |
| 16 | `end:move_x3_m0_m1` |  |
| 16 | `state` | `outcome move_x2_m0_m1:0, move_x3_m0_m1:0; + at x2 m1, at x3 m1` |
| 16 | `start:buyimmersion_m0` |  |
| 16 | `start:buyimmersion_m1` |  |
| 17 | `start:buyimmersion_m2` |  |
| 18 | `start:buyimmersion_m3` |  |
| 19 | `start:move_x0_m0_m1` |  |
| 19 | `state` | `- at x0 m0` |
| 19 | `start:move_x1_m0_m1` |  |
| 19 | `state` | `- at x1 m0` |
| 19 | `start:move_x2_m1_m0` |  |
| 19 | `state` | `- at x2 m1` |
| 19 | `start:move_x3_m1_m0` |  |
| 19 | `state` | `- at x3 m1` |
| 21 | `end:buyimmersion_m0` |  |
| 21 | `end:buyimmersion_m1` |  |
| 21 | `start:buyimmersion_m0` |  |
| 21 | `start:buyimmersion_m1` |  |
| 22 | `end:buyimmersion_m2` |  |
| 22 | `end:move_x0_m0_m1` |  |
| 22 | `end:move_x1_m0_m1` |  |
| 22 | `end:move_x2_m1_m0` |  |
| 22 | `end:move_x3_m1_m0` |  |
| 22 | `state` | `outcome move_x0_m0_m1:0, move_x1_m0_m1:0, move_x2_m1_m0:1, move_x3_m1_m0:0; + at x0 m1, at x1 m1, at x2 m1, at x3 m0` |
| 22 | `start:buyimmersion_m2` |  |
| 22 | `start:move_x0_m1_m0` |  |
| 22 | `state` | `- at x0 m1` |
| 22 | `start:move_x1_m1_m0` |  |
| 22 | `state` | `- at x1 m1` |
| 23 | `end:buyimmersion_m3` |  |
| 24 | `start:move_x2_m1_m0` |  |
| 24 | `state` | `- at x2 m1` |
| 24 | `start:move_x3_m0_m1` |  |
| 24 | `state` | `- at x3 m0` |
| 25 | `end:move_x0_m1_m0` |  |
| 25 | `end:move_x1_m1_m0` |  |
| 25 | `state` | `outcome move_x0_m1_m0:0, move_x1_m1_m0:0; + at x0 m0, at x1 m0` |
| 26 | `end:buyimmersion_m0` |  |
| 26 | `end:buyimmersion_m1` |  |
| 27 | `end:buyimmersion_m2` |  |
| 27 | `end:move_x2_m1_m0` |  |
| 27 | `end:move_x3_m0_m1` |  |
| 27 | `state` | `outcome move_x2_m1_m0:0, move_x3_m0_m1:0; + at x2 m0, at x3 m1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/09_machine_shop_4/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/09_machine_shop_4/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/09_machine_shop_4/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 계획 실패 · 마지막 모델 시각 27 · wall 9.64초</summary>

종료 이유: `goal_deadline:smooth x0`.

최종 미달성 목표: `free m0`, `free m2`, `painted x1`, `painted x3`, `polished x1`, `polished x3`, `smooth x0`.

행동 구간(시작을 선택한 순서):

- `place_x2_m2` `0 → 1`
- `move_x0_m0_m2` `0 → 3`
- `buyimmersion_m2` `0 → 5`
- `buyimmersion_m0` `0 → 5`
- `move_x3_m2_m0` `0 → 3`
- `move_x1_m0_m1` `1 → 4`
- `lathe_x2_m2` `1 → 3`
- `buyimmersion_m1` `1 → 6`
- `grind_x2_m2` `1 → 4`
- `buyimmersion_m3` `2 → 7`
- `move_x1_m1_m3` `4 → 7`
- `move_x2_m2_m1` `4 → 7`
- `move_x3_m0_m1` `4 → 7`
- `move_x0_m2_m0` `4 → 7`
- `buyimmersion_m2` `5 → 10`
- `buyimmersion_m0` `5 → 10`
- `buyimmersion_m1` `6 → 11`
- `buyimmersion_m3` `7 → 12`
- `move_x2_m1_m0` `7 → 10`
- `place_x0_m0` `7 → 8`
- `move_x3_m1_m0` `7 → 10`
- `move_x1_m3_m0` `7 → 10`
- `lathe_x0_m0` `8 → 10`
- `grind_x0_m0` `8 → 11`
- `move_x2_m0_m3` `10 → 13`
- `move_x1_m3_m0` `10 → 13`
- `move_x0_m0_m2` `11 → 14`
- `buyimmersion_m0` `11 → 16`
- `move_x3_m0_m1` `11 → 14`
- `buyimmersion_m2` `12 → 17`
- `buyimmersion_m1` `12 → 17`
- `buyimmersion_m3` `12 → 17`
- `place_x2_m3` `13 → 14`
- `move_x1_m0_m3` `13 → 16`
- `move_x2_m3_m0` `14 → 17`
- `place_x0_m0` `14 → 15`
- `move_x3_m0_m3` `14 → 17`
- `grind_x0_m0` `15 → 18`
- `lathe_x0_m0` `15 → 17`
- `move_x1_m3_m0` `16 → 19`
- `buyimmersion_m2` `17 → 22`
- `move_x3_m3_m0` `17 → 20`
- `lathe_x0_m0` `17 → 19`
- `buyimmersion_m3` `17 → 22`
- `move_x2_m0_m2` `17 → 20`
- `buyimmersion_m0` `17 → 22`
- `buyimmersion_m1` `18 → 23`
- `grind_x0_m0` `18 → 21`
- `lathe_x0_m0` `19 → 21`
- `move_x1_m0_m1` `19 → 22`
- `place_x2_m2` `20 → 21`
- `move_x3_m0_m1` `20 → 23`
- `grind_x0_m0` `21 → 24`
- `grind_x2_m2` `21 → 24`
- `lathe_x0_m0` `21 → 23`
- `lathe_x2_m2` `21 → 23`
- `move_x1_m0_m2` `22 → 25`
- `buyimmersion_m3` `22 → 27`
- `buyimmersion_m2` `22 → 27`
- `buyimmersion_m0` `22 → 27`
- `move_x3_m1_m0` `23 → 26`
- `lathe_x0_m0` `23 → 25`
- `lathe_x2_m2` `23 → 25`
- `grind_x0_m0` `24 → 27`
- `grind_x2_m2` `24 → 27`
- `lathe_x0_m0` `25 → 27`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:place_x2_m2` |  |
| 0 | `state` | `- free m2` |
| 0 | `start:move_x0_m0_m2` |  |
| 0 | `state` | `- at x0 m0` |
| 0 | `start:buyimmersion_m2` |  |
| 0 | `start:buyimmersion_m0` |  |
| 0 | `start:move_x3_m2_m0` |  |
| 0 | `state` | `- at x3 m2` |
| 1 | `end:place_x2_m2` |  |
| 1 | `state` | `+ on x2 m2` |
| 1 | `start:move_x1_m0_m1` |  |
| 1 | `state` | `- at x1 m0` |
| 1 | `start:lathe_x2_m2` |  |
| 1 | `start:buyimmersion_m1` |  |
| 1 | `start:grind_x2_m2` |  |
| 2 | `start:buyimmersion_m3` |  |
| 3 | `end:move_x0_m0_m2` |  |
| 3 | `end:move_x3_m2_m0` |  |
| 3 | `end:lathe_x2_m2` |  |
| 3 | `state` | `outcome lathe_x2_m2:0, move_x0_m0_m2:0, move_x3_m2_m0:0; + at x0 m2, at x3 m0, shaped x2` |
| 4 | `end:move_x1_m0_m1` |  |
| 4 | `end:grind_x2_m2` |  |
| 4 | `state` | `outcome grind_x2_m2:0, move_x1_m0_m1:0; + at x1 m1, smooth x2` |
| 4 | `start:move_x1_m1_m3` |  |
| 4 | `state` | `- at x1 m1` |
| 4 | `start:move_x2_m2_m1` |  |
| 4 | `state` | `- at x2 m2` |
| 4 | `start:move_x3_m0_m1` |  |
| 4 | `state` | `- at x3 m0` |
| 4 | `start:move_x0_m2_m0` |  |
| 4 | `state` | `- at x0 m2` |
| 5 | `end:buyimmersion_m2` |  |
| 5 | `end:buyimmersion_m0` |  |
| 5 | `state` | `+ hasimmersion m0, hasimmersion m2` |
| 5 | `start:buyimmersion_m2` |  |
| 5 | `start:buyimmersion_m0` |  |
| 6 | `end:buyimmersion_m1` |  |
| 6 | `state` | `+ hasimmersion m1` |
| 6 | `start:buyimmersion_m1` |  |
| 7 | `end:buyimmersion_m3` |  |
| 7 | `end:move_x1_m1_m3` |  |
| 7 | `end:move_x2_m2_m1` |  |
| 7 | `end:move_x3_m0_m1` |  |
| 7 | `end:move_x0_m2_m0` |  |
| 7 | `state` | `outcome move_x0_m2_m0:0, move_x1_m1_m3:0, move_x2_m2_m1:0, move_x3_m0_m1:0; + at x0 m0, at x1 m3, at x2 m1, at x3 m1, free m2, hasimmersion m3; - on x2 m2` |
| 7 | `start:buyimmersion_m3` |  |
| 7 | `start:move_x2_m1_m0` |  |
| 7 | `state` | `- at x2 m1` |
| 7 | `start:place_x0_m0` |  |
| 7 | `state` | `- free m0` |
| 7 | `start:move_x3_m1_m0` |  |
| 7 | `state` | `- at x3 m1` |
| 7 | `start:move_x1_m3_m0` |  |
| 7 | `state` | `- at x1 m3` |
| 8 | `end:place_x0_m0` |  |
| 8 | `state` | `+ on x0 m0` |
| 8 | `start:lathe_x0_m0` |  |
| 8 | `start:grind_x0_m0` |  |
| 10 | `end:buyimmersion_m2` |  |
| 10 | `end:buyimmersion_m0` |  |
| 10 | `end:move_x2_m1_m0` |  |
| 10 | `end:move_x3_m1_m0` |  |
| 10 | `end:move_x1_m3_m0` |  |
| 10 | `end:lathe_x0_m0` |  |
| 10 | `state` | `outcome lathe_x0_m0:0, move_x1_m3_m0:1, move_x2_m1_m0:0, move_x3_m1_m0:0; + at x1 m3, at x2 m0, at x3 m0, shaped x0` |
| 10 | `start:move_x2_m0_m3` |  |
| 10 | `state` | `- at x2 m0` |
| 10 | `start:move_x1_m3_m0` |  |
| 10 | `state` | `- at x1 m3` |
| 11 | `end:buyimmersion_m1` |  |
| 11 | `end:grind_x0_m0` |  |
| 11 | `state` | `outcome grind_x0_m0:0; + smooth x0` |
| 11 | `start:move_x0_m0_m2` |  |
| 11 | `state` | `- at x0 m0` |
| 11 | `start:buyimmersion_m0` |  |
| 11 | `start:move_x3_m0_m1` |  |
| 11 | `state` | `- at x3 m0` |
| 12 | `end:buyimmersion_m3` |  |
| 12 | `start:buyimmersion_m2` |  |
| 12 | `start:buyimmersion_m1` |  |
| 12 | `start:buyimmersion_m3` |  |
| 13 | `end:move_x2_m0_m3` |  |
| 13 | `end:move_x1_m3_m0` |  |
| 13 | `state` | `outcome move_x1_m3_m0:0, move_x2_m0_m3:0; + at x1 m0, at x2 m3` |
| 13 | `start:place_x2_m3` |  |
| 13 | `state` | `- free m3` |
| 13 | `start:move_x1_m0_m3` |  |
| 13 | `state` | `- at x1 m0` |
| 14 | `end:move_x0_m0_m2` |  |
| 14 | `end:move_x3_m0_m1` |  |
| 14 | `end:place_x2_m3` |  |
| 14 | `state` | `outcome move_x0_m0_m2:1, move_x3_m0_m1:1; + at x0 m0, at x3 m0, free m0, on x2 m3; - on x0 m0` |
| 14 | `start:move_x2_m3_m0` |  |
| 14 | `state` | `- at x2 m3` |
| 14 | `start:place_x0_m0` |  |
| 14 | `state` | `- free m0` |
| 14 | `start:move_x3_m0_m3` |  |
| 14 | `state` | `- at x3 m0` |
| 15 | `end:place_x0_m0` |  |
| 15 | `state` | `+ on x0 m0` |
| 15 | `start:grind_x0_m0` |  |
| 15 | `start:lathe_x0_m0` |  |
| 16 | `end:buyimmersion_m0` |  |
| 16 | `end:move_x1_m0_m3` |  |
| 16 | `state` | `outcome move_x1_m0_m3:0; + at x1 m3` |
| 16 | `start:move_x1_m3_m0` |  |
| 16 | `state` | `- at x1 m3` |
| 17 | `end:buyimmersion_m2` |  |
| 17 | `end:buyimmersion_m1` |  |
| 17 | `end:buyimmersion_m3` |  |
| 17 | `end:move_x2_m3_m0` |  |
| 17 | `end:move_x3_m0_m3` |  |
| 17 | `end:lathe_x0_m0` |  |
| 17 | `state` | `outcome lathe_x0_m0:1, move_x2_m3_m0:0, move_x3_m0_m3:0; + at x2 m0, at x3 m3, free m3; - on x2 m3, smooth x0` |
| 17 | `start:buyimmersion_m2` |  |
| 17 | `start:move_x3_m3_m0` |  |
| 17 | `state` | `- at x3 m3` |
| 17 | `start:lathe_x0_m0` |  |
| 17 | `start:buyimmersion_m3` |  |
| 17 | `start:move_x2_m0_m2` |  |
| 17 | `state` | `- at x2 m0` |
| 17 | `start:buyimmersion_m0` |  |
| 18 | `end:grind_x0_m0` |  |
| 18 | `state` | `outcome grind_x0_m0:0; + smooth x0` |
| 18 | `start:buyimmersion_m1` |  |
| 18 | `start:grind_x0_m0` |  |
| 19 | `end:move_x1_m3_m0` |  |
| 19 | `end:lathe_x0_m0` |  |
| 19 | `state` | `outcome lathe_x0_m0:0, move_x1_m3_m0:0; + at x1 m0; - smooth x0` |
| 19 | `start:lathe_x0_m0` |  |
| 19 | `start:move_x1_m0_m1` |  |
| 19 | `state` | `- at x1 m0` |
| 20 | `end:move_x3_m3_m0` |  |
| 20 | `end:move_x2_m0_m2` |  |
| 20 | `state` | `outcome move_x2_m0_m2:0, move_x3_m3_m0:0; + at x2 m2, at x3 m0` |
| 20 | `start:place_x2_m2` |  |
| 20 | `state` | `- free m2` |
| 20 | `start:move_x3_m0_m1` |  |
| 20 | `state` | `- at x3 m0` |
| 21 | `end:grind_x0_m0` |  |
| 21 | `end:lathe_x0_m0` |  |
| 21 | `end:place_x2_m2` |  |
| 21 | `state` | `outcome grind_x0_m0:0, lathe_x0_m0:1; + on x2 m2` |
| 21 | `start:grind_x0_m0` |  |
| 21 | `start:grind_x2_m2` |  |
| 21 | `start:lathe_x0_m0` |  |
| 21 | `start:lathe_x2_m2` |  |
| 22 | `end:buyimmersion_m2` |  |
| 22 | `end:buyimmersion_m3` |  |
| 22 | `end:buyimmersion_m0` |  |
| 22 | `end:move_x1_m0_m1` |  |
| 22 | `state` | `outcome move_x1_m0_m1:1; + at x1 m0` |
| 22 | `start:move_x1_m0_m2` |  |
| 22 | `state` | `- at x1 m0` |
| 22 | `start:buyimmersion_m3` |  |
| 22 | `start:buyimmersion_m2` |  |
| 22 | `start:buyimmersion_m0` |  |
| 23 | `end:buyimmersion_m1` |  |
| 23 | `end:move_x3_m0_m1` |  |
| 23 | `end:lathe_x0_m0` |  |
| 23 | `end:lathe_x2_m2` |  |
| 23 | `state` | `outcome lathe_x0_m0:0, lathe_x2_m2:0, move_x3_m0_m1:0; + at x3 m1; - smooth x2` |
| 23 | `start:move_x3_m1_m0` |  |
| 23 | `state` | `- at x3 m1` |
| 23 | `start:lathe_x0_m0` |  |
| 23 | `start:lathe_x2_m2` |  |
| 24 | `end:grind_x0_m0` |  |
| 24 | `end:grind_x2_m2` |  |
| 24 | `state` | `outcome grind_x0_m0:0, grind_x2_m2:0; + smooth x0, smooth x2` |
| 24 | `start:grind_x0_m0` |  |
| 24 | `start:grind_x2_m2` |  |
| 25 | `end:move_x1_m0_m2` |  |
| 25 | `end:lathe_x0_m0` |  |
| 25 | `end:lathe_x2_m2` |  |
| 25 | `state` | `outcome lathe_x0_m0:0, lathe_x2_m2:0, move_x1_m0_m2:0; + at x1 m2; - smooth x0, smooth x2` |
| 25 | `start:lathe_x0_m0` |  |
| 26 | `end:move_x3_m1_m0` |  |
| 26 | `state` | `outcome move_x3_m1_m0:0; + at x3 m0` |
| 27 | `end:buyimmersion_m3` |  |
| 27 | `end:buyimmersion_m2` |  |
| 27 | `end:buyimmersion_m0` |  |
| 27 | `end:grind_x0_m0` |  |
| 27 | `end:grind_x2_m2` |  |
| 27 | `end:lathe_x0_m0` |  |
| 27 | `state` | `outcome grind_x0_m0:0, grind_x2_m2:0, lathe_x0_m0:0; + smooth x2` |

원자료: [run.json](../../code/results/benchmark_20261027_all/09_machine_shop_4/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/09_machine_shop_4/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/09_machine_shop_4/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 27 · wall 0.27초</summary>

종료 이유: `goal_deadline:smooth x2`.

최종 미달성 목표: `painted x1`, `painted x3`, `polished x1`, `polished x3`, `shaped x0`, `shaped x2`, `smooth x0`, `smooth x2`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 27 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/09_machine_shop_4/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/09_machine_shop_4/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/09_machine_shop_4/rae_upom/accepted.jsonl).

</details>

### Simple

서로 다른 완료 목표들을 가진 작업들을 마감 안에 끝낸다. 여러 행동을 겹쳐 실행하는지를 보기 쉽다.

#### Simple-10 — `10_simple_10`

입력: [problem.pddl](../../code/data/paper/10_simple_10/problem.pddl) · 마감 15 · 목표: `got obj-0`, `got obj-1`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 4 · wall 2.57초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_9` `0 → 4`
- `action_0` `0 → 4`
- `action_7` `0 → 4`
- `action_6` `0 → 4`
- `action_8` `0 → 4`
- `action_5` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_4` `0 → 4`
- `action_3` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_9` |  |
| 0 | `start_action_0` |  |
| 0 | `start_action_7` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_3` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_7` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/10_simple_10/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/10_simple_10/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/10_simple_10/changmin/native/20261027_083257_10_simple_10_5b006990/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 2.47초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_9` `0 → 4`
- `action_8` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_0` `0 → 4`
- `action_5` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_4` `0 → 4`
- `action_3` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_9` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_7` |  |
| 0 | `start_action_0` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_3` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_7` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/10_simple_10/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/10_simple_10/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/10_simple_10/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 4 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_9` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_9` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/10_simple_10/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/10_simple_10/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/10_simple_10/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 4 · wall 1.08초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_5` `0 → 4`
- `action_1` `0 → 4`
- `action_8` `0 → 4`
- `action_2` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_0` `0 → 4`
- `action_9` `0 → 4`
- `action_3` `0 → 4`
- `action_4` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_5` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_0` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_4` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_4` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/10_simple_10/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/10_simple_10/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/10_simple_10/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got obj-9`.

최종 미달성 목표: `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `4 → 8`
- `action_2` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 4 | `end:action_0` |  |
| 4 | `state` | `+ got obj-0` |
| 4 | `start:action_1` |  |
| 8 | `end:action_1` |  |
| 8 | `state` | `+ got obj-1` |
| 8 | `start:action_2` |  |
| 12 | `end:action_2` |  |
| 12 | `state` | `+ got obj-2` |

원자료: [run.json](../../code/results/benchmark_20261027_all/10_simple_10/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/10_simple_10/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/10_simple_10/rae_upom/accepted.jsonl).

</details>

#### Simple-11 — `11_simple_11`

입력: [problem.pddl](../../code/data/paper/11_simple_11/problem.pddl) · 마감 15 · 목표: `got obj-0`, `got obj-1`, `got obj-10`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 4 · wall 2.80초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_7` `0 → 4`
- `action_9` `0 → 4`
- `action_10` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_3` `0 → 4`
- `action_6` `0 → 4`
- `action_8` `0 → 4`
- `action_0` `0 → 4`
- `action_2` `0 → 4`
- `action_1` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_7` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_0` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_1` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_10` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/11_simple_11/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/11_simple_11/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/11_simple_11/changmin/native/20261027_083303_11_simple_11_75082940/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 2.72초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_6` `0 → 4`
- `action_5` `0 → 4`
- `action_4` `0 → 4`
- `action_10` `0 → 4`
- `action_0` `0 → 4`
- `action_3` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_7` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_0` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_2` |  |
| 4 | `end_action_10` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_7` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/11_simple_11/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/11_simple_11/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/11_simple_11/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 4 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_10` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_10` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_10` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/11_simple_11/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/11_simple_11/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/11_simple_11/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 4 · wall 1.24초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_8` `0 → 4`
- `action_7` `0 → 4`
- `action_2` `0 → 4`
- `action_4` `0 → 4`
- `action_10` `0 → 4`
- `action_3` `0 → 4`
- `action_1` `0 → 4`
- `action_6` `0 → 4`
- `action_0` `0 → 4`
- `action_9` `0 → 4`
- `action_5` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_8` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_10` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_0` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_5` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_5` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/11_simple_11/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/11_simple_11/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/11_simple_11/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got obj-9`.

최종 미달성 목표: `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `4 → 8`
- `action_10` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 4 | `end:action_0` |  |
| 4 | `state` | `+ got obj-0` |
| 4 | `start:action_1` |  |
| 8 | `end:action_1` |  |
| 8 | `state` | `+ got obj-1` |
| 8 | `start:action_10` |  |
| 12 | `end:action_10` |  |
| 12 | `state` | `+ got obj-10` |

원자료: [run.json](../../code/results/benchmark_20261027_all/11_simple_11/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/11_simple_11/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/11_simple_11/rae_upom/accepted.jsonl).

</details>

#### Simple-12 — `12_simple_12`

입력: [problem.pddl](../../code/data/paper/12_simple_12/problem.pddl) · 마감 15 · 목표: `got obj-0`, `got obj-1`, `got obj-10`, `got obj-11`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 4 · wall 3.03초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_9` `0 → 4`
- `action_5` `0 → 4`
- `action_8` `0 → 4`
- `action_4` `0 → 4`
- `action_3` `0 → 4`
- `action_10` `0 → 4`
- `action_11` `0 → 4`
- `action_2` `0 → 4`
- `action_0` `0 → 4`
- `action_1` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_6` |  |
| 0 | `start_action_7` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_11` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_0` |  |
| 0 | `start_action_1` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_11` |  |
| 4 | `end_action_10` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_9` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/12_simple_12/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/12_simple_12/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/12_simple_12/changmin/native/20261027_083310_12_simple_12_bf0c301f/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 2.89초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_9` `0 → 4`
- `action_5` `0 → 4`
- `action_11` `0 → 4`
- `action_4` `0 → 4`
- `action_8` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_10` `0 → 4`
- `action_0` `0 → 4`
- `action_1` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_6` |  |
| 0 | `start_action_7` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_11` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_0` |  |
| 0 | `start_action_1` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_11` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_10` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/12_simple_12/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/12_simple_12/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/12_simple_12/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 4 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_10` `0 → 4`
- `action_11` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_10` |  |
| 0 | `start:action_11` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_11` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-11, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/12_simple_12/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/12_simple_12/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/12_simple_12/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 4 · wall 1.32초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_3` `0 → 4`
- `action_10` `0 → 4`
- `action_1` `0 → 4`
- `action_5` `0 → 4`
- `action_11` `0 → 4`
- `action_4` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_2` `0 → 4`
- `action_7` `0 → 4`
- `action_6` `0 → 4`
- `action_0` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_3` |  |
| 0 | `start:action_10` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_11` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_0` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_11` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_0` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-11, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/12_simple_12/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/12_simple_12/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/12_simple_12/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got obj-9`.

최종 미달성 목표: `got obj-11`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `4 → 8`
- `action_10` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 4 | `end:action_0` |  |
| 4 | `state` | `+ got obj-0` |
| 4 | `start:action_1` |  |
| 8 | `end:action_1` |  |
| 8 | `state` | `+ got obj-1` |
| 8 | `start:action_10` |  |
| 12 | `end:action_10` |  |
| 12 | `state` | `+ got obj-10` |

원자료: [run.json](../../code/results/benchmark_20261027_all/12_simple_12/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/12_simple_12/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/12_simple_12/rae_upom/accepted.jsonl).

</details>

#### Simple-13 — `13_simple_13`

입력: [problem.pddl](../../code/data/paper/13_simple_13/problem.pddl) · 마감 15 · 목표: `got obj-0`, `got obj-1`, `got obj-10`, `got obj-11`, `got obj-12`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 4 · wall 3.28초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_5` `0 → 4`
- `action_11` `0 → 4`
- `action_9` `0 → 4`
- `action_4` `0 → 4`
- `action_3` `0 → 4`
- `action_6` `0 → 4`
- `action_12` `0 → 4`
- `action_10` `0 → 4`
- `action_2` `0 → 4`
- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_1` `0 → 4`
- `action_0` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_5` |  |
| 0 | `start_action_11` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_12` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_7` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_0` |  |
| 4 | `end_action_12` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_11` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_10` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/13_simple_13/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/13_simple_13/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/13_simple_13/changmin/native/20261027_083318_13_simple_13_19543e99/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 3.10초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_12` `0 → 4`
- `action_11` `0 → 4`
- `action_8` `0 → 4`
- `action_4` `0 → 4`
- `action_3` `0 → 4`
- `action_5` `0 → 4`
- `action_10` `0 → 4`
- `action_2` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_9` `0 → 4`
- `action_1` `0 → 4`
- `action_0` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_12` |  |
| 0 | `start_action_11` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_7` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_0` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_10` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_11` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_12` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/13_simple_13/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/13_simple_13/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/13_simple_13/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 4 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_10` `0 → 4`
- `action_11` `0 → 4`
- `action_12` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_10` |  |
| 0 | `start:action_11` |  |
| 0 | `start:action_12` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_11` |  |
| 4 | `end:action_12` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-11, got obj-12, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/13_simple_13/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/13_simple_13/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/13_simple_13/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 4 · wall 1.42초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_10` `0 → 4`
- `action_8` `0 → 4`
- `action_11` `0 → 4`
- `action_5` `0 → 4`
- `action_1` `0 → 4`
- `action_3` `0 → 4`
- `action_9` `0 → 4`
- `action_6` `0 → 4`
- `action_2` `0 → 4`
- `action_12` `0 → 4`
- `action_4` `0 → 4`
- `action_0` `0 → 4`
- `action_7` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_10` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_11` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_12` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_0` |  |
| 0 | `start:action_7` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_11` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_12` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_7` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-11, got obj-12, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/13_simple_13/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/13_simple_13/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/13_simple_13/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got obj-9`.

최종 미달성 목표: `got obj-11`, `got obj-12`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `4 → 8`
- `action_10` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 4 | `end:action_0` |  |
| 4 | `state` | `+ got obj-0` |
| 4 | `start:action_1` |  |
| 8 | `end:action_1` |  |
| 8 | `state` | `+ got obj-1` |
| 8 | `start:action_10` |  |
| 12 | `end:action_10` |  |
| 12 | `state` | `+ got obj-10` |

원자료: [run.json](../../code/results/benchmark_20261027_all/13_simple_13/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/13_simple_13/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/13_simple_13/rae_upom/accepted.jsonl).

</details>

#### Simple-15 — `14_simple_15`

입력: [problem.pddl](../../code/data/paper/14_simple_15/problem.pddl) · 마감 15 · 목표: `got obj-0`, `got obj-1`, `got obj-10`, `got obj-11`, `got obj-12`, `got obj-13`, `got obj-14`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 4 · wall 3.79초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_7` `0 → 4`
- `action_3` `0 → 4`
- `action_6` `0 → 4`
- `action_11` `0 → 4`
- `action_2` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_1` `0 → 4`
- `action_10` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_12` `0 → 4`
- `action_13` `0 → 4`
- `action_14` `0 → 4`
- `action_0` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_7` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_11` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_12` |  |
| 0 | `start_action_13` |  |
| 0 | `start_action_14` |  |
| 0 | `start_action_0` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_12` |  |
| 4 | `end_action_10` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_11` |  |
| 4 | `end_action_14` |  |
| 4 | `end_action_13` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_9` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/14_simple_15/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/14_simple_15/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/14_simple_15/changmin/native/20261027_083326_14_simple_15_2260fef1/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 3.58초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_7` `0 → 4`
- `action_5` `0 → 4`
- `action_9` `0 → 4`
- `action_12` `0 → 4`
- `action_13` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_1` `0 → 4`
- `action_10` `0 → 4`
- `action_4` `0 → 4`
- `action_6` `0 → 4`
- `action_8` `0 → 4`
- `action_11` `0 → 4`
- `action_14` `0 → 4`
- `action_0` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_action_7` |  |
| 0 | `start_action_5` |  |
| 0 | `start_action_9` |  |
| 0 | `start_action_12` |  |
| 0 | `start_action_13` |  |
| 0 | `start_action_2` |  |
| 0 | `start_action_3` |  |
| 0 | `start_action_1` |  |
| 0 | `start_action_10` |  |
| 0 | `start_action_4` |  |
| 0 | `start_action_6` |  |
| 0 | `start_action_8` |  |
| 0 | `start_action_11` |  |
| 0 | `start_action_14` |  |
| 0 | `start_action_0` |  |
| 4 | `end_action_4` |  |
| 4 | `end_action_8` |  |
| 4 | `end_action_12` |  |
| 4 | `end_action_2` |  |
| 4 | `end_action_9` |  |
| 4 | `end_action_1` |  |
| 4 | `end_action_13` |  |
| 4 | `end_action_14` |  |
| 4 | `end_action_11` |  |
| 4 | `end_action_7` |  |
| 4 | `end_action_6` |  |
| 4 | `end_action_0` |  |
| 4 | `end_action_3` |  |
| 4 | `end_action_5` |  |
| 4 | `end_action_10` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/14_simple_15/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/14_simple_15/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/14_simple_15/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 4 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `0 → 4`
- `action_2` `0 → 4`
- `action_3` `0 → 4`
- `action_4` `0 → 4`
- `action_5` `0 → 4`
- `action_6` `0 → 4`
- `action_7` `0 → 4`
- `action_8` `0 → 4`
- `action_9` `0 → 4`
- `action_10` `0 → 4`
- `action_11` `0 → 4`
- `action_12` `0 → 4`
- `action_13` `0 → 4`
- `action_14` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_3` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_5` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_10` |  |
| 0 | `start:action_11` |  |
| 0 | `start:action_12` |  |
| 0 | `start:action_13` |  |
| 0 | `start:action_14` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_3` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_11` |  |
| 4 | `end:action_12` |  |
| 4 | `end:action_13` |  |
| 4 | `end:action_14` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-11, got obj-12, got obj-13, got obj-14, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/14_simple_15/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/14_simple_15/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/14_simple_15/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 4 · wall 1.67초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `action_5` `0 → 4`
- `action_10` `0 → 4`
- `action_11` `0 → 4`
- `action_14` `0 → 4`
- `action_13` `0 → 4`
- `action_2` `0 → 4`
- `action_6` `0 → 4`
- `action_12` `0 → 4`
- `action_9` `0 → 4`
- `action_4` `0 → 4`
- `action_0` `0 → 4`
- `action_7` `0 → 4`
- `action_1` `0 → 4`
- `action_8` `0 → 4`
- `action_3` `0 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_5` |  |
| 0 | `start:action_10` |  |
| 0 | `start:action_11` |  |
| 0 | `start:action_14` |  |
| 0 | `start:action_13` |  |
| 0 | `start:action_2` |  |
| 0 | `start:action_6` |  |
| 0 | `start:action_12` |  |
| 0 | `start:action_9` |  |
| 0 | `start:action_4` |  |
| 0 | `start:action_0` |  |
| 0 | `start:action_7` |  |
| 0 | `start:action_1` |  |
| 0 | `start:action_8` |  |
| 0 | `start:action_3` |  |
| 4 | `end:action_5` |  |
| 4 | `end:action_10` |  |
| 4 | `end:action_11` |  |
| 4 | `end:action_14` |  |
| 4 | `end:action_13` |  |
| 4 | `end:action_2` |  |
| 4 | `end:action_6` |  |
| 4 | `end:action_12` |  |
| 4 | `end:action_9` |  |
| 4 | `end:action_4` |  |
| 4 | `end:action_0` |  |
| 4 | `end:action_7` |  |
| 4 | `end:action_1` |  |
| 4 | `end:action_8` |  |
| 4 | `end:action_3` |  |
| 4 | `state` | `+ got obj-0, got obj-1, got obj-10, got obj-11, got obj-12, got obj-13, got obj-14, got obj-2, got obj-3, got obj-4, got obj-5, got obj-6, got obj-7, got obj-8, got obj-9` |

원자료: [run.json](../../code/results/benchmark_20261027_all/14_simple_15/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/14_simple_15/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/14_simple_15/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got obj-9`.

최종 미달성 목표: `got obj-11`, `got obj-12`, `got obj-13`, `got obj-14`, `got obj-2`, `got obj-3`, `got obj-4`, `got obj-5`, `got obj-6`, `got obj-7`, `got obj-8`, `got obj-9`.

행동 구간(시작을 선택한 순서):

- `action_0` `0 → 4`
- `action_1` `4 → 8`
- `action_10` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:action_0` |  |
| 4 | `end:action_0` |  |
| 4 | `state` | `+ got obj-0` |
| 4 | `start:action_1` |  |
| 8 | `end:action_1` |  |
| 8 | `state` | `+ got obj-1` |
| 8 | `start:action_10` |  |
| 12 | `end:action_10` |  |
| 12 | `state` | `+ got obj-10` |

원자료: [run.json](../../code/results/benchmark_20261027_all/14_simple_15/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/14_simple_15/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/14_simple_15/rae_upom/accepted.jsonl).

</details>

### Conc

여러 목표 작업을 제한 시간에 맞게 겹쳐 수행한다. 이 입력의 마감은 공개 코드 기준 15초다.

#### Conc — `15_conc`

입력: [problem.pddl](../../code/data/paper/15_conc/problem.pddl) · 마감 15 · 목표: `got a`, `got b`, `got c`, `got d`, `got e`, `got f`, `got g`, `got h`, `got i`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 15 · wall 3.73초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `one1` `0 → 1`
- `two1` `0 → 2`
- `nine` `0 → 9`
- `one2` `1 → 2`
- `four1` `1 → 5`
- `one3` `4 → 5`
- `two2` `7 → 9`
- `one4` `8 → 9`
- `one5` `9 → 10`
- `one1` `10 → 11`
- `two1` `10 → 12`
- `four1` `10 → 14`
- `one2` `11 → 12`
- `one3` `13 → 14`
- `two2` `13 → 15`
- `one4` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_one1` |  |
| 0 | `start_two1` |  |
| 0 | `start_nine` |  |
| 1 | `end_one1` |  |
| 1 | `start_one2` |  |
| 1 | `start_four1` |  |
| 2 | `end_two1` |  |
| 2 | `end_one2` |  |
| 4 | `start_one3` |  |
| 5 | `end_one3` |  |
| 5 | `end_four1` |  |
| 7 | `start_two2` |  |
| 8 | `start_one4` |  |
| 9 | `end_one4` |  |
| 9 | `end_two2` |  |
| 9 | `start_one5` |  |
| 9 | `end_nine` |  |
| 10 | `end_one5` |  |
| 10 | `start_one1` |  |
| 10 | `start_two1` |  |
| 10 | `start_four1` |  |
| 11 | `end_one1` |  |
| 11 | `start_one2` |  |
| 12 | `end_two1` |  |
| 12 | `end_one2` |  |
| 13 | `start_one3` |  |
| 13 | `start_two2` |  |
| 14 | `end_one3` |  |
| 14 | `start_one4` |  |
| 14 | `end_four1` |  |
| 15 | `end_two2` |  |
| 15 | `end_one4` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/15_conc/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/15_conc/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/15_conc/changmin/native/20261027_083335_15_conc_558ec714/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 15 · wall 3.69초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `one1` `0 → 1`
- `two1` `0 → 2`
- `nine` `0 → 9`
- `one2` `1 → 2`
- `four1` `1 → 5`
- `one3` `4 → 5`
- `two2` `7 → 9`
- `one4` `8 → 9`
- `one5` `9 → 10`
- `one1` `10 → 11`
- `two1` `10 → 12`
- `four1` `10 → 14`
- `one2` `11 → 12`
- `one3` `13 → 14`
- `two2` `13 → 15`
- `one4` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_one1` |  |
| 0 | `start_two1` |  |
| 0 | `start_nine` |  |
| 1 | `end_one1` |  |
| 1 | `start_one2` |  |
| 1 | `start_four1` |  |
| 2 | `end_two1` |  |
| 2 | `end_one2` |  |
| 4 | `start_one3` |  |
| 5 | `end_one3` |  |
| 5 | `end_four1` |  |
| 7 | `start_two2` |  |
| 8 | `start_one4` |  |
| 9 | `end_two2` |  |
| 9 | `end_one4` |  |
| 9 | `end_nine` |  |
| 9 | `start_one5` |  |
| 10 | `end_one5` |  |
| 10 | `start_one1` |  |
| 10 | `start_two1` |  |
| 10 | `start_four1` |  |
| 11 | `end_one1` |  |
| 11 | `start_one2` |  |
| 12 | `end_two1` |  |
| 12 | `end_one2` |  |
| 13 | `start_one3` |  |
| 13 | `start_two2` |  |
| 14 | `end_one3` |  |
| 14 | `start_one4` |  |
| 14 | `end_four1` |  |
| 15 | `end_two2` |  |
| 15 | `end_one4` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/15_conc/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/15_conc/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/15_conc/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 12 · wall 0.32초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `nine` `0 → 9`
- `four1` `0 → 4`
- `two1` `0 → 2`
- `one1` `0 → 1`
- `one2` `1 → 2`
- `two2` `2 → 4`
- `one3` `2 → 3`
- `one4` `4 → 5`
- `one5` `5 → 6`
- `four1` `5 → 9`
- `two1` `5 → 7`
- `two2` `5 → 7`
- `one1` `7 → 8`
- `one2` `9 → 10`
- `one3` `10 → 11`
- `one4` `11 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:nine` |  |
| 0 | `start:four1` |  |
| 0 | `start:two1` |  |
| 0 | `start:one1` |  |
| 1 | `end:one1` |  |
| 1 | `state` | `+ got d` |
| 1 | `start:one2` |  |
| 2 | `end:two1` |  |
| 2 | `end:one2` |  |
| 2 | `state` | `+ got c, got e` |
| 2 | `start:two2` |  |
| 2 | `start:one3` |  |
| 3 | `end:one3` |  |
| 3 | `state` | `+ got g` |
| 4 | `end:four1` |  |
| 4 | `end:two2` |  |
| 4 | `state` | `+ got b, got f` |
| 4 | `start:one4` |  |
| 5 | `end:one4` |  |
| 5 | `state` | `+ got h` |
| 5 | `start:one5` |  |
| 5 | `start:four1` |  |
| 5 | `start:two1` |  |
| 5 | `start:two2` |  |
| 6 | `end:one5` |  |
| 6 | `state` | `+ got i; - got b, got c, got d, got e, got f, got g, got h` |
| 7 | `end:two1` |  |
| 7 | `end:two2` |  |
| 7 | `state` | `+ got c, got f` |
| 7 | `start:one1` |  |
| 8 | `end:one1` |  |
| 8 | `state` | `+ got d` |
| 9 | `end:nine` |  |
| 9 | `end:four1` |  |
| 9 | `state` | `+ got a, got b` |
| 9 | `start:one2` |  |
| 10 | `end:one2` |  |
| 10 | `state` | `+ got e` |
| 10 | `start:one3` |  |
| 11 | `end:one3` |  |
| 11 | `state` | `+ got g` |
| 11 | `start:one4` |  |
| 12 | `end:one4` |  |
| 12 | `state` | `+ got h` |

원자료: [run.json](../../code/results/benchmark_20261027_all/15_conc/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/15_conc/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/15_conc/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 14 · wall 3.72초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `one1` `0 → 1`
- `nine` `0 → 9`
- `one1` `2 → 3`
- `four1` `2 → 6`
- `one1` `3 → 4`
- `one2` `4 → 5`
- `one2` `5 → 6`
- `one1` `5 → 6`
- `two1` `5 → 7`
- `four1` `6 → 10`
- `one1` `6 → 7`
- `one2` `6 → 7`
- `one3` `7 → 8`
- `two2` `7 → 9`
- `one2` `7 → 8`
- `one1` `7 → 8`
- `two1` `7 → 9`
- `one4` `8 → 9`
- `two1` `9 → 11`
- `one5` `9 → 10`
- `four1` `10 → 14`
- `one1` `10 → 11`
- `one2` `11 → 12`
- `one1` `11 → 12`
- `one3` `12 → 13`
- `two2` `12 → 14`
- `one2` `12 → 13`
- `two1` `12 → 14`
- `one4` `13 → 14`
- `one1` `13 → 14`
- `one3` `13 → 14`
- `one2` `13 → 14`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:one1` |  |
| 0 | `start:nine` |  |
| 1 | `end:one1` |  |
| 1 | `state` | `+ got d` |
| 2 | `start:one1` |  |
| 2 | `start:four1` |  |
| 3 | `end:one1` |  |
| 3 | `start:one1` |  |
| 4 | `end:one1` |  |
| 4 | `start:one2` |  |
| 5 | `end:one2` |  |
| 5 | `state` | `+ got e` |
| 5 | `start:one2` |  |
| 5 | `start:one1` |  |
| 5 | `start:two1` |  |
| 6 | `end:four1` |  |
| 6 | `end:one2` |  |
| 6 | `end:one1` |  |
| 6 | `state` | `+ got b` |
| 6 | `start:four1` |  |
| 6 | `start:one1` |  |
| 6 | `start:one2` |  |
| 7 | `end:two1` |  |
| 7 | `end:one1` |  |
| 7 | `end:one2` |  |
| 7 | `state` | `+ got c` |
| 7 | `start:one3` |  |
| 7 | `start:two2` |  |
| 7 | `start:one2` |  |
| 7 | `start:one1` |  |
| 7 | `start:two1` |  |
| 8 | `end:one3` |  |
| 8 | `end:one2` |  |
| 8 | `end:one1` |  |
| 8 | `state` | `+ got g` |
| 8 | `start:one4` |  |
| 9 | `end:nine` |  |
| 9 | `end:two2` |  |
| 9 | `end:two1` |  |
| 9 | `end:one4` |  |
| 9 | `state` | `+ got a, got f, got h` |
| 9 | `start:two1` |  |
| 9 | `start:one5` |  |
| 10 | `end:four1` |  |
| 10 | `end:one5` |  |
| 10 | `state` | `+ got i; - got b, got c, got d, got e, got f, got g, got h` |
| 10 | `start:four1` |  |
| 10 | `start:one1` |  |
| 11 | `end:two1` |  |
| 11 | `end:one1` |  |
| 11 | `state` | `+ got c, got d` |
| 11 | `start:one2` |  |
| 11 | `start:one1` |  |
| 12 | `end:one2` |  |
| 12 | `end:one1` |  |
| 12 | `state` | `+ got e` |
| 12 | `start:one3` |  |
| 12 | `start:two2` |  |
| 12 | `start:one2` |  |
| 12 | `start:two1` |  |
| 13 | `end:one3` |  |
| 13 | `end:one2` |  |
| 13 | `state` | `+ got g` |
| 13 | `start:one4` |  |
| 13 | `start:one1` |  |
| 13 | `start:one3` |  |
| 13 | `start:one2` |  |
| 14 | `end:four1` |  |
| 14 | `end:two2` |  |
| 14 | `end:two1` |  |
| 14 | `end:one4` |  |
| 14 | `end:one1` |  |
| 14 | `end:one3` |  |
| 14 | `end:one2` |  |
| 14 | `state` | `+ got b, got f, got h` |

원자료: [run.json](../../code/results/benchmark_20261027_all/15_conc/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/15_conc/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/15_conc/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got i`.

최종 미달성 목표: `got d`, `got e`, `got f`, `got g`, `got h`, `got i`.

행동 구간(시작을 선택한 순서):

- `nine` `0 → 9`
- `four1` `9 → 13`
- `two1` `13 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:nine` |  |
| 9 | `end:nine` |  |
| 9 | `state` | `+ got a` |
| 9 | `start:four1` |  |
| 13 | `end:four1` |  |
| 13 | `state` | `+ got b` |
| 13 | `start:two1` |  |
| 15 | `end:two1` |  |
| 15 | `state` | `+ got c` |

원자료: [run.json](../../code/results/benchmark_20261027_all/15_conc/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/15_conc/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/15_conc/rae_upom/accepted.jsonl).

</details>

### Prob Conc

고정 duration 작업의 확률적 완료 효과를 관측하면서 필수 목표를 달성한다. 목표와 무관한 행동도 들어 있다.

#### Prob Conc+7 — `16_prob_conc_7`

입력: [problem.pddl](../../code/data/paper/16_prob_conc_7/problem.pddl) · 마감 15 · 목표: `got a`, `got b`, `got c`, `got d`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 13 · wall 2.52초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage2` `0 → 1`
- `eight` `0 → 8`
- `garbage3` `0 → 1`
- `garbage0` `0 → 1`
- `two` `0 → 2`
- `garbage5` `0 → 1`
- `four` `1 → 5`
- `one` `1 → 2`
- `four` `5 → 9`
- `four` `9 → 13`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage2` |  |
| 0 | `start_eight` |  |
| 0 | `start_garbage3` |  |
| 0 | `start_garbage0` |  |
| 0 | `start_two` |  |
| 0 | `start_garbage5` |  |
| 1 | `end_garbage5` |  |
| 1 | `end_garbage3` |  |
| 1 | `start_four` |  |
| 1 | `end_garbage2` |  |
| 1 | `start_one` |  |
| 1 | `end_garbage0` |  |
| 2 | `end_two` |  |
| 2 | `end_one` |  |
| 5 | `end_four` |  |
| 5 | `start_four` |  |
| 8 | `end_eight` |  |
| 9 | `end_four` |  |
| 9 | `start_four` |  |
| 13 | `end_four` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/16_prob_conc_7/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/16_prob_conc_7/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/16_prob_conc_7/changmin/native/20261027_083347_16_prob_conc_7_45b154a8/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 8 · wall 2.03초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage2` `0 → 1`
- `eight` `0 → 8`
- `four` `0 → 4`
- `garbage5` `0 → 1`
- `two` `0 → 2`
- `garbage0` `0 → 1`
- `garbage1` `0 → 1`
- `one` `1 → 2`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage2` |  |
| 0 | `start_eight` |  |
| 0 | `start_four` |  |
| 0 | `start_garbage5` |  |
| 0 | `start_two` |  |
| 0 | `start_garbage0` |  |
| 0 | `start_garbage1` |  |
| 1 | `end_garbage0` |  |
| 1 | `end_garbage2` |  |
| 1 | `start_one` |  |
| 1 | `end_garbage1` |  |
| 1 | `end_garbage5` |  |
| 2 | `end_two` |  |
| 2 | `end_one` |  |
| 4 | `end_four` |  |
| 8 | `end_eight` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/16_prob_conc_7/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/16_prob_conc_7/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/16_prob_conc_7/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 15 · wall 0.22초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `0 → 4`
- `two` `0 → 2`
- `one` `0 → 1`
- `four` `8 → 12`
- `two` `12 → 14`
- `one` `13 → 14`
- `one` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 0 | `start:four` |  |
| 0 | `start:two` |  |
| 0 | `start:one` |  |
| 1 | `end:one` |  |
| 1 | `state` | `outcome one:1` |
| 2 | `end:two` |  |
| 2 | `state` | `outcome two:1` |
| 4 | `end:four` |  |
| 4 | `state` | `outcome four:0; + got b` |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:0` |
| 12 | `start:two` |  |
| 13 | `start:one` |  |
| 14 | `end:two` |  |
| 14 | `end:one` |  |
| 14 | `state` | `outcome one:1, two:0; + got c` |
| 14 | `start:one` |  |
| 15 | `end:one` |  |
| 15 | `state` | `outcome one:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/16_prob_conc_7/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/16_prob_conc_7/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/16_prob_conc_7/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 15 · wall 5.67초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage5` `0 → 1`
- `garbage4` `0 → 1`
- `garbage6` `0 → 1`
- `one` `0 → 1`
- `garbage3` `0 → 1`
- `eight` `0 → 8`
- `garbage2` `1 → 2`
- `four` `1 → 5`
- `two` `1 → 3`
- `garbage1` `1 → 2`
- `garbage5` `2 → 3`
- `garbage1` `2 → 3`
- `garbage1` `4 → 5`
- `garbage2` `5 → 6`
- `garbage1` `5 → 6`
- `garbage3` `5 → 6`
- `two` `5 → 7`
- `four` `6 → 10`
- `one` `7 → 8`
- `garbage6` `7 → 8`
- `garbage3` `7 → 8`
- `one` `8 → 9`
- `one` `9 → 10`
- `two` `9 → 11`
- `one` `10 → 11`
- `garbage0` `10 → 11`
- `garbage1` `10 → 11`
- `four` `10 → 14`
- `garbage2` `10 → 11`
- `garbage5` `10 → 11`
- `one` `11 → 12`
- `garbage4` `11 → 12`
- `garbage6` `11 → 12`
- `one` `12 → 13`
- `garbage5` `12 → 13`
- `garbage1` `12 → 13`
- `garbage0` `12 → 13`
- `garbage2` `12 → 13`
- `garbage6` `12 → 13`
- `two` `12 → 14`
- `one` `13 → 14`
- `garbage1` `13 → 14`
- `garbage2` `14 → 15`
- `one` `14 → 15`
- `garbage1` `14 → 15`
- `garbage3` `14 → 15`
- `garbage0` `14 → 15`
- `garbage4` `14 → 15`
- `garbage6` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:garbage5` |  |
| 0 | `start:garbage4` |  |
| 0 | `start:garbage6` |  |
| 0 | `start:one` |  |
| 0 | `start:garbage3` |  |
| 0 | `start:eight` |  |
| 1 | `end:garbage5` |  |
| 1 | `end:garbage4` |  |
| 1 | `end:garbage6` |  |
| 1 | `end:one` |  |
| 1 | `end:garbage3` |  |
| 1 | `state` | `outcome one:1; + got e` |
| 1 | `start:garbage2` |  |
| 1 | `start:four` |  |
| 1 | `start:two` |  |
| 1 | `start:garbage1` |  |
| 2 | `end:garbage2` |  |
| 2 | `end:garbage1` |  |
| 2 | `start:garbage5` |  |
| 2 | `start:garbage1` |  |
| 3 | `end:two` |  |
| 3 | `end:garbage5` |  |
| 3 | `end:garbage1` |  |
| 3 | `state` | `outcome two:1` |
| 4 | `start:garbage1` |  |
| 5 | `end:four` |  |
| 5 | `end:garbage1` |  |
| 5 | `state` | `outcome four:0; + got b` |
| 5 | `start:garbage2` |  |
| 5 | `start:garbage1` |  |
| 5 | `start:garbage3` |  |
| 5 | `start:two` |  |
| 6 | `end:garbage2` |  |
| 6 | `end:garbage1` |  |
| 6 | `end:garbage3` |  |
| 6 | `start:four` |  |
| 7 | `end:two` |  |
| 7 | `state` | `outcome two:0; + got c` |
| 7 | `start:one` |  |
| 7 | `start:garbage6` |  |
| 7 | `start:garbage3` |  |
| 8 | `end:eight` |  |
| 8 | `end:one` |  |
| 8 | `end:garbage6` |  |
| 8 | `end:garbage3` |  |
| 8 | `state` | `outcome one:1; + got a` |
| 8 | `start:one` |  |
| 9 | `end:one` |  |
| 9 | `state` | `outcome one:1` |
| 9 | `start:one` |  |
| 9 | `start:two` |  |
| 10 | `end:four` |  |
| 10 | `end:one` |  |
| 10 | `state` | `outcome four:1, one:1` |
| 10 | `start:one` |  |
| 10 | `start:garbage0` |  |
| 10 | `start:garbage1` |  |
| 10 | `start:four` |  |
| 10 | `start:garbage2` |  |
| 10 | `start:garbage5` |  |
| 11 | `end:two` |  |
| 11 | `end:one` |  |
| 11 | `end:garbage0` |  |
| 11 | `end:garbage1` |  |
| 11 | `end:garbage2` |  |
| 11 | `end:garbage5` |  |
| 11 | `state` | `outcome one:1, two:1` |
| 11 | `start:one` |  |
| 11 | `start:garbage4` |  |
| 11 | `start:garbage6` |  |
| 12 | `end:one` |  |
| 12 | `end:garbage4` |  |
| 12 | `end:garbage6` |  |
| 12 | `state` | `outcome one:1` |
| 12 | `start:one` |  |
| 12 | `start:garbage5` |  |
| 12 | `start:garbage1` |  |
| 12 | `start:garbage0` |  |
| 12 | `start:garbage2` |  |
| 12 | `start:garbage6` |  |
| 12 | `start:two` |  |
| 13 | `end:one` |  |
| 13 | `end:garbage5` |  |
| 13 | `end:garbage1` |  |
| 13 | `end:garbage0` |  |
| 13 | `end:garbage2` |  |
| 13 | `end:garbage6` |  |
| 13 | `state` | `outcome one:1` |
| 13 | `start:one` |  |
| 13 | `start:garbage1` |  |
| 14 | `end:four` |  |
| 14 | `end:two` |  |
| 14 | `end:one` |  |
| 14 | `end:garbage1` |  |
| 14 | `state` | `outcome four:0, one:1, two:1` |
| 14 | `start:garbage2` |  |
| 14 | `start:one` |  |
| 14 | `start:garbage1` |  |
| 14 | `start:garbage3` |  |
| 14 | `start:garbage0` |  |
| 14 | `start:garbage4` |  |
| 14 | `start:garbage6` |  |
| 15 | `end:garbage2` |  |
| 15 | `end:one` |  |
| 15 | `end:garbage1` |  |
| 15 | `end:garbage3` |  |
| 15 | `end:garbage0` |  |
| 15 | `end:garbage4` |  |
| 15 | `end:garbage6` |  |
| 15 | `state` | `outcome one:0; + got d` |

원자료: [run.json](../../code/results/benchmark_20261027_all/16_prob_conc_7/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/16_prob_conc_7/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/16_prob_conc_7/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got b`, `got c`, `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/16_prob_conc_7/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/16_prob_conc_7/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/16_prob_conc_7/rae_upom/accepted.jsonl).

</details>

#### Prob Conc+8 — `17_prob_conc_8`

입력: [problem.pddl](../../code/data/paper/17_prob_conc_8/problem.pddl) · 마감 15 · 목표: `got a`, `got b`, `got c`, `got d`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 8 · wall 2.97초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage1` `0 → 1`
- `eight` `0 → 8`
- `garbage0` `0 → 1`
- `four` `0 → 4`
- `two` `0 → 2`
- `garbage3` `0 → 1`
- `one` `0 → 1`
- `garbage5` `0 → 1`
- `one` `1 → 2`
- `garbage6` `1 → 2`
- `garbage2` `1 → 2`
- `four` `4 → 8`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage1` |  |
| 0 | `start_eight` |  |
| 0 | `start_garbage0` |  |
| 0 | `start_four` |  |
| 0 | `start_two` |  |
| 0 | `start_garbage3` |  |
| 0 | `start_one` |  |
| 0 | `start_garbage5` |  |
| 1 | `end_one` |  |
| 1 | `start_one` |  |
| 1 | `start_garbage6` |  |
| 1 | `start_garbage2` |  |
| 1 | `end_garbage1` |  |
| 1 | `end_garbage5` |  |
| 1 | `end_garbage0` |  |
| 1 | `end_garbage3` |  |
| 2 | `end_garbage2` |  |
| 2 | `end_two` |  |
| 2 | `end_one` |  |
| 2 | `end_garbage6` |  |
| 4 | `end_four` |  |
| 4 | `start_four` |  |
| 8 | `end_eight` |  |
| 8 | `end_four` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/17_prob_conc_8/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/17_prob_conc_8/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/17_prob_conc_8/changmin/native/20261027_083358_17_prob_conc_8_5d7cef7f/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 11 · wall 3.07초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage1` `0 → 1`
- `eight` `0 → 8`
- `garbage7` `0 → 1`
- `two` `0 → 2`
- `four` `0 → 4`
- `garbage6` `0 → 1`
- `garbage4` `0 → 1`
- `garbage3` `0 → 1`
- `one` `1 → 2`
- `four` `4 → 8`
- `one` `8 → 9`
- `one` `9 → 10`
- `one` `10 → 11`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage1` |  |
| 0 | `start_eight` |  |
| 0 | `start_garbage7` |  |
| 0 | `start_two` |  |
| 0 | `start_four` |  |
| 0 | `start_garbage6` |  |
| 0 | `start_garbage4` |  |
| 0 | `start_garbage3` |  |
| 1 | `end_garbage4` |  |
| 1 | `end_garbage3` |  |
| 1 | `end_garbage6` |  |
| 1 | `start_one` |  |
| 1 | `end_garbage7` |  |
| 1 | `end_garbage1` |  |
| 2 | `end_two` |  |
| 2 | `end_one` |  |
| 4 | `end_four` |  |
| 4 | `start_four` |  |
| 8 | `end_four` |  |
| 8 | `start_one` |  |
| 8 | `end_eight` |  |
| 9 | `end_one` |  |
| 9 | `start_one` |  |
| 10 | `end_one` |  |
| 10 | `start_one` |  |
| 11 | `end_one` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/17_prob_conc_8/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/17_prob_conc_8/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/17_prob_conc_8/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 15 · wall 0.27초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `0 → 4`
- `two` `0 → 2`
- `one` `0 → 1`
- `four` `8 → 12`
- `two` `12 → 14`
- `one` `13 → 14`
- `one` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 0 | `start:four` |  |
| 0 | `start:two` |  |
| 0 | `start:one` |  |
| 1 | `end:one` |  |
| 1 | `state` | `outcome one:1` |
| 2 | `end:two` |  |
| 2 | `state` | `outcome two:1` |
| 4 | `end:four` |  |
| 4 | `state` | `outcome four:0; + got b` |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:0` |
| 12 | `start:two` |  |
| 13 | `start:one` |  |
| 14 | `end:two` |  |
| 14 | `end:one` |  |
| 14 | `state` | `outcome one:1, two:0; + got c` |
| 14 | `start:one` |  |
| 15 | `end:one` |  |
| 15 | `state` | `outcome one:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/17_prob_conc_8/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/17_prob_conc_8/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/17_prob_conc_8/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 13 · wall 8.38초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `four` `0 → 4`
- `garbage4` `0 → 1`
- `garbage7` `0 → 1`
- `two` `0 → 2`
- `eight` `0 → 8`
- `garbage1` `0 → 1`
- `garbage6` `0 → 1`
- `one` `0 → 1`
- `garbage3` `0 → 1`
- `garbage1` `1 → 2`
- `garbage4` `1 → 2`
- `garbage0` `2 → 3`
- `garbage6` `2 → 3`
- `garbage3` `2 → 3`
- `two` `2 → 4`
- `garbage6` `3 → 4`
- `garbage0` `3 → 4`
- `garbage6` `5 → 6`
- `garbage1` `5 → 6`
- `four` `5 → 9`
- `garbage2` `5 → 6`
- `garbage5` `5 → 6`
- `garbage0` `5 → 6`
- `two` `5 → 7`
- `one` `5 → 6`
- `garbage3` `5 → 6`
- `garbage7` `5 → 6`
- `garbage4` `6 → 7`
- `one` `6 → 7`
- `garbage3` `6 → 7`
- `garbage5` `6 → 7`
- `garbage1` `6 → 7`
- `garbage7` `7 → 8`
- `garbage1` `7 → 8`
- `garbage2` `7 → 8`
- `two` `7 → 9`
- `one` `7 → 8`
- `garbage0` `8 → 9`
- `garbage7` `8 → 9`
- `one` `8 → 9`
- `garbage3` `8 → 9`
- `garbage4` `8 → 9`
- `garbage5` `8 → 9`
- `garbage1` `8 → 9`
- `garbage6` `8 → 9`
- `garbage2` `8 → 9`
- `four` `9 → 13`
- `garbage7` `9 → 10`
- `one` `9 → 10`
- `garbage1` `9 → 10`
- `garbage3` `9 → 10`
- `garbage2` `9 → 10`
- `garbage4` `9 → 10`
- `garbage0` `9 → 10`
- `garbage6` `9 → 10`
- `two` `9 → 11`
- `one` `10 → 11`
- `garbage3` `10 → 11`
- `garbage0` `10 → 11`
- `garbage4` `10 → 11`
- `garbage1` `10 → 11`
- `two` `11 → 13`
- `garbage1` `11 → 12`
- `one` `11 → 12`
- `garbage6` `11 → 12`
- `garbage0` `11 → 12`
- `garbage3` `11 → 12`
- `garbage7` `11 → 12`
- `garbage2` `11 → 12`
- `garbage5` `11 → 12`
- `one` `12 → 13`
- `garbage0` `12 → 13`
- `garbage3` `12 → 13`
- `garbage2` `12 → 13`
- `garbage4` `12 → 13`
- `garbage7` `12 → 13`
- `garbage5` `12 → 13`
- `garbage6` `12 → 13`
- `garbage1` `12 → 13`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:four` |  |
| 0 | `start:garbage4` |  |
| 0 | `start:garbage7` |  |
| 0 | `start:two` |  |
| 0 | `start:eight` |  |
| 0 | `start:garbage1` |  |
| 0 | `start:garbage6` |  |
| 0 | `start:one` |  |
| 0 | `start:garbage3` |  |
| 1 | `end:garbage4` |  |
| 1 | `end:garbage7` |  |
| 1 | `end:garbage1` |  |
| 1 | `end:garbage6` |  |
| 1 | `end:one` |  |
| 1 | `end:garbage3` |  |
| 1 | `state` | `outcome one:1; + got e` |
| 1 | `start:garbage1` |  |
| 1 | `start:garbage4` |  |
| 2 | `end:two` |  |
| 2 | `end:garbage1` |  |
| 2 | `end:garbage4` |  |
| 2 | `state` | `outcome two:1` |
| 2 | `start:garbage0` |  |
| 2 | `start:garbage6` |  |
| 2 | `start:garbage3` |  |
| 2 | `start:two` |  |
| 3 | `end:garbage0` |  |
| 3 | `end:garbage6` |  |
| 3 | `end:garbage3` |  |
| 3 | `start:garbage6` |  |
| 3 | `start:garbage0` |  |
| 4 | `end:four` |  |
| 4 | `end:two` |  |
| 4 | `end:garbage6` |  |
| 4 | `end:garbage0` |  |
| 4 | `state` | `outcome four:0, two:0; + got b, got c` |
| 5 | `start:garbage6` |  |
| 5 | `start:garbage1` |  |
| 5 | `start:four` |  |
| 5 | `start:garbage2` |  |
| 5 | `start:garbage5` |  |
| 5 | `start:garbage0` |  |
| 5 | `start:two` |  |
| 5 | `start:one` |  |
| 5 | `start:garbage3` |  |
| 5 | `start:garbage7` |  |
| 6 | `end:garbage6` |  |
| 6 | `end:garbage1` |  |
| 6 | `end:garbage2` |  |
| 6 | `end:garbage5` |  |
| 6 | `end:garbage0` |  |
| 6 | `end:one` |  |
| 6 | `end:garbage3` |  |
| 6 | `end:garbage7` |  |
| 6 | `state` | `outcome one:1` |
| 6 | `start:garbage4` |  |
| 6 | `start:one` |  |
| 6 | `start:garbage3` |  |
| 6 | `start:garbage5` |  |
| 6 | `start:garbage1` |  |
| 7 | `end:two` |  |
| 7 | `end:garbage4` |  |
| 7 | `end:one` |  |
| 7 | `end:garbage3` |  |
| 7 | `end:garbage5` |  |
| 7 | `end:garbage1` |  |
| 7 | `state` | `outcome one:1, two:1` |
| 7 | `start:garbage7` |  |
| 7 | `start:garbage1` |  |
| 7 | `start:garbage2` |  |
| 7 | `start:two` |  |
| 7 | `start:one` |  |
| 8 | `end:eight` |  |
| 8 | `end:garbage7` |  |
| 8 | `end:garbage1` |  |
| 8 | `end:garbage2` |  |
| 8 | `end:one` |  |
| 8 | `state` | `outcome one:1; + got a` |
| 8 | `start:garbage0` |  |
| 8 | `start:garbage7` |  |
| 8 | `start:one` |  |
| 8 | `start:garbage3` |  |
| 8 | `start:garbage4` |  |
| 8 | `start:garbage5` |  |
| 8 | `start:garbage1` |  |
| 8 | `start:garbage6` |  |
| 8 | `start:garbage2` |  |
| 9 | `end:four` |  |
| 9 | `end:two` |  |
| 9 | `end:garbage0` |  |
| 9 | `end:garbage7` |  |
| 9 | `end:one` |  |
| 9 | `end:garbage3` |  |
| 9 | `end:garbage4` |  |
| 9 | `end:garbage5` |  |
| 9 | `end:garbage1` |  |
| 9 | `end:garbage6` |  |
| 9 | `end:garbage2` |  |
| 9 | `state` | `outcome four:0, one:1, two:1` |
| 9 | `start:four` |  |
| 9 | `start:garbage7` |  |
| 9 | `start:one` |  |
| 9 | `start:garbage1` |  |
| 9 | `start:garbage3` |  |
| 9 | `start:garbage2` |  |
| 9 | `start:garbage4` |  |
| 9 | `start:garbage0` |  |
| 9 | `start:garbage6` |  |
| 9 | `start:two` |  |
| 10 | `end:garbage7` |  |
| 10 | `end:one` |  |
| 10 | `end:garbage1` |  |
| 10 | `end:garbage3` |  |
| 10 | `end:garbage2` |  |
| 10 | `end:garbage4` |  |
| 10 | `end:garbage0` |  |
| 10 | `end:garbage6` |  |
| 10 | `state` | `outcome one:1` |
| 10 | `start:one` |  |
| 10 | `start:garbage3` |  |
| 10 | `start:garbage0` |  |
| 10 | `start:garbage4` |  |
| 10 | `start:garbage1` |  |
| 11 | `end:two` |  |
| 11 | `end:one` |  |
| 11 | `end:garbage3` |  |
| 11 | `end:garbage0` |  |
| 11 | `end:garbage4` |  |
| 11 | `end:garbage1` |  |
| 11 | `state` | `outcome one:0, two:1; + got d` |
| 11 | `start:two` |  |
| 11 | `start:garbage1` |  |
| 11 | `start:one` |  |
| 11 | `start:garbage6` |  |
| 11 | `start:garbage0` |  |
| 11 | `start:garbage3` |  |
| 11 | `start:garbage7` |  |
| 11 | `start:garbage2` |  |
| 11 | `start:garbage5` |  |
| 12 | `end:garbage1` |  |
| 12 | `end:one` |  |
| 12 | `end:garbage6` |  |
| 12 | `end:garbage0` |  |
| 12 | `end:garbage3` |  |
| 12 | `end:garbage7` |  |
| 12 | `end:garbage2` |  |
| 12 | `end:garbage5` |  |
| 12 | `state` | `outcome one:1` |
| 12 | `start:one` |  |
| 12 | `start:garbage0` |  |
| 12 | `start:garbage3` |  |
| 12 | `start:garbage2` |  |
| 12 | `start:garbage4` |  |
| 12 | `start:garbage7` |  |
| 12 | `start:garbage5` |  |
| 12 | `start:garbage6` |  |
| 12 | `start:garbage1` |  |
| 13 | `end:four` |  |
| 13 | `end:two` |  |
| 13 | `end:one` |  |
| 13 | `end:garbage0` |  |
| 13 | `end:garbage3` |  |
| 13 | `end:garbage2` |  |
| 13 | `end:garbage4` |  |
| 13 | `end:garbage7` |  |
| 13 | `end:garbage5` |  |
| 13 | `end:garbage6` |  |
| 13 | `end:garbage1` |  |
| 13 | `state` | `outcome four:0, one:1, two:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/17_prob_conc_8/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/17_prob_conc_8/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/17_prob_conc_8/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got b`, `got c`, `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/17_prob_conc_8/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/17_prob_conc_8/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/17_prob_conc_8/rae_upom/accepted.jsonl).

</details>

#### Prob Conc+9 — `18_prob_conc_9`

입력: [problem.pddl](../../code/data/paper/18_prob_conc_9/problem.pddl) · 마감 15 · 목표: `got a`, `got b`, `got c`, `got d`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 9 · wall 2.83초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage1` `0 → 1`
- `two` `0 → 2`
- `garbage4` `0 → 1`
- `eight` `0 → 8`
- `one` `0 → 1`
- `garbage6` `0 → 1`
- `garbage0` `1 → 2`
- `garbage2` `1 → 2`
- `four` `1 → 5`
- `two` `2 → 4`
- `four` `5 → 9`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage1` |  |
| 0 | `start_two` |  |
| 0 | `start_garbage4` |  |
| 0 | `start_eight` |  |
| 0 | `start_one` |  |
| 0 | `start_garbage6` |  |
| 1 | `end_one` |  |
| 1 | `start_garbage0` |  |
| 1 | `start_garbage2` |  |
| 1 | `end_garbage1` |  |
| 1 | `end_garbage6` |  |
| 1 | `end_garbage4` |  |
| 1 | `start_four` |  |
| 2 | `end_two` |  |
| 2 | `start_two` |  |
| 2 | `end_garbage2` |  |
| 2 | `end_garbage0` |  |
| 4 | `end_two` |  |
| 5 | `end_four` |  |
| 5 | `start_four` |  |
| 8 | `end_eight` |  |
| 9 | `end_four` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/18_prob_conc_9/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/18_prob_conc_9/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/18_prob_conc_9/changmin/native/20261027_083413_18_prob_conc_9_0156d083/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 8 · wall 3.09초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage1` `0 → 1`
- `garbage8` `0 → 1`
- `garbage7` `0 → 1`
- `garbage5` `0 → 1`
- `eight` `0 → 8`
- `four` `0 → 4`
- `one` `0 → 1`
- `one` `1 → 2`
- `two` `2 → 4`
- `one` `3 → 4`
- `two` `4 → 6`
- `one` `5 → 6`
- `one` `6 → 7`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage1` |  |
| 0 | `start_garbage8` |  |
| 0 | `start_garbage7` |  |
| 0 | `start_garbage5` |  |
| 0 | `start_eight` |  |
| 0 | `start_four` |  |
| 0 | `start_one` |  |
| 1 | `end_garbage5` |  |
| 1 | `end_garbage7` |  |
| 1 | `end_one` |  |
| 1 | `start_one` |  |
| 1 | `end_garbage8` |  |
| 1 | `end_garbage1` |  |
| 2 | `start_two` |  |
| 2 | `end_one` |  |
| 3 | `start_one` |  |
| 4 | `end_two` |  |
| 4 | `end_four` |  |
| 4 | `start_two` |  |
| 4 | `end_one` |  |
| 5 | `start_one` |  |
| 6 | `end_one` |  |
| 6 | `start_one` |  |
| 6 | `end_two` |  |
| 7 | `end_one` |  |
| 8 | `end_eight` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/18_prob_conc_9/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/18_prob_conc_9/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/18_prob_conc_9/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 15 · wall 0.27초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `0 → 4`
- `two` `0 → 2`
- `one` `0 → 1`
- `four` `8 → 12`
- `two` `12 → 14`
- `one` `13 → 14`
- `one` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 0 | `start:four` |  |
| 0 | `start:two` |  |
| 0 | `start:one` |  |
| 1 | `end:one` |  |
| 1 | `state` | `outcome one:1` |
| 2 | `end:two` |  |
| 2 | `state` | `outcome two:1` |
| 4 | `end:four` |  |
| 4 | `state` | `outcome four:0; + got b` |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:0` |
| 12 | `start:two` |  |
| 13 | `start:one` |  |
| 14 | `end:two` |  |
| 14 | `end:one` |  |
| 14 | `state` | `outcome one:1, two:0; + got c` |
| 14 | `start:one` |  |
| 15 | `end:one` |  |
| 15 | `state` | `outcome one:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/18_prob_conc_9/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/18_prob_conc_9/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/18_prob_conc_9/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 9 · wall 5.43초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage4` `0 → 1`
- `garbage5` `0 → 1`
- `garbage0` `0 → 1`
- `garbage1` `0 → 1`
- `two` `0 → 2`
- `one` `0 → 1`
- `garbage3` `0 → 1`
- `garbage7` `0 → 1`
- `garbage6` `0 → 1`
- `four` `0 → 4`
- `garbage7` `1 → 2`
- `garbage8` `1 → 2`
- `garbage1` `1 → 2`
- `one` `1 → 2`
- `garbage4` `1 → 2`
- `eight` `1 → 9`
- `garbage0` `1 → 2`
- `garbage6` `1 → 2`
- `garbage3` `1 → 2`
- `garbage5` `1 → 2`
- `garbage2` `1 → 2`
- `garbage4` `2 → 3`
- `garbage6` `2 → 3`
- `one` `2 → 3`
- `garbage3` `2 → 3`
- `four` `4 → 8`
- `one` `4 → 5`
- `garbage0` `4 → 5`
- `garbage5` `4 → 5`
- `garbage2` `5 → 6`
- `garbage6` `5 → 6`
- `garbage1` `6 → 7`
- `garbage7` `6 → 7`
- `one` `6 → 7`
- `two` `6 → 8`
- `garbage2` `6 → 7`
- `garbage5` `6 → 7`
- `garbage0` `6 → 7`
- `garbage0` `7 → 8`
- `garbage1` `7 → 8`
- `one` `7 → 8`
- `garbage3` `7 → 8`
- `garbage8` `7 → 8`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:garbage4` |  |
| 0 | `start:garbage5` |  |
| 0 | `start:garbage0` |  |
| 0 | `start:garbage1` |  |
| 0 | `start:two` |  |
| 0 | `start:one` |  |
| 0 | `start:garbage3` |  |
| 0 | `start:garbage7` |  |
| 0 | `start:garbage6` |  |
| 0 | `start:four` |  |
| 1 | `end:garbage4` |  |
| 1 | `end:garbage5` |  |
| 1 | `end:garbage0` |  |
| 1 | `end:garbage1` |  |
| 1 | `end:one` |  |
| 1 | `end:garbage3` |  |
| 1 | `end:garbage7` |  |
| 1 | `end:garbage6` |  |
| 1 | `state` | `outcome one:1; + got e` |
| 1 | `start:garbage7` |  |
| 1 | `start:garbage8` |  |
| 1 | `start:garbage1` |  |
| 1 | `start:one` |  |
| 1 | `start:garbage4` |  |
| 1 | `start:eight` |  |
| 1 | `start:garbage0` |  |
| 1 | `start:garbage6` |  |
| 1 | `start:garbage3` |  |
| 1 | `start:garbage5` |  |
| 1 | `start:garbage2` |  |
| 2 | `end:two` |  |
| 2 | `end:garbage7` |  |
| 2 | `end:garbage8` |  |
| 2 | `end:garbage1` |  |
| 2 | `end:one` |  |
| 2 | `end:garbage4` |  |
| 2 | `end:garbage0` |  |
| 2 | `end:garbage6` |  |
| 2 | `end:garbage3` |  |
| 2 | `end:garbage5` |  |
| 2 | `end:garbage2` |  |
| 2 | `state` | `outcome one:1, two:0; + got c` |
| 2 | `start:garbage4` |  |
| 2 | `start:garbage6` |  |
| 2 | `start:one` |  |
| 2 | `start:garbage3` |  |
| 3 | `end:garbage4` |  |
| 3 | `end:garbage6` |  |
| 3 | `end:one` |  |
| 3 | `end:garbage3` |  |
| 3 | `state` | `outcome one:0; + got d` |
| 4 | `end:four` |  |
| 4 | `state` | `outcome four:0; + got b` |
| 4 | `start:four` |  |
| 4 | `start:one` |  |
| 4 | `start:garbage0` |  |
| 4 | `start:garbage5` |  |
| 5 | `end:one` |  |
| 5 | `end:garbage0` |  |
| 5 | `end:garbage5` |  |
| 5 | `state` | `outcome one:1` |
| 5 | `start:garbage2` |  |
| 5 | `start:garbage6` |  |
| 6 | `end:garbage2` |  |
| 6 | `end:garbage6` |  |
| 6 | `start:garbage1` |  |
| 6 | `start:garbage7` |  |
| 6 | `start:one` |  |
| 6 | `start:two` |  |
| 6 | `start:garbage2` |  |
| 6 | `start:garbage5` |  |
| 6 | `start:garbage0` |  |
| 7 | `end:garbage1` |  |
| 7 | `end:garbage7` |  |
| 7 | `end:one` |  |
| 7 | `end:garbage2` |  |
| 7 | `end:garbage5` |  |
| 7 | `end:garbage0` |  |
| 7 | `state` | `outcome one:1` |
| 7 | `start:garbage0` |  |
| 7 | `start:garbage1` |  |
| 7 | `start:one` |  |
| 7 | `start:garbage3` |  |
| 7 | `start:garbage8` |  |
| 8 | `end:four` |  |
| 8 | `end:two` |  |
| 8 | `end:garbage0` |  |
| 8 | `end:garbage1` |  |
| 8 | `end:one` |  |
| 8 | `end:garbage3` |  |
| 8 | `end:garbage8` |  |
| 8 | `state` | `outcome four:0, one:1, two:1` |
| 9 | `end:eight` |  |
| 9 | `state` | `+ got a` |

원자료: [run.json](../../code/results/benchmark_20261027_all/18_prob_conc_9/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/18_prob_conc_9/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/18_prob_conc_9/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got b`, `got c`, `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/18_prob_conc_9/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/18_prob_conc_9/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/18_prob_conc_9/rae_upom/accepted.jsonl).

</details>

#### Prob Conc+10 — `19_prob_conc_10`

입력: [problem.pddl](../../code/data/paper/19_prob_conc_10/problem.pddl) · 마감 15 · 목표: `got a`, `got b`, `got c`, `got d`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 8 · wall 2.37초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `garbage4` `0 → 1`
- `garbage3` `0 → 1`
- `eight` `0 → 8`
- `garbage8` `0 → 1`
- `two` `0 → 2`
- `garbage9` `0 → 1`
- `garbage7` `0 → 1`
- `one` `0 → 1`
- `four` `1 → 5`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage4` |  |
| 0 | `start_garbage3` |  |
| 0 | `start_eight` |  |
| 0 | `start_garbage8` |  |
| 0 | `start_two` |  |
| 0 | `start_garbage9` |  |
| 0 | `start_garbage7` |  |
| 0 | `start_one` |  |
| 1 | `end_one` |  |
| 1 | `end_garbage8` |  |
| 1 | `end_garbage3` |  |
| 1 | `start_four` |  |
| 1 | `end_garbage4` |  |
| 1 | `end_garbage9` |  |
| 1 | `end_garbage7` |  |
| 2 | `end_two` |  |
| 5 | `end_four` |  |
| 8 | `end_eight` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/19_prob_conc_10/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/19_prob_conc_10/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/19_prob_conc_10/changmin/native/20261027_083424_19_prob_conc_10_a6bf5e0d/plan.json).

</details>

<details><summary>01_TP_MCTS — 계획 실패 · 마지막 모델 시각 13 · wall 2.90초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 별도 상태 snapshot 없음.

행동 구간(시작을 선택한 순서):

- `garbage4` `0 → 1`
- `garbage2` `0 → 1`
- `eight` `0 → 8`
- `two` `0 → 2`
- `garbage3` `0 → 1`
- `garbage8` `0 → 1`
- `garbage7` `0 → 1`
- `four` `1 → 5`
- `one` `1 → 2`
- `four` `5 → 9`
- `four` `9 → 13`
- `four` `13 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_garbage4` |  |
| 0 | `start_garbage2` |  |
| 0 | `start_eight` |  |
| 0 | `start_two` |  |
| 0 | `start_garbage3` |  |
| 0 | `start_garbage8` |  |
| 0 | `start_garbage7` |  |
| 1 | `end_garbage8` |  |
| 1 | `end_garbage7` |  |
| 1 | `start_four` |  |
| 1 | `start_one` |  |
| 1 | `end_garbage2` |  |
| 1 | `end_garbage4` |  |
| 1 | `end_garbage3` |  |
| 2 | `end_one` |  |
| 2 | `end_two` |  |
| 5 | `end_four` |  |
| 5 | `start_four` |  |
| 8 | `end_eight` |  |
| 9 | `end_four` |  |
| 9 | `start_four` |  |
| 13 | `end_four` |  |
| 13 | `start_four` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/19_prob_conc_10/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/19_prob_conc_10/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/19_prob_conc_10/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 15 · wall 0.27초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `0 → 4`
- `two` `0 → 2`
- `one` `0 → 1`
- `four` `8 → 12`
- `two` `12 → 14`
- `one` `13 → 14`
- `one` `14 → 15`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 0 | `start:four` |  |
| 0 | `start:two` |  |
| 0 | `start:one` |  |
| 1 | `end:one` |  |
| 1 | `state` | `outcome one:1` |
| 2 | `end:two` |  |
| 2 | `state` | `outcome two:1` |
| 4 | `end:four` |  |
| 4 | `state` | `outcome four:0; + got b` |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:0` |
| 12 | `start:two` |  |
| 13 | `start:one` |  |
| 14 | `end:two` |  |
| 14 | `end:one` |  |
| 14 | `state` | `outcome one:1, two:0; + got c` |
| 14 | `start:one` |  |
| 15 | `end:one` |  |
| 15 | `state` | `outcome one:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/19_prob_conc_10/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/19_prob_conc_10/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/19_prob_conc_10/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 9 · wall 4.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `one` `0 → 1`
- `garbage6` `0 → 1`
- `garbage0` `1 → 2`
- `one` `1 → 2`
- `garbage2` `1 → 2`
- `garbage8` `1 → 2`
- `eight` `1 → 9`
- `garbage9` `1 → 2`
- `four` `1 → 5`
- `garbage1` `2 → 3`
- `one` `2 → 3`
- `one` `3 → 4`
- `garbage8` `5 → 6`
- `garbage7` `5 → 6`
- `two` `5 → 7`
- `garbage0` `5 → 6`
- `four` `5 → 9`
- `garbage2` `5 → 6`
- `two` `7 → 9`
- `one` `7 → 8`
- `garbage0` `7 → 8`
- `garbage1` `7 → 8`
- `garbage2` `7 → 8`
- `garbage5` `7 → 8`
- `garbage3` `7 → 8`
- `garbage4` `7 → 8`
- `garbage7` `7 → 8`
- `garbage8` `7 → 8`
- `garbage9` `7 → 8`
- `garbage4` `8 → 9`
- `garbage0` `8 → 9`
- `garbage6` `8 → 9`
- `garbage1` `8 → 9`
- `garbage9` `8 → 9`
- `garbage2` `8 → 9`
- `garbage3` `8 → 9`
- `one` `8 → 9`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:one` |  |
| 0 | `start:garbage6` |  |
| 1 | `end:one` |  |
| 1 | `end:garbage6` |  |
| 1 | `state` | `outcome one:1; + got e` |
| 1 | `start:garbage0` |  |
| 1 | `start:one` |  |
| 1 | `start:garbage2` |  |
| 1 | `start:garbage8` |  |
| 1 | `start:eight` |  |
| 1 | `start:garbage9` |  |
| 1 | `start:four` |  |
| 2 | `end:garbage0` |  |
| 2 | `end:one` |  |
| 2 | `end:garbage2` |  |
| 2 | `end:garbage8` |  |
| 2 | `end:garbage9` |  |
| 2 | `state` | `outcome one:1` |
| 2 | `start:garbage1` |  |
| 2 | `start:one` |  |
| 3 | `end:garbage1` |  |
| 3 | `end:one` |  |
| 3 | `state` | `outcome one:1` |
| 3 | `start:one` |  |
| 4 | `end:one` |  |
| 4 | `state` | `outcome one:0; + got d` |
| 5 | `end:four` |  |
| 5 | `state` | `outcome four:0; + got b` |
| 5 | `start:garbage8` |  |
| 5 | `start:garbage7` |  |
| 5 | `start:two` |  |
| 5 | `start:garbage0` |  |
| 5 | `start:four` |  |
| 5 | `start:garbage2` |  |
| 6 | `end:garbage8` |  |
| 6 | `end:garbage7` |  |
| 6 | `end:garbage0` |  |
| 6 | `end:garbage2` |  |
| 7 | `end:two` |  |
| 7 | `state` | `outcome two:0; + got c` |
| 7 | `start:two` |  |
| 7 | `start:one` |  |
| 7 | `start:garbage0` |  |
| 7 | `start:garbage1` |  |
| 7 | `start:garbage2` |  |
| 7 | `start:garbage5` |  |
| 7 | `start:garbage3` |  |
| 7 | `start:garbage4` |  |
| 7 | `start:garbage7` |  |
| 7 | `start:garbage8` |  |
| 7 | `start:garbage9` |  |
| 8 | `end:one` |  |
| 8 | `end:garbage0` |  |
| 8 | `end:garbage1` |  |
| 8 | `end:garbage2` |  |
| 8 | `end:garbage5` |  |
| 8 | `end:garbage3` |  |
| 8 | `end:garbage4` |  |
| 8 | `end:garbage7` |  |
| 8 | `end:garbage8` |  |
| 8 | `end:garbage9` |  |
| 8 | `state` | `outcome one:1` |
| 8 | `start:garbage4` |  |
| 8 | `start:garbage0` |  |
| 8 | `start:garbage6` |  |
| 8 | `start:garbage1` |  |
| 8 | `start:garbage9` |  |
| 8 | `start:garbage2` |  |
| 8 | `start:garbage3` |  |
| 8 | `start:one` |  |
| 9 | `end:eight` |  |
| 9 | `end:four` |  |
| 9 | `end:two` |  |
| 9 | `end:garbage4` |  |
| 9 | `end:garbage0` |  |
| 9 | `end:garbage6` |  |
| 9 | `end:garbage1` |  |
| 9 | `end:garbage9` |  |
| 9 | `end:garbage2` |  |
| 9 | `end:garbage3` |  |
| 9 | `end:one` |  |
| 9 | `state` | `outcome four:0, one:1, two:1; + got a` |

원자료: [run.json](../../code/results/benchmark_20261027_all/19_prob_conc_10/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/19_prob_conc_10/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/19_prob_conc_10/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 15 · wall 0.17초</summary>

종료 이유: `goal_deadline:got d`.

최종 미달성 목표: `got b`, `got c`, `got d`.

행동 구간(시작을 선택한 순서):

- `eight` `0 → 8`
- `four` `8 → 12`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:eight` |  |
| 8 | `end:eight` |  |
| 8 | `state` | `+ got a` |
| 8 | `start:four` |  |
| 12 | `end:four` |  |
| 12 | `state` | `outcome four:1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/19_prob_conc_10/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/19_prob_conc_10/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/19_prob_conc_10/rae_upom/accepted.jsonl).

</details>

### Prob Match Cellar

성냥을 켜는 동안 퓨즈를 수리한다. 행동의 유지 조건·시간적 겹침과 확률 결과가 중요하다.

#### P. Match Cell.(1) — `21_prob_match_cellar_1`

입력: [problem.pddl](../../code/data/paper/21_prob_match_cellar_1/problem.pddl) · 마감 10 · 목표: `mended f0`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 2 · wall 0.72초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 미완료`
- `mend_fuse_m0_f0` `0 → 2`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f0` |  |
| 2 | `end_mend_fuse_m0_f0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/changmin/native/20261027_083438_21_prob_match_cellar_1_debee2d7/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 0.92초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 미완료`
- `mend_fuse_m0_f0` `0 → 2`
- `mend_fuse_m0_f0` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f0` |  |
| 2 | `end_mend_fuse_m0_f0` |  |
| 2 | `start_mend_fuse_m0_f0` |  |
| 4 | `end_mend_fuse_m0_f0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 5 · wall 0.17초</summary>

종료 이유: `invariant_violation:mend_fuse_m0_f0`.

최종 미달성 목표: `mended f0`.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f0` `0 → 2`
- `mend_fuse_m0_f0` `2 → 4`
- `mend_fuse_m0_f0` `4 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f0` |  |
| 0 | `state` | `- handfree m0` |
| 2 | `end:mend_fuse_m0_f0` |  |
| 2 | `state` | `outcome mend_fuse_m0_f0:1; + handfree m0` |
| 2 | `start:mend_fuse_m0_f0` |  |
| 2 | `state` | `- handfree m0` |
| 4 | `end:mend_fuse_m0_f0` |  |
| 4 | `state` | `outcome mend_fuse_m0_f0:1; + handfree m0` |
| 4 | `start:mend_fuse_m0_f0` |  |
| 4 | `state` | `- handfree m0` |
| 5 | `end:light_match_m0` |  |
| 5 | `state` | `- light m0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 계획 실패 · 마지막 모델 시각 10 · wall 0.32초</summary>

종료 이유: `goal_deadline:mended f0`.

최종 미달성 목표: `mended f0`.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f0` `0 → 2`
- `mend_fuse_m0_f0` `3 → 5`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f0` |  |
| 0 | `state` | `- handfree m0` |
| 2 | `end:mend_fuse_m0_f0` |  |
| 2 | `state` | `outcome mend_fuse_m0_f0:1; + handfree m0` |
| 3 | `start:mend_fuse_m0_f0` |  |
| 3 | `state` | `- handfree m0` |
| 5 | `end:light_match_m0` |  |
| 5 | `end:mend_fuse_m0_f0` |  |
| 5 | `state` | `outcome mend_fuse_m0_f0:1; + handfree m0; - light m0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.17초</summary>

종료 이유: `goal_deadline:mended f0`.

최종 미달성 목표: `mended f0`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 10 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/21_prob_match_cellar_1/rae_upom/accepted.jsonl).

</details>

#### P. Match Cell.(2) — `22_prob_match_cellar_2`

입력: [problem.pddl](../../code/data/paper/22_prob_match_cellar_2/problem.pddl) · 마감 10 · 목표: `mended f0`, `mended f1`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 5 · wall 1.22초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 미완료`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m1` `0 → 미완료`
- `mend_fuse_m1_f0` `0 → 2`
- `mend_fuse_m0_f0` `3 → 5`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f1` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_mend_fuse_m1_f0` |  |
| 2 | `end_mend_fuse_m0_f1` |  |
| 2 | `end_mend_fuse_m1_f0` |  |
| 3 | `start_mend_fuse_m0_f0` |  |
| 5 | `end_mend_fuse_m0_f0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/changmin/native/20261027_083440_22_prob_match_cellar_2_f2bc2720/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 2 · wall 1.02초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 미완료`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m1` `0 → 미완료`
- `mend_fuse_m1_f0` `0 → 2`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f1` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_mend_fuse_m1_f0` |  |
| 2 | `end_mend_fuse_m1_f0` |  |
| 2 | `end_mend_fuse_m0_f1` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 5 · wall 0.17초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m1` `0 → 5`
- `mend_fuse_m1_f0` `0 → 2`
- `mend_fuse_m0_f0` `2 → 4`
- `mend_fuse_m1_f1` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f1` |  |
| 0 | `state` | `- handfree m0` |
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:mend_fuse_m1_f0` |  |
| 0 | `state` | `- handfree m1` |
| 2 | `end:mend_fuse_m0_f1` |  |
| 2 | `end:mend_fuse_m1_f0` |  |
| 2 | `state` | `outcome mend_fuse_m0_f1:1, mend_fuse_m1_f0:1; + handfree m0, handfree m1` |
| 2 | `start:mend_fuse_m0_f0` |  |
| 2 | `state` | `- handfree m0` |
| 2 | `start:mend_fuse_m1_f1` |  |
| 2 | `state` | `- handfree m1` |
| 4 | `end:mend_fuse_m0_f0` |  |
| 4 | `end:mend_fuse_m1_f1` |  |
| 4 | `state` | `outcome mend_fuse_m0_f0:0, mend_fuse_m1_f1:0; + handfree m0, handfree m1, mended f0, mended f1` |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m1` |  |
| 5 | `state` | `- light m0, light m1` |

원자료: [run.json](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 8 · wall 0.58초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m1` `1 → 6`
- `mend_fuse_m1_f1` `2 → 4`
- `light_match_m0` `3 → 8`
- `mend_fuse_m0_f0` `3 → 5`
- `mend_fuse_m1_f1` `4 → 6`
- `mend_fuse_m0_f0` `5 → 7`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 1 | `start:light_match_m1` |  |
| 1 | `state` | `+ light m1; - unused m1` |
| 2 | `start:mend_fuse_m1_f1` |  |
| 2 | `state` | `- handfree m1` |
| 3 | `start:light_match_m0` |  |
| 3 | `state` | `+ light m0; - unused m0` |
| 3 | `start:mend_fuse_m0_f0` |  |
| 3 | `state` | `- handfree m0` |
| 4 | `end:mend_fuse_m1_f1` |  |
| 4 | `state` | `outcome mend_fuse_m1_f1:1; + handfree m1` |
| 4 | `start:mend_fuse_m1_f1` |  |
| 4 | `state` | `- handfree m1` |
| 5 | `end:mend_fuse_m0_f0` |  |
| 5 | `state` | `outcome mend_fuse_m0_f0:1; + handfree m0` |
| 5 | `start:mend_fuse_m0_f0` |  |
| 5 | `state` | `- handfree m0` |
| 6 | `end:light_match_m1` |  |
| 6 | `end:mend_fuse_m1_f1` |  |
| 6 | `state` | `outcome mend_fuse_m1_f1:0; + handfree m1, mended f1; - light m1` |
| 7 | `end:mend_fuse_m0_f0` |  |
| 7 | `state` | `outcome mend_fuse_m0_f0:0; + handfree m0, mended f0` |
| 8 | `end:light_match_m0` |  |
| 8 | `state` | `- light m0` |

원자료: [run.json](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.22초</summary>

종료 이유: `goal_deadline:mended f1`.

최종 미달성 목표: `mended f0`, `mended f1`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 10 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/22_prob_match_cellar_2/rae_upom/accepted.jsonl).

</details>

#### P. Match Cell.(3) — `23_prob_match_cellar_3`

입력: [problem.pddl](../../code/data/paper/23_prob_match_cellar_3/problem.pddl) · 마감 10 · 목표: `mended f0`, `mended f1`, `mended f2`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 2 · wall 1.32초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 미완료`
- `mend_fuse_m0_f0` `0 → 2`
- `light_match_m1` `0 → 미완료`
- `light_match_m2` `0 → 미완료`
- `mend_fuse_m1_f1` `0 → 2`
- `mend_fuse_m2_f2` `0 → 2`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f0` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_light_match_m2` |  |
| 0 | `start_mend_fuse_m1_f1` |  |
| 0 | `start_mend_fuse_m2_f2` |  |
| 2 | `end_mend_fuse_m2_f2` |  |
| 2 | `end_mend_fuse_m1_f1` |  |
| 2 | `end_mend_fuse_m0_f0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/changmin/native/20261027_083443_23_prob_match_cellar_3_a6939dcb/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 1.53초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 미완료`
- `mend_fuse_m0_f0` `0 → 2`
- `light_match_m2` `0 → 미완료`
- `light_match_m1` `0 → 미완료`
- `mend_fuse_m1_f1` `0 → 2`
- `mend_fuse_m2_f2` `0 → 2`
- `mend_fuse_m0_f0` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f0` |  |
| 0 | `start_light_match_m2` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_mend_fuse_m1_f1` |  |
| 0 | `start_mend_fuse_m2_f2` |  |
| 2 | `end_mend_fuse_m2_f2` |  |
| 2 | `end_mend_fuse_m0_f0` |  |
| 2 | `start_mend_fuse_m0_f0` |  |
| 2 | `end_mend_fuse_m1_f1` |  |
| 4 | `end_mend_fuse_m0_f0` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 5 · wall 0.22초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m1` `0 → 5`
- `mend_fuse_m1_f0` `0 → 2`
- `light_match_m2` `0 → 5`
- `mend_fuse_m2_f2` `0 → 2`
- `mend_fuse_m1_f1` `2 → 4`
- `mend_fuse_m2_f0` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f1` |  |
| 0 | `state` | `- handfree m0` |
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:mend_fuse_m1_f0` |  |
| 0 | `state` | `- handfree m1` |
| 0 | `start:light_match_m2` |  |
| 0 | `state` | `+ light m2; - unused m2` |
| 0 | `start:mend_fuse_m2_f2` |  |
| 0 | `state` | `- handfree m2` |
| 2 | `end:mend_fuse_m0_f1` |  |
| 2 | `end:mend_fuse_m1_f0` |  |
| 2 | `end:mend_fuse_m2_f2` |  |
| 2 | `state` | `outcome mend_fuse_m0_f1:1, mend_fuse_m1_f0:1, mend_fuse_m2_f2:0; + handfree m0, handfree m1, handfree m2, mended f2` |
| 2 | `start:mend_fuse_m1_f1` |  |
| 2 | `state` | `- handfree m1` |
| 2 | `start:mend_fuse_m2_f0` |  |
| 2 | `state` | `- handfree m2` |
| 4 | `end:mend_fuse_m1_f1` |  |
| 4 | `end:mend_fuse_m2_f0` |  |
| 4 | `state` | `outcome mend_fuse_m1_f1:0, mend_fuse_m2_f0:0; + handfree m1, handfree m2, mended f0, mended f1` |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m1` |  |
| 5 | `end:light_match_m2` |  |
| 5 | `state` | `- light m0, light m1, light m2` |

원자료: [run.json](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 5 · wall 0.92초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m1` `0 → 5`
- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m2` `0 → 5`
- `mend_fuse_m1_f0` `1 → 3`
- `mend_fuse_m2_f1` `1 → 3`
- `mend_fuse_m2_f2` `3 → 5`
- `mend_fuse_m0_f0` `3 → 5`
- `mend_fuse_m1_f2` `3 → 5`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f1` |  |
| 0 | `state` | `- handfree m0` |
| 0 | `start:light_match_m2` |  |
| 0 | `state` | `+ light m2; - unused m2` |
| 1 | `start:mend_fuse_m1_f0` |  |
| 1 | `state` | `- handfree m1` |
| 1 | `start:mend_fuse_m2_f1` |  |
| 1 | `state` | `- handfree m2` |
| 2 | `end:mend_fuse_m0_f1` |  |
| 2 | `state` | `outcome mend_fuse_m0_f1:1; + handfree m0` |
| 3 | `end:mend_fuse_m1_f0` |  |
| 3 | `end:mend_fuse_m2_f1` |  |
| 3 | `state` | `outcome mend_fuse_m1_f0:1, mend_fuse_m2_f1:0; + handfree m1, handfree m2, mended f1` |
| 3 | `start:mend_fuse_m2_f2` |  |
| 3 | `state` | `- handfree m2` |
| 3 | `start:mend_fuse_m0_f0` |  |
| 3 | `state` | `- handfree m0` |
| 3 | `start:mend_fuse_m1_f2` |  |
| 3 | `state` | `- handfree m1` |
| 5 | `end:light_match_m1` |  |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m2` |  |
| 5 | `end:mend_fuse_m2_f2` |  |
| 5 | `end:mend_fuse_m0_f0` |  |
| 5 | `end:mend_fuse_m1_f2` |  |
| 5 | `state` | `outcome mend_fuse_m0_f0:0, mend_fuse_m1_f2:0, mend_fuse_m2_f2:0; + handfree m0, handfree m1, handfree m2, mended f0, mended f2; - light m0, light m1, light m2` |

원자료: [run.json](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.22초</summary>

종료 이유: `goal_deadline:mended f2`.

최종 미달성 목표: `mended f0`, `mended f1`, `mended f2`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 10 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/23_prob_match_cellar_3/rae_upom/accepted.jsonl).

</details>

#### P. Match Cell.(4) — `24_prob_match_cellar_4`

입력: [problem.pddl](../../code/data/paper/24_prob_match_cellar_4/problem.pddl) · 마감 10 · 목표: `mended f0`, `mended f1`, `mended f2`, `mended f3`.

<details><summary>00_changmin — 성공 · 마지막 모델 시각 4 · wall 1.68초</summary>

종료 이유: `goal_reached`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m2` `0 → 미완료`
- `mend_fuse_m2_f0` `0 → 2`
- `light_match_m1` `0 → 미완료`
- `light_match_m3` `0 → 미완료`
- `mend_fuse_m3_f3` `0 → 2`
- `light_match_m0` `2 → 미완료`
- `mend_fuse_m3_f1` `2 → 4`
- `mend_fuse_m1_f2` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m2` |  |
| 0 | `start_mend_fuse_m2_f0` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_light_match_m3` |  |
| 0 | `start_mend_fuse_m3_f3` |  |
| 2 | `end_mend_fuse_m3_f3` |  |
| 2 | `start_light_match_m0` |  |
| 2 | `start_mend_fuse_m3_f1` |  |
| 2 | `start_mend_fuse_m1_f2` |  |
| 2 | `end_mend_fuse_m2_f0` |  |
| 4 | `end_mend_fuse_m3_f1` |  |
| 4 | `end_mend_fuse_m1_f2` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/changmin/native/20261027_083448_24_prob_match_cellar_4_dd4fc16c/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 1.62초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m2` `0 → 미완료`
- `mend_fuse_m2_f0` `0 → 2`
- `light_match_m1` `0 → 미완료`
- `light_match_m3` `0 → 미완료`
- `mend_fuse_m3_f3` `0 → 2`
- `light_match_m0` `2 → 미완료`
- `mend_fuse_m0_f1` `2 → 4`
- `mend_fuse_m1_f2` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m2` |  |
| 0 | `start_mend_fuse_m2_f0` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_light_match_m3` |  |
| 0 | `start_mend_fuse_m3_f3` |  |
| 2 | `end_mend_fuse_m2_f0` |  |
| 2 | `start_light_match_m0` |  |
| 2 | `start_mend_fuse_m0_f1` |  |
| 2 | `start_mend_fuse_m1_f2` |  |
| 2 | `end_mend_fuse_m3_f3` |  |
| 4 | `end_mend_fuse_m1_f2` |  |
| 4 | `end_mend_fuse_m0_f1` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 성공 · 마지막 모델 시각 5 · wall 0.37초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m1` `0 → 5`
- `mend_fuse_m1_f0` `0 → 2`
- `light_match_m2` `0 → 5`
- `mend_fuse_m2_f2` `0 → 2`
- `light_match_m3` `0 → 5`
- `mend_fuse_m3_f3` `0 → 2`
- `mend_fuse_m2_f1` `2 → 4`
- `mend_fuse_m3_f0` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f1` |  |
| 0 | `state` | `- handfree m0` |
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:mend_fuse_m1_f0` |  |
| 0 | `state` | `- handfree m1` |
| 0 | `start:light_match_m2` |  |
| 0 | `state` | `+ light m2; - unused m2` |
| 0 | `start:mend_fuse_m2_f2` |  |
| 0 | `state` | `- handfree m2` |
| 0 | `start:light_match_m3` |  |
| 0 | `state` | `+ light m3; - unused m3` |
| 0 | `start:mend_fuse_m3_f3` |  |
| 0 | `state` | `- handfree m3` |
| 2 | `end:mend_fuse_m0_f1` |  |
| 2 | `end:mend_fuse_m1_f0` |  |
| 2 | `end:mend_fuse_m2_f2` |  |
| 2 | `end:mend_fuse_m3_f3` |  |
| 2 | `state` | `outcome mend_fuse_m0_f1:1, mend_fuse_m1_f0:1, mend_fuse_m2_f2:0, mend_fuse_m3_f3:0; + handfree m0, handfree m1, handfree m2, handfree m3, mended f2, mended f3` |
| 2 | `start:mend_fuse_m2_f1` |  |
| 2 | `state` | `- handfree m2` |
| 2 | `start:mend_fuse_m3_f0` |  |
| 2 | `state` | `- handfree m3` |
| 4 | `end:mend_fuse_m2_f1` |  |
| 4 | `end:mend_fuse_m3_f0` |  |
| 4 | `state` | `outcome mend_fuse_m2_f1:0, mend_fuse_m3_f0:0; + handfree m2, handfree m3, mended f0, mended f1` |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m1` |  |
| 5 | `end:light_match_m2` |  |
| 5 | `end:light_match_m3` |  |
| 5 | `state` | `- light m0, light m1, light m2, light m3` |

원자료: [run.json](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 5 · wall 1.56초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m1` `0 → 5`
- `mend_fuse_m1_f1` `0 → 2`
- `light_match_m0` `0 → 5`
- `light_match_m3` `0 → 5`
- `mend_fuse_m0_f0` `0 → 2`
- `mend_fuse_m3_f2` `0 → 2`
- `light_match_m2` `0 → 5`
- `mend_fuse_m2_f1` `0 → 2`
- `mend_fuse_m1_f3` `3 → 5`
- `mend_fuse_m2_f0` `3 → 5`
- `mend_fuse_m0_f0` `3 → 5`
- `mend_fuse_m3_f3` `3 → 5`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:mend_fuse_m1_f1` |  |
| 0 | `state` | `- handfree m1` |
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:light_match_m3` |  |
| 0 | `state` | `+ light m3; - unused m3` |
| 0 | `start:mend_fuse_m0_f0` |  |
| 0 | `state` | `- handfree m0` |
| 0 | `start:mend_fuse_m3_f2` |  |
| 0 | `state` | `- handfree m3` |
| 0 | `start:light_match_m2` |  |
| 0 | `state` | `+ light m2; - unused m2` |
| 0 | `start:mend_fuse_m2_f1` |  |
| 0 | `state` | `- handfree m2` |
| 2 | `end:mend_fuse_m1_f1` |  |
| 2 | `end:mend_fuse_m0_f0` |  |
| 2 | `end:mend_fuse_m3_f2` |  |
| 2 | `end:mend_fuse_m2_f1` |  |
| 2 | `state` | `outcome mend_fuse_m0_f0:1, mend_fuse_m1_f1:1, mend_fuse_m2_f1:0, mend_fuse_m3_f2:0; + handfree m0, handfree m1, handfree m2, handfree m3, mended f1, mended f2` |
| 3 | `start:mend_fuse_m1_f3` |  |
| 3 | `state` | `- handfree m1` |
| 3 | `start:mend_fuse_m2_f0` |  |
| 3 | `state` | `- handfree m2` |
| 3 | `start:mend_fuse_m0_f0` |  |
| 3 | `state` | `- handfree m0` |
| 3 | `start:mend_fuse_m3_f3` |  |
| 3 | `state` | `- handfree m3` |
| 5 | `end:light_match_m1` |  |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m3` |  |
| 5 | `end:light_match_m2` |  |
| 5 | `end:mend_fuse_m1_f3` |  |
| 5 | `end:mend_fuse_m2_f0` |  |
| 5 | `end:mend_fuse_m0_f0` |  |
| 5 | `end:mend_fuse_m3_f3` |  |
| 5 | `state` | `outcome mend_fuse_m0_f0:0, mend_fuse_m1_f3:0, mend_fuse_m2_f0:1, mend_fuse_m3_f3:0; + handfree m0, handfree m1, handfree m2, handfree m3, mended f0, mended f3; - light m0, light m1, light m2, light m3` |

원자료: [run.json](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.27초</summary>

종료 이유: `goal_deadline:mended f3`.

최종 미달성 목표: `mended f0`, `mended f1`, `mended f2`, `mended f3`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 10 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/24_prob_match_cellar_4/rae_upom/accepted.jsonl).

</details>

#### P. Match Cell.(5) — `25_prob_match_cellar_5`

입력: [problem.pddl](../../code/data/paper/25_prob_match_cellar_5/problem.pddl) · 마감 10 · 목표: `mended f0`, `mended f1`, `mended f2`, `mended f3`, `mended f4`.

<details><summary>00_changmin — 계획 실패 · 마지막 모델 시각 5 · wall 2.68초</summary>

종료 이유: `no_feasible_action`.

최종 미달성 목표: `mended(f2)`.

행동 구간(시작을 선택한 순서):

- `light_match_m4` `0 → 5`
- `light_match_m3` `0 → 5`
- `light_match_m2` `0 → 5`
- `light_match_m1` `0 → 미완료`
- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f0` `0 → 2`
- `mend_fuse_m1_f1` `0 → 2`
- `mend_fuse_m4_f3` `0 → 2`
- `mend_fuse_m2_f2` `0 → 2`
- `mend_fuse_m3_f4` `2 → 4`
- `mend_fuse_m1_f2` `4 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m4` |  |
| 0 | `start_light_match_m3` |  |
| 0 | `start_light_match_m2` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_light_match_m0` |  |
| 0 | `start_mend_fuse_m0_f0` |  |
| 0 | `start_mend_fuse_m1_f1` |  |
| 0 | `start_mend_fuse_m4_f3` |  |
| 0 | `start_mend_fuse_m2_f2` |  |
| 2 | `end_mend_fuse_m1_f1` |  |
| 2 | `end_mend_fuse_m4_f3` |  |
| 2 | `end_mend_fuse_m0_f0` |  |
| 2 | `start_mend_fuse_m3_f4` |  |
| 2 | `end_mend_fuse_m2_f2` |  |
| 4 | `end_mend_fuse_m3_f4` |  |
| 4 | `start_mend_fuse_m1_f2` |  |
| 5 | `end_light_match_m2` |  |
| 5 | `end_light_match_m3` |  |
| 5 | `end_light_match_m0` |  |
| 5 | `end_light_match_m4` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/changmin/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/changmin/stdout.log) · [plan.json](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/changmin/native/20261027_083453_25_prob_match_cellar_5_58950664/plan.json).

</details>

<details><summary>01_TP_MCTS — 성공 · 마지막 모델 시각 4 · wall 2.43초</summary>

종료 이유: `reference_plan_finished`.

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m4` `0 → 미완료`
- `light_match_m3` `0 → 미완료`
- `mend_fuse_m4_f4` `0 → 2`
- `light_match_m1` `0 → 미완료`
- `light_match_m0` `0 → 미완료`
- `light_match_m2` `0 → 미완료`
- `mend_fuse_m1_f2` `0 → 2`
- `mend_fuse_m3_f3` `0 → 2`
- `mend_fuse_m2_f0` `0 → 2`
- `mend_fuse_m0_f1` `0 → 2`
- `mend_fuse_m1_f2` `2 → 4`
- `mend_fuse_m4_f1` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start_light_match_m4` |  |
| 0 | `start_light_match_m3` |  |
| 0 | `start_mend_fuse_m4_f4` |  |
| 0 | `start_light_match_m1` |  |
| 0 | `start_light_match_m0` |  |
| 0 | `start_light_match_m2` |  |
| 0 | `start_mend_fuse_m1_f2` |  |
| 0 | `start_mend_fuse_m3_f3` |  |
| 0 | `start_mend_fuse_m2_f0` |  |
| 0 | `start_mend_fuse_m0_f1` |  |
| 2 | `end_mend_fuse_m0_f1` |  |
| 2 | `end_mend_fuse_m4_f4` |  |
| 2 | `end_mend_fuse_m1_f2` |  |
| 2 | `start_mend_fuse_m1_f2` |  |
| 2 | `end_mend_fuse_m2_f0` |  |
| 2 | `start_mend_fuse_m4_f1` |  |
| 2 | `end_mend_fuse_m3_f3` |  |
| 4 | `end_mend_fuse_m4_f1` |  |
| 4 | `end_mend_fuse_m1_f2` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/tp_mcts/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/tp_mcts/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/tp_mcts/accepted.jsonl).

</details>

<details><summary>02_HOPS — 계획 실패 · 마지막 모델 시각 5 · wall 0.78초</summary>

종료 이유: `invariant_violation:mend_fuse_m1_f4`.

최종 미달성 목표: `mended f4`.

행동 구간(시작을 선택한 순서):

- `light_match_m0` `0 → 5`
- `mend_fuse_m0_f1` `0 → 2`
- `light_match_m1` `0 → 5`
- `mend_fuse_m1_f0` `0 → 2`
- `light_match_m2` `0 → 5`
- `mend_fuse_m2_f3` `0 → 2`
- `light_match_m3` `0 → 5`
- `mend_fuse_m3_f2` `0 → 2`
- `mend_fuse_m0_f0` `2 → 4`
- `mend_fuse_m1_f1` `2 → 4`
- `mend_fuse_m2_f4` `2 → 4`
- `mend_fuse_m1_f4` `4 → 미완료`
- `light_match_m4` `4 → 미완료`
- `mend_fuse_m4_f4` `4 → 미완료`
- `mend_fuse_m0_f0` `4 → 미완료`
- `mend_fuse_m2_f0` `4 → 미완료`
- `mend_fuse_m3_f0` `4 → 미완료`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m0_f1` |  |
| 0 | `state` | `- handfree m0` |
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:mend_fuse_m1_f0` |  |
| 0 | `state` | `- handfree m1` |
| 0 | `start:light_match_m2` |  |
| 0 | `state` | `+ light m2; - unused m2` |
| 0 | `start:mend_fuse_m2_f3` |  |
| 0 | `state` | `- handfree m2` |
| 0 | `start:light_match_m3` |  |
| 0 | `state` | `+ light m3; - unused m3` |
| 0 | `start:mend_fuse_m3_f2` |  |
| 0 | `state` | `- handfree m3` |
| 2 | `end:mend_fuse_m0_f1` |  |
| 2 | `end:mend_fuse_m1_f0` |  |
| 2 | `end:mend_fuse_m2_f3` |  |
| 2 | `end:mend_fuse_m3_f2` |  |
| 2 | `state` | `outcome mend_fuse_m0_f1:1, mend_fuse_m1_f0:1, mend_fuse_m2_f3:0, mend_fuse_m3_f2:0; + handfree m0, handfree m1, handfree m2, handfree m3, mended f2, mended f3` |
| 2 | `start:mend_fuse_m0_f0` |  |
| 2 | `state` | `- handfree m0` |
| 2 | `start:mend_fuse_m1_f1` |  |
| 2 | `state` | `- handfree m1` |
| 2 | `start:mend_fuse_m2_f4` |  |
| 2 | `state` | `- handfree m2` |
| 4 | `end:mend_fuse_m0_f0` |  |
| 4 | `end:mend_fuse_m1_f1` |  |
| 4 | `end:mend_fuse_m2_f4` |  |
| 4 | `state` | `outcome mend_fuse_m0_f0:0, mend_fuse_m1_f1:0, mend_fuse_m2_f4:1; + handfree m0, handfree m1, handfree m2, mended f0, mended f1` |
| 4 | `start:mend_fuse_m1_f4` |  |
| 4 | `state` | `- handfree m1` |
| 4 | `start:light_match_m4` |  |
| 4 | `state` | `+ light m4; - unused m4` |
| 4 | `start:mend_fuse_m4_f4` |  |
| 4 | `state` | `- handfree m4` |
| 4 | `start:mend_fuse_m0_f0` |  |
| 4 | `state` | `- handfree m0` |
| 4 | `start:mend_fuse_m2_f0` |  |
| 4 | `state` | `- handfree m2` |
| 4 | `start:mend_fuse_m3_f0` |  |
| 4 | `state` | `- handfree m3` |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m1` |  |
| 5 | `end:light_match_m2` |  |
| 5 | `end:light_match_m3` |  |
| 5 | `state` | `- light m0, light m1, light m2, light m3` |

원자료: [run.json](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/hops/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/hops/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/hops/accepted.jsonl).

</details>

<details><summary>03_OnPlan — 성공 · 마지막 모델 시각 5 · wall 2.14초</summary>

최종 미달성 목표: 없음.

행동 구간(시작을 선택한 순서):

- `light_match_m1` `0 → 5`
- `mend_fuse_m1_f1` `0 → 2`
- `light_match_m4` `0 → 5`
- `light_match_m3` `0 → 5`
- `mend_fuse_m3_f3` `0 → 2`
- `light_match_m0` `0 → 5`
- `mend_fuse_m4_f4` `0 → 2`
- `light_match_m2` `0 → 5`
- `mend_fuse_m2_f3` `0 → 2`
- `mend_fuse_m0_f2` `0 → 2`
- `mend_fuse_m1_f0` `2 → 4`
- `mend_fuse_m3_f1` `2 → 4`
- `mend_fuse_m0_f4` `2 → 4`
- `mend_fuse_m2_f2` `2 → 4`
- `mend_fuse_m4_f0` `2 → 4`

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 0 | `start:light_match_m1` |  |
| 0 | `state` | `+ light m1; - unused m1` |
| 0 | `start:mend_fuse_m1_f1` |  |
| 0 | `state` | `- handfree m1` |
| 0 | `start:light_match_m4` |  |
| 0 | `state` | `+ light m4; - unused m4` |
| 0 | `start:light_match_m3` |  |
| 0 | `state` | `+ light m3; - unused m3` |
| 0 | `start:mend_fuse_m3_f3` |  |
| 0 | `state` | `- handfree m3` |
| 0 | `start:light_match_m0` |  |
| 0 | `state` | `+ light m0; - unused m0` |
| 0 | `start:mend_fuse_m4_f4` |  |
| 0 | `state` | `- handfree m4` |
| 0 | `start:light_match_m2` |  |
| 0 | `state` | `+ light m2; - unused m2` |
| 0 | `start:mend_fuse_m2_f3` |  |
| 0 | `state` | `- handfree m2` |
| 0 | `start:mend_fuse_m0_f2` |  |
| 0 | `state` | `- handfree m0` |
| 2 | `end:mend_fuse_m1_f1` |  |
| 2 | `end:mend_fuse_m3_f3` |  |
| 2 | `end:mend_fuse_m4_f4` |  |
| 2 | `end:mend_fuse_m2_f3` |  |
| 2 | `end:mend_fuse_m0_f2` |  |
| 2 | `state` | `outcome mend_fuse_m0_f2:1, mend_fuse_m1_f1:1, mend_fuse_m2_f3:0, mend_fuse_m3_f3:0, mend_fuse_m4_f4:0; + handfree m0, handfree m1, handfree m2, handfree m3, handfree m4, mended f3, mended f4` |
| 2 | `start:mend_fuse_m1_f0` |  |
| 2 | `state` | `- handfree m1` |
| 2 | `start:mend_fuse_m3_f1` |  |
| 2 | `state` | `- handfree m3` |
| 2 | `start:mend_fuse_m0_f4` |  |
| 2 | `state` | `- handfree m0` |
| 2 | `start:mend_fuse_m2_f2` |  |
| 2 | `state` | `- handfree m2` |
| 2 | `start:mend_fuse_m4_f0` |  |
| 2 | `state` | `- handfree m4` |
| 4 | `end:mend_fuse_m1_f0` |  |
| 4 | `end:mend_fuse_m3_f1` |  |
| 4 | `end:mend_fuse_m0_f4` |  |
| 4 | `end:mend_fuse_m2_f2` |  |
| 4 | `end:mend_fuse_m4_f0` |  |
| 4 | `state` | `outcome mend_fuse_m0_f4:0, mend_fuse_m1_f0:1, mend_fuse_m2_f2:0, mend_fuse_m3_f1:0, mend_fuse_m4_f0:0; + handfree m0, handfree m1, handfree m2, handfree m3, handfree m4, mended f0, mended f1, mended f2` |
| 5 | `end:light_match_m1` |  |
| 5 | `end:light_match_m4` |  |
| 5 | `end:light_match_m3` |  |
| 5 | `end:light_match_m0` |  |
| 5 | `end:light_match_m2` |  |
| 5 | `state` | `- light m0, light m1, light m2, light m3, light m4` |

원자료: [run.json](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/onplan/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/onplan/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/onplan/accepted.jsonl).

</details>

<details><summary>04_RAE_UPOM — 계획 실패 · 마지막 모델 시각 10 · wall 0.26초</summary>

종료 이유: `goal_deadline:mended f4`.

최종 미달성 목표: `mended f0`, `mended f1`, `mended f2`, `mended f3`, `mended f4`.

| 시각 | 채택·완료 이벤트 | 관측 변화 |
|---:|---|---|
| 10 | `선택한 행동 없음` |  |

원자료: [run.json](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/rae_upom/run.json) · [stdout.log](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/rae_upom/stdout.log) · [accepted.jsonl](../../code/results/benchmark_20261027_all/25_prob_match_cellar_5/rae_upom/accepted.jsonl).

</details>

## 5. 실패·시간 초과·실행 오류의 해석

### 이번 trace에서 직접 확인한 차이

- **Hosting·Simple·Conc의 동시 실행**: 시작·종료 구간을 보면 겹쳐 수행한 작업을 확인할 수 있다. 기본 RAE method의 직렬 root 구조는 병렬 수행이 필요한 benchmark 비교에 적합하지 않은 부분이다. 사람이 작성한 method를 제공하는 조건은 이번 실행에 섞지 않았다.
- **NASA Rover의 안전 조건 실패**: HOPS의 Rover(1)은 `invariant_violation:sample_rock_good_r0_s1_x0_h0`로 종료했다. 입력 오류가 아닌 실행 중 유지 조건 위반이며, 아래 최종 상태·관측 변화에서 확인할 수 있다. 좋은 goal 진행률과 유지 조건 만족은 별개다.
- **RAE에서 시작조차 하지 못한 문제**: Rover 계열에서는 기본 자동 method와 현재 탐색 설정으로 실행할 refinement를 선택하지 못하고 `wait`만 한 기록이 있다. 구체적인 실패 지점은 method 전개와 depth 제한을 추가 분석해야 한다. 전체 RAE+UPOM이나 적절한 domain methods로도 풀 수 없다는 뜻이 아니다.
- **대형 문제의 계산 제한**: timeout의 부분 경로와 마지막 목표를 보존했다. 20초 뒤 강제 종료했다는 사실과, planner가 자체적으로 `no_feasible_action` 또는 `goal_deadline`을 보고한 사실을 구분해야 한다.

### 구현별 종료 이유 집계

- **00_changmin**: `no_feasible_action` 5회; `프로세스 실행시간 상한 도달; 불가능 판정 아님` 1회.
- **01_TP_MCTS**: `reference_plan_finished` 4회.
- **02_HOPS**: `goal_deadline:car_out` 1회; `goal_deadline:car_out c1` 1회; `invariant_violation:sample_rock_good_r0_s1_x0_h0` 1회; `goal_deadline:communicated_rock_data x3` 1회; `goal_deadline:communicated_rock_data x5` 1회; `goal_deadline:smooth x0` 1회; `goal_deadline:smooth x2` 2회; `goal_deadline:got d` 4회; `goal_deadline:houseclean` 1회; `invariant_violation:mend_fuse_m0_f0` 1회; `invariant_violation:mend_fuse_m1_f4` 1회.
- **03_OnPlan**: `goal_deadline:car_out c0` 1회; `goal_deadline:communicated_rock_data x3` 1회; `프로세스 실행시간 상한 도달; 불가능 판정 아님` 1회; `goal_deadline:smooth x0` 1회; `goal_deadline:houseclean` 1회; `goal_deadline:mended f0` 1회.
- **04_RAE_UPOM**: `goal_deadline:car_out` 1회; `goal_deadline:car_out c1` 1회; `goal_deadline:houseclean` 2회; `goal_deadline:communicated_rock_data x1` 1회; `goal_deadline:communicated_rock_data x3` 1회; `goal_deadline:communicated_rock_data x5` 1회; `goal_deadline:smooth x0` 1회; `goal_deadline:smooth x2` 2회; `goal_deadline:got obj-9` 5회; `goal_deadline:got i` 1회; `goal_deadline:got d` 4회; `goal_deadline:mended f0` 1회; `goal_deadline:mended f1` 1회; `goal_deadline:mended f2` 1회; `goal_deadline:mended f3` 1회; `goal_deadline:mended f4` 1회.

입력 로딩 통과는 좋은 plan을 보장하지 않는다. HOPS의 단일 결과 compilation·제한된 best-first 탐색, OnPlan의 짧은 UCT rollout, RAE의 자동 method 구조는 각각 탐색·표현의 제약을 갖는다. 특정 실패의 원인을 모두 알고리즘 이론의 한계로 확정하지 않으며, 위 trace에서 확인한 선택·미달성 목표·실제 예외를 근거로 후속 분석한다. 두 TP-MCTS의 차이도 한 seed의 wall-clock 제한 실행만으로 이식 오류라고 결론 내리지 않는다. 기존 고정 iteration 동등성 검사는 별도다.

## 6. 재실행과 결과 위치

원자료: [전체 결과 JSON](../../code/results/benchmark_20261027_all/summary.json) · [입력·목표·duration inventory](../../code/results/benchmark_20261027_all/inventory.json) · [실험 설정](../../code/results/benchmark_20261027_all/settings.json). 결과 디렉터리는 Git에서 제외되는 생성물이다. 이 문서에는 모든 실행 경로와 집계 결과를 포함했다.

프로젝트 루트에서 실행한다. 전체 125회 실행은 수 분 이상 걸릴 수 있다.

```bash
mkdir -p code/results/benchmark_20261027_rerun
docker run --rm --network none --read-only --tmpfs /tmp \
  -e PYTHONHASHSEED=0 --workdir /code \
  --mount "type=bind,source=$PWD/code,target=/code,readonly" \
  --mount "type=bind,source=$PWD/code/results/benchmark_20261027_rerun,target=/results" \
  tp-mcts:local python3 -u /code/benchmark_domains.py \
  --output-dir /results --search-time 0.1 --iterations 200 \
  --depth 30 --run-timeout 20 --seed 0
```

보고서 재생성:

```bash
python3 code/render_benchmark_report.py \
  --input-dir code/results/benchmark_20261027_rerun \
  --report docs/연구노트/20261027_benchmark_rerun.md
```

