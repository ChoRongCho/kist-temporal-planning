# Barman FO

입력은 `domain.pddl`, `instance/p1.pddl`–`p3.pddl`이다. [행동·시간·양팔 자원·변환 내역](temp_time.md)을 따른다.

```bash
./run/run_optic_fo.sh 05_barman_fo all
```

제공된 커스텀 입력을 프로젝트 형식으로 옮겼다. 기존 `grasp-needed`, `serve-requested` 유도 조건도 유지한다. 이전 프로젝트의 C++ 성공 주장·실행 경로는 현재 결과에 적용하지 않는다. 이번 확인은 6개 FO 입력 중 Barman 3개의 OPTIC 계획 및 원래 입력 목표의 replay다. 현재 TP-MCTS 전용 FO 배치와 POMCP 환경에는 아직 연결하지 않았다.
