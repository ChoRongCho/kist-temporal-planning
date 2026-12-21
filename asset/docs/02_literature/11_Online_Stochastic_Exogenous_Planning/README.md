# 확률적 행동 결과·온라인 탐색·외생 이벤트

[전체 안내](../README.md) · [출처와 판본](../SOURCES.md)

[13편 통합 리뷰·비교표·읽는 순서](review.md) · [RAE+UPOM 2021 리뷰](review.md#paper-o04)

[문제·입력·출력·방법과 원문 근거](../../04_연구노트/20261026.md#9-확률적-행동-결과온라인-탐색외생-이벤트-논문-모음) · [최근 2022–2026 연구 보완](../../04_연구노트/20261026.md#10-최근-연구-보완-20222026)

12개 항목 중 PDF 12편을 확보했고 기존 [RAE+UPOM 2021, O04](O04_2021_Patra_RAE_UPOM.pdf)를 연결했다. O04는 기존 파일의 상대 심볼릭 링크이며 중복 집계하지 않는다. 최근 연구 중 세 조건의 직접 비교·관련 후속·실행 전제 검토 대상을 연구노트 §10에서 구분한다. RAE 계열 2019·2020·2021·2025는 같은 연구 계열이다. Martínez와 ROSPlan은 PROST를 사용하므로 논문 수를 독립 알고리즘 수로 해석하지 않는다.

사용자가 제공한 제조 시스템·FLAP 출판사 PDF를 E11·E12로 등록했다. [RAE 제공 파일](E09_2025_Lima_RAE_Mobile_Robot_arXiv_v1.pdf)은 E09와 해시가 같고, [ExoPredicator 학회판](E10_2026_Liang_ExoPredicator_ICLR.pdf)은 E10 arXiv 판과 별도 판본으로 보관한다. 같은 논문의 사본·판본은 확보 편수에 중복 집계하지 않는다.

[초기 수집·검증 기록](../_metadata/stochastic_exogenous_review_2026-10-26.json) · [최근 연구 수집·검증 기록](../_metadata/recent_stochastic_exogenous_review_2026-10-26.json)

| ID | 연도 | 자료 | 읽을 이유 |
|---|---|---|---|
| E01 | 2012 | [PROST: Probabilistic Planning Based on UCT](E01_2012_Keller_PROST.pdf) | RDDL factored MDP의 온라인 UCT. 모델 안의 확률적 외생 효과를 예측하며, 비모델링 교란의 회복과 구분. [논문 리뷰](review.md#paper-e01) |
| E02 | 2016 | [OnPlan: A Framework for Simulation-Based Online Planning](E02_2016_Belzner_OnPlan.pdf) | 온라인 시뮬레이션 기반 MCTS/CE planning. 모델의 확률적 전이와 모델 밖 교란을 구분해 원문 확인. [논문 리뷰](review.md#paper-e02) |
| E03 | 2017 | [Relational Reinforcement Learning for Planning with Exogenous Effects](E03_2017_Martinez_Exogenous_Effects.pdf) | 관계형 확률적 행동 효과와 외생 효과를 분리 학습하고 model-based RL·온라인 계획에 사용. 로봇 식기 정리 사례. [논문 리뷰](review.md#paper-e03) |
| E04 | 2019 | [Probabilistic Planning for Robotics with ROSPlan](E04_2019_Canal_Probabilistic_ROSPlan.pdf) | ROSPlan에 RDDL·PROST의 매 결정 온라인 계획과 관측을 연결. 일반 확률 효과 지원과 프린터 실험의 외생 불확실성 범위를 구분. [논문 리뷰](review.md#paper-e04) |
| E05 | 2019 | [Acting and Planning Using Operational Models](E05_2019_Patra_RAEplan.pdf) | RAEplan: operational methods와 확률적 command 결과의 Monte Carlo rollout. 이벤트 대응은 실행 RAE와 결합. UPOM의 선행 연구. [논문 리뷰](review.md#paper-e05) |
| E06 | 2020 | [Integrating Acting, Planning, and Learning in Hierarchical Operational Models](E06_2020_Patra_UPOM.pdf) | UPOM의 UCT 기반 anytime search와 학습. RAEplan 2019·AIJ 2021과 같은 연구 계열로 비교. [논문 리뷰](review.md#paper-e06) |
| E07 | 2023 | [Enhancing Operational Deliberation in a Refinement Acting Engine with Continuous Planning](E07_2023_Turi_OMPAS.pdf) | 시간·자원·병렬 refinement의 OMPAS 후속 연구. §6의 실험은 Plan-Exec 구현이며 continuous planning은 미완성. 확률적 탐색·외생 교란 실험으로 세지 않음. [논문 리뷰](review.md#paper-e07) |
| E08 | 2022 | [Towards Plug’n Play Task-Level Autonomy for Robotics Using POMDPs and Generative Models](E08_2022_Wertheim_AOS.pdf) | AOS 공개 선행판: POMCP 온라인 탐색, 확률적 skill 결과, 별도 외생 전이를 한 모델에서 지원. 2024 RA-L 후속판과 판본을 구분. [논문 리뷰](review.md#paper-e08) |
| E09 | 2025 | [Acting and Planning with Hierarchical Operational Models on a Mobile Robot: A Study with RAE+UPOM](E09_2025_Lima_RAE_Mobile_Robot.pdf) | 2025 실제 모바일 로봇 RAE+UPOM. 100 rollouts/선택 약 1초, 확률적 행동 실패 대응. 별도의 외생 상태 교란 실험까지 입증한 것으로 세지 않음. [논문 리뷰](review.md#paper-e09) |
| E10 | 2026 | [ExoPredicator: Learning Abstract Models of Dynamic Worlds for Robot Planning](E10_2026_Liang_ExoPredicator.pdf) | ICLR 2026. 지연이 확률적인 행동·외생 causal process를 학습하고 A*로 계획. Online learning과 실행 도중 매 결정 재탐색을 구분. [논문 리뷰](review.md#paper-e10) |
| E11 | 2024 | [Hierarchical online automated planning for a flexible manufacturing system](E11_2024_Dong_Flexible_Manufacturing.pdf) | HOPS: 확률적 pick 결과의 MAP 학습·single-outcome compilation + FF 온라인 재탐색 + 외생 사건 대응. 이벤트는 예측 탐색 대상이 아닌 재탐색 trigger. ARIAC 12개 시나리오 검증. [논문 리뷰](review.md#paper-e11) |
| E12 | 2025 | [FLAP: Fireworks algorithm based probabilistic planning](E12_2025_Rao_FLAP.pdf) | RDDL 확률적 전이·외생 효과와 병렬 look-ahead MCTS. §4.1은 best-median 상태를 서버에 update_state하는 구조. 표준 실제 관측 기반 온라인 실행과 같은 전제로 단정하지 않음. [논문 리뷰](review.md#paper-e12) |
