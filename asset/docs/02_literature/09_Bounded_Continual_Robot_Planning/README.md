# 운영시간·동적 업무·확률적 실행의 로봇 계획

[전체 안내](../README.md) · [출처와 판본](../SOURCES.md)

[논문별 비교·검증 범위·읽기 순서](REVIEW.md) · [연구 문제 정의](../../03_review/02_연구_문제와_환경_정의.md)

12개 집중 항목 중 PDF 11개 확보. 검토 범위와 미확보 항목은 리뷰와 아래 목록을 확인한다.

| ID | 연도 | 자료 | 읽을 이유 |
|---|---|---|---|
| Q01 | 2025 | [Online Planning in MDPs with Stochastic Durative Actions](Q01_2025_Berman_TP_MCTS.pdf) | Symbolic concurrent durative actions와 online MCTS. duration은 deterministic, effects는 stochastic. TIL 지원도 확인. |
| Q02 | 2025 | [Time-bounded planning with uncertain task duration distributions](Q02_2025_Staniaszek_Time_Bounded.pdf) | 근무시간에 가까운 time budget, context별 stochastic duration, task reward. 고정된 위치 집합과 동적 goal 유입을 구분. |
| Q03 | 2021 | [Time-Bounded Mission Planning in Time-Varying Domains with Semi-MDPs and Gaussian Processes](Q03_2021_Duckworth_SMDP_GP.pdf) | Time-varying dynamics 아래 duration/outcome belief와 online time-bounded mission planning. 일반 symbolic concurrency와 구분. |
| Q04 | 2017 | [Multi-Objective Policy Generation for Mobile Robots under Probabilistic Time-Bounded Guarantees](Q04_2017_Lacerda_Care_Home.pdf) | Care-home delivery, stochastic execution time, soft goals와 제한시간 내 성공 확률. 적용 환경과 보장 정의의 직접 비교. |
| Q05 | 2019 | [Replanning for Situated Robots](Q05_2019_Cashmore_Situated_Replanning.pdf) | 이미 실행 중인 action의 보존, TIL, 안전한 중단을 위한 bail-out action. 확률적 duration과는 다른 time-dependent duration. |
| Q06 | 2021 | [Choosing the Initial State for Online Replanning](Q06_2021_Fickert_Online_Replanning.pdf) | 계획을 계산하는 동안 실행이 진행될 때 새 계획이 시작될 상태를 탐색 중 선택. 계산시간을 환경시간에 반영. |
| Q07 | 2018 | [Anticipation of goals in automated planning](https://doi.org/10.3233/AIC-180753) — PDF 미확보 | Continual planning and anticipation of future goal arrivals. Publisher abstract verified; durative action and concurrency support unverified because full text is unavailable. |
| Q08 | 2026 | [Continuous Mission Execution over Infinite Time Horizon](Q08_2026_Lee_Continuous_Mission.pdf) | CRTE*: 새 plan으로 전환하면서 execution history 보존. Rubato용 conflict extraction은 별도 기여. 새 symbolic goal로부터의 plan 생성과 구분. |
| Q09 | 2017 | [Robust Execution of Probabilistic Temporal Plans](Q09_2017_Lund_Robust_Execution.pdf) | 주어진 probabilistic temporal network에서 static/dynamic dispatch의 실행 성공률. task action synthesis와 구분. |
| Q10 | 2024 | [Robust Execution of Probabilistic STNs](Q10_2024_Hunsberger_Robust_PSTN.pdf) | PSTN을 STNU로 근사하고 실행 중 관측과 interval 밖 duration에 대응. 미완료라는 관측의 활용도 비교. |
| Q11 | 2006 | [An Approach to Temporal Planning and Scheduling in Domains with Predictable Exogenous Events](Q11_2006_Gerevini_Exogenous_Events.pdf) | 예정된 외생 이벤트가 만드는 action time windows와 temporal planning. 갑작스러운 미지의 event arrival와 구분. |
| Q12 | 2025 | [Proactive and Reactive Constraint Programming for Stochastic Project Scheduling with Maximal Time-Lags](Q12_2025_Houten_Stochastic_Project_Scheduling.pdf) | Stochastic duration, resource constraints, maximal time lags 아래 proactive CP, online rescheduling, STNU 비교. scheduling baseline 후보. |
