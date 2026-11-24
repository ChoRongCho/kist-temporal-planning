# Barman FO

입력은 `domain.pddl`, `instance/p1.pddl`–`p3.pddl`이다. [행동·시간·양팔 자원·변환 내역](temp_time.md)을 따른다.

```bash
./run/run_optic_fo.sh 03_barman all
```

제공된 커스텀 입력을 프로젝트 형식으로 옮겼다. 2026-11-24에 `grasp-needed`를 제거해 내려놓은 용기를 다시 집을 수 있게 했다. `serve-requested` 주문 배정과 실제 손·물체 자원 조건은 유지한다. 수정 후 p1–p3의 OPTIC 계획과 독립 재생 검사를 통과했다. 확률적 완전관측 입력은 `02_mdp/03_barman`, 부분관측 입력은 `03_pomdp/03_barman`에서 별도로 관리한다.
