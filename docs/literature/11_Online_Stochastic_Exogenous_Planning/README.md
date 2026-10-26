# 확률적 행동 결과·온라인 탐색·외생 이벤트

[전체 안내](../README.md) · [출처와 판본](../SOURCES.md)

[문제·입력·출력·방법과 원문 근거](../../연구노트/20261026.md#9-확률적-행동-결과온라인-탐색외생-이벤트-논문-모음)

새 PDF 6편과 기존 [RAE+UPOM 2021, O04](O04_2021_Patra_RAE_UPOM.pdf)를 함께 읽는다. O04는 기존 파일의 상대 심볼릭 링크이며 중복 집계하지 않는다. RAE 계열 2019·2020·2021은 같은 연구 계열이다. Martínez와 ROSPlan은 PROST를 사용하므로 논문 수를 독립 알고리즘 수로 해석하지 않는다.

[수집·검증 기록](../_metadata/stochastic_exogenous_review_2026-10-26.json)

| ID | 연도 | 자료 | 읽을 이유 |
|---|---|---|---|
| E01 | 2012 | [PROST: Probabilistic Planning Based on UCT](E01_2012_Keller_PROST.pdf) | RDDL factored MDP의 온라인 UCT. 모델 안의 확률적 외생 효과를 예측하며, 비모델링 교란의 회복과 구분. |
| E02 | 2016 | [OnPlan: A Framework for Simulation-Based Online Planning](E02_2016_Belzner_OnPlan.pdf) | 온라인 시뮬레이션 기반 MCTS/CE planning. 모델의 확률적 전이와 모델 밖 교란을 구분해 원문 확인. |
| E03 | 2017 | [Relational Reinforcement Learning for Planning with Exogenous Effects](E03_2017_Martinez_Exogenous_Effects.pdf) | 관계형 확률적 행동 효과와 외생 효과를 분리 학습하고 model-based RL·온라인 계획에 사용. 로봇 식기 정리 사례. |
| E04 | 2019 | [Probabilistic Planning for Robotics with ROSPlan](E04_2019_Canal_Probabilistic_ROSPlan.pdf) | ROSPlan에 RDDL·PROST의 매 결정 온라인 계획과 관측을 연결. 일반 확률 효과 지원과 프린터 실험의 외생 불확실성 범위를 구분. |
| E05 | 2019 | [Acting and Planning Using Operational Models](E05_2019_Patra_RAEplan.pdf) | RAEplan: operational methods와 확률적 command 결과의 Monte Carlo rollout. 이벤트 대응은 실행 RAE와 결합. UPOM의 선행 연구. |
| E06 | 2020 | [Integrating Acting, Planning, and Learning in Hierarchical Operational Models](E06_2020_Patra_UPOM.pdf) | UPOM의 UCT 기반 anytime search와 학습. RAEplan 2019·AIJ 2021과 같은 연구 계열로 비교. |
