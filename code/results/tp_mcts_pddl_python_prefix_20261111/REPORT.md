# 원본 생성기 → PDDL/config → C++ 차등 검증

원본 생성기로 만든 모델은 Python C_MCTS에, 세 입력 파일을 별도로 읽은 모델은 C++에 전달했다.

결정당 8회, 깊이 20, seed 0. 각 실행 최대 10개 전이, 외부 시간 한도 60.0초.

초기값·목표·행동 순서·지속시간·컴파일된 조건/효과·확률 효과 선언을 비교했다. 확률 결과는 조건 변수의 전체 참/거짓 조합과 배경 상태 네 종류에서 순서까지 대조했다. 실행에서는 상태·합법 행동·방문 수·가치·시간 구간·확률 분기·선택 행동·실행 시각을 대조했다.

원본처럼 목표가 참이면 진행 중 행동이 있어도 종료하며 사후 retiming하지 않는다. 일치에는 양쪽이 같은 탐색 실패에 도달한 경우도 포함된다. 단일 seed·고정 반복 비교이며 논문의 성공률이나 최적 계획을 재현했다는 뜻은 아니다.

| 입력 | 선택 방식 | 결과 | 일치 전이 |
|---|---|---|---:|
| 06_nasa_rover_3 | rootInterval | [접두부 일치](06_nasa_rover_3_rootInterval.json) | 10 |
| 06_nasa_rover_3 | avg | [접두부 일치](06_nasa_rover_3_avg.json) | 10 |
| 06_nasa_rover_3 | max | [접두부 일치](06_nasa_rover_3_max.json) | 10 |
| 09_machine_shop_4 | rootInterval | [접두부 일치](09_machine_shop_4_rootInterval.json) | 10 |
| 09_machine_shop_4 | avg | [접두부 일치](09_machine_shop_4_avg.json) | 10 |
| 09_machine_shop_4 | max | [접두부 일치](09_machine_shop_4_max.json) | 10 |

합계: {'matched_goal': 0, 'matched_search_failure': 0, 'matched_prefix': 6, 'timeout': 0, 'error': 0}; 일치한 전이 60개.
