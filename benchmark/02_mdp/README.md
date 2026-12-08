# 02_mdp — TP-MCTS 실행 확인

01_offline의 인코딩 검사 다음 단계다. 여섯 도메인, 24개 문제를 `tp_mcts`로 실행한다. 행동 결과를 확률적으로 뽑고, 실행 후 전체 상태를 알고 다음 행동을 선택한다. OPTIC을 먼저 실행하거나 offline 해를 입력으로 사용하지 않는다.

Tomato·Butler·Barman·Cafe는 `temporal-mdp-v1` YAML을 사용한다. Machine Shop과 Match Cellar는 PDDL과 확률 효과를 담은 문제별 `.config.json`을 함께 읽는다. Machine Shop은 같은 기계에서 가공 작업을 하나씩 실행한다.

Cafe의 실행 번호는 `4`다. 쟁반 서빙 p1–p3을 사용한다. [Cafe 행동과 문제 구성](04_cafe/README.md)

Barman의 실행 번호는 `3`이다. jigger, 셰이커 뚜껑, rinser와 plate를 사용하는 [offline Barman](../01_offline/03_barman/README.md)을 기반으로 한다. p1은 shaken cocktail 한 잔, p2는 shaken 한 잔과 stirred 한 잔, p3는 shaken 두 잔과 stirred 한 잔을 서빙한다. jigger를 든 손 하나로 디스펜서를 사용한다. 모든 물리 행동은 종료 시 성공 0.9와 실패 0.1을 적용한다. 진토닉은 60초 전에 plate1에 올려야 한다. 60초의 Timed Initial Literal이 plate1을 닫고 p2·p3의 plate2를 연다.

```bash
./run/run_mdp.sh --benchmarks 02_mdp/01_tomato --instances p1
./run/run_mdp.sh --benchmarks 02_mdp/05_machine_shop --instances p1
./run/run_mdp.sh --check-input --instances all
```

검사 후 03_pomdp에서 관측 불확실성을 추가하고 연구 방법을 발전시킨다.

스크립트 이름의 `fo`는 완전관측을 뜻한다. 이 단계의 입력은 확률적 전이를 유지한다. 행동의 duration과 deadline은 benchmark 입력에서 정한다.
