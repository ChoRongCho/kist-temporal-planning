# PO 벤치마크

앞으로의 테스트 기준은 아래 네 환경이다. 폴더명으로 도메인을 바로 찾을 수 있게 번호를 제거했다.

| 폴더 | 문제 | 부분관측 요소 | 현재 실행 |
|---|---|---|---|
| [tomato_po](tomato_po/domain.yaml) | p1–p5 | 토마토 위치·줄기 소속·숙도·상품성 | C++ 환경·POMCP |
| [butler_po](butler_po/domain.yaml) | p1–p5 | 부엌 외 방의 정리·청결 상태 | C++ 환경·POMCP |
| [barman_po](barman_po/domain.yaml) | p1–p3 | 병의 남은 사용 가능 분량 | C++ 환경·POMCP |
| [cafe_po](cafe_po/domain.yaml) | p1–p3 | 냅킨 재고 | C++ 환경·POMCP |

```text
benchmark/
  tomato_po/        domain.yaml + instance/p1.yaml … p5.yaml
  butler_po/        domain.yaml + instance/p1.yaml … p5.yaml
  barman_po/        domain.yaml + instance/p1.yaml … p3.yaml
  cafe_po/          domain.yaml + instance/p1.yaml … p3.yaml
  reference/        기존 FO PDDL·완전관측 확률 MDP
  fixtures/         소형 회귀 검사 입력
```

## 실행

프로젝트 루트에서 실행한다. [run/run_po.sh](../run/run_po.sh) 상단의 BENCHMARKS·INSTANCES·seed·계산 예산을 수정한다.

```bash
# 전체 16개를 파싱·grounding·native 입력 검사
./run/run_po.sh --check-input --instances all

# 기본: 네 도메인의 p1을 순서대로 원본 POMCP로 실행
./run/run_po.sh

# 도메인 하나 또는 해당 도메인의 모든 문제
./run/run_po.sh butler_po p1
./run/run_po.sh barman_po all

# CLI로 여러 도메인·문제를 선택
./run/run_po.sh --benchmarks tomato_po butler_po --instances p1 p2
```

네 도메인의 공통 기준은 `rollout=random`, `belief-update=tree`다. 알고리즘·전이 확률·보상은 도메인 선택에 따라 자동 변경하지 않는다. Tomato의 기존 확장을 비교하려면 명시한다.

```bash
./run/run_po.sh tomato_po p1 --rollout tomato --belief-update reachable
```

기존 번호 `03_tomato_po`, `04_butler_po`, `09_barman_po`, `10_cafe_po`는 공통 실행기에서만 별칭으로 받는다. 파일 복제나 이전 폴더 symlink는 두지 않는다. 예전 절대 파일 경로는 새 위치로 수정해야 한다.

결과는 `code/results/po/<실행폴더>/summary.md`·`summary.json`으로 확인한다. 상세 기록은 `<도메인>/<문제>/console.log`, `settings.json`, `trace.jsonl`, `result.json`이다. 입력·바이너리 해시를 기록하며 기존 결과를 덮어쓰지 않는다. 명시한 문제 파일이 없으면 실행 전에 오류로 알린다. `all`은 각 폴더의 실제 문제 목록을 사용한다.

실행 중 행동·모델 시각·계산시간은 터미널에도 실시간으로 출력하고 같은 내용을 `console.log`에 보존한다. p1은 문제 번호이며, 한 문제 안에서도 매 결정마다 검색한다. 기본 예산은 결정당 5초·문제당 300초다. `Ctrl+C`는 현재 실행과 하위 native 프로세스를 종료하고 `interrupted` 상태·확인된 부분 진행을 저장하며, 뒤의 문제는 시작하지 않는다. `summary.json`에는 실행하지 않은 문제도 따로 기록한다.

## 입력 의미

- `domain.yaml`: untyped 매개변수와 category predicate, 시작·유지·종료 조건, 효과, 확률 전이·관측 규칙.
- `instance/pN.yaml`: 공개 초기 사실·수치, 비공개 실제 초기 정답, 공개 초기 belief, 달력·목표.
- Particle은 fact 하나가 아니라 하나의 완전한 가능한 상태다. private 정답은 실제 환경을 만들 때만 사용한다.
- Duration은 고정이며 Butler 이동의 `(travel-time …)`은 공개·불변 수치에서 계산한다. 변경 가능한 수치의 duration을 초기값으로 임의 고정하지 않는다.
- Butler는 버튼 조작·물걸레질 종료 직후 해당 자동 과정이 시작된다. 조작 시간(조리 30초, 나머지 기계 10초), 조리 900초·세척/세탁/건조 1800초·바닥 건조 300초는 유지하고, offline 인코딩의 930.01/1810.01/600.01초 보조 구간과 별도 선택을 제거했다.
- 부분관측의 원인은 숨은 상태다. 확률 전이의 결과를 정확히 보고하더라도 미관측 재고·방 상태를 전부 공개하는 것은 아니다.
- 공통 실행기는 외생 목표 추가, 랜드마크, 새 휴리스틱을 넣지 않는다.

실제 환경의 C++ 구성은 `code/09_POMCP_cpp/src/envs/`에 있다. `TomatoEnv`, `ButlerEnv`, `BarmanEnv`, `CafeEnv`가 각 YAML 모델과 인스턴스를 공통 실행기에 연결한다. 상태·시각·환경 RNG는 Env 인스턴스마다 독립적이다. `ready`/입력 검사 기록의 `environment`, `domain`, `instance`로 선택된 환경을 확인할 수 있다. [환경 코드 구조](../code/09_POMCP_cpp/README.md#구조)를 따른다.

Tomato는 기존 수확·폐기 +10을 유지한다. Butler·Barman·Cafe는 각 문제의 `reward_milestones`에 명시한 중간 작업 목표를 처음 달성할 때 각각 +10을 준다. 최초 상태에서 이미 참인 항목에는 점수를 주지 않고, 이후 그 fact를 지웠다가 다시 달성해도 같은 항목에 중복 지급하지 않는다. 이동·집기·내려놓기·검사·대기 자체에는 보상이 없다. 선언된 목표 전체의 충족 여부로 성공을 판정하며, 제약 위반은 −100이다. 누적 보상만으로 성공을 판정하지 않는다.

| 도메인 | +10을 주는 작업 진척 |
|---|---|
| Butler | 식사별 재료 준비·조리·담기, 세탁·건조, 의류별 수거·접기·수납, 장보기 수집·결제·수납, 세척·세척 후 그릇 수납, 방별 정리·진공청소·청소 완료 |
| Barman | 주문 음료별 첫 재료 투입·둘째 재료 투입·혼합·서빙 |
| Cafe | 문제에서 요구한 네 종류 젓기와 냅킨 준비 |

Barman의 `grasp-needed` 작업 유도 flag는 PO 정의에서 제거했다. `can-grasp`·손 상태·물체 위치가 허용하면 잔과 셰이커를 내려놓았다가 다시 집을 수 있다. `serve-requested`의 주문 배정과 팔별 물리 제약은 유지한다. `reference/`의 기존 FO·MDP 파일은 당시 정의로 보존한다.

Cafe의 `return-spoon`은 전체 작업 완료를 기다리지 않고, 해당 손이 유휴 상태이며 숟가락을 들고 있으면 수행할 수 있다. 내려놓은 숟가락은 다시 집을 수 있다.

냅킨 준비는 젓기와 독립된 작업이다. 미리 준비하거나 다른 팔의 젓기와 병행할 수 있고, 젓기가 시작돼도 준비 상태를 지우지 않는다. 냅킨 재고 부족은 준비 미완료 관측과 보충·재시도로 처리한다. 젓기 종료의 냅킨 필수 조건은 제거했다. 컵 지지가 필요한 `stir-fast-held`의 실제 지지·손 자원 조건은 유지한다.

Tomato는 토마토 한 개를 든 채 이동할 수 있다. `navigate`는 빈손 대신 `(not (basket-in-hand))`를 요구한다. `basket-in-hand`는 `unload_basket` 성공 시 참, `place_basket` 성공 시 거짓이며 실패하면 기존 상태를 유지한다. 로봇에 적재한 바구니는 이동을 막지 않는다. 운반 중 토마토의 위치는 로봇 위치와 `holding-tomato`로 표현하고, `tomato-at`은 수확 전 원래 위치를 유지한다. `place_in_ground_basket ?t ?b ?l`은 같은 장소의 바닥 바구니에 토마토를 넣는다. 적재 바구니에 넣기와 같은 10초·성공 0.9/실패 0.1이며, 성공하면 손이 비어 바구니를 적재할 수 있다. 가득 찬 바구니 옆에서 토마토를 들고 있는 경우에는 포장대로 이동해 `place_tomato_on_table`(10초)로 임시 보관하고, 바구니를 처리한 뒤 `pick_up_tomato`(15초)로 다시 집을 수 있다. 두 행동도 성공 0.9/실패 0.1이며 기존 넣기·집기의 시간을 사용한다. 임시 보관·다시 집기는 수확 보상을 추가로 주지 않는다. 포장대에서만 임시 보관하며, 토마토를 맨바닥에 내려놓는 행동은 추가하지 않았다.

현재 시나리오는 아래 품질별 총수량을 로봇도 아는 것으로 정의한다. 개체별 품질·위치는 숨긴다. `initial_belief.population_groups`는 지정한 클래스 개수에 맞는 모든 개체 배정을 균등하게 허용한다. 위치는 별도의 독립 분포다. 환경 정답의 개체 배정을 복사하거나 일부 순열만 선택하지 않는다. p1–p5의 모든 초기 세계는 상자를 채울 상품 수량을 확보한다.

| 문제 | 총 토마토 | 익고 신선함 | 미숙 | 썩음 |
|---|---:|---:|---:|---:|
| p1 | 6 | 5 | 1 | 0 |
| p2 | 12 | 10 | 1 | 1 |
| p3 | 21 | 15 | 4 | 2 |
| p4 | 30 | 15 | 9 | 6 |
| p5 | 40 | 20 | 12 | 8 |

Python은 수량 제약과 실제 정답의 일치를 검사하고 `PRIOR_POPULATIONS_V1` 입력으로 전달한다. C++ 초기 샘플러는 수량 조건을 지키는 결합분포에서 표본화한다. 기존 reachable 확장도 이 결합분포의 관측 조건부 확률을 사용한다. POMCP의 UCT·rollout·tree 갱신·particle 복제 규칙은 변경하지 않았으므로, 원본 tree 모드의 표본 다양성 손실은 여전히 별도로 측정한다.

Butler의 `goal_deadlines`는 08:00을 0초로 하여 아침 담기 3600초(09:00), 저녁 담기 32400초(17:00)를 명시한다. 해당 시각에 조건이 충족되지 않으면 환경과 탐색 시뮬레이션 모두 `constraint_violation`으로 종료하고 −100을 반환한다. 식사 시간창과 18:00 근무 종료는 기존 정의를 유지한다. 일반 deadline은 같은 시각의 완료 효과를 적용한 뒤 검사하며, 행동의 유지조건·종료조건·동시 쓰기 충돌 검사는 별도로 적용된다. 마감은 그 시점의 충족 조건이며 이후 모든 시점의 불변식으로 재해석하지 않는다.

Tomato도 벌통 열기 600초, 벌통 닫기 완료(`hive-serviced`) 13200초를 `goal_deadlines`에 명시한다. 열기는 10분 이내, 닫기는 기존 12600–13200초 시간창을 유지한다. 창이 닫혀 더 이상 필수 업무를 완료할 수 없으면 즉시 −100의 제약 실패다. 초기 belief·실제 품질·상자 목표는 이번 마감 수정으로 변경하지 않는다.

Butler의 `automatic: true` 과정은 로봇이 선택할 행동 목록에 나오지 않는다. 버튼 조작이 끝나 공개 시작 조건이 성립하면 같은 시각에 시작 효과와 종료 예약을 적용한다. 진행 중 과정은 유지조건·자원 점유·종료 조건을 계속 검사하고 완료 관측과 중간 보상을 반환한다. `start_cooking`은 사용할 냄비를 인자로 받아 `start_cooking breakfast pot1 kitchen`으로 실행한다. `dish-washed`는 세척기에서 꺼낸 뒤에도 유지하고 다음 조리로 더러워질 때 해제하므로, 세척 후 수납의 보상 조건이 실제로 성립한다.

중간 목표 보상과 마감 판정은 환경 모델의 정의다. rollout 규칙·탐색 우선순위·belief 갱신 방식은 변경하지 않는다. 실행 연결·nominal 환경 witness·입력 검사를 planner의 전체 문제 해결로 해석하지 않는다.

## 환경만 검사·재생

```bash
./run/run_po_env.sh butler_po p1
./run/run_po_env.sh cafe_po p1 --replay <commands.json> --seed 0
./run/run_po.sh butler_po p1 --replay <commands.json>
```

Replay는 제공한 명령을 환경에서 수행하며 행동을 탐색하지 않는다. 실패 분포는 원본 YAML을 따른다. 성공 경로 회귀용 확률 1 fixture는 테스트에서만 임시로 만든다.

## 참고 입력·정의 비교

기존 FO·MDP는 [reference/](reference/README.md)에 보존했다. `python3 code/tools/check_po_drafts.py`는 Tomato·Butler의 FO/PO 정의를 비교하며, native 실행 검사는 별도로 한다. 원본 논문 bundle은 계속 `code/data/paper`에 있다.

가이드: [Tomato 실행](../docs/guideline/TOMATO_PO_EXECUTION.md), [양팔 PO](../docs/guideline/PARTIALLY_OBSERVED_DUAL_ARM.md), [양팔 MDP](../docs/guideline/STOCHASTIC_FO_DUAL_ARM.md).
