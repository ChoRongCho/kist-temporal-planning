# Cafe FO

입력은 `domain.pddl`, `instance/p1.pddl`–`p3.pddl`이다. [행동·시간·필수 양팔 중첩·변환 내역](temp_time.md)을 따른다.

```bash
./run/run_optic_fo.sh 06_cafe_fo all
```

각 문제는 네 종류의 젓기와 냅킨 준비를 모두 요구한다. 컵 지지 구간 안의 fast-held, slow-task 구간 안의 냅킨 준비를 검사했다. `instructions.json`은 요청 설명 자료이며 planner는 PDDL을 읽는다. 원래의 작업 완료 flag·숟가락 반환 조건은 유지했다. 정적 참 `cup-on-table` 중복 목표 제거 이유는 `temp_time.md`에 기록했다.

이전 프로젝트의 C++ 성공 주장·실행 경로는 현재 결과에 적용하지 않는다. 이번 확인은 OPTIC 계획 및 원래 입력 전체 목표의 replay다. 현재 TP-MCTS 전용 FO 배치와 POMCP 환경에는 아직 연결하지 않았다.
