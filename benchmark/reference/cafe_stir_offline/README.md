# Cafe FO

입력은 `domain.pddl`, `instance/p1.pddl`–`p3.pddl`이다. [행동·시간·양팔 자원·변환 내역](temp_time.md)을 따른다.

```bash
./run/run_offline.sh 04_cafe all
```

요청된 컵마다 한 손으로 컵을 지지하고 다른 손으로 6초간 젓는다. 두 손을 쓰는 동안에는 냅킨을 준비할 손이 없으므로, 냅킨은 젓기 전후 또는 한 손이 비는 구간에 준비한다. 마지막에는 숟가락을 반환한다. [문제별 작업 요청](instructions.json)

2026-12-02 수정 후 p1–p3의 OPTIC 계획을 모두 재생해 검증했다. [OPTIC 실행 결과](../../../results/optic_fo/04_cafe_eq53m2ii/summary.json)
