# 원본 생성기 → PDDL/config → C++ 차등 검증

원본 생성기로 만든 모델은 Python C_MCTS에, 세 입력 파일을 별도로 읽은 모델은 C++에 전달했다.

결정당 8회, 깊이 20, seed 0. 각 실행 최대 200개 전이, 외부 시간 한도 60.0초.

초기값·목표·행동 순서·지속시간·컴파일된 조건/효과·확률 효과 선언을 비교했다. 확률 결과는 조건 변수의 전체 참/거짓 조합과 배경 상태 네 종류에서 순서까지 대조했다. 실행에서는 상태·합법 행동·방문 수·가치·시간 구간·확률 분기·선택 행동·실행 시각을 대조했다.

원본처럼 목표가 참이면 진행 중 행동이 있어도 종료하며 사후 retiming하지 않는다. 일치에는 양쪽이 같은 탐색 실패에 도달한 경우도 포함된다. 단일 seed·고정 반복 비교이며 논문의 성공률이나 최적 계획을 재현했다는 뜻은 아니다.

| 입력 | 선택 방식 | 결과 | 일치 전이 |
|---|---|---|---:|
| 01_stuck_car_1 | rootInterval | [목표 도달 일치](01_stuck_car_1_rootInterval.json) | 14 |
| 01_stuck_car_1 | avg | [목표 도달 일치](01_stuck_car_1_avg.json) | 12 |
| 01_stuck_car_1 | max | [목표 도달 일치](01_stuck_car_1_max.json) | 6 |
| 02_stuck_car_2 | rootInterval | [같은 탐색 실패](02_stuck_car_2_rootInterval.json) | 51 |
| 02_stuck_car_2 | avg | [목표 도달 일치](02_stuck_car_2_avg.json) | 36 |
| 02_stuck_car_2 | max | [목표 도달 일치](02_stuck_car_2_max.json) | 11 |
| 03_hosting_1 | rootInterval | [목표 도달 일치](03_hosting_1_rootInterval.json) | 4 |
| 03_hosting_1 | avg | [같은 탐색 실패](03_hosting_1_avg.json) | 2 |
| 03_hosting_1 | max | [같은 탐색 실패](03_hosting_1_max.json) | 2 |
| 04_nasa_rover_1 | rootInterval | [같은 탐색 실패](04_nasa_rover_1_rootInterval.json) | 67 |
| 04_nasa_rover_1 | avg | [같은 탐색 실패](04_nasa_rover_1_avg.json) | 65 |
| 04_nasa_rover_1 | max | [목표 도달 일치](04_nasa_rover_1_max.json) | 54 |
| 05_nasa_rover_2 | rootInterval | [같은 탐색 실패](05_nasa_rover_2_rootInterval.json) | 141 |
| 05_nasa_rover_2 | avg | [목표 도달 일치](05_nasa_rover_2_avg.json) | 100 |
| 05_nasa_rover_2 | max | [목표 도달 일치](05_nasa_rover_2_max.json) | 89 |
| 06_nasa_rover_3 | rootInterval | [외부 시간 한도](06_nasa_rover_3_rootInterval.json) | 0 |
| 06_nasa_rover_3 | avg | [외부 시간 한도](06_nasa_rover_3_avg.json) | 0 |
| 06_nasa_rover_3 | max | [외부 시간 한도](06_nasa_rover_3_max.json) | 0 |
| 07_machine_shop_2 | rootInterval | [목표 도달 일치](07_machine_shop_2_rootInterval.json) | 32 |
| 07_machine_shop_2 | avg | [목표 도달 일치](07_machine_shop_2_avg.json) | 28 |
| 07_machine_shop_2 | max | [목표 도달 일치](07_machine_shop_2_max.json) | 32 |
| 08_machine_shop_3 | rootInterval | [같은 탐색 실패](08_machine_shop_3_rootInterval.json) | 53 |
| 08_machine_shop_3 | avg | [목표 도달 일치](08_machine_shop_3_avg.json) | 35 |
| 08_machine_shop_3 | max | [같은 탐색 실패](08_machine_shop_3_max.json) | 56 |
| 09_machine_shop_4 | rootInterval | [같은 탐색 실패](09_machine_shop_4_rootInterval.json) | 64 |
| 09_machine_shop_4 | avg | [같은 탐색 실패](09_machine_shop_4_avg.json) | 78 |
| 09_machine_shop_4 | max | [외부 시간 한도](09_machine_shop_4_max.json) | 0 |
| 10_simple_10 | rootInterval | [목표 도달 일치](10_simple_10_rootInterval.json) | 20 |
| 10_simple_10 | avg | [목표 도달 일치](10_simple_10_avg.json) | 20 |
| 10_simple_10 | max | [목표 도달 일치](10_simple_10_max.json) | 20 |
| 11_simple_11 | rootInterval | [목표 도달 일치](11_simple_11_rootInterval.json) | 22 |
| 11_simple_11 | avg | [목표 도달 일치](11_simple_11_avg.json) | 22 |
| 11_simple_11 | max | [목표 도달 일치](11_simple_11_max.json) | 22 |
| 12_simple_12 | rootInterval | [목표 도달 일치](12_simple_12_rootInterval.json) | 24 |
| 12_simple_12 | avg | [목표 도달 일치](12_simple_12_avg.json) | 24 |
| 12_simple_12 | max | [목표 도달 일치](12_simple_12_max.json) | 24 |
| 13_simple_13 | rootInterval | [목표 도달 일치](13_simple_13_rootInterval.json) | 26 |
| 13_simple_13 | avg | [목표 도달 일치](13_simple_13_avg.json) | 26 |
| 13_simple_13 | max | [목표 도달 일치](13_simple_13_max.json) | 26 |
| 14_simple_15 | rootInterval | [목표 도달 일치](14_simple_15_rootInterval.json) | 30 |
| 14_simple_15 | avg | [목표 도달 일치](14_simple_15_avg.json) | 30 |
| 14_simple_15 | max | [목표 도달 일치](14_simple_15_max.json) | 30 |
| 15_conc | rootInterval | [목표 도달 일치](15_conc_rootInterval.json) | 32 |
| 15_conc | avg | [목표 도달 일치](15_conc_avg.json) | 32 |
| 15_conc | max | [목표 도달 일치](15_conc_max.json) | 32 |
| 16_prob_conc_7 | rootInterval | [목표 도달 일치](16_prob_conc_7_rootInterval.json) | 16 |
| 16_prob_conc_7 | avg | [목표 도달 일치](16_prob_conc_7_avg.json) | 10 |
| 16_prob_conc_7 | max | [같은 탐색 실패](16_prob_conc_7_max.json) | 35 |
| 17_prob_conc_8 | rootInterval | [목표 도달 일치](17_prob_conc_8_rootInterval.json) | 16 |
| 17_prob_conc_8 | avg | [목표 도달 일치](17_prob_conc_8_avg.json) | 10 |
| 17_prob_conc_8 | max | [목표 도달 일치](17_prob_conc_8_max.json) | 22 |
| 18_prob_conc_9 | rootInterval | [목표 도달 일치](18_prob_conc_9_rootInterval.json) | 16 |
| 18_prob_conc_9 | avg | [목표 도달 일치](18_prob_conc_9_avg.json) | 10 |
| 18_prob_conc_9 | max | [목표 도달 일치](18_prob_conc_9_max.json) | 28 |
| 19_prob_conc_10 | rootInterval | [목표 도달 일치](19_prob_conc_10_rootInterval.json) | 16 |
| 19_prob_conc_10 | avg | [목표 도달 일치](19_prob_conc_10_avg.json) | 10 |
| 19_prob_conc_10 | max | [목표 도달 일치](19_prob_conc_10_max.json) | 28 |
| 20_hosting_2 | rootInterval | [목표 도달 일치](20_hosting_2_rootInterval.json) | 10 |
| 20_hosting_2 | avg | [같은 탐색 실패](20_hosting_2_avg.json) | 9 |
| 20_hosting_2 | max | [같은 탐색 실패](20_hosting_2_max.json) | 9 |
| 21_prob_match_cellar_1 | rootInterval | [목표 도달 일치](21_prob_match_cellar_1_rootInterval.json) | 3 |
| 21_prob_match_cellar_1 | avg | [목표 도달 일치](21_prob_match_cellar_1_avg.json) | 3 |
| 21_prob_match_cellar_1 | max | [목표 도달 일치](21_prob_match_cellar_1_max.json) | 3 |
| 22_prob_match_cellar_2 | rootInterval | [목표 도달 일치](22_prob_match_cellar_2_rootInterval.json) | 6 |
| 22_prob_match_cellar_2 | avg | [목표 도달 일치](22_prob_match_cellar_2_avg.json) | 6 |
| 22_prob_match_cellar_2 | max | [목표 도달 일치](22_prob_match_cellar_2_max.json) | 9 |
| 23_prob_match_cellar_3 | rootInterval | [목표 도달 일치](23_prob_match_cellar_3_rootInterval.json) | 9 |
| 23_prob_match_cellar_3 | avg | [목표 도달 일치](23_prob_match_cellar_3_avg.json) | 11 |
| 23_prob_match_cellar_3 | max | [목표 도달 일치](23_prob_match_cellar_3_max.json) | 9 |
| 24_prob_match_cellar_4 | rootInterval | [같은 탐색 실패](24_prob_match_cellar_4_rootInterval.json) | 18 |
| 24_prob_match_cellar_4 | avg | [같은 탐색 실패](24_prob_match_cellar_4_avg.json) | 18 |
| 24_prob_match_cellar_4 | max | [같은 탐색 실패](24_prob_match_cellar_4_max.json) | 18 |
| 25_prob_match_cellar_5 | rootInterval | [같은 탐색 실패](25_prob_match_cellar_5_rootInterval.json) | 24 |
| 25_prob_match_cellar_5 | avg | [같은 탐색 실패](25_prob_match_cellar_5_avg.json) | 24 |
| 25_prob_match_cellar_5 | max | [목표 도달 일치](25_prob_match_cellar_5_max.json) | 15 |

합계: {'matched_goal': 53, 'matched_search_failure': 18, 'matched_prefix': 0, 'timeout': 4, 'error': 0}; 일치한 전이 1915개.
