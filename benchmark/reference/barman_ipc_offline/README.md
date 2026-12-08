# Barman IPC 기반 offline 보관본

양손 로봇이 재료를 잔에 계량하고 셰이커에서 섞어 주문된 잔에 따른다. Offline 모델은 IPC 2011 Barman의 12개 행동과 인자 순서, 물리적 전제조건과 효과를 사용한다. 프로젝트 방식에 맞춰 타입을 단항 fact로 풀고, 각 행동에 지속시간과 손·용기의 점유 구간을 부여했다. p1–p3은 프로젝트용 소형 주문이다. [IPC 2011 Barman 원본](https://github.com/aibasel/downward-benchmarks/blob/master/barman-opt11-strips/domain.pddl)

| 문제 | 주문 | OPTIC 계획 행동 수 | 계획 종료 시각 | 시간상 겹친 행동 쌍 |
|---|---|---:|---:|---:|
| p1 | shot1에 drink1 | 13 | 28.010초 | 2 |
| p2 | shot1에 drink1, shot2에 drink2 | 27 | 55.021초 | 5 |
| p3 | shot1과 shot2에 각각 drink1 | 14 | 30.011초 | 2 |

2026-11-25에 OPTIC `-N`으로 구한 계획을 프로젝트 검사기로 재생해 목표와 시간 조건을 확인했다. 표의 시간은 계획 안에서 로봇이 작업을 끝낸 시각이다. p2에서는 shot3으로 두 주문의 재료를 계량했고, p3에서는 셰이커를 한 번 흔들어 두 잔에 나눠 따랐다. 이전 커스텀 Barman에서 측정한 값과 구분한다.

```bash
./planners/optic-cplex -N \
  benchmark/reference/barman_ipc_offline/domain.pddl \
  benchmark/reference/barman_ipc_offline/instance/p1.pddl
```

[행동별 시간과 자원](temp_time.md) · [현재 offline Barman](../../01_offline/03_barman/README.md)
