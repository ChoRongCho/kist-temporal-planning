# 02_mdp — TP-MCTS 실행 확인

01_offline의 인코딩 검사 다음 단계다. 여섯 도메인, 24개 문제를 `01_TP_MCTS_CPP`로 실행한다. 행동 결과를 확률적으로 뽑고, 실행 후 전체 상태를 알고 다음 행동을 선택한다. OPTIC을 먼저 실행하거나 offline 해를 입력으로 사용하지 않는다.

Tomato·Butler·Barman·Cafe는 `temporal-mdp-v1` YAML, Machine Shop·Match Cellar는 원본 PDDL과 문제별 `.config.json`을 사용한다. 원본 PDDL에 생략된 확률 효과가 config에 있으므로 두 파일을 함께 읽는다.

```bash
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/01_tomato --instances p1
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/05_machine_shop --instances p1
./run/run_tp_mcts_fo.sh --check-input --instances all
```

검사 후 03_pomdp에서 관측 불확실성을 추가하고 연구 방법을 발전시킨다.

스크립트 이름의 `fo`는 완전관측을 뜻한다. 이 단계의 입력은 확률적 전이를 유지한다. 고정 duration·마감·자원 조건·원본 UCT/PTRPG/STN 수식도 유지한다.
