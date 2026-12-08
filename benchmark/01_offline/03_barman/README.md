# Barman

양손 로봇이 디스펜서에서 `jigger`로 재료를 계량하고, 셰이커에서 섞어 `glass`에 따른 뒤 주문에 지정된 plate에 서빙한다. `fill-jigger`는 jigger, 재료, 조작하는 손, 디스펜서의 네 인자를 받고, 그 손 하나만 사용한다. 다른 손은 별도 용기를 집거나 셰이커 뚜껑을 여는 작업을 동시에 할 수 있다. [도메인](domain.pddl)

셰이커는 뚜껑을 닫은 채 시작한다. 재료를 붓거나 `stir`할 때는 뚜껑을 열고 `shake`할 때는 닫는다. 빈 jigger나 열린 빈 셰이커는 rinser에 놓고 버튼을 누른 뒤 다시 가져온다. 셰이커 한 배치로 한 잔을 만든다.

| 문제 | `plate1`에 60초 전에 서빙 완료 | `plate2`가 열린 뒤 서빙 |
|---|---|---|
| p1 | 진토닉 `shake` | |
| p2 | 진토닉 `shake` | 토닉 주스 `stir` |
| p3 | 진토닉 `shake` | 진 주스 `shake`, 토닉 주스 `stir` |

60초에 `plate1`이 닫히고 p2·p3의 `plate2`가 열린다. 세 문제는 공통 `serve`를 사용한다.

```bash
./run/run_offline.sh 3 p1
```

[MDP 입력](../../02_mdp/03_barman/domain.yaml) · [이전 IPC 기반 offline 입력](../../reference/barman_ipc_offline/README.md)
