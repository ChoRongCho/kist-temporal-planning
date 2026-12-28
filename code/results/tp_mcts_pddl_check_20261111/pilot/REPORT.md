# 원본 생성기 → PDDL/config → C++ 차등 검증

원본 생성기로 만든 모델은 Python C_MCTS에, 세 입력 파일을 별도로 읽은 모델은 C++에 전달했다.

결정당 8회, 깊이 20, seed 0. 각 실행 최대 200개 전이, 외부 시간 한도 60초.

초기값·목표·행동 순서·지속시간·컴파일된 조건/효과·확률 효과 선언을 비교했다. 확률 결과는 조건 변수의 전체 참/거짓 조합과 배경 상태 네 종류에서 순서까지 대조했다. 실행에서는 상태·합법 행동·방문 수·가치·시간 구간·확률 분기·선택 행동·실행 시각을 대조했다.

원본처럼 목표가 참이면 진행 중 행동이 있어도 종료하며 사후 retiming하지 않는다. 일치에는 양쪽이 같은 탐색 실패에 도달한 경우도 포함된다. 단일 seed·고정 반복 비교이며 논문의 성공률이나 최적 계획을 재현했다는 뜻은 아니다.

| 입력 | 선택 방식 | 결과 | 일치 전이 |
|---|---|---|---:|
| 03_hosting_1 | rootInterval | [목표 도달 일치](03_hosting_1_rootInterval.json) | 4 |
| 07_machine_shop_2 | rootInterval | [목표 도달 일치](07_machine_shop_2_rootInterval.json) | 32 |
| 16_prob_conc_7 | rootInterval | [목표 도달 일치](16_prob_conc_7_rootInterval.json) | 16 |

합계: {'matched_goal': 3, 'matched_search_failure': 0, 'matched_prefix': 0, 'timeout': 0, 'error': 0}; 일치한 전이 52개.
