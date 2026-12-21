# 구현 및 실험 이력

현재 실행 방법은 [플래너 안내](../README.md)에 있다.

현재 공통 실행은 프로젝트 루트의 `./run/run_pomdp.sh`다. 여섯 PO 입력은 [benchmark/](../../../benchmark/README.md)에 모았다. 이 문서의 이전 검증 JSON·실행 기록은 해당 시점의 모델·경로를 기록한다.

## 2026-11-24: 추가된 원본 기반 PO 환경

`machine_shop_po` p1–p3와 `prob_match_cellar_po` p1–p5를 공통 POMCP 입력에 연결했다. 각각 `MachineShopEnv`, `ProbMatchCellarEnv`가 이 폴더의 공통 Env를 사용한다. 초기 세계는 알려져 있고, 확률적 가공/수리 결과가 검사 전까지 숨겨지는 PO다. 데이터·추가 검사·원본과의 차이는 [벤치마크 설명](../../../benchmark/README.md)을 따른다.

원본의 목표 종료 규칙을 표현하기 위해 `execution_semantics.goal_requires_idle: false`를 지원한다. native 입력의 선택적 `GOAL_POLICY_V1 0` 헤더로 전달하며, 기존 네 PO 도메인은 기본값 true를 유지한다. 필수 마감은 `goal_deadlines`로 원본 끝점까지 허용한다. 조건부 확률 효과의 지식 갱신은 행동 전 공개 지식으로 guard를 평가하며, 알 수 없는 guard의 실제 hidden 값을 공개하지 않는다.

```bash
./run/run_pomdp.sh --check-input --benchmarks all --instances all
./run/run_pomdp.sh --benchmarks machine_shop_po prob_match_cellar_po --instances p1
```

기존 네 도메인의 `*_fo` 대응본도 입력 검사/Env 재생을 지원한다. FO 계획 선택은 독립된 `01_TP_MCTS_CPP`의 YAML 입력 경로에서 수행한다. 이 폴더가 그 구현을 호출하거나 링크하지 않는다.

## 2026-11-24: PTRPG 평가 + STN 확장 검사 실험

```bash
./run/run_tp_mcts_po.sh
./run/run_tp_mcts_po.sh --check-input --instances all
```

첫 입력 범위는 **Tomato PO p1–p5, 선택 행동의 순차 실행**이다. 스크립트 상단에서 인스턴스·seed·깊이·예산을 수정한다. 기본 검색 soft 예산은 TP-MCTS 실행기와 같은 1초, 실제 응답 한도는 5초다. `SIMULATIONS=0`은 시간 기반이며, 양수는 고정 횟수다. 기존 `run_pomdp.sh`의 random/tree 기준선과 512회 기본값은 유지한다.

이 실험은 POMCP의 행동–관측 트리에 다음 두 요소를 연결한다. 전체 TP-MCTS 또는 새로운 PO 휴리스틱을 재현했다는 의미는 아니다.

구현 폴더는 독립적이다. PTRPG·STN·평가용 모델과 지원 헤더는 `src/temporal_components/`에, 임의 정밀도 계산용 Boost 헤더와 라이선스는 `third_party/boost/`에 둔다. 다른 알고리즘 폴더의 소스·헤더·라이브러리를 빌드하거나 링크하지 않는다. 동일한 기능도 여기에서 독립적으로 관리한다. 내부 구현의 출처와 복사 시 해시는 `src/temporal_components/provenance.json`에 기록한다.

- **PTRPG로 rollout 대체:** 새 노드와 깊이 제한에서 [폴더 내부 PTRPG](../src/temporal_components/heuristic.cc)의 `tp::heuristic`를 호출한다. 확률 효과 샘플링·delete relaxation·시간 전파·완료 시각의 logistic 평가는 그 함수 그대로다. 고정된 규칙 행동열을 실행하는 rollout은 호출하지 않는다.
- **STN으로 후보 확장 검사:** [폴더 내부 exact STN](../src/temporal_components/stn.cc)을 사용한다. 현재 시각·진행 중 시작/종료·고정 duration·공개 calendar·예약된 cooldown으로 네트워크를 재구성하고 후보의 시작을 현재 시각에 고정한다. 공개 시간창·미완료 필수 마감과 모순되면 확장하지 않는다. 선택 행동이 진행 중이면 새 선택 행동을 시작하지 않는다. 0.001초 간격이나 임의 시간 격자는 추가하지 않는다.

사용자 지정대로 **트리 값은 PTRPG 평가와 목표 종료 1 / 실패 0만** 역전파한다. 할인율은 설정값을 사용하고, 환경의 중간 +10·제약 위반 −100은 `step`·`result`의 실행 보상으로만 기록한다. UCT·Q 평균 갱신·history 구조는 유지한다. Belief는 아래의 전체 전파 방식으로 갱신한다. Action prior·탐색 트리에서의 추가 particle 보충·별도 탐색 배치를 넣지 않는다.

[입력 연결 코드](../src/temporal/ptrpg_stn.cc)는 수량을 공개 capacity/target 범위의 one-hot fact로 변환하고, duration 행동을 start/end로 분할한다. 시작 전 Boolean 문맥별 동등한 variant로 실패 시 자원 복원을 표현한다. 진행 중 end에는 실제 STN 하한을 사용하고, 공개 calendar·cooldown은 평가용 timer로 표현한다. Timer는 실제 Env의 선택 행동으로 추가되지 않는다. 원본 PTRPG에 없는 수량 값이나 임의 확률을 만들지 않는다. 첫 어댑터가 지원하지 않는 자동 과정·시작 시 확률 전이는 명시적으로 거부하며, 다른 세 도메인에 적용됐다고 보고하지 않는다.

STN은 완료된 과거의 고정 시각을 현재 시각과 pending 종료로 투영한 prefix를 검사한다. 앞으로 선택하지 않은 모든 작업의 시간 배치를 해결하거나 전체 목표의 달성 가능성을 보장하는 것은 아니다. PTRPG도 원본처럼 upper bound를 모두 반영하는 정확한 feasibility 판정이 아니다.

PTRPG는 **각 sampled complete state에 적용한 FO 완화 평가**다. 실제 환경의 hidden 정답은 읽지 않으며, history 노드의 여러 simulation이 서로 다른 particle 값을 평균한다. 관측 분기는 기존 POMCP로 처리한다. 정보 획득 가치·belief 수준 landmark·새 cost partitioning은 아직 추가하지 않았다. PTRPG에는 원본 NumPy 호환 난수 스트림을 별도로 사용하며 환경 RNG는 바꾸지 않는다.

`settings.json`은 `ptrpg_stn_sequential_po`, `rollout=disabled`, `tree_value=ptrpg_only`, `environment_rewards=record_only`를 기록한다. `temporal_search_diagnostics`에는 PTRPG 호출 수·STN 검사/탈락 수·순차 실행 때문에 제외한 시작 수가 남는다. `--trace-search`로 root Q/visits도 확인한다. 현재 TP-MCTS PO 실행의 기본 `BELIEF_UPDATE="reachable"`는 탐색 트리의 표본 수와 별개로 이전 belief 전체를 전파한다. `tree`는 원본 비교용으로 명시적으로 선택할 수 있다.

2026-11-24 belief 수정: 각 이전 particle에 전이 모델 T를 적용하고, 관측 O와 관측된 전이 결과의 확률로 가중치를 계산한 뒤 정규화·재표집한다. 미변경 초기 속성의 새 관측은 선언된 초기 분포와 누적 관측에 조건화하며, 입력에 결합 제약이 명시된 경우 그 제약도 유지한다. 현재 Tomato p1–p5는 품질별 수량을 공개하지 않는 독립 품질 분포를 사용한다. 새 latent 정보가 없고 running 상태가 새로운 정보를 주지 않으면, 각 source를 다시 임의로 뽑지 않고 그 source의 전이 결과를 그대로 후보로 사용한다. 이전/이후 개수가 같고 가중치가 같으면 source들의 구성과 중복 횟수를 유지한다. 탐색 가지가 비어도 belief를 교체하지 않고 갱신한 뒤 필요한 트리만 새로 만든다.

`delete_me/scripts/models/belief_update.py`의 전이확률 × 관측확률 형태를 확인했고, 현재 C++의 전체 source 기반 필터를 연결했다. knowledge 하나를 대신 전파하거나 MAP로 상태를 확정하지 않는다. TP-MCTS PO의 shell·Python·native 진입점은 belief 방식을 생략하면 이 필터를 사용한다. 일반 POMCP 기본 `tree`와 명시적인 `--belief-update tree` 비교는 유지한다.

실행 화면에는 `이전 1024개 전파 → 유효 후보 …개 → 1024개 (서로 다른 상태 …개)`를 출력한다. 서로 다른 상태 수는 관측으로 줄어들 수 있다. 예를 들어 p1의 위치를 관측한 뒤에는 미숙 토마토가 어느 개인지에 대한 6개 경우가 남고, 두 개가 익었다고 확인하면 4개 경우가 남는다. 이는 정보로 줄어든 posterior이며 탐색 중 4개 표본만 복제한 현상과 구분한다.


# POMCP C++ — pomdp-py 기준 이식

[09_POMCP/upstream](../../reference/09_POMCP/README.md)에 보관한 `h2r/pomdp-py`의 **POMCP 탐색 코어**를 C++17로 이식했다. UCT·rollout·역전파·particle 누적과 보충·관측 후 트리 재사용을 C++ 프로세스에서 수행한다. Tomato PO의 전이·관측·환경 실행도 C++에서 수행하며, Python은 YAML grounding·입력 전달·프로세스 제한·결과 기록과 원본 비교를 맡는다.

원본 커밋은 `bd0e4392247aebfe9a95b449275237dcc25e7737`이다. [출처와 파일 해시](../upstream_source.json), [이식 범위](MIGRATION.md), [원본 대조](UPSTREAM_ALIGNMENT.md), [검증 결과](verification/verification.json)를 함께 둔다. 일반 POMCP 코어는 원본대로 유지한다. Tomato 실행에는 별도의 공개 지식 기반 정책(`--rollout tomato`)을 추가했고, 원본 균등 정책은 `--rollout random`으로 남겨 둔다. 두 설정을 같은 baseline으로 보고하지 않는다.

2026-11-19: 같은 C++ `TemporalModel`·`Environment`에 **완전관측 Barman/Cafe 확률 전이**를 추가했다. `TEMPORAL_MDP1` 입력은 `temporal-mdp-v1` YAML을 읽으며 `hold-cup`의 시작 결과·결과별 종료 정리와 full-state feedback을 지원한다. 기존 Tomato 입력 `TOMATO_PO5`는 유지한다. 당시 새 두 도메인은 `code/tools/run_mdp_env.py`로 환경 검사·재생만 지원하며, POMCP 탐색·belief·rollout을 연결하지 않았다. [전이 규칙·검증·실행](../../../asset/docs/01_guideline/STOCHASTIC_FO_DUAL_ARM.md)을 따른다.

이어 `barman_po`, `cafe_po`에 병 잔량·냅킨 재고를 숨긴 모델을 추가했다. `TEMPORAL_PO1`은 시작 결과·종료 정리 필드를 유지하면서 전체 상태를 공개하지 않는다. 이 두 PO 입력은 C++ 환경 및 원본 POMCP `random`/`tree`로 실행할 수 있다. 기존 초기-factor 필터는 소모되는 숨은 재고를 지원하지 않아 적용하지 않는다. [모델과 확인 범위](../../../asset/docs/01_guideline/PARTIALLY_OBSERVED_DUAL_ARM.md)를 따른다.

2026-11-20: Cafe MDP/PO의 부모 젓기 실패 효과를 명시해 다른 팔의 냅킨 완료·소모 재고를 보존한다. 지지 시작 실패는 `finish_at_start: true`로 손과 pending을 같은 응답에서 해제하며, 성공 시 8초 지지는 유지한다. 이를 사용하는 Cafe 입력은 `TEMPORAL_MDP2`/`TEMPORAL_PO2`, 나머지는 이전 형식으로 컴파일한다. reader는 구형도 지원한다. YAML 형식·종료 조건·보상·POMCP 검색 코어는 유지했다.

## 현재 실험 기준 — 2026-11-19

목적은 원본 POMCP에 시간 제약 벤치마크를 넣고 실패 원인을 관찰하는 것이다. 성공률을 높이는 변경을 자동 적용하지 않는다. 수정 대상은 구현 버그·모델 인코딩 오류·누락된 구현이며, 표본 부족·rollout 품질·탐색 깊이·예산에 따른 실패는 관찰 결과로 남긴다.

당시 Tomato 전용 shell 기본은 `ROLLOUT="tomato"`, `GUIDE_PRIOR_VISITS=0`, `BELIEF_UPDATE="reachable"`였다. 현재 공통 shell은 random/tree이며 아래 명령처럼 옵션을 명시한다. 기존 공개 지식 규칙 rollout을 재사용하며, UCT·확장·역전파는 유지한다. belief 갱신은 아래의 명시적 모델 기반 확장이다. Python/native 진입점 자체는 `random`·`tree` 기본값을 유지하고 shell이 `tomato`·`reachable`을 전달한다. 행동 순서를 도메인 정책으로 바꾸지 않고, StateTransform 입자 보충이나 빈 가지 회피를 위한 추가 탐색도 하지 않는다. 공개 상태 기반 행동 캐시는 두 rollout에 동일하게 적용한다.

```bash
# 규칙 rollout + 모델 기반 reachable belief 갱신
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable

# 이전 tree 갱신과 규칙 rollout 비교
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update tree

# 원본 균등 rollout + 원본 tree 갱신
./run/run_pomdp.sh tomato_po p1 --rollout random --belief-update tree
```

`--guide-prior-visits`의 양수 값 및 `--belief-update factorized`는 이전에 추가한 별도 확장이다. 현재 기본·규칙 rollout 비교에서 사용하지 않는다. 설정·로그는 `reference`, `rule_rollout_only`, `custom_extension`을 구분한다. 이전 11월 18–19일 성공 기록 중 prior·행동 순서 변경·입자 보충·추가 탐색 또는 factorized 갱신이 포함된 결과를 원본 POMCP나 rollout만의 효과로 보고하지 않는다.

## Tomato 규칙 rollout

`src/temporal/tomato_rollout.cc`의 기존 정책을 사용한다. rollout에서만 applicable action 중 하나를 고르는 결정론적 우선순위 규칙이다. Rollout 옵션 자체는 트리 확장에서 행동을 제거하거나 재정렬하지 않고, root prior·보상·시간 제약·particle 갱신도 바꾸지 않는다. 별도의 `--belief-update` 설정이 갱신 방식을 정한다. 실제 행동은 이 규칙을 바로 실행하는 것이 아니라 POMCP가 탐색 후 선택한다.

| 순서 | 공개 지식에 따른 선택 |
|---|---|
| 1 | 진행 중 로봇 작업이 있으면 다음 종료 시각으로 진행 |
| 2 | 손에 든 토마토의 품질 검사 → 썩으면 폐기, 신선하면 바구니에 넣기. 들고 있는 바구니는 내려놓기 |
| 3 | 열려 있는 벌통 관리 시간창의 작업을 수행하도록 이동·문 조작 |
| 4 | 가득 찬 상자는 컨베이어로 보내기. 바구니가 찼거나 남은 수확이 없으면 포장하러 이동·하역·포장 |
| 5 | 수확할 일이 있고 바구니가 없으면 있는 곳으로 이동해서 적재 |
| 6 | 현재 줄기에서 급수 미완료·cooldown 해제 상태이면 버튼 누르기 |
| 7 | 현재 위치 토마토의 숙도 검사 → 익었고 바구니 여유가 있으면 수확 |
| 8 | 미확인 토마토 위치 또는 남은 급수 작업이 있는 장소로 이동 |
| 9 | 남은 수확이 없으면 바구니를 포장소에 놓고 목표 위치로 귀환. 기다릴 때는 실제 다음 이벤트까지 진행 |

같은 우선순위의 후보는 입력의 객체 순서로 선택한다. 물리 실패 후에도 다음 rollout 선택 시 같은 규칙을 다시 평가한다. 숙도·상품성·위치는 `known` 정보만 읽으며, simulated particle의 미관측 참값으로 선택하지 않는다. rollout 도중의 생성 모델 관측이 들어오면 그 관측 정보는 사용한다. 별도의 landmark·시간제약 휴리스틱 값이나 OPTIC 호출은 없다.

이 정책은 별도의 domain knowledge 기준선이다. 이후 새 휴리스틱과 비교할 수 있지만, 큰 인스턴스나 stochastic 실패에서의 성공을 보장하지 않는다. `--belief-update tree`를 선택하면 기존 particle deprivation도 남아 있다.

## 현재 전이 모델 — 2026-11-19

Tomato의 물리 행동은 성공 0.9 / 실패 0.1이다. 2026-11-20 바닥 바구니 삽입·포장대 임시 보관·다시 집기를 추가해 현재 17개다. 고정 duration이 끝날 때 결과를 표본 추출하고, **같은 종료 응답**의 `observation.outcomes`로 결과를 정확히 알려 준다. 관측 오류 분포는 이후에 정한다. Duration·물리 목표는 유지한다. 초기 품질 prior는 공개 수량을 조건으로 하는 결합분포로 수정했다.

| 행동 | 전이 결과 | 종료 시 관측 |
|---|---|---|
| `navigate` | 목적지 0.9. 나머지 0.1은 출발 위치와 의도한 목적지 외의 연결된 위치에 균등 배분 | 결과 label·실제 위치·해당 위치의 on-vine 토마토 존재 여부 |
| 나머지 물리 행동 16개 | 성공 0.9: 작업 효과와 해당 완료 보상. 실패 0.1: 작업 효과·보상 없음, 시작 시 예약한 자원 복구 | `succeeded` 또는 `failed`; pick은 holding-tomato 값도 관측 |
| `inspect_ripeness`, `scan_quality` | 확률 1의 기존 검사 완료 | 기존 exact Boolean 관측 |

Tomato의 실패는 duration 전체를 소모한다. `restore_start: true`는 해당 행동이 시작 때 쓴 fact의 이전 값과 수치 변화량을 복원한다. 자원 소유권이나 다른 행동의 갱신을 자동 판별하는 기능은 아니다. 다른 행동도 쓰는 작업 fact에는 명시적인 실패 효과를 써야 한다. 물리 실패는 episode 종료나 -100 벌점의 원인이 아니다. 실제 시간·불변식·종료 조건 위반과 dead end에는 기존 -100이 적용된다. 실행기가 재시도를 자동 선택하지 않는다.

급수는 `press_water_switch` 하나로 표현한다. 성공한 10초 행동의 종료에서 급수량을 더하고, 목표량에 도달하면 `water-complete`를 만든다. 그 종료 시각 +1800초에 `water-ready`를 복구하는 `delayed_effects`를 예약한다. 실패하면 급수량·cooldown에 변화가 없어서 종료 직후 재시도할 수 있다. cooldown 중 로봇은 다른 일을 할 수 있으며, 모든 목표를 달성했다면 마지막 cooldown 종료까지 기다릴 필요가 없다. 기존 `water-cycle-repeat`, `water-cycle-final`, `automatic-cooldown`과 이들의 보조 초기 fact는 제거했다. 이 변경은 성공·실패 급수를 구별하기 위한 모델 수정이다.

공통 `effects`와 결과별 `transition.outcomes[].effects`를 합쳐 적용한다. `restore_start` 결과에는 공통 종료 효과를 적용하지 않는다. navigation의 `other_destination` 확률 0.1은 outcome-local 변수 `?actual`의 유효한 grounding에 나눈다. `where`는 immutable public proposition과 객체 equality만 검사한다. 각 grounded action의 확률 합은 1이다.

Butler YAML에는 행동별 성공확률 0.90–0.99의 확률적 행동 20개를 정의했다. 기동·물걸레 5개 행동과 자동 사이클 5개, 센서 1개는 확률 1이다. 활성 PO에서는 offline `_process` 보조행동을 제거했고 사이클은 별도의 agent 선택 없이 시작한다. 이동 실패 목적지는 나머지 연결된 위치와 출발 위치에 균등 배분하고 실제 위치를 관측한다. 값과 실패 효과는 [벤치마크 설명](../../../benchmark/README.md)을 따른다. 2026-11-20부터 Butler도 같은 native 환경과 random/tree POMCP에 연결했다. 공개 travel-time duration, 시작 효과로 성립하는 유지조건, 달력에서 바뀌는 식사 시간창을 처리한다. 전체 목표 경로는 확률 1 회귀 fixture로 검증하며, 실제 POMCP의 성공률과 구분한다.

Env와 생성 모델은 같은 전이·관측 엔진을 쓰며 RNG 상태는 분리한다. Python 진입점은 `--seed`에서 환경 seed를 `SHA256("<seed>:environment")`의 앞 64비트로 파생해 전달하고 두 seed를 기록한다. 환경 seed를 명시하면 동일 행동열의 실제 전이 난수열을 유지할 수 있다.

Native/Python의 `--belief-update tree`는 원본 비교 경로다. Shell은 `reachable`을 명시한다. 과거 `factorized` 확장은 초기 독립 요인에만 조건화하므로 비퇴화 전이가 있으면 거부한다. 결과를 관측하지 않는 확률적 수치 변화·rollback·delayed 효과도 지원하지 않는다. 현재 물리 행동은 결과를 관측하므로 이 제한에 해당하지 않는다.

현재 Tomato native 입력은 벌통 마감을 포함한 `TEMPORAL_PO3`다. 추가 `PRIOR_POPULATIONS_V1` 헤더는 공개된 클래스 개수와 해당 prior 그룹을 전달한다. `counted_prior.cc`는 모든 개체 배정에 대한 결합분포를 표본화하고, `temporal_input.py`는 개수·환경 정답의 일치를 검사한다. 관측 조건부 갱신에서도 같은 개수 제약을 사용하며, 원본 `search.cc`·`model.cc`·`tree.cc`는 변경하지 않는다. 이전 `TOMATO_PO5`도 읽는다. 이전 deterministic witness는 nominal projection의 회귀 검사로 사용한다. 별도 임시 테스트 입력에서 성공 결과 확률을 1로 두며, 실제 벤치마크 YAML의 확률은 바꾸지 않는다. 확률적 실패와 자원 복구는 별도 native 검사로 검증한다. 아래의 이전 프로토콜·성공 기록은 해당 시점 모델의 이력이다.

## 작업 진척 보상과 필수 목표 마감

Butler·Barman·Cafe의 문제 YAML은 `reward_milestones`를 사용한다. 각 항목은 `name`, `condition`, 양수 `reward`를 가지며, 최초 상태에서 이미 충족된 항목은 보상 없이 처리한다. 전이 뒤 처음 충족하면 한 번 지급한다. 지급 이력은 particle과 함께 복제하는 episode 상태이며 물리 행동의 실행 조건에는 사용하지 않는다. 실패 종료에는 중간 목표 보상을 추가하지 않는다.

`goal_deadlines`는 `name`, 초 단위 `time`, `condition`을 선언한다. 해당 시각의 완료 효과 뒤 조건을 검사하여 미달성 시 즉시 제약 실패·기존 실패 페널티를 적용한다. 진행 중 행동이 없어도 마감 시각은 advance의 다음 후보 시각이 된다. 환경과 생성 모델이 같은 구현을 사용한다. Butler는 아침·저녁 담기, Tomato는 벌통 열기·닫기 마감을 선언한다.

이 항목이 있는 입력은 native `TEMPORAL_PO3`/`TEMPORAL_MDP3`를 사용하며 기존 버전 입력도 읽는다. POMCP 코어, rollout, belief update는 이 변경의 대상이 아니다.

Butler는 `automatic: true`의 결정론적 durative 과정을 사용해 `TEMPORAL_PO4`로 컴파일한다. 버튼 조작 종료 후 과정의 trigger가 성립하면 같은 모델 시각에 환경이 시작한다. trigger는 시작 효과로 소비하며 별도 agent 행동·epsilon은 없다. 과정의 실제 duration, pending 자원·불변식·완료 관측은 동일 엔진에서 처리한다. 조리·세척·세탁·건조·바닥 건조가 이 방식이며, 기존 offline `_process` 보조 구간은 활성 PO에서 제거했다. 자동 과정이 진행되는 동안 조건이 허용하는 다른 로봇 작업을 선택할 수 있다.

## 구조

실제 환경은 공통 실행기와 도메인별 구성으로 분리한다. 전이·관측·보상·목표의 원본은 계속 benchmark YAML이다.

| 코드 | 역할 |
|---|---|
| `src/temporal/temporal.cc` | 실제 환경과 탐색 시뮬레이션이 공유하는 시간·전이·관측 커널 |
| `src/envs/common_env.cc` | 실제 상태와 환경 전용 RNG를 가진 공통 `Environment` 실행기 |
| `src/envs/domain_env.cc` | `DomainEnvironment` 모델 수명 관리, 도메인 등록·factory |
| `src/envs/tomato_env.cc` | `TomatoEnv`와 `tomato-po` 연결 |
| `src/envs/butler_env.cc` | `ButlerEnv`와 `butler-po` 연결 |
| `src/envs/barman_env.cc` | `BarmanEnv`와 `barman-po`/기존 `barman-mdp` 연결 |
| `src/envs/cafe_env.cc` | `CafeEnv`와 `cafe-po`/기존 `cafe-mdp` 연결 |

공개 인터페이스는 `include/pomcp/envs/`에 있다. 각 도메인 Env는 자기 인스턴스의 실제 상태·RNG를 관리하는 공통 실행기를 소유하고, 공유 모델의 수명을 보장한다. Planner는 이 모델로 particle을 생성·시뮬레이션하며 실제 세계의 state accessor는 받지 않는다. 같은 모델을 사용하는 Env를 여러 개 만들어도 실제 상태·시각·난수열은 독립적이다.

YAML 컴파일러는 기존 native magic 다음에 `ENVIRONMENT_V1 "<domain.name>" "<problem.name>"`이라는 공개 식별 정보를 기록한다. Factory는 이를 읽어 명시된 Env를 생성하며 `ready`/입력 검사 JSON의 `environment`, `domain`, `instance`에 연결 결과를 남긴다. 식별 정보가 없는 기존 native fixture는 공통 실행기를 사용한다. 명시했지만 등록되지 않은 이름은 오류이며 fact나 행동 이름으로 도메인을 추측하지 않는다.

작업 규칙은 `benchmark/<도메인>/domain.yaml`·`instance/`에서 수정하고, 공통 실행 의미는 커널에서 수정한다. 새 도메인의 타입·이름 연결은 도메인 Env 파일과 registry에 추가한다. 도메인별 C++ 파일에 YAML의 전이·관측 규칙을 중복 작성하지 않는다. 기존 실행 스크립트는 같은 factory를 사용한다.

```text
09_POMCP_cpp/
├── CMakeLists.txt
├── cmake/                  # 시스템 컴파일러가 없을 때 Zig 빌드
├── include/pomcp/
│   ├── model.h             # 상태·생성 모델·rollout·prior 인터페이스
│   ├── models.h            # Tiger와 비교용 유한 모델
│   ├── random.h            # CPython 호환 난수
│   ├── tree.h              # Agent, VNode, QNode
│   ├── search.h            # POMCP 설정·plan·update
│   ├── protocol.h          # 차등 검사 프로세스 인터페이스
│   ├── temporal.h          # 시간 상태·생성 모델·공통 실행기 인터페이스
│   └── envs/               # DomainEnvironment 및 네 도메인 Env 인터페이스
├── src/                    # 공통 커널·탐색·native main
│   ├── temporal_components/ # 이 폴더의 PTRPG·STN·평가 모델 및 지원 헤더
│   └── envs/               # 공통 실제 환경 실행기·도메인별 Env 구성·factory
├── third_party/boost/      # 이 폴더의 유리수 계산 헤더·라이선스
├── pomcp_cpp/              # YAML 입력 컴파일·프로세스 실행·watchdog
├── main.py                 # Tiger 또는 Tomato PO 실행 진입점
├── tests/                  # C++ 코어·native Env 회귀, 수동 실행 witness
├── requirements-build.txt
├── requirements-test.txt   # 원본 비교 환경에만 필요
└── build/portable/         # 생성 바이너리·라이브러리, Git 제외
```

프로젝트 루트의 `run/`에는 셸 스크립트만 둔다. 원본 비교 Python 도구는 [code/tools/compare_pomcp_cpp.py](../../tools/compare_pomcp_cpp.py)에 있다.

## 실행

프로젝트 루트에서 실행한다.

```bash
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable
```

[run_pomdp.sh](../../../run/run_pomdp.sh) 상단의 `BENCHMARKS`, `INSTANCES`와 시뮬레이션 수·깊이·실행 단계·particle 수·seed·할인율·탐색 상수를 수정한다. 공통 기본은 **여섯 PO 도메인 p1, random/tree**이며 위 명령은 Tomato 규칙 rollout과 reachable 갱신을 명시한다. `--check-input`으로 grounding만 검사할 수 있다. YAML 입력에는 루트 requirements에 포함된 PyYAML이 필요하다.

```bash
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable --check-input

# 실행마다 새 seed. 실제 seed는 터미널·settings.json·result.json에 기록
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable --seed random

# 직접 파일을 지정할 때
python3 -B code/02_pomcp/main.py \
  --domain benchmark/03_pomdp/01_tomato/domain.yaml \
  --problem benchmark/03_pomdp/01_tomato/instance/p1.yaml

# 고정 반복 대신 결정당 soft 탐색시간 사용
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable --sims -1 --planning-time 0.1

# 기존 일반 POMDP인 Tiger 예제
python3 -B code/02_pomcp/main.py --tiger --sims 1000 --depth 5 --steps 10 --seed 0
```

양수 `--sims`가 있으면 탐색의 soft 시간 예산보다 우선한다. Tomato 실행기는 별도 프로세스 watchdog으로 기본 결정 응답 5초·에피소드 300초를 제한한다. 결정 제한에는 탐색 이후 실행 피드백과 belief 갱신까지 포함한다. 모델 시간은 계산 중 정지한다. `--sims -1 --planning-time ...`는 원본 방식의 시간 기반 검색이다.

Native 프로세스는 기본 CPU affinity 2개·가상 메모리 12GiB 제한을 적용한다. Docker의 기존 cgroup 제한도 함께 적용된다. 스크립트 상단의 `CPU_COUNT`·`MEMORY_GIB` 또는 `--cpus`·`--memory-gib`로 조정한다.

결과는 `results/pomcp_po/<인스턴스_고유ID>/`의 `settings.json`, `trace.jsonl`, `result.json`, `stderr.txt`에 저장한다. 설정 파일에 입력·바이너리 해시를 기록하고 기존 실행을 덮어쓰지 않는다. `solved`·`constraint_violation`·`search_failed`·`decision_time_limit`·`episode_time_limit`·`step_limit`을 구분한다. 정상 실행 종료 코드만으로 목표 달성을 판정하지 않는다.

현재 만들어 둔 `build/portable/pomcp`를 실행한다. 실행 중 자동 설치·다운로드·컴파일은 하지 않는다. `POMCP_CPP_BINARY` 환경변수로 다른 실행기를 지정할 수 있다. 바이너리가 없는 새 체크아웃에서는 CMake와 C++ 컴파일러로 한 번 빌드해야 한다.

```bash
cmake -S code/02_pomcp -B code/02_pomcp/build
cmake --build code/02_pomcp/build --parallel 2
ctest --test-dir code/02_pomcp/build --output-on-failure
```

## 원본과 비교

비교용 Python 환경에만 참조 라이브러리를 설치한다. Native 실행에는 이 패키지가 필요 없다.

```bash
python3 -m pip install -r code/02_pomcp/requirements-test.txt
python3 -B code/tools/compare_pomcp_cpp.py --output results/pomcp_cpp/comparison.json
```

9개 조건 × 6개 seed **54/54 통과**. 고정 시뮬레이션 수에서 선택 행동, 전체 트리의 방문 수·Q값, 순서가 있는 particle 목록, 관측 후 belief와 트리, particle 부족 오류를 **수치 허용 오차 없이** 비교했다. 원본의 첫 확장·깊이 경계·prior·복수 step·0 step 처리도 포함한다. 실행시간 기반 탐색은 구현 속도에 따라 반복 수가 다르므로 같은 결과를 보장하지 않는다. 이 검사는 모든 가능한 모델에 대한 동치 증명이나 성공률 실험은 아니다.

## 우리 벤치마크와의 연결

`tomato_po`의 p1–p5를 읽는 로더·생성 모델·Env를 연결했다. `butler_po`는 아직 지원하지 않으며 입력 시 명시적으로 거부한다. `src/core/search.cc` 등 기존 POMCP 코어는 변경하지 않았다.

- Python loader는 공개 category predicate로 grounding하고, 공개 prior에서 가능한 fluent를 컴파일한다. 숨은 정답으로 행동·후보 세계를 줄이지 않는다.
- `TemporalModel`에는 실제 hidden 초기값을 저장하지 않는다. Planner 초기 particle은 공개 prior에서 표본 추출하고, `Environment`만 실제 hidden state를 보관한다.
- Particle은 명제·수량·시각·진행 중 행동·달력 위치와 공개 관측 기록을 가진다. 관측 후 prior 대안들의 일관성을 이용해 위치·숙도·상품성을 추론한다. `actions()`는 실제 hidden truth가 아닌 이 공개 지식으로 전제조건을 확인한다. 따라서 위치를 모르는 개체를 임의로 검사하거나, 상품성을 모르는 채 바구니에 넣는 행동도 제시하지 않는다.
- `start:<행동과 인자>`는 시작 효과를 적용하고 종료를 예약한다. `__advance__`는 다음 행동 종료·달력 변경·예약된 cooldown 종료 시각으로 진행한다. 완료 효과·관측을 처리한 뒤 그 결과를 사용하는 다음 시작도 같은 모델 시각에 가능하다. 성공한 급수의 종료에서만 +1800초 `water-ready` 효과를 예약한다. 이 시간은 YAML의 급수 규칙이며 최소 의존성 간격을 추가하지 않는다.
- 시간은 YAML의 duration·달력을 정확히 표현하는 공통 정수 tick으로 계산한다. 최소 시간 간격을 추가하거나 시간 전체를 임의로 반올림하지 않는다.
- `inspect_ripeness`, 이동 관측, 품질 검사와 완료 보상은 동일 엔진을 통해 실제 환경과 가상 particle 모두에서 계산한다. 수확/썩은 토마토 폐기 완료는 +10, 제약 위반·목표 미달 근무 종료·dead end로 실패하는 전환은 -100이다. YAML의 `reward_model.failure_penalty`로 조정하며, 실패 이후 absorbing 전이는 0으로 유지해 같은 실패에 중복 부과하지 않는다. 나머지 행동은 0이다. 외부 계산시간 제한이나 검색 오류는 모델의 물리 실패와 구분한다.
- `nsteps=1`은 start/advance 명령 하나당 탐색 깊이·할인 한 단계다. 실제 경과 초는 시간 상태에 별도로 기록한다. 실패·성공 상태는 이후 보상 0의 absorbing state로 표현하여 원본 코어를 유지한다. 불법 물리 행동에 self-loop나 대체 행동을 추가하지 않는다.

`--belief-update tree`는 시뮬레이션에서 만나지 못한 실제 관측을 받으면 원본의 `Particle deprivation.`으로 실패한다. `--belief-update factorized`는 명시적으로 선택하는 별도 확장이며 현재 기본에서 제외했다. 실제 정답을 particle에 주입하거나 다른 검색기로 전환하지 않는다.

`./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable --trace-search`는 `trace.jsonl`에 매 결정의 `search_diagnostics`를 추가한다. Root 행동별 Q값·방문 수, 관측 가지별 particle 수, 생성 모델 호출 수·종료 상태 호출 수·양의 보상 발생 건수·제약 위반 이유별 건수를 기록한다. 탐색·rollout 규칙과 RNG 소비는 바꾸지 않는다. 고정 반복 수로 비교하고, 계측 비용은 실제 응답시간에 포함한다.

2026-11-18 벌점 추가 전 seed 0과 사용자 랜덤 seed 두 개를 재현해 계측 전후 실제 행동·관측·보상·모델 시각이 일치함을 확인했다. 첫 결정에서는 모든 root Q가 0이었고, 각 1000회 시뮬레이션에서 양의 보상 없이 제약 위반이 발생했다. 당시 실패가 보상 0의 종료 상태라 원본의 Q 동률 선택 순서가 같은 행동열을 반복했다. 이후 사용자 요청으로 실패 벌점 -100을 환경과 생성 모델에 추가했다. 미래 위반 행동을 선택에서 제외하는 제약 검색은 없으며, 유한 벌점에 의한 선호와 시간 제약 준수 보장은 구분한다.

## Tomato의 두 rollout 정책

기본은 `--rollout random`이다. `--rollout tomato`를 지정하면 공개 지식 기반 규칙 rollout만 선택한다.

| 설정 | random | tomato |
|---|---|---|
| rollout의 다음 행동 | 합법 행동 균등 선택 | 공개 상태에 대한 작업 규칙 |
| 트리 확장·행동 순서 | 모델의 합법 행동 순서 | 동일 |
| 초기 Q·방문 수 | 원본 기본값 0 | 동일 |
| belief 갱신·보충 | 원본 트리 기반 갱신과 복제 보충 | 동일 |
| 시뮬레이션 예산 | 설정값 그대로 | 동일 |
| 시간 위반·particle 부족 | 실패를 기록 | 실패를 기록 |

규칙은 `src/temporal/tomato_rollout.cc`에 있다. 실제 hidden truth 대신 공개 관측과 그 추론값을 읽는다. 이 규칙이 시간 제약 준수를 보장하는 것은 아니다. 별도 옵션으로 prior 또는 factorized 갱신을 선택하면 rollout만 바꾸는 비교가 아니므로 `custom_extension`으로 기록한다.

기본 실험 모수는 512회 시뮬레이션, 깊이 40, particle 1024개, 할인율 1, 탐색 상수 10, 결정 5초·에피소드 300초다. 이는 현재 명시한 실험 설정이며 POMCP 알고리즘이 요구하는 유일한 모수가 아니다. 실패했다고 자동 조정하지 않는다.

## Tomato 어댑터 검증

2026-11-19부터 인위적인 최소 시간 간격을 제거했다. 아래의 초기 witness·FO 재생 및 2026-11-18 전체 실행 표는 이전 규칙의 이력이다. 현재의 같은 시각에서 완료 후 시작하는 규칙은 [실행 규칙](../../../asset/docs/01_guideline/TOMATO_PO_EXECUTION.md)을 따른다.

```bash
python3 -B -m unittest discover -s code/02_pomcp/tests -p 'test_temporal_adapter.py' -v

# 환경 규칙의 수동 witness 재생. POMCP가 찾은 계획이 아님
./run/run_pomdp.sh tomato_po p1 --rollout tomato --belief-update reachable \
  --replay code/02_pomcp/tests/fixtures/tomato_p1_witness.json --steps 1000
```

환경 검사 12개, 공개 지식 정책의 정답 변경·개체명 변경 검사 4개와 기존 원본 비교 54개가 통과했다. 정책 단독 검사는 전체 POMCP 실행과 구분한다. 수동 p1 witness는 모든 목표를 완료하며, 모델 시각 12620.001초·보상 50점이다. 센서 동작을 제외한 물리 행동 29개를 기존 FO 검사기로 재생해 모든 목표와 시간·자원 조건도 확인했다. 벌점 추가 전 기본 POMCP(seed 0, 1000 simulations, depth 30)는 7결정 후 급수 envelope의 종료 조건을 위반했다. 이 환경 검증을 POMCP 성공률로 보고하지 않는다. [초기 어댑터 검증 기록](verification/adapter_verification.json)과 [벌점 추가 검증](verification/penalty_verification.json)을 따른다.

## 2026-11-18 전체 POMCP 실행 확인

최종 `tomato` 설정으로 실제 Env를 실행했다. 아래는 정책 단독 witness가 아니라 POMCP의 선택→실행→관측→belief 갱신 전체 결과다.

| seed | 결과 | 결정 수 | 실제 계산시간 | 가장 긴 탐색 응답 | 보상 |
|---|---|---:|---:|---:|---:|
| 0 | solved | 141 | 112.46초 | 2.10초 | 50 |
| 10726069322025069137 | solved | 135 | 108.38초 | 2.11초 | 50 |

두 실행 모두 모델 시각 12620.001초에 종료했다. 이전에 빈 particle로 중단되던 결정에서는 실행 전 추가 탐색 한 배치가 필요했다. 모든 결정이 5초 watchdog을 통과했다. 포장·컨베이어·급수·벌통 닫기·귀환을 포함한 물리 행동 34개를 각각 기존 FO 검사기로 독립 재생하여 18개 목표와 조건·불변식·시간·자원 제약을 확인했다. 이 검사는 프로젝트 전용 검사기이며 VAL 인증은 아니다.

원본 코어 차등 비교 54/54, 환경 회귀 12개, 정책의 hidden-world/개체명 변경 4개, CTest 2개도 통과했다. 세부 설정·입력/바이너리/소스 해시·결과 경로는 [rollout_verification.json](verification/rollout_verification.json)에 남겼다. 기존 random 모드의 사용자 실패(급수 envelope 종료 위반, 7결정, -100)도 그대로 재현했다. 이 두 seed의 p1 성공을 전체 p1–p5 성공률이나 새 모드의 일반적 성능 보장으로 확장하지 않는다.

## 2026-11-19 최소 시간 간격 제거

`dependent_event_separation`과 native 최소 간격 값, 최근 읽기/쓰기 시각 추적, 의존성 해제만을 위한 `advance`를 제거했다. 종료 효과·관측을 처리한 다음 같은 모델 시각에서 다음 행동을 시작한다. 시간 진행은 실제 행동 종료와 문제 파일의 달력 변경만 사용한다. 입력 프로토콜은 `TOMATO_PO3`이며 이전 규칙의 native 입력은 재사용하지 않는다.

Env 회귀 13개, 정책 검사 4개, CTest 2개와 원본 코어 대조 54건이 통과했다. p1 seed 0의 전체 실행은 **solved, 50점, 92결정, 모델 시각 12620초**로 끝났다. 실제 계산시간은 46.58초였다. 이는 기존 지식 정책을 유지한 한 번의 회귀 실행이며, 이전 실행과 경로도 달라 계산 성능의 통제 실험으로 해석하지 않는다. 기존 FO 검사기는 같은 시각의 순차 종료·시작을 거부하므로 이번 결과의 검증 근거로 사용하지 않았다. [설정·결과·소스 해시](verification/timing_verification.json)를 따른다.

## 관측 조건부 belief 갱신 — 2026-11-19

한때 기본으로 연결했던 `--belief-update factorized`는 현재 별도 확장으로 격리했다. 현재 기본은 원본의 `--belief-update tree`다. `--belief-update tree`는 이전 원본 POMCP 트리 particle 갱신을 유지한다. 이 옵션은 `--rollout`과 독립적이고, shell 상단의 `BELIEF_UPDATE`에서 선택한다. factorized 설정을 원본 무작위 POMCP와 같은 baseline으로 보고하면 안 된다.

p2의 첫 이동은 토마토 12개의 위치에 대한 참·거짓을 한 번에 관측한다. 초기 독립 위치 prior에서 가능한 관측 조합은 4096개다. 기존 tree 모드는 실제 전체 조합을 시뮬레이션에서 만나지 못하면 실패하며, p2 seed 0과 사용자의 두 random seed가 6번째 결정에서 중단됐다. p2의 실제 초기세계에는 전체 목표를 만족하는 Env witness가 있으므로 문제 파일을 약화시키지 않았다.

`src/temporal/temporal_belief.cc`는 관측 packet의 Boolean 값을 각 초기 categorical factor의 대안에 대조한다. 관측 및 이력에 모순되는 대안의 확률을 0으로 두고 나머지 원래 확률을 정규화하여 PRE-action hidden state를 표본 추출한 다음, 같은 생성 모델로 선택한 행동을 실행한다. 전체 관측·완료·시간·공개 종료 상태·보상과 일치하는 다음 상태만 posterior particle로 채택한다. 관측하지 않은 숙도·품질은 기존 분포를 유지한다. Env 정답이나 실제 성공 개수는 입력으로 받지 않는다.

이 갱신은 매 단계 사용하며, tree update 예외를 잡고 정답을 주입하는 fallback이 아니다. 실제 관측 가지가 있으면 해당 subtree를 재사용하고 새 posterior로 root belief를 교체한다. 가지가 없으면 다음 탐색을 새 root에서 시작한다. 새 관측 가지의 방문 수·Q값을 발명하지 않는다. `belief_updated` 로그에 모드·particle 수·트리 재사용 여부·갱신시간을 기록한다. 갱신도 기존 결정당 5초 watchdog에 포함한다.

적용 범위는 현재 YAML의 독립 categorical 초기 prior, 결정론적 전이, 정확한 Boolean 관측과 공개 조건으로 결정되는 관측 대상이다. noisy sensor나 확률 전이에 일반적인 exact Bayesian filter라는 주장은 하지 않는다. 관측과 모델이 모순되면 오류로 종료한다. 과거 공개 비종료 goal 피드백의 상관관계는 rejection 조건으로 유지한다.

`src/core/search.cc`, `src/core/tree.cc`, `src/core/model.cc`, `src/core/random.cc`의 원본 코어는 변경하지 않았다. 그러나 **factorized 모드는 belief 갱신 절차를 추가한 확장**이며 원본 `POMCP.update()`와 동작이 같다는 주장은 하지 않는다. 원본 비교 54건은 원본 갱신 경로를 검사한다.

### 관측 갱신 변경 검증

| 실행 | 결과 | 결정 수 | 보상 |
|---|---|---:|---:|
| p2 seed 0, factorized | solved | 162 | 120 |
| p1 seed 0, factorized | solved | 96 | 50 |
| p2 seed 0, tree | 첫 위치 관측 후 Particle deprivation 재현 | 6 | 0 |

사용자가 제공한 random seed 14179324584755426583과 3775840092201229716도 factorized 모드에서 첫 위치 관측 갱신을 통과했다. 두 실행은 7결정에서 의도적으로 중단한 회귀 검사이며 전체 목표 완료로 세지 않는다. 두 경우 모두 실제 관측 subtree가 없어 새 root가 필요했으므로, 단순히 해당 관측을 탐색에서 우연히 본 경우만 검사한 것은 아니다.

Env·통합 검사 15개, 정책 검사 4개, CTest 3개 및 원본 코어 대조 54건이 통과했다. 추가 native 검사는 40개 Boolean의 동시 관측(2^40 조합), 미관측 prior 보존, 조건부 가중치 정규화, 원래 particle의 숨은 값과 독립적인 결과, 모순 관측 거부, 과거 비종료 goal 정보 보존을 확인한다. 전체 설정·입력·바이너리·소스 해시와 실행시간은 [belief_verification.json](verification/belief_verification.json)을 따른다.

## 확률 전이 검증 — 2026-11-19

행동별 categorical 전이 추가 후 stochastic 검사 5개, nominal projection 환경·설정 검사 16개, nominal 정책 검사 4개, CTest 3개와 원본 POMCP 코어 대조 54건이 통과했다. Native 전이 검사는 동일한 이동 전 상태에서 5000회 표본 추출하여 성공·균등 실패 목적지를 확인하고, pick 성공/실패·실패 후 재시도 가능성·즉시 종료 관측·미관측 결과 비공개·확률 1 허용·Env/시뮬레이터 일치·실제 환경 RNG 분리를 검사했다.

실제 Env replay에서 `--env-seed 8`은 pick 실패를 42초에 관측했고 보상 0·재시도 가능한 상태로 끝났다. `--env-seed 2`는 depot→row1 명령 후 25초에 실제 row2 도착과 row2 토마토를 관측했다. 이는 전이·관측 모델 검사이며 전체 POMCP 계획 성공으로 보고하지 않는다. [입력·바이너리·소스 해시와 결과](verification/stochastic_transition_verification.json)를 따른다.

## 전체 물리 행동 전이·급수 수정 검증 — 2026-11-19

최신 모델에서 Python 검사 24개(확률 전이 5·nominal 환경 15·nominal 정책 4), CTest 3개와 원본 POMCP 코어 대조 54건이 통과했다. Native 확률 검사는 이동 이외의 물리 행동 13종 실패·자원 복구·결과 관측·재시도를 확인했다. 이동 5000회 표본은 의도 위치 4505회, 실패 위치별 168·164·163회였다. 실패 급수의 즉시 재시도, 성공 종료 +1800초, 최종 급수 fact, 동시 행동 결과 보존과 미관측 fact 비공개도 검사했다.

실제 Env replay에서 급수는 35초 실패 → 같은 35초 재시도 → 45초 성공 → 1845초 cooldown 해제를 확인했다. 콘솔은 종료 시 관측한 `failed`·`succeeded`도 출력한다. Nominal p1·p2 수동 witness는 각각 12620초에 전체 목표를 완료했고 보상은 50·120이었다. **POMCP의 확률적 전체 문제 성공률을 측정한 결과는 아니다.** Butler는 정의 검사만 했다. [최신 검증 기록](verification/all_action_transition_verification.json)을 따른다.

## 규칙 rollout 활성화 검증 — 2026-11-19

기존 `TomatoRollout`을 shell 기본 `ROLLOUT="tomato"`로 활성화했다. 정책의 숨은 정답 참조 여부를 확인하기 위해 nominal 수동 실행의 매 상태에서 미관측 fact 참값을 뒤집고 캐시를 지워도 같은 행동을 권하는지 검사했다. Python 검사 24개와 CTest 3개가 통과했다. POMCP 코어 파일 4개의 SHA-256은 직전 검증과 같다.

사용자 seed `3736233689084726496`, 환경 seed `18168362951969775543`을 유지한 단일 실행은 벌통 열기·바구니 적재·급수·숙도 검사·수확·품질 검사·바구니 보관을 거쳐 10점을 얻었다. 20번째 결정, 149초에 `inspect_ripeness t06 row2`의 관측 후 `Particle deprivation.`으로 종료했다. 이는 성공률 비교가 아니며 particle 문제를 고친 결과도 아니다. [실행 설정·결과·관측 가지 진단](verification/rule_rollout_only_verification.json)을 따른다.

## Reachable belief 갱신 — 2026-11-19

사용자의 이전 `delete_me/scripts/models/belief_update.py`에서 전이 후보와 관측 likelihood를 결합하는 구조를 참고했다. 그 코드의 단일 `knowledge` 확장·MAP 확정·초기화는 가져오지 않았다. `src/temporal/reachable_belief.cc`는 현재 belief의 **모든 particle**을 입력으로 사용한다. 이전 tree 관측 가지의 방문 수나 저장된 입자 수에 갱신을 의존시키지 않는다.

현재 모델에서 센싱은 정확하고 모든 확률적 물리 결과 label을 종료 응답으로 관측한다. 따라서 각 source에 대해 관측된 결과와 일치하는 전이 분기를 공유 엔진으로 재생하고, 그 분기의 T 확률을 적용한다. 나머지 전이 분기는 O likelihood가 0이다. 여러 행동이 동시에 끝나면 결과 확률을 곱한다. 이는 새 전이 모델이나 센서 잡음 완화가 아니다.

초기 분포는 선언된 독립 categorical 요인으로 주어져 있다. 아직 변경되지 않은 초기 속성은 그 요인을 과거·현재 관측으로 조건화해 다시 표본 추출한다. **이 때문에 이전 유한 표본에 우연히 없던 상태도 선언된 prior와 관측 이력이 허용하면 생성할 수 있다.** 단순히 기존 particle에서 T만 적용하는 필터와 다른, 모델 기반 조건부 proposal이다. 관측·변경된 fact, 수치, clock, 진행 중 행동·cooldown은 보존한다. 실제 hidden 정답이나 MAP 상태를 주입하지 않는다.

가중치는 다음과 같다. 각 source의 이전 질량은 empirical belief에서의 중복 횟수로 표현된다.

```text
이전 질량 × 관측된 전이 분기 확률 × 새 초기 속성 증거의 조건부 확률
```

정확 관측과 맞지 않는 공개 효과는 0으로 배제한다. 조건부 초기 속성의 확률은 선언된 prior와 support에서 계산하며, 과거의 nonterminal goal 관측으로 생긴 상관관계도 포함한다. 정규화한 후보에서 systematic weighted resampling으로 검색에 전달할 동일 가중 particle을 만든다. 보충할 근거가 없으면 uniform 분포로 대체하지 않고 zero-support 오류를 기록한다.

`belief_updated` 로그에 source/candidate/retained 수, 서로 다른 전체 state 수(`unique_states`), 후보 가중치 ESS(`effective_samples`), 증거 확률을 남긴다. ESS는 서로 다른 상태 수와 다르므로 두 값을 함께 본다. 갱신 시간은 기존 결정당 5초 제한 안에 포함한다. 관측 가지가 있으면 subtree를 재사용하고 root belief를 교체하며, 없으면 다음 탐색에서 새 root를 만든다. 방문 수·Q를 발명하거나 추가 simulation을 실행하지 않는다.

지원 범위는 **관측되는 고정 확률 전이 결과, 정확 Boolean 관측, 공개 observation filter, fact 목표, 선언된 독립 초기 요인**이다. 숨은 조건부 효과·숨은 종료 조건·초기 latent fact의 시작 예약은 현재 명시적으로 거부한다. noisy O나 미관측 확률 전이에 대한 범용 필터로 주장하지 않는다. 검색 코어 `search.cc`, `tree.cc`, `model.cc`, `random.cc`는 바꾸지 않았지만, **belief 갱신 절차는 원본 이식과 구분되는 확장**이다.

이전 코드의 `scan`처럼 숙도·품질을 전이 때 새로 생성하지 않는다. 현재 YAML의 고정된 초기 hidden 속성을 관측 이력에 조건화하는 방식이며, 벤치마크 T/O/R·목표·시간 제약은 유지한다.

### Reachable 갱신 검증

Python 검사 26개·CTest 4개·원본 POMCP 코어 대조 54건이 통과했다. Native 분석 검사는 40개 동시 관측의 확률 `2^-40`, 상관된 초기 속성의 조건부 확률 `.75`, 이전 belief의 3:1 혼합 보존, 동시 전이 결과 `.9 × .8`, goal-status 상관관계와 모순 관측 거부를 확인한다. tree 관측 가지가 전혀 없는 한 번의 simulation 조건에서도 별도 filter 갱신을 확인했다.

동일한 stochastic Env에서 규칙 정책만 실행한 p1·p2는 전체 목표를 완료했다. 이는 filter/Env 통합 검사이며 POMCP 탐색 성공과 구분한다. 실제 POMCP p1 재실행(seed `12027729863868854456`, 환경 seed `7084549263406089312`)에서는 이전 실패 품질 관측을 통과하고 300번 갱신했다. 첫 위치 관측 후 서로 다른 state 수는 기존 tree의 2개에서 554개였으며, 전체 실행은 보상 30·300결정 `step_limit`으로 끝났다. 후반 이동 반복은 남아 있고 전체 계획 성공으로 보고하지 않는다. p2는 8결정 smoke test에서 첫 위치·숙도 관측 갱신을 통과했다. [설정·해시·범위·결과](verification/reachable_filter_verification.json)를 따른다.

PTRPG/STN 모드에서 모든 공개 상태의 물리 행동 후보와 시간 진행이 시간 제약으로 배제되면 `temporal_dead_end`로 종료한다. 미충족 마감과 남은 시간을 이유에 기록한다. 이는 마감 전에 이미 가능한 다음 행동이 없어진 상황이며, 환경에서 마감 위반이 실제로 발생한 `constraint_violation`이나 내부 `search_failed`와 구분한다. 시간창·행동 소요시간·전이 확률은 바꾸지 않는다.


### 여섯 PO 도메인에서 temporal heuristic으로 평가

```bash
./run/run_pomdp.sh all p1 --heuristic work_til --sims 512 --steps 100 --trace-search
```

`--heuristic`은 `ptrpg`, `temporal_landmark`, `optic`, `sapa_min_slack`, `lpg_time_threats`, `til_relaxed`, `sapa_maxspan`, `sapa_sumspan`, `window_work`, `duration_work`, `work_slack`, `work_threats`, `work_til`을 받는다. 이 모드에서는 random rollout을 temporal leaf 평가로 교체한다. 환경 보상은 실행 로그에 기록한다. 실행 가능한 행동, 동시 실행, 관측에 따른 tree belief 갱신은 기존 PO 모델에서 처리한다. Leaf 추정에는 실제 환경에서 숨긴 값 대신 시뮬레이션의 particle 사실과 진행 중인 행동의 시각을 쓴다. 선택 옵션을 생략하면 기존 random rollout 모드로 실행한다.

[계산식·비교 결과](../../../asset/docs/04_연구노트/20261126_temporal_heuristics.md)

### Temporal heuristic batch

```bash
./run/run_pomdp_batch.sh
```

기본 설정은 Tomato, Barman, Cafe, Machine Shop, Prob Match Cellar의 p1을 13개 heuristic과 seed 1–10으로 실행한다. Seed별 worker에는 물리 코어 하나를 배정한다. POMCP는 decision당 5초 동안 path sampling iteration을 수행한 뒤 action을 선택한다. Run은 최대 200회 decision을 수행하며, 개별 native 응답에는 10초 watchdog을 사용한다. 출력 폴더의 `summary.md`는 heuristic과 도메인별로 평균 Elapsed time per run과 Success rate를 실행 중에도 갱신한다.
