# 실행 벤치마크

환경 조건과 실행 방식을 세 단계로 구분한다. **01_offline에서 인코딩 무결성 확인 → 02_mdp에서 TP-MCTS 실행 확인 → 03_pomdp에서 연구 방법 발전** 순서로 진행한다.

| 단계 | 관측 | 전이 | 계획·실행 | 실행기 |
|---|---|---|---|---|
| [01_offline](01_offline/README.md) | 완전관측 | 결정론적 | 실행 전에 시간 계획 생성 | OPTIC-CPLEX |
| [02_mdp](02_mdp/README.md) | 완전관측 | 확률적 | 결과를 확인하며 다음 행동 선택 | TP-MCTS C++ |
| [03_pomdp](03_pomdp/README.md) | 부분관측 | 확률적 | belief와 관측 이력으로 다음 행동 선택 | POMCP C++ 및 별도 PTRPG/STN 실험 |

시간 제약과 고정 duration을 유지하면서 전이 불확실성, 관측 불확실성을 단계적으로 추가하는 구분이다. 첫 네 Offline 입력은 기존 검증용 PDDL로, 현재 MDP와 작업 인코딩까지 완전히 동일한 비교쌍은 아니다. 관측성만의 효과를 비교하려면 그 차이도 통제해야 한다.

| 도메인 | offline | mdp | pomdp |
|---|---|---|---|
| Tomato | [01_tomato](01_offline/01_tomato/domain.pddl), p1–p5 | [01_tomato](02_mdp/01_tomato/domain.yaml), p1–p5 | [01_tomato](03_pomdp/01_tomato/domain.yaml), p1–p5 |
| Butler | [02_butler](01_offline/02_butler/domain.pddl), p1–p5 | [02_butler](02_mdp/02_butler/domain.yaml), p1–p5 | [02_butler](03_pomdp/02_butler/domain.yaml), p1–p5 |
| Barman | [03_barman](01_offline/03_barman/domain.pddl), p1–p3 | [03_barman](02_mdp/03_barman/domain.yaml), p1–p3 | [03_barman](03_pomdp/03_barman/domain.yaml), p1–p3 |
| Cafe | [04_cafe](01_offline/04_cafe/domain.pddl), p1–p3 | [04_cafe](02_mdp/04_cafe/domain.yaml), p1–p3 | [04_cafe](03_pomdp/04_cafe/domain.yaml), p1–p3 |
| Machine Shop | [05_machine_shop](01_offline/05_machine_shop/domain.pddl), p1–p3 | [05_machine_shop](02_mdp/05_machine_shop/domain.pddl), p1–p3 | [05_machine_shop](03_pomdp/05_machine_shop/domain.yaml), p1–p3 |
| Prob Match Cellar | [06_prob_match_cellar](01_offline/06_prob_match_cellar/domain.pddl), p1–p5 | [06_prob_match_cellar](02_mdp/06_prob_match_cellar/domain.pddl), p1–p5 | [06_prob_match_cellar](03_pomdp/06_prob_match_cellar/domain.yaml), p1–p5 |

총 **01_offline 24개 + 02_mdp 24개 + 03_pomdp 24개 = 72개 문제**다. 원본 두 도메인의 offline은 각 확률 조건에서 가장 확률이 높은 결과를 고정한 결정론적 버전이며, 선택 기준과 원본 대응은 `provenance.json`에 기록한다. `reference/`의 과거 MDP 6개와 `fixtures/`, 원본 paper 25개는 이 수에서 제외한다.

```text
benchmark/
  01_offline/       # 여섯 도메인의 결정론적 PDDL
  02_mdp/           # 같은 여섯 도메인, 완전관측 확률 모델
  03_pomdp/         # 같은 여섯 도메인, 부분관측 확률 모델
  reference/     # 과거 양팔 MDP 입력 두 개 보관
  fixtures/      # 소형 회귀 입력
```

```bash
# 단계별 대표 실행
./run/run_optic_fo.sh 01_offline all  # 전체 offline 24개
./run/run_optic_fo.sh 03_barman p1
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/01_tomato --instances p1
./run/run_po.sh --benchmarks 03_pomdp/01_tomato --instances p1
```

## 실행

프로젝트 루트에서 실행한다. [run/run_po.sh](../run/run_po.sh) 상단의 BENCHMARKS·INSTANCES·seed·계산 예산을 수정한다.

```bash
# 전체 PO 24개를 파싱·grounding·native 입력 검사
./run/run_po.sh --check-input --instances all

# 기본: 여섯 도메인의 p1을 순서대로 POMCP로 실행
./run/run_po.sh

# 도메인 하나 또는 해당 도메인의 모든 문제
./run/run_po.sh 03_pomdp/02_butler p1
./run/run_po.sh 03_pomdp/03_barman all

# CLI로 여러 도메인·문제를 선택
./run/run_po.sh --benchmarks 03_pomdp/01_tomato 03_pomdp/02_butler --instances p1 p2
```

여섯 도메인의 공통 기준은 `rollout=random`, `belief-update=tree`다. 알고리즘·전이 확률·보상은 도메인 선택에 따라 자동 변경하지 않는다. Tomato의 기존 확장을 비교하려면 명시한다.

```bash
./run/run_po.sh 03_pomdp/01_tomato p1 --rollout tomato --belief-update reachable
```

2026-11-24의 별도 실험 `./run/run_tp_mcts_po.sh`는 Tomato PO에 TP-MCTS의 PTRPG leaf 평가와 STN 후보 확장 검사를 연결한다. 선택 행동은 순차 실행이며, 환경 보상은 기록하고 트리에는 PTRPG 값만 역전파한다. 이 실험의 기본 belief는 이전 particle 전체를 전파하고 관측으로 조건화하는 `reachable`이며, 원본 `tree` 갱신은 비교 옵션으로 유지한다. 다른 도메인·원본 random/tree 기준선에는 자동 적용하지 않는다. [실험 범위와 입력 연결](../code/09_POMCP_cpp/README.md)을 따른다.

번호 없는 논리 이름(`tomato_po` 등)도 실행기에서 사용할 수 있다. 기존 번호 `03_tomato_po`, `04_butler_po`, `03_pomdp/03_barman`, `03_pomdp/04_cafe`는 공통 실행기에서만 별칭으로 받는다. 파일 복제나 이전 폴더 symlink는 두지 않는다. 예전 절대 파일 경로는 새 위치로 수정해야 한다.

결과는 `code/results/po/<실행폴더>/summary.md`·`summary.json`으로 확인한다. 상세 기록은 `<도메인>/<문제>/console.log`, `settings.json`, `trace.jsonl`, `result.json`이다. 입력·바이너리 해시를 기록하며 기존 결과를 덮어쓰지 않는다. 명시한 문제 파일이 없으면 실행 전에 오류로 알린다. `all`은 각 폴더의 실제 문제 목록을 사용한다.

실행 중 행동·모델 시각·계산시간은 터미널에도 실시간으로 출력하고 같은 내용을 `console.log`에 보존한다. p1은 문제 번호이며, 한 문제 안에서도 매 결정마다 탐색한다. 기본 예산은 결정당 5초·문제당 300초다. `Ctrl+C`는 현재 실행과 하위 native 프로세스를 종료하고 `interrupted` 상태·확인된 부분 진행을 저장하며, 뒤의 문제는 시작하지 않는다. `summary.json`에는 실행하지 않은 문제도 따로 기록한다.

## MDP와 POMDP 대응본

MDP/POMDP 부분은 **6개 작업 도메인, 12개 폴더, 48개 문제**다. FO 24개·PO 24개이며, 기존 네 도메인의 대응본 32개와 원본 두 도메인의 FO/PO 16개다. `reference/`와 원본 `code/data/paper/` 자료는 이 수에 포함하지 않는다.

| FO 폴더 | 대응 PO | 문제 |
|---|---|---|
| [02_mdp/01_tomato](02_mdp/01_tomato/domain.yaml) | 03_pomdp/01_tomato | p1–p5 |
| [02_mdp/02_butler](02_mdp/02_butler/domain.yaml) | 03_pomdp/02_butler | p1–p5 |
| [02_mdp/03_barman](02_mdp/03_barman/domain.yaml) | 03_pomdp/03_barman | p1–p3 |
| [02_mdp/04_cafe](02_mdp/04_cafe/domain.yaml) | 03_pomdp/04_cafe | p1–p3 |
| [02_mdp/05_machine_shop](02_mdp/05_machine_shop/domain.pddl) | 03_pomdp/05_machine_shop | p1–p3 |
| [02_mdp/06_prob_match_cellar](02_mdp/06_prob_match_cellar/domain.pddl) | 03_pomdp/06_prob_match_cellar | p1–p5 |

FO는 **완전관측**을 뜻하며 전이를 결정론적으로 바꾼다는 의미가 아니다. 첫 네 YAML 대응본은 공개/비공개 초기 사실을 `initial_state.facts`로 합치고, 초기 belief를 제거하고 `observability: full`로 설정했다. 행동·확률·duration·검사 완료 fact·목표·시간창·자동 과정·cooldown·보상은 유지한다. 검사 행동도 삭제하지 않는다. 기존 `reference/01_tomato_fo` 등 결정론적 PDDL 보관본과 구분한다.

```bash
./run/run_tp_mcts_fo.sh --check-input --instances all
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/01_tomato --instances p1
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/02_butler --instances p1
```

이 스크립트는 `code/01_TP_MCTS_CPP/main.py --fo`를 실행한다. 상단의 도메인·문제·탐색 예산·선택 방식·할인율을 수정할 수 있다. Barman/Cafe에는 원래 작업 마감이 없어 새 마감을 추가하지 않는다. `EVALUATION_HORIZON=3600`은 이 두 입력의 PTRPG 평가에만 사용하며 STN 실행 상한이 아니다. 기본 할인율은 원본 TP-MCTS의 0.95이며, 현재 PO 스크립트의 1과 다르므로 비교 실험에서 명시적으로 맞춘다.

## 원본 FO 두 도메인

`02_mdp/05_machine_shop`와 `02_mdp/06_prob_match_cellar`는 보존된 원본 bundle의 바이트 동일 복사본이다. 공통 `domain.pddl`, `instance/pN.pddl`, `instance/pN.config.json`, 출처를 기록한 `provenance.json`을 둔다. PDDL에 없는 확률 효과·허용 grounding·마감은 config에 있으므로 함께 읽는다. 원본 타입 선언·물리 전이·시간·목표·terminal +1 평가를 유지하며, PO용 검사 행동이나 +10 중간 보상을 넣지 않는다.

```bash
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/05_machine_shop 02_mdp/06_prob_match_cellar --instances all --check-input
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/05_machine_shop --instances p1
./run/run_tp_mcts_fo.sh --benchmarks 02_mdp/06_prob_match_cellar --instances p1
```

원본 Bundle → 원본 재현 모델 컴파일러 → C++ C_MCTS를 사용한다. 실행 시각은 원본 STN 선택을 유지하고, 목표가 참이면 진행 중인 배경 행동이 있어도 종료한다. 스크립트 상단의 탐색 설정은 여섯 도메인에 공통 적용하며, 원본 config의 실험 설정은 `symbols.json`에 별도 기록한다. config의 전이·작업 마감을 탐색 설정으로 덮어쓰지 않는다.

기존 YAML 16개에는 별도 YAML replay를 수행하고, 원본 FO 8개에는 원본과 파일·native 입력 동일성을 검사한다. 두 검증을 같은 재생 인증이라고 부르지 않는다. 이전의 `--yaml-fo` 옵션도 호환되지만 현재 공통 진입점은 `--fo`다.

## 원본에서 파생한 PO 두 도메인

- **Machine Shop:** `code/data/paper/07_machine_shop_2`·`08_machine_shop_3`·`09_machine_shop_4`를 p1–p3에 대응시킨다. 원본의 작업·허용 grounding·조건부 확률 효과·27초 마감을 유지한다. 가공 후 품질과 도료 재고는 자동 공개하지 않으며, 1초짜리 `inspect_piece`·`inspect_machine`으로 확인한다. 검사기 한 대를 공유하고 기계 가공과는 병행할 수 있다. 이동·장착 위치·기계 free 상태는 관측된다.
- **Probabilistic Match Cellar:** 원본 `21_prob_match_cellar_1`–`25_prob_match_cellar_5`를 p1–p5에 대응시킨다. 성냥 조명 5초·수리 2초·성공 0.7/실패 0.3·10초 마감을 유지한다. 수리 결과를 자동 공개하지 않고, 켜진 성냥과 빈손을 이용한 1초 `inspect_fuse`로 확인한다. 성냥은 원본처럼 소모되므로 실패 후 반드시 복구 가능하다고 가정하지 않는다.

두 도메인은 **초기 상태를 알고 시작**한다. 숨은 초기 품질 비율을 임의로 만들지 않았으며, 관측되지 않은 확률적 작업 결과 때문에 이후 belief가 여러 상태로 갈라진다. 물리 전이 결과 이름은 관측하지 않는다. 목표 달성 시 종료를 알리므로 p1처럼 목표 하나뿐인 경우 종료 신호가 결과를 식별할 수 있다. 더 큰 문제에서 PO 효과를 확인한다.

검사 행동·관측 모델·중간 목표 +10 보상은 프로젝트의 PO 실험 설정으로 추가했다. 원본의 물리 행동·전이 분포와 구분한다. 보상은 현재 history 관측 키에 포함하지 않고 기존 POMCP처럼 평가값/실행 점수로 사용한다. 원본 `MDP.is_terminal`에 맞춰 `goal_requires_idle: false`로 목표 fact가 참이면 종료하며, 예를 들어 켜진 성냥이 다 타기를 기다리지 않는다. `goal_deadlines`는 같은 시각의 완료 효과를 반영한 뒤 검사해 27초/10초 끝점의 목표 완료를 허용한다.

각 도메인의 `provenance.json`에 원본 파일 해시와 변경 범위를 기록했다. 내보내기 도구는 `code/01_TP_MCTS_CPP/tp_mcts_cpp/export_po_benchmarks.py`이며 원본 자료를 읽어 YAML을 생성한다. 실행 때 원본 Python 도메인 생성기를 호출하지 않는다.

```bash
./run/run_po.sh --benchmarks 03_pomdp/05_machine_shop 03_pomdp/06_prob_match_cellar --instances p1
./run/run_po.sh --check-input --benchmarks 03_pomdp/05_machine_shop 03_pomdp/06_prob_match_cellar --instances all
```

새 도메인은 공통 random/tree POMCP 경로를 지원한다. Tomato 전용 rule rollout·reachable filter·PTRPG/STN PO 실험이 새 두 도메인에도 적용된 것은 아니다.

## 입력 의미

- `domain.yaml`: untyped 매개변수와 category predicate, 시작·유지·종료 조건, 효과, 확률 전이·관측 규칙.
- `instance/pN.yaml`: 공개 초기 사실·수치, 비공개 실제 초기 정답, 공개 초기 belief, 달력·목표.
- Particle은 fact 하나가 아니라 하나의 완전한 가능한 상태다. private 정답은 실제 환경을 만들 때만 사용한다.
- Duration은 고정이며 Butler 이동의 `(travel-time …)`은 공개·불변 수치에서 계산한다. 변경 가능한 수치의 duration을 초기값으로 임의 고정하지 않는다.
- Butler는 버튼 조작·물걸레질 종료 직후 해당 자동 과정이 시작된다. 조작 시간(조리 30초, 나머지 기계 10초), 조리 900초·세척/세탁/건조 1800초·바닥 건조 300초는 유지하고, offline 인코딩의 930.01/1810.01/600.01초 보조 구간과 별도 선택을 제거했다.
- 부분관측의 원인은 숨은 상태다. 확률 전이의 결과를 정확히 보고하더라도 미관측 재고·방 상태를 전부 공개하는 것은 아니다.
- 공통 실행기는 외생 목표 추가, 랜드마크, 새 휴리스틱을 넣지 않는다.

실제 환경의 C++ 구성은 `code/09_POMCP_cpp/src/envs/`에 있다. `TomatoEnv`, `ButlerEnv`, `BarmanEnv`, `CafeEnv`, `MachineShopEnv`, `ProbMatchCellarEnv`가 각 YAML 모델과 인스턴스를 공통 실행기에 연결한다. 상태·시각·환경 RNG는 Env 인스턴스마다 독립적이다. `ready`/입력 검사 기록의 `environment`, `domain`, `instance`로 선택된 환경을 확인할 수 있다. [환경 코드 구조](../code/09_POMCP_cpp/README.md#구조)를 따른다.

Tomato는 기존 수확·폐기 +10을 유지한다. Butler·Barman·Cafe는 각 문제의 `reward_milestones`에 명시한 중간 작업 목표를 처음 달성할 때 각각 +10을 준다. 최초 상태에서 이미 참인 항목에는 점수를 주지 않고, 이후 그 fact를 지웠다가 다시 달성해도 같은 항목에 중복 지급하지 않는다. 이동·집기·내려놓기·검사·대기 자체에는 보상이 없다. 선언된 목표 전체의 충족 여부로 성공을 판정하며, 제약 위반은 −100이다. 누적 보상만으로 성공을 판정하지 않는다.

| 도메인 | +10을 주는 작업 진척 |
|---|---|
| Butler | 식사별 재료 준비·조리·담기, 세탁·건조, 의류별 수거·접기·수납, 장보기 수집·결제·수납, 세척·세척 후 그릇 수납, 방별 정리·진공청소·청소 완료 |
| Barman | 주문 음료별 첫 재료 투입·둘째 재료 투입·혼합·서빙 |
| Cafe | 문제에서 요구한 네 종류 젓기와 냅킨 준비 |

Barman의 `grasp-needed` 작업 유도 flag는 PO 정의에서 제거했다. `can-grasp`·손 상태·물체 위치가 허용하면 잔과 셰이커를 내려놓았다가 다시 집을 수 있다. `serve-requested`의 주문 배정과 팔별 물리 제약은 유지한다. 2026-11-24에는 같은 재파지 수정과 Cafe의 순서 제한 제거·Tomato 운반 허용을 `01_offline`에도 반영했다. Machine Shop의 offline 변환에는 원본 컴파일러의 실행 충돌 제약을 복원했다. [offline 수정 범위](01_offline/README.md)를 따르며, 이번 수정에서 MDP/POMDP 입력은 바꾸지 않았다.

Cafe의 `return-spoon`은 전체 작업 완료를 기다리지 않고, 해당 손이 유휴 상태이며 숟가락을 들고 있으면 수행할 수 있다. 내려놓은 숟가락은 다시 집을 수 있다.

냅킨 준비는 젓기와 독립된 작업이다. 미리 준비하거나 다른 팔의 젓기와 병행할 수 있고, 젓기가 시작돼도 준비 상태를 지우지 않는다. 냅킨 재고 부족은 준비 미완료 관측과 보충·재시도로 처리한다. 젓기 종료의 냅킨 필수 조건은 제거했다. 컵 지지가 필요한 `stir-fast-held`의 실제 지지·손 자원 조건은 유지한다.

Tomato는 토마토 한 개를 든 채 이동할 수 있다. `navigate`는 빈손 대신 `(not (basket-in-hand))`를 요구한다. `basket-in-hand`는 `unload_basket` 성공 시 참, `place_basket` 성공 시 거짓이며 실패하면 기존 상태를 유지한다. 로봇에 적재한 바구니는 이동을 막지 않는다. 운반 중 토마토의 위치는 로봇 위치와 `holding-tomato`로 표현하고, `tomato-at`은 수확 전 원래 위치를 유지한다. `place_in_ground_basket ?t ?b ?l`은 같은 장소의 바닥 바구니에 토마토를 넣는다. 적재 바구니에 넣기와 같은 10초·성공 0.9/실패 0.1이며, 성공하면 손이 비어 바구니를 적재할 수 있다. 가득 찬 바구니 옆에서 토마토를 들고 있는 경우에는 포장대로 이동해 `place_tomato_on_table`(10초)로 임시 보관하고, 바구니를 처리한 뒤 `pick_up_tomato`(15초)로 다시 집을 수 있다. 두 행동도 성공 0.9/실패 0.1이며 기존 넣기·집기의 시간을 사용한다. 임시 보관·다시 집기는 수확 보상을 추가로 주지 않는다. 포장대에서만 임시 보관하며, 토마토를 맨바닥에 내려놓는 행동은 추가하지 않았다.

로봇은 토마토의 총 개수만 안다. 위치·익음·상품성과 품질별 개수는 모른다. 각 토마토의 품질은 `initial_belief.independent_groups`에서 익고 신선함·미숙·썩음에 각각 1/3을 배정한다. 위치 분포는 별도로 유지한다. 이 확률은 초기 모델 가정이며 실제 환경의 품질별 개수로 조건화하지 않는다. 따라서 로봇의 초기 belief에는 포장 물량이 부족한 세계도 포함된다.

아래 품질별 수량은 **시뮬레이터의 실제 환경 정답**이며 로봇에게 제공하지 않는다.
| 문제 | 총 토마토 | 익고 신선함 | 미숙 | 썩음 |
|---|---:|---:|---:|---:|
| p1 | 6 | 5 | 1 | 0 |
| p2 | 12 | 10 | 1 | 1 |
| p3 | 21 | 15 | 4 | 2 |
| p4 | 30 | 15 | 9 | 6 |
| p5 | 40 | 20 | 12 | 8 |

p1–p5에서는 `population_groups`를 사용하지 않는다. 초기 표본화와 관측 후 belief 갱신은 위 독립 품질 분포를 사용하며, 한 토마토의 미숙 관측으로 다른 토마토의 품질이 확정되지 않는다. 일반 입력 형식의 수량 제약 기능은 남아 있지만 이 시나리오에는 적용하지 않는다.

Butler의 `goal_deadlines`는 08:00을 0초로 하여 아침 담기 3600초(09:00), 저녁 담기 32400초(17:00)를 명시한다. 해당 시각에 조건이 충족되지 않으면 환경과 탐색 시뮬레이션 모두 `constraint_violation`으로 종료하고 −100을 반환한다. 식사 시간창과 18:00 근무 종료는 기존 정의를 유지한다. 일반 deadline은 같은 시각의 완료 효과를 적용한 뒤 검사하며, 행동의 유지조건·종료조건·동시 쓰기 충돌 검사는 별도로 적용된다. 마감은 그 시점의 충족 조건이며 이후 모든 시점의 불변식으로 재해석하지 않는다.

Tomato도 벌통 열기 600초, 벌통 닫기 완료(`hive-serviced`) 13200초를 `goal_deadlines`에 명시한다. 열기는 10분 이내, 닫기는 기존 12600–13200초 시간창을 유지한다. 창이 닫혀 더 이상 필수 업무를 완료할 수 없으면 즉시 −100의 제약 실패다. 초기 belief·실제 품질·상자 목표는 이번 마감 수정으로 변경하지 않는다.

Butler의 `automatic: true` 과정은 로봇이 선택할 행동 목록에 나오지 않는다. 버튼 조작이 끝나 공개 시작 조건이 성립하면 같은 시각에 시작 효과와 종료 예약을 적용한다. 진행 중 과정은 유지조건·자원 점유·종료 조건을 계속 검사하고 완료 관측과 중간 보상을 반환한다. `start_cooking`은 사용할 냄비를 인자로 받아 `start_cooking breakfast pot1 kitchen`으로 실행한다. `dish-washed`는 세척기에서 꺼낸 뒤에도 유지하고 다음 조리로 더러워질 때 해제하므로, 세척 후 수납의 보상 조건이 실제로 성립한다.

중간 목표 보상과 마감 판정은 환경 모델의 정의다. rollout 규칙·탐색 우선순위·belief 갱신 방식은 변경하지 않는다. 실행 연결·nominal 환경 witness·입력 검사를 planner의 전체 문제 해결로 해석하지 않는다.

## 환경만 검사·재생

```bash
./run/run_po.sh 03_pomdp/02_butler p1 --check-input
./run/run_po.sh 03_pomdp/04_cafe p1 --replay <commands.json> --seed 0
./run/run_po.sh 03_pomdp/02_butler p1 --replay <commands.json>
```

Replay는 제공한 명령을 환경에서 수행하며 행동을 탐색하지 않는다. 실패 분포는 원본 YAML을 따른다. 성공 경로 회귀용 확률 1 fixture는 테스트에서만 임시로 만든다.

## 참고 입력·정의 비교

기존 결정론적 PDDL은 [01_offline/](01_offline/README.md), 과거 MDP는 [reference/](reference/README.md)에 보존했다. `python3 code/tools/check_po_drafts.py`는 Tomato·Butler의 FO/PO 정의를 비교하며, native 실행 검사는 별도로 한다. 원본 논문 bundle은 계속 `code/data/paper`에 있다.

가이드: [Tomato 실행](../docs/guideline/TOMATO_PO_EXECUTION.md), [양팔 PO](../docs/guideline/PARTIALLY_OBSERVED_DUAL_ARM.md), [양팔 MDP](../docs/guideline/STOCHASTIC_FO_DUAL_ARM.md).
