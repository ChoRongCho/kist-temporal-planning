# 원본 TP-MCTS 벤치마크 직접 비교

원본 GitHub 커밋 `b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239`의 생성기·grounder·Convert_problem을 사용했다. 토마토/집사, PDDL 변환본, 확률을 지운 결정적 투영본을 사용하지 않았다.

고정 반복 비교는 원본 C_MCTS를 직접 호출했다. 벽시계 비교의 Python은 수정하지 않은 `mcts.plan()`을 직접 호출했다. C++에도 같은 컴파일 모델과 seed를 전달했다. 확률 함수는 조건별 결과 분포로 컴파일하고 C++에서 샘플링한다.

고정 반복 일치 0/0, 일치한 snap 전이 0개. 목표 도달 일치 0개, 같은 탐색 실패 일치 0개.

별도 벽시계 실행: Python 2/2 성공·0개 탐색 실패·0개 외부 시간 한도, C++ 2/2 성공·0개 입력 미지원.

## 설정과 검증 범위

- 깊이 30, seed 0, 각 입력/선택 방식 1회. 벽시계 실행 비교: root-interval, 검색 0.2초/결정.
- 탐색 상수: Machine Shop 30, 나머지 10. Discount 0.95. CPU affinity 2개·주소 공간 12GiB. 원본 가정대로 탐색 중 모델 시간 정지.
- 개별 worker 벽시계 안전 한도 30.0초. 원본과 같이 목표가 참이면 진행 중 행동이 있어도 성공으로 센다. 별도 PDDL retiming/VAL 검증은 하지 않았다.
- 고정 반복 비교: 원본 입력 × 지정 선택 방식, 결정당 16회. 같은 작업량과 난수열에서 상태·합법 행동·후보 방문/가치/시간 구간·확률 결과별 하위 상태·실행 전이를 대조했다.
- 추가 후보 PTRPG 진단 probe 주기: 0 (0은 추가 probe 없음). 확률 PTRPG를 검색 외에서 호출하면 원본 난수열도 소비한다.
- 논문의 100회 반복 및 10초 예산 실험은 수행하지 않았다. 단일 seed 결과를 성공률 재현으로 해석하지 않는다.
- C_MCTS의 root-interval·earliest·max가 비교 대상이다. 다른 baseline인 combination/RTDP, PO belief 검색, 토마토·집사 전체 성공 및 결정 응답 5초 보장은 이 실험의 검증 대상이 아니다.
- Conc deadline은 공개 runexpMain의 15초다(논문 서술의 9초와 차이). Machine Shop(3)은 논문 표의 크기이며 공개 스크립트의 해당 loop는 주석 상태다.
- 별도 worker의 컴파일 입력 구조 해시가 일치한 Python/C++ 쌍: 2개.

- 원본 101개 파일 Git blob SHA-1 및 생성기/실행 설정 14개 SHA-256을 재검사했다. C++ 바이너리 해시는 provenance.json에 고정했다.

## 실제 결과

| 원본 문제 | 확률 효과 그룹 | Python 원본, 0.2초 | C++, 0.2초 | 고정 반복 root-interval | 고정 반복 earliest | 고정 반복 max |
|---|---|---|---|---|---|---|
| Hosting-1 | 0 | [성공 / 모델 10초 / 계산 1.01초](03_hosting_1_python_rootInterval.json) | [성공 / 모델 10초 / 계산 0.99초](03_hosting_1_cpp_rootInterval.json) | — | — | — |
| Prob Conc+7 | 3 | [성공 / 모델 14초 / 계산 7.04초](16_prob_conc_7_python_rootInterval.json) | [성공 / 모델 15초 / 계산 8.21초](16_prob_conc_7_cpp_rootInterval.json) | — | — | — |

모델 시간은 계획의 makespan이다. 실제 계산 경과시간과 로그, C++의 검색 반복 수는 각 JSON과 summary.json에 별도 저장했다. 같은 1초라도 C++와 Python의 탐색 반복 수가 달라 결과가 달라질 수 있다.

NASA Rover에는 원본의 순간 행동도 4/8/12개 포함된다. 해당 행동을 duration 0의 독립 순간 행동으로 전달해 검증했다.

고정 반복의 일치는 같은 실패가 일치한 경우도 포함한다. 유한한 실행 비교는 전체 상태 공간에 대한 동등성 증명이나 논문 성공률 재현은 아니다.
