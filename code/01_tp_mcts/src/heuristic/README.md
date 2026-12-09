# TP-MCTS 휴리스틱 13개

`./run/run_mdp.sh mdp all`의 각 실행 ID에 대응하는 계산은 같은 이름의 `.cc` 한 파일에서 찾을 수 있다. 파일명은 실행 ID와 같으며 다섯 프로젝트 변형의 `variant:` 접두사만 생략한다.

| 실행 ID | C++ 파일 | 이 파일이 정하는 값 |
| --- | --- | --- |
| `ptrpg` | [ptrpg.cc](ptrpg.cc) | 확률적 효과를 샘플링한 그래프에서 모든 목표가 처음 성립하는 시각을 구하고 PTRPG의 시간 score로 변환한다. |
| `temporal_landmark` | [temporal_landmark.cc](temporal_landmark.cc) | 필수 fact와 action 사이의 시간 제약에서 목표 완료까지 남은 시간의 하한을 구한다. |
| `optic` | [optic.cc](optic.cc) | OPTIC이 현재 leaf의 실행 기록을 반영해 계산한 relaxed plan의 step 수를 사용한다. |
| `sapa_min_slack` | [sapa_min_slack.cc](sapa_min_slack.cc) | deadline이 있는 목표마다 deadline에서 첫 도달 시각을 뺀 뒤 최솟값을 취한다. |
| `lpg_time_threats` | [lpg_time_threats.cc](lpg_time_threats.cc) | leaf에서 목표까지의 relaxed plan을 기준 일정으로 삼고, 선행 action 삽입에 따른 지연이 slack을 넘는 후속 action의 수를 센다. |
| `til_relaxed` | [til_relaxed.cc](til_relaxed.cc) | COLIN-TRH가 현재 실행 기록과 TIL 시각을 반영해 반환한 duration 조정량을 사용한다. 완화된 하위 문제는 COLIN이 푼다. |
| `sapa_maxspan` | [sapa_maxspan.cc](sapa_maxspan.cc) | 마지막 목표의 첫 도달 시각에서 현재 시각을 뺀다. |
| `sapa_sumduration` | [sapa_sumduration.cc](sapa_sumduration.cc) | 목표에서 선행 action을 역추적해 선택된 각 action의 duration을 한 번씩 더한다. |
| `variant:sapa_goal_time_sum` | [sapa_goal_time_sum.cc](sapa_goal_time_sum.cc) | 현재 시각부터 각 목표에 처음 도달할 때까지 걸리는 시간을 모두 더한다. |
| `variant:optic_length_control` | [optic_length_control.cc](optic_length_control.cc) | 같은 leaf에 같은 OPTIC 계산을 한 번 더 적용하는 실험 대조군이다. |
| `variant:optic_length_x_sapa_slack` | [optic_length_x_sapa_slack.cc](optic_length_x_sapa_slack.cc) | OPTIC score × Sapa Minimum Slack score |
| `variant:optic_length_x_lpg_threats` | [optic_length_x_lpg_threats.cc](optic_length_x_lpg_threats.cc) | OPTIC score × LPG-td Time Threats score |
| `variant:optic_length_x_til_relaxed` | [optic_length_x_til_relaxed.cc](optic_length_x_til_relaxed.cc) | OPTIC score × TIL-Relaxed score |

## 실행 경로

[main.cc](../main.cc)는 [heuristic.cc](heuristic.cc) 하나를 포함한다. 이 관리 파일이 13개 구현을 포함하고 실행 ID에 맞는 평가 함수를 선택한다. [leaf_types.h](leaf_types.h)는 leaf의 facts, action, 시각, 평가 함수의 입력과 반환 형식을 정의한다.

각 휴리스틱의 `.cc`에는 `#include`가 없다. TP-MCTS에 돌려주는 score의 식도 각 파일에 있다. 예를 들어 Sapa Max-Span의 그래프 확장과 최대 도달 시간 계산은 모두 [sapa_maxspan.cc](sapa_maxspan.cc)에 있다. Sapa Minimum Slack의 그래프 확장과 최소 여유 계산은 [sapa_min_slack.cc](sapa_min_slack.cc)에 있다. 따라서 한쪽의 계산을 바꾸면 그 파일을 선택한 실험에만 적용된다.

OPTIC과 TIL-Relaxed는 해당 파일에 지정한 저자의 실행 파일에서 raw cost를 얻는다. OPTIC은 relaxed plan의 길이를, COLIN-TRH는 duration 조정량을 계산한다. 현재 leaf와 실행 기록을 저자 실행 파일에 전달하는 부분은 [PDDL replay](../../tp_mcts_cpp/pddl_replay.py)에 있다.

세 곱셈 조합은 각각 자신의 파일에서 두 항의 계산과 결합식을 정한다. 예를 들어 [OPTIC Length × Sapa Minimum Slack](optic_length_x_sapa_slack.cc)은 OPTIC을 지정하고 Sapa의 그래프와 최소 여유를 이 파일에서 계산한다. 두 항은 같은 leaf에서 샘플링한 같은 전이 결과를 쓴다. 두 raw cost가 유한한 `a`, `b`이면 `h = a + b + a*b`이고, `1/(1+h)`는 두 score의 곱이다. 한 항이라도 `dead_end`이면 score는 0이다.

## 과거 실험 재현

`mdp all`은 위 표의 13개를 선택한다. [src/legacy_heuristics/](../legacy_heuristics/)는 과거 실험을 다시 실행할 수 있도록 빌드에 포함한다. 명시적으로 `legacy:optic` 같은 ID를 선택하면 그때 이 구현을 쓴다. `mdp legacy`는 과거 구현 12개와 PTRPG를 선택한다. [실행 목록](../../tp_mcts_cpp/experiment_selection.py)
