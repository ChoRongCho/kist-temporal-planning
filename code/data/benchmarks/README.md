# 현재 벤치마크

2026-11-19 양팔 FO·MDP·PO 입력 통합. **결정론적 FO PDDL 네 도메인, 완전관측 MDP YAML 두 도메인, PO YAML 네 도메인이 있다.** OPTIC은 네 PDDL 도메인을 실행한다. TP-MCTS 전용 FO 배치는 Tomato·Butler에 연결돼 있다. C++ 공통 환경과 원본 POMCP는 Tomato·Barman·Cafe PO를 읽는다. 양팔 MDP는 환경 재생만, Butler PO는 정의만 지원한다.

```text
benchmarks/
├── 01_tomato_fo/
│   ├── domain.pddl
│   ├── instance/p1.pddl … p5.pddl
│   └── temp_time.md
├── 02_butler_fo/
│   ├── domain.pddl
│   ├── instance/p1.pddl … p5.pddl
│   ├── temp_time.md
│   └── validation.json
├── 03_tomato_po/
│   ├── domain.yaml
│   └── instance/p1.yaml … p5.yaml
├── 04_butler_po/
│   ├── domain.yaml
│   └── instance/p1.yaml … p5.yaml
├── 05_barman_fo/
│   ├── domain.pddl
│   ├── instance/p1.pddl … p3.pddl
│   └── temp_time.md
├── 06_cafe_fo/
│   ├── domain.pddl
│   ├── instance/p1.pddl … p3.pddl
│   └── temp_time.md
├── 07_barman_mdp/
│   ├── domain.yaml
│   └── instance/p1.yaml … p3.yaml
├── 08_cafe_mdp/
│   ├── domain.yaml
│   └── instance/p1.yaml … p3.yaml
├── 09_barman_po/
│   ├── domain.yaml
│   └── instance/p1.yaml … p3.yaml
├── 10_cafe_po/
│   ├── domain.yaml
│   └── instance/p1.yaml … p3.yaml
└── fixtures/
    └── 01_tomato_harvesting/
```

| 번호 | 도메인 | 현재 조건 | 인스턴스 |
|---|---|---|---|
| 01 | [tomato_fo](01_tomato_fo/temp_time.md) | 완전관측, 고정 duration, 돌발 이벤트 없음 | p1–p5, 수확·폐기·포장·급수·벌통 |
| 02 | [butler_fo](02_butler_fo/temp_time.md) | 완전관측, 고정 duration, 돌발 이벤트 없음 | p1–p5, 식사·장보기·설거지·빨래·청소 |
| 03 | [tomato_po](03_tomato_po/domain.yaml) | 위치·줄기 소속·익음·상품성 부분관측, 고정 duration, 범주형 확률 전이·정확 관측 | FO p1–p5에 일대일 대응하는 YAML 정의 |
| 04 | [butler_po](04_butler_po/domain.yaml) | 부엌 외 방 청결 부분관측, 고정 duration, 범주형 확률 전이·정확 관측 | FO p1–p5에 일대일 대응하는 YAML 정의 |
| 05 | [barman_fo](05_barman_fo/temp_time.md) | 완전관측, 결정론적 전이, 고정 duration, 외생 이벤트 없음, 양팔 자원 | 제공된 p1–p3, 음료 제조·서빙·손 간 전달 |
| 06 | [cafe_fo](06_cafe_fo/temp_time.md) | 완전관측, 결정론적 전이, 고정 duration, 외생 이벤트 없음, 필수 양팔 중첩 | 제공된 p1–p3, 컵 지지·젓기·냅킨 |
| 07 | [barman_mdp](07_barman_mdp/domain.yaml) | 완전관측, 성공 0.9 / 실패 0.1, 고정 duration, 외생 이벤트 없음 | FO p1–p3에 대응하는 확률 효과·C++ 환경 |
| 08 | [cafe_mdp](08_cafe_mdp/domain.yaml) | 완전관측, 성공 0.9 / 실패 0.1, 고정 duration, 외생 이벤트 없음 | FO p1–p3에 대응. 지지 결과는 시작 시 확정 |
| 09 | [barman_po](09_barman_po/domain.yaml) | 병별 잔량 부분관측, 사용 시 차감, 검사·새 병 교체 | p1–p3, 기계 동작 확률 0.9/0.1, 정확 관측 |
| 10 | [cafe_po](10_cafe_po/domain.yaml) | 냅킨 재고 부분관측, 검사·보충과 6초 협동 작업 | p1–p3, 지지 결과는 시작 시 관측 |

`temp_time.md`는 규칙 및 변경 기록이고 실행 입력은 PDDL이다. 집사 p3의 현재 의류는 2벌이다. 기존 `validation.json`은 OPTIC 및 참조 일정의 과거 기록이며 C++ 온라인 성공 기록으로 재사용하지 않는다.

## 실행

```bash
# Offline: 상단 BENCHMARK·INSTANCES 수정 또는 도메인/문제를 인자로 지정
./run/run_optic_fo.sh
./run/run_optic_fo.sh 05_barman_fo all
./run/run_optic_fo.sh 06_cafe_fo p1 p2 p3

# Online: 상단 BENCHMARKS·INSTANCES·탐색/자원 제한 수정
./run/run_tp_mcts_fo.sh

# 집사 p1만 실행
./run/run_tp_mcts_fo.sh --benchmarks 02_butler_fo --instances p1

# 토마토 한 인스턴스만 사용하는 기존 편의 실행기
./run/run_tomato_online.sh

# 같은 FO PDDL에서 원본 Python C_MCTS와 C++ 비교
./run/compare_tp_mcts_fo.sh

# Tomato PO: 기본 p1. 상단 INSTANCE 수정, 기존 POMCP C++ 코어 사용
./run/run_pomcp_cpp.sh
./run/run_pomcp_cpp.sh --check-input
```

C++ 바이너리는 먼저 빌드해야 한다. [빌드·원본 비교·실행 계약](../../01_TP_MCTS_CPP/README.md)을 따른다. 2026-11-10부터 `--online`은 원본 TP-MCTS의 start/end·STN·PTRPG·root-interval을 사용한다. 숫자는 유한 Boolean 상태로, 공개 TIL은 고정 시각 dummy action으로 변환한다. 원본 가정대로 탐색 중 모델 시간은 정지하며 실제 결정 응답 5초 제한은 유지한다. 기존 PDDL의 목표·시간창·행동시간을 완화하지 않는다. 이전 UCT·도메인 휴리스틱은 명시적 `--experimental-online`이며 과거 결과와 구분한다. 아직 PO 실행기는 아니다.

온라인 배치는 인스턴스를 순서대로 실행하고 `code/results/tp_mcts_fo/<실행폴더>/`에 입력 해시·설정·상태 표, 개별 로그·계획·전체 결정 기록을 남긴다. 성공 시 두 실행 기록 재생 검사를 수행한다. 시간/단계 한도 내 실패는 해 없음의 증명이 아니다. 검사는 프로젝트 PDDL 부분집합에 대한 자체 검사이며 VAL 인증은 아니다.

원본/C++ FO 비교는 `code/results/tp_mcts_fo_comparison/<실행폴더>/`에 따로 저장한다. 원본은 현재 수량·TIL PDDL을 직접 읽지 못하므로 공통 Boolean 입력과 초 단위 PTRPG·달력/STN 실행 어댑터를 사용한다. 원본의 MCTS·MDP·PTRPG 소스는 수정하지 않는다. 입력 준비 한도와 에피소드 검색 한도는 별도이며, 준비 한도 초과는 `preprocessing_timeout`으로 기록한다. [비교 스크립트](../../../run/compare_tp_mcts_fo.sh) 상단의 도메인·인스턴스·예산을 수정할 수 있다. `--resume --output <기존폴더>`는 입력·설정이 같고, C++의 경우 바이너리 SHA-256까지 같은 완료 결과만 보존한다. 바이너리 해시가 없는 예전 C++ 결과는 다시 실행한다.

[2026-11-11 두 FO 도메인 비교 기록](../../results/tp_mcts_fo_comparison/compare_a9ue430p/REPORT.md)은 양쪽의 동일 입력 해시, 준비/검색 시간, 결정 횟수와 중단 이유를 기록한다. PO 실행 실험이나 논문의 반복 성공률 재현과 구분한다.

이 비교에서 발견한 집사 p1의 STN 정지에 대해 직후 적용했던 밀리초 격자·범위 제한 수정은 철회했다. 현재는 [원본 Fraction 수 연산을 이식한 구현](../../results/tp_mcts_fraction_port_20261111/REPORT.md)을 사용한다. 임의 시간 정밀도 제한이나 조건 완화는 없다. 기존 표는 당시 바이너리의 결과로 유지하며 전체 FO 목표 완주 검증과 구분한다.

```bash
# 원본 PDDL과 계획을 직접 대조
python3 code/tools/validate_fo_plan.py \
  code/data/benchmarks/02_butler_fo/domain.pddl \
  code/data/benchmarks/02_butler_fo/instance/p1.pddl \
  <실행폴더>/plan.txt

# PO YAML의 FO 대응·초기 belief·관측 정의 검사: 실제 PO 정책 실행은 아님
python3 code/tools/check_po_drafts.py
```

## 양팔 FO 입력 — Barman / Cafe

제공된 `barman`, `cafe` 폴더를 `05_barman_fo`, `06_cafe_fo`로 옮기고 각 p1–p3를 `instance/`에 배치했다. 기존 규칙에 맞춰 `:types`를 category fact·행동 조건으로 바꿨으며, 동적 부정 조건은 보완 fact로 표현한다. 행동 시간·작업 효과·양팔 점유를 유지했다. 원래 들어 있던 유도 조건도 보존했으며 각 `temp_time.md`에 범위를 명시한다.

Cafe의 정적 참 `cup-on-table`은 현재 OPTIC의 비정상 종료를 유발해 중복 목표에서만 제외했다. 초기 상태에서 참이고 모든 행동이 보존하므로 컵 배치 요구는 유지된다. 여섯 계획 모두 **원래 typed 입력의 전체 목표를 포함한 replay**도 통과했다. Cafe p1–p3에는 네 종류의 젓기 요청이 모두 있으며 컵 수만 달라진다. 새 문제 p4·p5나 근무 마감은 추가하지 않았다.

[행동·자원·동시 실행 검사기](../../tools/check_dual_arm_fo.py)를 사용할 수 있다.

```bash
python3 code/tools/check_dual_arm_fo.py \
  code/data/benchmarks/06_cafe_fo/domain.pddl \
  code/data/benchmarks/06_cafe_fo/instance/p1.pddl \
  <실행폴더>/p1.plan
```

[6개 OPTIC 계획·원본 대조·변환 기록](../../results/dual_arm_fo_20261119_rd1_zxql/REPORT.md). 현재 확인 범위는 FO offline 입력과 계획이다. POMCP 모델·환경 연결, `__advance__` 변경, TP-MCTS 탐색 성공은 이번 결과에 포함하지 않는다.

## 완전관측 확률 전이 — 양팔 MDP

`07_barman_mdp`, `08_cafe_mdp`는 각 FO 문제의 객체·초기 상태·목표·duration을 유지하는 `temporal-mdp-v1` YAML이다. 모든 행동에 성공 0.9 / 실패 0.1을 둔다. Cafe의 `hold-cup`은 시작 시 결과를 확정하고 성공할 때만 `cup-held`를 만든다. 그 외 행동은 종료 시 결과를 정하며 실패하면 자신의 시작 예약을 복구한다. `stir-slow-task`는 시도마다 냅킨 완료 기록을 초기화해 새 시도에서도 부가 작업을 요구한다.

상태 전체를 공개하며 hidden state·belief·sensing은 없다. C++ 공통 환경에서 입력 검사와 명령 재생을 지원한다. 현재 탐색 planner는 연결하지 않았다. [전이·동시 실행·실패·검증 가이드](../../../docs/guideline/STOCHASTIC_FO_DUAL_ARM.md)를 따른다.

```bash
./run/run_mdp_env.sh 07_barman_mdp p1
./run/run_mdp_env.sh 08_cafe_mdp p1
./run/run_mdp_env.sh 08_cafe_mdp p1 --replay <commands.json> --seed 0
```

## 양팔 PO — 유한한 숨은 재고

`09_barman_po`, `10_cafe_po`는 병 잔량과 냅킨 재고를 숨긴 PO 확장이다. 재고는 행동으로 소모되며 매 행동마다 새로 뽑지 않는다. 부족한 재고도 작업을 시도할 수 있어 적용 가능 행동에서 정답이 새지 않는다. 검사·보충은 선택 가능한 행동이며 rollout 규칙으로 강제하지 않는다. [PO 여부·전이·관측·가정·실행 가이드](../../../docs/guideline/PARTIALLY_OBSERVED_DUAL_ARM.md)를 따른다.

```bash
./run/run_po_env.sh 09_barman_po p1
./run/run_po_env.sh 10_cafe_po p1
```

C++ 환경 재생과 원본 POMCP의 `random`/`tree`를 연결했다. 숨은 재고가 전이로 바뀌므로 기존 초기-factor 필터는 적용하지 않는다. 초기 0/1/2회분은 Barman에서 각각 1/3, Cafe의 재고 있음/없음은 각각 1/2다. 모두 초안 가정이다. 07/08에 재고 제약과 복구 행동을 추가한 물리 모델이므로, 07/08과의 직접 성능 차이를 관측성만의 차이라고 해석하지 않는다.

## Tomato / Butler PO 도메인·문제 정의

`03_tomato_po`와 `04_butler_po`에는 각각 **`domain.yaml`과 `instance/p1.yaml`–`p5.yaml`만** 둔다. 별도 robot/private JSON, 실행 시간 계약, 알고리즘 설정, landmark 주석은 두지 않는다. 초기 불확실성과 관측을 표현하기 위해 프로젝트용 YAML 형식을 사용하며, 표준 PDDL이나 기존 OPTIC 입력이라고 부르지 않는다.

| 문제 | Tomato 줄기 | Tomato 개체 | Tomato 상자 | Butler 방 | Butler 의류 |
|---|---:|---:|---:|---:|---:|
| p1 | 2 | 6 | 1 | 3 | 1 |
| p2 | 2 | 12 | 2 | 3 | 2 |
| p3 | 3 | 21 | 3 | 3 | 2 |
| p4 | 4 | 30 | 3 | 4 | 3 |
| p5 | 4 | 40 | 4 | 5 | 3 |

모든 인스턴스의 **객체, 실제 초기 물리 상태, 수량·자원, 시간창, 목표**는 같은 번호의 FO 문제와 같다. 기존 물리 행동의 효과·duration을 유지하며, Tomato의 `pick_tomato`에는 숙도 검사 완료 조건 `ripeness-detected`를 추가했다. Tomato에는 `inspect_ripeness` 2초·`scan_quality` 3초, Butler에는 `inspect_room` 5초를 추가했다. `inspect_ripeness`가 종료되면 관측과 함께 공개 검사 기록이 생긴다. 검사 전이거나 결과가 덜 익음이면 수확할 수 없다. Tomato의 `navigate`에는 도착 위치의 토마토 존재 여부를 알려주는 관측을 추가했으며 이동시간은 여전히 25초다. 2026-11-19부터 PO 물리 행동에 성공 0.9 / 실패 0.1 분포와 정확한 종료 결과 관측을 추가했다. 센서 오류·새 외생 이벤트는 아직 없다. p2와 p3의 Butler 객체 수는 같지만 실제 초기 방 청결 상태가 다르다.

Tomato 보상은 `pick_tomato` 정상 완료 +10, `discard_tomato` 정상 완료 +10이다. 2026-11-18부터 제약 위반·목표 미달 근무 종료·dead end의 실패 전환에 `reward_model.failure_penalty`인 -100을 한 번 적용한다. 실패 이후 absorbing 전이는 0이며, 나머지 행동도 0이다. 추가 목표 보너스·시간 비용은 없다. 익었지만 썩은 개체는 수확과 폐기로 총 20점을 받을 수 있다. 기존 물리 목표는 그대로 유지한다. [숙도 검사·끝점 처리·보상 규칙](../../../docs/guideline/TOMATO_PO_EXECUTION.md)을 따른다.

Tomato는 **전체 토마토 개체·총수와 줄기/통로의 위치는 알지만, 어느 토마토가 어느 줄기·위치에 있는지는 모른다.** `tomato-at`뿐 아니라 위치를 간접적으로 드러내는 `on-stem`도 숨긴다. `navigate` 종료 시 도착 위치에 아직 나무에 달린 토마토의 목록을 자동으로 관측한다. 해당 위치에 없는 개체라는 정보도 얻지만, 방문하지 않은 위치를 직접 관측한 것으로 처리하지 않는다. 익음과 상품성은 이 관측에 포함되지 않으며 별도 검사를 사용한다. 후보 위치와 총수를 이용한 논리적 위치 추론은 가능하다.

### YAML 의미

- `domain.yaml`: `predicates`, `numeric_fluents`, `actions`를 정의한다. 매개변수는 untyped이며 객체 구분은 전제조건의 category predicate를 사용한다. 조건·효과의 각 목록은 논리곱이고, `at_start`·`over_all`·`at_end`의 시간 의미는 원래 PDDL과 같다. 고정 duration은 초 단위 수, 이동시간 같은 표현식은 PDDL 문법의 문자열이다. 원래 전제조건을 만족하지 않는 행동에 임의 실패 전이나 self-loop를 추가하지 않았다.
- Tomato의 `execution_semantics.endpoint_policy: finish_then_start`는 행동 완료 효과·관측을 처리한 뒤 같은 모델 시각에서 다음 행동을 시작하도록 한다. 10초에 생긴 `hand-empty`를 다음 집기가 10초에 사용할 수 있다. 최소 대기시간과 이를 위한 `advance`는 없다. `advance`는 행동 종료나 명시한 달력 변경 시각으로 진행한다. 진행 중 행동의 불변조건과 동시 종료·달력 변경의 충돌은 검사한다. Env와 생성 모델에 같은 규칙을 적용하고, duration·달력을 정확히 표현하는 정수 tick을 사용한다.
- 행동의 `observation`은 행동 **종료 시각**의 `fluents`별 실제 Boolean 값을 반환한다. `exact_boolean_values`는 오류 없는 관측 모델이다. 관측은 토마토의 실제 숙도·상품성을 바꾸지 않는다. `inspect_ripeness` 종료 효과의 `ripeness-detected`는 공개 검사 기록이다. `quantified_parameters`는 category predicate를 만족하는 모든 객체에 매개변수를 바인딩하며, `filter`를 만족하는 바인딩만 관측한다. Tomato의 이동 관측은 아직 `on-vine`인 개체만 대상으로 한다. 원래 FO의 `tomato-at`은 수확 후에도 남는 원산지 사실이므로, 이 filter가 수확한 토마토를 다시 발견하는 것을 막는다.
- 문제의 `initial_state.public_facts`와 `numeric_values`는 로봇의 초기 공개 정보다. `hidden_facts`는 **해당 FO와 동일한 실제 환경 정답**이며 로봇에게 관측으로 제공하지 않는다. 환경의 전체 초기 상태는 public/hidden facts의 합집합이다. 정답을 파일에 포함한 것과 로봇이 이를 아는 것은 다르다.
- `initial_belief.independent_groups`는 공개된 초기 확률 모델이다. `parameter`를 각 `objects`에 치환해 서로 독립인 유한 상태 변수를 만든다. 각 alternative는 나열한 group `fluents` 중 `true_fluents`만 참으로 두고 나머지는 거짓으로 둔다. **Belief 그룹에 속한 fluent는 public 목록에 없다는 이유로 알려진 거짓으로 해석하지 않는다.** 그룹 바깥의 명제는 공개 초기 상태의 closed-world 규칙을 따른다.
- 초기 prior는 우선 **Tomato 개체별 세 상태 각각 1/3**, **Butler의 부엌 외 방별 두 상태 각각 1/2**인 초안값이다. Tomato는 익고 신선함 / 덜 익고 신선함 / 익고 썩음이며, 덜 익은 개체는 FO와 같이 처음부터 물리적으로 `resolved`다. Tomato의 위치는 별도 독립 그룹으로, 각 개체가 후보 줄기 중 하나에 속할 확률을 균등하게 둔다. `on-stem`과 `tomato-at`을 하나의 alternative에 함께 넣어 줄기 위치와 모순되는 particle이 생기지 않게 한다. Butler는 정리·청소 완료 / 어질러지고 청소 미완료다. 실제 클래스별 개수·줄기별 토마토 수·실제 방 상태는 prior에 공개하지 않는다.
- `timed_initial_literals`와 `goal`은 FO에서 그대로 가져온 공개 달력과 물리 목표다. Landmark나 휴리스틱은 모델에 포함하지 않는다.

실제 환경은 FO와 같은 고정 정답으로 두었다. 독립 prior에는 이 정답 외에 물품 수량이나 deadline 때문에 목표가 불가능한 세계도 포함될 수 있다. **모든 prior 세계의 해결 가능성을 보장하지 않는다.** Tomato 실행기는 초기 particle을 공개 prior에서 표본 추출하며 실제 정답 주입이나 feasibility 필터링을 하지 않는다. 현재 환경 연결 검증과 POMCP 성공률 실험은 구분한다. [실행·검증 범위](../../09_POMCP_cpp/README.md)를 따른다.

정의 검사기는 10개 문제의 FO 대응, 명시한 숙도 검사 조건 추가 이외의 물리 행동 보존, 보상, 확률합, 정답의 prior 포함, hidden 정보 분리와 sensing 참조를 확인한다. Tomato는 검사 전 수확 금지·검사 음성 시 수확 금지, 위치가 줄기 소속으로 새지 않는지, 도착 관측의 양성·음성 결과가 위치 prior와 양립하는지, 수확한 과실이 재발견되지 않는지도 확인한다. 명령 이름 `check_po_drafts.py`는 기존 사용법을 위해 유지했고, PyYAML은 루트 requirements에 포함했다.

## 테스트 입력

`fixtures/01_tomato_harvesting`는 `code/tests/test_sensing.py`가 사용하는 소형 관측·실행 계약 테스트 입력이다. FO 실험 도메인으로 세지 않는다.

## 제거·이동 내역

| 이전 항목 | 처리 |
|---|---|
| `tomato_fo`, `butler_fo` | `01_tomato_fo`, `02_butler_fo`로 변경. PDDL 내용·해시 보존 |
| `tomato_online` | FO p1과 의미가 같은 중복 입력을 통합. 복사본은 결과 아카이브로 이동 |
| `tomato_shift_draft` | 이전 설계는 결과 아카이브로 이동 |
| `tomato_po`, `burtler_po` → `drafts/01_tomato_po`, `drafts/02_butler_po` | 2026-11-09 이동·철자 통일 후, 2026-11-17 기존 PDDL+JSON 초안 제거. `03_tomato_po`, `04_butler_po`의 YAML p1–p5 정의로 교체 |
| `tomato_harvesting` | 삭제하지 않고 테스트용 `fixtures/`로 이동 |
| `tp_hosting_1`, `tp_conc`, `tp_stuck_car_1`, `tp_nasa_rover_1`, `tp_machine_shop_2` | 원본과 바이트 동일함을 확인한 중복 사본 삭제. `code/data/paper` 원본 유지 |

다섯 논문 입력의 원본은 각각 `paper/03_hosting_1`, `paper/15_conc`, `paper/01_stuck_car_1`, `paper/04_nasa_rover_1`, `paper/07_machine_shop_2`다. 확률 효과·grounding·deadline이 `config.json`에도 있는 native bundle이므로 새 FO 실행기에 PDDL만 넣어 같은 문제라고 간주하지 않는다.

이동 전 입력과 경로·해시 기록: [정리 기록](../../results/benchmark_cleanup_20261109_x9j6e7uj/migration.json). 과거 `code/results` 로그와 연구주제 문서는 수정하지 않았다. 옛 경로는 이 표를 통해 해석한다.

### 행동별 transition distribution

Tomato PO는 행동마다 범주형 전이분포를 가진다. 물리 행동 14개는 성공 0.9 / 실패 0.1이며 종료 응답에서 결과를 관측한다. navigate의 실패는 출발 위치와 다른 연결된 위치에 균등 배분한다. 나머지는 실패 시 전체 duration을 소모하고 작업 효과 없이 시작 자원을 복구한다. 급수 실패는 즉시 재시도 가능하며, 성공한 버튼 종료 후 1800초에 다시 급수할 수 있다. 고정 급수 보조행동 3개와 그 보조 fact는 제거했다. 센싱은 확률 1이다.

Butler는 20개 행동에 행동별 확률 전이·종료 결과 관측을 명시한다. 고정 시간 보조행동 내부의 기동·사이클·물걸레 10개 단계와 `_process` 보조행동 5개, 센서 1개는 확률 1이다. Butler native 어댑터는 미연결이므로 실행 검증은 아직 없다. 정의 검사는 FO 초기 물리세계·목표·duration·조건과 nominal 효과를 대조하며, Tomato의 성공 조건부 급수는 별도로 검사한다.
### Butler PO 전이분포 — 2026-11-19

[04_butler_po/domain.yaml](04_butler_po/domain.yaml)에 Tomato와 같은 `transition: {timing: at_end, observe_outcome, outcomes}` 형식으로 기록한다. 다음 값은 측정된 신뢰도가 아닌 **벤치마크용 설계 가정**이다. p1–p5의 초기 상태·수량·목표·시간창 및 모든 행동의 duration·조건·nominal 효과는 유지한다.

| 성공확률 | 행동 |
|---|---|
| 0.90 | `prepare_ingredients` |
| 0.95 | `navigate`, `pick_up`, `plate_meal`, `load_dishwasher`, `unload_dishwasher`, `collect_laundry`, `load_washer`, `transfer_to_dryer`, `unload_dryer`, `fold_laundry`, `collect_groceries`, `tidy_room`, `vacuum_room` |
| 0.98 | `put_down`, `store_clean_dishes`, `store_laundry`, `store_groceries` |
| 0.99 | `turn_off_stove`, `pay_for_groceries` |
| 1.00 | `start_cooking`, `cooking_cycle`, `start_dishwasher`, `dishwashing_cycle`, `start_washer`, `washing_cycle`, `start_dryer`, `drying_cycle`, `mop_floor`, `floor_drying`; 보조 `_process` 5개와 `inspect_room` |

이동은 목표 위치 확률 0.95, 출발 위치에 남거나 목표 외의 연결된 위치로 가는 결과들에 총 0.05를 균등 배분한다. 실제 위치와 결과 label은 종료 응답에서 정확히 관측한다. 집고 있던 물건은 그대로 유지한다.

그 외 확률적 행동은 성공 시 기존 작업 효과를 적용하고, 실패 시 전체 duration을 소모한 뒤 작업 효과 없이 시작 예약을 복구한다. 예를 들어 재료 준비 실패는 예약한 식재료 1회분을 돌려주고 `prepared`를 만들지 않는다. 적재·수납 실패도 물건과 용량 수치를 보존한다. 시간창이 남아 있고 전제조건이 유지되면 재시도할 수 있다. 평범한 행동 실패 자체는 제약 위반이 아니다.

기존 `_process`는 내부 기동·사이클의 성공을 고정된 종료 시각에 요구한다. 내부 단계를 독립적으로 실패시키면 재시도와 고정 종료 의무가 충돌하므로, 이번 분포에서는 이들 10개 내부 단계를 퇴화분포(확률 1)로 명시한다. 이 단계까지 확률화하려면 과정의 중단·재시작과 시간 모델을 함께 설계해야 한다. 성공률을 높이기 위한 planner 예외처리는 없다.

Tomato와 같은 실행 선언(`finish_then_start`, 독립 이벤트 동시 처리)과 보상 기본값 0·제약 실패 벌점 -100을 명시한다. 물리 행동별 완료 보상은 기존 0이다. 센서 오류 분포는 추가하지 않는다.

`check_po_drafts.py`는 두 PO 도메인의 확률 질량, FO nominal 효과·조건·duration 및 p1–p5 초기세계·목표를 대조한다. **Butler 전체 native 어댑터는 아직 미연결**이다. 이동·재료 준비의 격리 fixture는 공통 C++ 엔진에서 확인하지만, 이를 Butler 전체 실행 성공으로 보고하지 않는다.
