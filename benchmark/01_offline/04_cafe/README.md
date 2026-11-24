# Cafe FO

입력은 `domain.pddl`, `instance/p1.pddl`–`p3.pddl`이다. [행동·시간·양팔 자원·변환 내역](temp_time.md)을 따른다.

```bash
./run/run_optic_fo.sh 04_cafe all
```

각 문제는 네 종류의 젓기와 냅킨 준비를 모두 요구한다. 2026-11-24에 냅킨 준비와 느린 젓기 사이의 강제 의존성, 모든 작업이 끝나야 숟가락을 반환할 수 있던 조건을 제거했다. 냅킨은 젓기 전·중·후에 준비할 수 있고, 유휴 상태의 손은 작업 도중에도 숟가락을 내려놓을 수 있다. 컵 지지가 필요한 fast-held의 지지 구간·손·컵 자원 제약은 유지한다. `instructions.json`은 요청 설명 자료이며 planner는 PDDL을 읽는다.

수정 후 p1–p3의 OPTIC 계획과 독립 재생 검사를 통과했다. 확률적 완전관측 입력은 `02_mdp/04_cafe`, 부분관측 입력은 `03_pomdp/04_cafe`에서 별도로 관리한다. 정적 참 `cup-on-table` 중복 목표 제거 이력은 `temp_time.md`에 기록했다.
