# 01_offline — 인코딩 무결성 확인

여섯 도메인, 24개 문제다. `domain.pddl`과 `instance/pN.pddl`을 OPTIC-CPLEX로 실행해 결정론적 시간 계획을 먼저 확인한다. 파싱·목표 도달과 함께 나온 계획의 시작/유지/종료 조건·효과·자원·마감을 재생 검사한다. 다음 단계는 `02_mdp`의 TP-MCTS 실행이다.

```bash
./run/run_optic_fo.sh 01_offline p3   # 여섯 도메인의 p3
./run/run_optic_fo.sh 01_offline all  # 여섯 도메인의 전체 24개 문제
./run/run_optic_fo.sh 05_machine_shop all
./run/run_optic_fo.sh 06_prob_match_cellar all
python3 code/tools/validate_fo_plan.py <domain.pddl> <instance.pddl> <plan.txt> <validation.json>
```

상단 `BENCHMARK="01_offline"`은 전체 단계 선택이다. `INSTANCES=("p3")`이면 도메인별 p3, `("all")`이면 각 도메인의 실제 문제 목록을 실행한다. 개별 번호를 지정하면 모든 선택 도메인에 그 파일이 있어야 하며, 누락·중복은 실행 전에 검사한다. 도메인 하나만 지정하는 기존 방식도 유지한다.

전체 단계 실행은 `code/results/optic_fo/01_offline_<실행번호>/`에 결과를 모은다. `<도메인>/pN.log`·`pN.plan`으로 구분하고, 상위 `summary.json`에 전체 결과를 저장한다. 실패·시간 초과가 있어도 나머지 문제는 계속 실행하며 `Ctrl+C`는 현재 실행을 종료하고 뒤의 문제는 실행하지 않는다.

Machine Shop p1–p3, Prob Match Cellar p1–p5는 원본 PDDL/config의 **조건별 최대 확률 결과 고정** 버전이다. 수리 성공 0.7을 성공으로, 침지 도장은 0.57 결과(도장 성공·도료 잔여 있음)로 고정한다. 이동은 각 탑재 조건에서 0.9의 의도한 목적지 도착을 선택한다. 선택한 결과의 효과를 PDDL에 포함하므로 실행 시 config가 필요하지 않다. 이는 원본 확률 모델 자체가 아니다.

원본 duration·효과·자원·목표·허용 grounding·마감 27/10을 유지한다. `:types` 없이 category fact로 구분한다. 원본 이동의 상태별 분포는 종료 조건별 행동으로 나눴다. OPTIC이 음수 종료 조건을 거부하므로 `not-on`이라는 명시적 반대 fact를 두고, `on`을 변경할 때 함께 갱신한다. 조건을 삭제한 것이 아니다. 마감은 hard `within` 제약이며 무시하거나 뒤로 옮기지 않는다.

2026-11-24 감사에서 원본 컴파일러가 추가하던 `inExecution` 실행 제약이 offline 변환에서 빠진 것을 수정했다. 원본의 시작·종료 제약을 그대로 추출해 ground operation별 수치 카운터와 정적 binding fact로 표현한다. 동일 작업의 중복 실행과 원본에서 금지한 작업 충돌을 막고, 독립 작업의 병행은 허용한다. `grind_x0_m0`처럼 이름에 grounding이 포함되지만 실제 객체·작업시간·목표는 같다. 별도 스케줄 정책이나 가상 물리 객체를 추가하지 않는다. `provenance.json`의 `execution_guards`에서 원본과 대조할 수 있다.

동일 감사에서 Barman의 재파지 제한, Cafe의 숟가락 반환·냅킨 준비 순서 제한을 제거하고 Tomato의 토마토 운반·포장대 임시 보관·바닥 바구니 투입을 반영했다. 손에 든 바구니의 이동 금지와 실제 팔·용기 자원 제약은 유지한다. 이 수정은 offline 입력에 적용했으며 MDP/POMDP 모델·탐색 알고리즘을 변경하지 않았다.

새 8개는 OPTIC 해 발견과 독립 재생 검사 모두 통과했다. 이 결과가 MDP/POMDP의 확률적 성공을 보장하지는 않는다. 기존 네 Offline과 MDP에는 일부 작업 인코딩 차이가 남아 있으므로 정보·전이 조건만의 효과를 비교할 때는 이를 통제한다.

재생성: `PYTHONPATH=code/01_TP_MCTS_CPP python3 -m tp_mcts_cpp.export_offline_paper`. 원본은 수정하지 않는다. 도메인별 `provenance.json`에 모든 조건·ground action의 결과 선택과 원본 해시를 기록한다.
