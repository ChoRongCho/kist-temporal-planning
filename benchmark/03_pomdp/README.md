# 03_pomdp — 부분관측 연구 방법 발전

01_offline의 인코딩 검사와 02_mdp의 TP-MCTS 실행 확인을 거친 뒤 연구를 발전시키는 단계다. 여섯 도메인, 24개 문제다. 전체 상태 대신 관측을 받아 belief를 갱신한다. 환경 정답은 실제 전이를 생성할 때만 사용한다. 도메인 번호는 02_mdp/와 같다.

```bash
./run/run_pomdp.sh --benchmarks 03_pomdp/01_tomato --instances p1
./run/run_pomdp.sh --check-input --instances all
```

공통 기준은 POMCP random rollout·tree belief 갱신이다. Tomato의 PTRPG/STN·reachable 갱신 실험은 별도 옵션이며 전체 도메인에 자동 적용하지 않는다. Machine Shop·Match Cellar에는 원본 MDP에 없는 검사 행동과 중간 보상이 있으므로 비교 시 이 차이도 기록한다.
