# 참고용 FO·MDP 입력

현재 PO 테스트 기준은 상위 폴더의 tomato_po·butler_po·barman_po·cafe_po다. 여기에는 도메인 검증·원본 비교용 입력을 보존한다.

| 폴더 | 형식 | 문제 |
|---|---|---|
| 01_tomato_fo | 결정론적 FO PDDL | p1–p5 |
| 02_butler_fo | 결정론적 FO PDDL | p1–p5 |
| 05_barman_fo | 결정론적 양팔 FO PDDL | p1–p3 |
| 06_cafe_fo | 결정론적 양팔 FO PDDL | p1–p3 |
| 07_barman_mdp | 완전관측 확률 전이 YAML | p1–p3 |
| 08_cafe_mdp | 완전관측 확률 전이 YAML | p1–p3 |

```bash
./run/run_optic_fo.sh 01_tomato_fo p1
./run/run_optic_fo.sh 05_barman_fo all
./run/run_mdp_env.sh 08_cafe_mdp p1
```

FO 번호와 입력 내용은 유지했다. 양팔 PO에는 숨은 유한 재고·검사·보충을 추가했으므로 기존 FO/MDP와 바로 비교한 차이를 관측성의 효과만이라고 해석하지 않는다. 입력 이동 전후 해시와 과거 JSON 실행 기록은 별도로 보존한다.
