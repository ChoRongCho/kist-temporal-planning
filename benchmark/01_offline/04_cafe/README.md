# Cafe FO

입력은 `domain.pddl`, `instance/p1.pddl`–`p3.pddl`이다. [행동·시간·양팔 자원·변환 내역](temp_time.md)을 따른다.

```bash
./run/run_offline.sh 04_cafe all
```

각 문제는 다른 팔이 컵을 지지하는 동안의 빠른 젓기(`stir-fast-held`), 별도로 요청된 느린 젓기(`stir-slow-task`), 냅킨 준비를 요구한다. 냅킨은 젓기 전·중·후에 준비할 수 있고, 유휴 상태의 손은 작업 도중에도 숟가락을 내려놓을 수 있다. `instructions.json`은 두 젓기 요청과 대상 컵을 설명한다. Planner 입력은 PDDL이다.

수정 후 p1–p3의 OPTIC 계획과 독립 재생 검사를 통과했다. 확률적 완전관측 입력은 `02_mdp/04_cafe`, 부분관측 입력은 `03_pomdp/04_cafe`에서 별도로 관리한다. 정적 참 `cup-on-table` 중복 목표 제거 이력은 `temp_time.md`에 기록했다.
