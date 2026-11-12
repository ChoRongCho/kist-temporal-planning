# 부분관측 temporal planning 문헌

2026-10-27 정리. [통합 리뷰](review.md) · [방법론 비교표](review.md#method-comparison) · [전체 문헌 안내](../README.md) · [파일·검토 상태](metadata.json)

부분관측 대상을 중심으로 세계 상태의 불완전 지식, 확률적 상태 추론, 사건 시각의 부분관측을 비교한다. 각 논문의 문제·입력·출력·방법·belief·시간 모델·우리 문제와의 관계는 `review.md` 한 문서에 정리했다. 앞서 제안한 네 편은 **PT01·PT04·PT05·PT06**이며, 기존 세 편과 TraCE가 겹쳐 총 여섯 편이다.

## 2026-11-10: 온라인 목표 달성 계획 관련 논문

이번 요청의 세 편과 함께 언급한 AIJ 논문·TP-MCTS를 아래에서 열 수 있다. 기존 PDF는 재사용하며, OPCPS만 새로 수집했다. 이 목록의 추가가 기존 여섯 편 `review.md`·`review.pdf`의 갱신이나 OPCPS 전체 리뷰 완료를 뜻하지는 않는다. [이번 파일 확인 기록](online_goal_papers_20261110.json).

| 논문 | 로컬 PDF | 확보·확인 |
|---|---|---|
| TraCE — Temporal Planning with Incomplete Knowledge and Perceptual Information | [PDF](Temporal_Planning_with_Incomplete_Knowledge_and_Perceptual_Information.pdf) | 기존 파일 재사용, 17쪽 |
| OPCPS — Online Partial Conditional Plan Synthesis for POMDPs With Safe-Reachability Objectives: Methods and Experiments | [PDF](Online_Partial_Conditional_Plan_Synthesis_for_POMDPs_With_Safe-Reachability_Objectives_Methods_and_Experiments.pdf) | 저자 공개본 신규 다운로드, 14쪽 |
| HILP — Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions | [PDF](Heuristic_Search_in_Dual_Space_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf) | 기존 AAAI 2023 파일 재사용, 10쪽 |
| Approximability and efficient algorithms for constrained fixed-horizon POMDPs with durative actions | [PDF](Approximability_and_Efficient_Algorithms_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf) | 기존 AIJ 2023 파일 재사용, 24쪽 |
| TP-MCTS — Online Planning in MDPs with Stochastic Durative Actions | [PDF](Online_Planning_in_MDPs_with_Stochastic_Durative_Actions.pdf) | 기존 `code/01_TP_MCTS/TP_MCTS.pdf`로 연결, 15쪽 |

OPCPS는 명시적 목표 도달·안전 조건을 다루는 온라인 부분 조건부 계획 방법이다. 일반적인 durative action과 concurrent execution을 직접 지원하는 temporal planner로 분류하지 않는다. [저자 논문 안내](https://www.kavrakilab.org/publications/wang2021-online-partial-conditional-plan-synthesis.html) · [저자 공개 PDF](https://www.cs.utexas.edu/~swarat/pubs/tase21-pomdp.pdf) · DOI [10.1109/TASE.2021.3057111](https://doi.org/10.1109/TASE.2021.3057111).

## 기존 여섯 편 비교 — 2026-10-27

| ID | 논문 | 저자 | 연도 | 학회·학술지 / 자료 유형 | 로컬 자료·검토 상태 |
|---|---|---|---|---|---|
| PT01 | Temporal Planning with Incomplete Knowledge and Perceptual Information | Yaniel Carreno, Yvan Petillot, Ronald P. A. Petrick | 2022 | AREA 워크숍, EPTCS 출판 | [PDF](Temporal_Planning_with_Incomplete_Knowledge_and_Perceptual_Information.pdf), 17쪽 원문 검토 |
| PT02 | Approximability and efficient algorithms for constrained fixed-horizon POMDPs with durative actions | Majid Khonji | 2023 | Artificial Intelligence | [사용자 제공 출판사 PDF](Approximability_and_Efficient_Algorithms_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf), 24쪽 본문 확인 |
| PT03 | Dynamic Controllability of Partially Observable Temporal Plans | Arthur Bit-Monnot, Paul H. Morris | 2020 | NASA Technical Memorandum | [PDF](Dynamic_Controllability_of_Partially_Observable_Temporal_Plans.pdf), 34쪽 원문 검토 |
| PT04 | Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions | Majid Khonji, Duoaa Khalifa | 2023 | AAAI | [PDF](Heuristic_Search_in_Dual_Space_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf), 10쪽 원문 검토 · [상세 리뷰](review.md#pt04) |
| PT05 | Decentralized control of multi-robot partially observable Markov decision processes using belief space macro-actions | Shayegan Omidshafiei, Ali–Akbar Agha–Mohammadi, Christopher Amato, Shih–Yuan Liu, Jonathan P. How, John Vian | 2017 | The International Journal of Robotics Research | **2017 PDF 미확보**. 출판사 본문 발췌·저자 설명 및 별도 2015 원고 보충 · [리뷰](review.md#pt05) |
| PT06 | Online Replanning in Belief Space for Partially Observable Task and Motion Problems | Caelan Reed Garrett, Chris Paxton, Tomás Lozano-Pérez, Leslie Pack Kaelbling, Dieter Fox | 2020 | ICRA | [PDF](Online_Replanning_in_Belief_Space_for_Partially_Observable_Task_and_Motion_Problems.pdf), 8쪽 원문 검토 · [상세 리뷰](review.md#pt06) |

DOI·공식 원문: PT01 [10.4204/EPTCS.362.6](https://doi.org/10.4204/EPTCS.362.6), PT02 [10.1016/j.artint.2023.103968](https://doi.org/10.1016/j.artint.2023.103968). PT03은 [NASA 공식 보고서](https://ntrs.nasa.gov/citations/20200003134)를 사용한다.

추가 DOI: PT04 [10.1609/aaai.v37i12.26743](https://doi.org/10.1609/aaai.v37i12.26743), PT05 [10.1177/0278364917692864](https://doi.org/10.1177/0278364917692864), PT06 [10.1109/ICRA40945.2020.9196681](https://doi.org/10.1109/ICRA40945.2020.9196681).

PT02 AIJ와 PT04 AAAI는 **서로 다른 출판물이면서 핵심 ILP·HILP·belief smoothing을 공유한다**. 알고리즘 baseline 수로 중복 계산하지 않는다. AIJ에는 복잡도·FPTAS 이론 분석이 있다. AIJ가 preliminary version으로 지목한 것은 IJCAI 2019이며, AAAI 2023의 확장판이라고 단정하지 않는다. [본문 비교와 근거](review.md#pt02)

PT05의 2015년 선행 원고 [PDF](Decentralized_Control_of_Partially_Observable_Markov_Decision_Processes_using_Belief_Space_Macro-actions.pdf)는 **2015년 네 저자 선행 원고, 10쪽**이다. 2017년 여섯 저자 저널판과 구분한 보충 자료다.

기존 PDF 5개는 `05_Partial_Observability`를 가리키는 상대 심볼릭 링크다. 사용자가 AIJ 출판사 PDF와 [AAAI PDF 사본](Heuristic_Search_in_Dual_Space_for_Constrained_Fixed-Horizon_POMDPs_with_Durative_Actions.pdf)을 추가했다. AAAI 사본은 기존 파일과 SHA-256이 같아 중복 집계하지 않는다. 현재 요청 여섯 편 중 다섯 편의 PDF가 있고, Dec-POSMDP 2015 보충 원고는 별도다. **미확보는 IJRR 2017**이다. 이전 AIJ HTTP 403 실패 기록은 제공 파일로 원문을 확보하기 전의 수집 이력이다.

파일명은 논문 제목의 공백을 `_`로 바꿔 통일했다. AAAI의 본 파일과 동일한 기존 링크 사본은 `_Linked_Copy.pdf`로 구분했다. 물리 파일·링크를 합쳐 PDF 경로 7개, 서로 다른 PDF 내용은 6개다. 변경 전후 파일명과 SHA-256은 `metadata.json`에 기록했다.
