# 부분 관측과 belief

[전체 안내](../README.md) · [출처와 판본](../SOURCES.md)

[확률적 시간 계획과 부분 관측 논문 6편 리뷰](../10_Temporal_and_Belief_Planning/REVIEW.md) · [요청 논문 원문 묶음](../10_Temporal_and_Belief_Planning/README.md)

| ID | 연도 | 자료 | 읽을 이유 |
|---|---|---|---|
| B01 | 1998 | [Planning and acting in partially observable stochastic domains](B01_1998_Kaelbling_Littman_Cassandra_POMDP.pdf) | belief와 정책의 기본 교재급 논문. 연속 실제 시간 scheduling을 바로 해결하는 자료는 아님. |
| B02 | 2022 | [Temporal Planning with Incomplete Knowledge and Perceptual Information](B02_2022_Carreno_TraCE.pdf) | TraCE: 불완전 지식·지각·temporal contingent planning. set-valued belief, 알려진 제어 가능한 duration 등의 가정 확인. |
| B03 | 2015 | [Decentralized Control of Partially Observable Markov Decision Processes using Belief Space Macro-actions](B03_2015_Omidshafiei_DecPOSMDP.pdf) | Dec-POSMDP: 다중 에이전트, 부분 관측, 가변 길이 macro-action. hard deadline 보장과는 별도. |
| B04 | 2020 | [Dynamic Controllability of Partially Observable Temporal Plans](B04_2020_BitMonnot_Morris_PO_Temporal_Plans.pdf) | 관측 가능한/불가능한 시간 사건을 함께 다루는 DC. POMDP의 일반 hidden world state와 같은 의미의 PO인지 구분. |
| B05 | 2023 | [Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions](B05_2023_Khonji_Khalifa_Durative_POMDP.pdf) | 부분 관측·durative model·비용/위험 제약을 함께 다루는 정책 탐색. HILP가 history And-Or tree와 partial ILP를 결합. 일반 concurrent PDDL planner나 online 실행기는 아님. |
| B06 | 2010 | [PUMA: Planning Under Uncertainty with Macro-Actions](B06_2010_He_Brunskill_Roy_PUMA.pdf) | POMDP의 open-loop macro-action 생성과 observation-trajectory sampling, anytime refinement. 탐색상의 macro 경계 분기와 primitive action 실행 후 재계획을 구분. |
| B07 | 2006 | [Strong planning under partial observability](https://doi.org/10.1016/j.artint.2006.01.004) — PDF 미확보 | 비결정적 부분 관측에서 모든 가능한 실행의 유한 종료와 목표 도달을 보장하는 strong conditional planning. Belief 집합의 AND/OR 탐색과 BDD. |
| B08 | 2020 | [Online Replanning in Belief Space for Partially Observable Task and Motion Problems](B08_2020_Garrett_Belief_Space_Replanning.pdf) | Hybrid belief의 deterministic cost-sensitive task/motion planning과 관측 후 온라인 재계획. 미실행 plan skeleton 재사용과 실패 시 fallback을 읽는다. |
