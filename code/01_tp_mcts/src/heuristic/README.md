# TP-MCTS 휴리스틱

각 실행 ID는 번호가 붙은 `.cc` 파일 하나에 대응한다. 다섯 프로젝트 변형의 파일명에서 `variant:` 접두사를 생략한다.

| 실행 ID | C++ 파일 | 이 파일이 정하는 값 |
| --- | --- | --- |
| `ptrpg` | [01_ptrpg.cc](01_ptrpg.cc) | 확률적 효과를 샘플링한 그래프에서 모든 목표가 처음 성립하는 시각을 구하고 PTRPG의 시간 score로 변환한다. |
| `temporal_landmark` | [02_temporal_landmark.cc](02_temporal_landmark.cc) | 필수 fact와 action 사이의 시간 제약에서 목표 완료까지 남은 시간의 하한을 구한다. |
| `optic` | [03_optic.cc](03_optic.cc) | OPTIC이 현재 leaf의 실행 기록을 반영해 계산한 relaxed plan의 step 수를 사용한다. |
| `sapa_min_slack` | [04_sapa_min_slack.cc](04_sapa_min_slack.cc) | deadline이 있는 목표마다 deadline에서 첫 도달 시각을 뺀 뒤 최솟값을 취한다. |
| `lpg_time_threats` | [05_lpg_time_threats.cc](05_lpg_time_threats.cc) | leaf에서 목표까지의 relaxed plan을 기준 일정으로 삼고, 선행 action 삽입에 따른 지연이 slack을 넘는 후속 action의 수를 센다. |
| `til_relaxed` | [06_til_relaxed.cc](06_til_relaxed.cc) | COLIN-TRH가 현재 실행 기록과 TIL 시각을 반영해 반환한 duration 조정량을 사용한다. 완화된 하위 문제는 COLIN이 푼다. |
| `sapa_maxspan` | [07_sapa_maxspan.cc](07_sapa_maxspan.cc) | 마지막 목표의 첫 도달 시각에서 현재 시각을 뺀다. |
| `sapa_sumduration` | [08_sapa_sumduration.cc](08_sapa_sumduration.cc) | 목표에서 선행 action을 역추적해 선택된 각 action의 duration을 한 번씩 더한다. |
| `variant:sapa_goal_time_sum` | [09_sapa_goal_time_sum.cc](09_sapa_goal_time_sum.cc) | 현재 시각부터 각 목표에 처음 도달할 때까지 걸리는 시간을 모두 더한다. |
| `variant:optic_length_control` | [10_optic_length_control.cc](10_optic_length_control.cc) | 같은 leaf에 같은 OPTIC 계산을 한 번 더 적용하는 실험 대조군이다. |
| `variant:optic_length_x_sapa_slack` | [11_optic_length_x_sapa_slack.cc](11_optic_length_x_sapa_slack.cc) | OPTIC score × Sapa Minimum Slack score |
| `variant:optic_length_x_lpg_threats` | [12_optic_length_x_lpg_threats.cc](12_optic_length_x_lpg_threats.cc) | OPTIC score × LPG-td Time Threats score |
| `variant:optic_length_x_til_relaxed` | [13_optic_length_x_til_relaxed.cc](13_optic_length_x_til_relaxed.cc) | OPTIC score × TIL-Relaxed score |
| `til_relaxed_mod` | [14_til_relaxed_mod.cc](14_til_relaxed_mod.cc) | 같은 TIL-Relaxed 평가식을 사용하고, MDP에서 기록한 endpoint를 재생하는 부분을 수정한다. |

## 실행 경로

[main.cc](../main.cc)는 [heuristic.cc](heuristic.cc) 하나를 포함한다. 관리 파일은 실행 ID에 맞는 평가 함수를 선택한다. [leaf_types.h](leaf_types.h)는 leaf의 facts, action, 시각, 평가 함수의 입력과 반환 형식을 정의한다.

각 휴리스틱의 `.cc`에는 `#include`가 없다. TP-MCTS에 돌려주는 score의 식도 각 파일에 있다. 예를 들어 Sapa Max-Span의 그래프 확장과 최대 도달 시간 계산은 모두 [07_sapa_maxspan.cc](07_sapa_maxspan.cc)에 있다. Sapa Minimum Slack의 그래프 확장과 최소 여유 계산은 [04_sapa_min_slack.cc](04_sapa_min_slack.cc)에 있다. 따라서 한쪽의 계산을 바꾸면 그 파일을 선택한 실험에만 적용된다.

OPTIC과 TIL-Relaxed는 해당 파일에 지정한 저자의 실행 파일에서 raw cost를 얻는다. OPTIC은 relaxed plan의 길이를, COLIN-TRH는 duration 조정량을 계산한다. 현재 leaf와 실행 기록을 저자 실행 파일에 전달하는 부분은 [PDDL replay](../../tp_mcts_cpp/pddl_replay.py)에 있다.

세 곱셈 조합은 각각 자신의 파일에서 두 항의 계산과 결합식을 정한다. 예를 들어 [OPTIC Length × Sapa Minimum Slack](11_optic_length_x_sapa_slack.cc)은 OPTIC을 지정하고 Sapa의 그래프와 최소 여유를 이 파일에서 계산한다. 두 항은 같은 leaf에서 샘플링한 같은 전이 결과를 쓴다. 두 raw cost가 유한한 `a`, `b`이면 `h = a + b + a*b`이고, `1/(1+h)`는 두 score의 곱이다. 한 항이라도 `dead_end`이면 score는 0이다.

## TIL-Relaxed-mod 비교

`til_relaxed_mod`는 기록된 endpoint를 순서대로 재생하고, 요청된 leaf에서만 COLIN을 호출한다. Relaxed plan과 이미 실행한 prefix를 합칠 때 실제 시작·종료 순서를 사용한다. 같은 시각의 endpoint는 원래 시간과 순서를 유지한다. 진행 중인 행동의 보조 action은 실제 시작 시각에서 남은 duration을 계산하며 한 번만 완료할 수 있다. 확률적으로 작업 효과가 모두 사라진 action은 하위 PDDL에 빈 effect `(and)`로 출력한다. duration 조정량 계산과 `1/(1+h)` 변환은 기존 방식을 사용한다. COLIN의 LP가 prefix를 재생할 수 없으면 `unsupported_input`을 기록한다. [COLIN-TRH replay 수정](../../tools/colin-trh-evaluate-leaf.patch)

기존 [COLIN-TRH 빌드 스크립트](../../tools/build_til_reference.sh)는 두 실행 파일 `colin-trh`와 `colin-trh-mod`를 만든다. 두 방식을 비교하려면 실행 ID를 직접 지정한다.

```bash
./run/run_debug_60.sh --benchmarks 4 --cases 9 10 --heuristics til_relaxed til_relaxed_mod
```

독립적인 root 점수 진단을 생략하고 MCTS decision을 수행하려면 `--skip-root-evaluation`을 추가한다. 로그에는 동일한 state, STN 및 선택 후보가 기록된다.

## 과거 실험 재현

`mdp all`은 기존 01–13번을 선택한다. [src/legacy_heuristics/](../legacy_heuristics/)는 과거 실험을 다시 실행할 수 있도록 빌드에 포함한다. 명시적으로 `legacy:optic` 같은 ID를 선택하면 그때 이 구현을 쓴다. `mdp legacy`는 과거 구현 12개와 PTRPG를 선택한다. [실행 목록](../../tp_mcts_cpp/experiment_selection.py)
