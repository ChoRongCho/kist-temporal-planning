# TP-MCTS 휴리스틱

각 실행 ID는 번호가 붙은 `.cc` 파일 하나에 대응한다. 다섯 프로젝트 변형의 파일명에서 `variant:` 접두사를 생략한다.

| 실행 ID | C++ 파일 | 이 파일이 정하는 값 |
| --- | --- | --- |
| `ptrpg` | [01_ptrpg.cc](01_ptrpg.cc) | 확률적 효과를 샘플링한 그래프에서 모든 목표가 처음 성립하는 시각을 구하고 PTRPG의 시간 score로 변환한다. |
| `temporal_landmark` | [02_temporal_landmark.cc](02_temporal_landmark.cc) | 필수 fact와 action 사이의 시간 제약에서 목표 완료까지 남은 시간의 하한을 구한다. |
| `optic` | [03_optic.cc](03_optic.cc) | Temporal RPG에서 목표를 역추적해 선택한 시작·종료 endpoint를 센다. |
| `sapa_min_slack` | [04_sapa_min_slack.cc](04_sapa_min_slack.cc) | deadline이 있는 목표마다 deadline에서 첫 도달 시각을 뺀 뒤 최솟값을 취한다. |
| `lpg_time_threats` | [05_lpg_time_threats.cc](05_lpg_time_threats.cc) | leaf에서 목표까지의 relaxed plan을 기준 일정으로 삼고, 선행 action 삽입에 따른 지연이 slack을 넘는 후속 action의 수를 센다. |
| `til_relaxed` | [06_til_relaxed.cc](06_til_relaxed.cc) | TIL의 순서를 유지하는 완화 문제를 푼 뒤, 원래 TIL 시각을 복원하는 데 필요한 duration 조정량을 구한다. |
| `sapa_maxspan` | [07_sapa_maxspan.cc](07_sapa_maxspan.cc) | 마지막 목표의 첫 도달 시각에서 현재 시각을 뺀다. |
| `sapa_sumduration` | [08_sapa_sumduration.cc](08_sapa_sumduration.cc) | 목표에서 선행 action을 역추적해 선택된 각 action의 duration을 한 번씩 더한다. |
| `variant:sapa_goal_time_sum` | [09_sapa_goal_time_sum.cc](09_sapa_goal_time_sum.cc) | 현재 시각부터 각 목표에 처음 도달할 때까지 걸리는 시간을 모두 더한다. |
| `variant:optic_length_control` | [10_optic_length_control.cc](10_optic_length_control.cc) | 같은 leaf에 같은 OPTIC 계산을 한 번 더 적용하는 실험 대조군이다. |
| `variant:optic_length_x_sapa_slack` | [11_optic_length_x_sapa_slack.cc](11_optic_length_x_sapa_slack.cc) | OPTIC score × Sapa Minimum Slack score |
| `variant:optic_length_x_lpg_threats` | [12_optic_length_x_lpg_threats.cc](12_optic_length_x_lpg_threats.cc) | OPTIC score × LPG-td Time Threats score |
| `variant:optic_length_x_til_relaxed` | [13_optic_length_x_til_relaxed.cc](13_optic_length_x_til_relaxed.cc) | OPTIC score × TIL-Relaxed score |
| `til_relaxed_mod` | [14_til_relaxed_mod.cc](14_til_relaxed_mod.cc) | 현재 leaf와 진행 중인 행동을 입력으로 받아 TIL-Relaxed 계산을 자체 수행한다. |
| `temporal_merge_and_shrink` | [15_temporal_merge_and_shrink.cc](15_temporal_merge_and_shrink.cc) | 실행 변수를 둔 surrogate를 merge-and-shrink하고, 추상 상태의 goal-makespan 식에 leaf의 시각을 대입한다. |

## 구현 구조

[heuristic.cc](heuristic.cc)는 실행 ID를 등록한다. [leaf_types.h](leaf_types.h)는 입력과 반환 타입을 선언한다. 번호가 붙은 파일마다 그래프 확장, 비용 계산, score 변환을 구현한다. 곱셈 조합은 두 raw cost를 각 파일에서 계산한다. 두 비용이 유한한 `a`, `b`이면 결합 비용은 `a + b + a*b`이고, `1/(1+h)`는 각 score의 곱이다. 두 항은 같은 leaf에서 샘플링한 같은 전이 결과를 사용한다.

## 이전 reference replay와의 비교

`optic` 계열은 TP-MCTS의 grounded 입력으로 relaxed plan length를 계산한다. OPTIC의 실행 파일은 `--optic-binary`를 지정한 PDDL 대조 실험에서 별도로 사용할 수 있다. 예를 들어 Barman p1 초기 상태에서 native 계산은 22, 저자 실행 파일은 24를 반환한다.

`til_relaxed`와 `til_relaxed_mod`는 TIL 순서가 유지된 상태 공간에서 후속 계획을 찾고, 그 계획의 causal constraint과 원래 TIL 시각으로 STN을 만든다. duration 조정량 계산은 각 파일에 구현돼 있다. 두 실행 ID는 기록된 상태와 진행 중인 행동을 직접 받으므로 하나의 leaf에서 같은 계산을 수행한다. 기존 수정판의 차이는 COLIN-TRH에 prefix를 재생하는 방식에 있었다. COLIN-TRH와 같은 완화 계획을 찾는다는 보장은 없으므로 과거 실험과 비교할 때는 evaluator를 함께 기록한다. 원 저자 실행 파일과 수정 replay를 대조하려면 PDDL 경로에서 `--trh-binary`를 명시한다.

```bash
./run/run_debug_60.sh --benchmarks 4 --cases 9 10 --heuristics optic til_relaxed til_relaxed_mod
```

## 과거 실험 재현

`mdp all`은 기존 01–13번을 선택한다. [src/legacy_heuristics/](../legacy_heuristics/)는 과거 실험을 다시 실행할 수 있도록 빌드에 포함한다. 명시적으로 `legacy:optic` 같은 ID를 선택하면 그때 이 구현을 쓴다. `mdp legacy`는 과거 구현 12개와 PTRPG를 선택한다. [실행 목록](../../python/execution/experiment_selection.py)

## Temporal Merge-and-Shrink 실행

```bash
./run/run_debug_60.sh --benchmarks 1 2 --cases 1 6 --heuristics temporal_merge_and_shrink
./run/run_mdp.sh --heuristics temporal_merge_and_shrink
```

Brandão 등의 논문 §§4.1–4.4에 따라 변수를 투영한 transition graph를 같은 action label에서 동기화해 병합한다. `use`와 `chg`에 대한 max 식을 목표에서 역전파하고, 한 상태에서 여러 경로가 나온 경우 지배되는 식을 제거한다. 같은 목표 여부와 같은 식을 가진 상태를 합치는 h-preserving shrinking을 적용한다. 각 목표에서 인과 관계를 따라 작은 abstraction을 구성하고 하한 중 최댓값으로 남은 makespan을 구한다. 입력 topology와 시간 상수가 같은 leaf는 컴파일한 식을 재사용한다. [논문](https://doi.org/10.1613/jair.1.18212)

TP-MCTS 어댑터는 leaf마다 미래 outcome을 샘플링하고, 컴파일된 endpoint의 실행 변수와 STN 시각을 전달한다. 종료 시각이 예약된 action은 별도로 표현한다. 실행 카운터는 이 입력에서 각 grounded endpoint 쌍을 추적하는 Boolean 변수다. 논문의 압축 가능한 action 판정이나 Fast Downward 변수 순서를 사용하지 않는다. 토폴로지가 샘플에 따라 달라지므로 필요한 식은 해당 topology가 처음 나타날 때 계산한다. edge, formula update, class 상한은 각각 500, 500, 100이다. 다음 merge가 상한을 초과하면 이미 계산한 작은 abstraction의 하한을 사용한다.

명시적인 goal deadline을 검사하고, 모든 achiever에 TIL 전제조건으로부터 종료 시각 상한을 얻을 수 있으면 그 상한도 검사한다. 선택한 시나리오의 하한이 deadline을 넘으면 score는 0이다. 유한한 남은 makespan `h`는 `1/(1+h)`로 변환한다. 시나리오의 score 0은 확률적 MDP 전체의 dead-end 인증에 사용하지 않는다. [수식과 pseudocode](../../../../latex/heuristics/section/05_temporal_merge_and_shrink.tex)

## 경과 시간을 포함한 score

`--include-elapsed`는 남은 시간 `h`에 root부터 leaf까지 흐른 model time을 더한 뒤 `1/(1+h)`를 계산한다. `h`가 남은 시간인 `temporal_landmark`, `sapa_maxspan`, `temporal_merge_and_shrink`에서만 쓸 수 있고 기본값은 끔이다. [비교 결과](../../../../asset/docs/04_연구노트/20261216.md)

```bash
./run/run_debug_60.sh --heuristics temporal_merge_and_shrink --include-elapsed
```
