# 자료 목록과 출처

초기 수집: 2026-10-12. 최근 로컬 확인: 2026-10-26. **75개 항목 중 72개 PDF 확보, 3개 링크만 보관.** DOI/출판 정보가 없는 필드는 추정해서 채우지 않았다. 출판사 최종본, 저자 원고, preprint, 강의자료가 섞여 있으므로 인용 시 각 항목의 판본을 확인한다.

모든 논문을 정독하거나 실험을 재현한 문헌 리뷰는 아니다. 아래 메모는 초록·도입부와 일부 관련 절을 바탕으로 한 읽기 안내다. Q 계열의 검토 범위와 비교 근거는 [집중 문헌 리뷰](09_Bounded_Continual_Robot_Planning/REVIEW.md), 기존 파일의 중복·누락은 [자료집 점검](../03_review/07_문헌_자료집_점검_기록.md)에 기록했다.

[읽는 순서](READING_GUIDE.md) · [BibLaTeX](references.bib) · [CSV](catalog.csv) · [다운로드·해시 기록](_metadata/downloads.json)

## 교재·강의·학위논문

### T01 · Automated Planning and Acting

- 저자: Malik Ghallab; Dana Nau; Paolo Traverso
- 연도·출처: 2016 · Cambridge University Press
- 자료 유형: book
- 읽기 메모: 주교재. temporal models와 planning/acting 연결부터 읽기. 저자 공개 원고이며 개인 열람용, 재배포 금지.
- 출처 페이지: [공식/저자/학술 저장소](https://projects.laas.fr/planning/apa/index.html)
- 로컬 원문: [T01_2016_Ghallab_Automated_Planning_and_Acting.pdf](00_Textbooks_and_Tutorials/T01_2016_Ghallab_Automated_Planning_and_Acting.pdf) · 321 PDF쪽 · 7,992,217 bytes
- 실제 다운로드: [원문 URL](https://projects.laas.fr/planning/apa/APAbook.pdf)
- 판본 주의: 저자 공개 원고, 표지 개정일 2024-09-16; 책 출판 연도 2016.

### T02 · Planning Algorithms

- 저자: Steven M. LaValle
- 연도·출처: 2006 · Cambridge University Press
- 자료 유형: book
- 읽기 메모: 보조교재. 10–12장 decision making, information spaces, uncertainty. temporal planning 전용 교재는 아님.
- 출처 페이지: [공식/저자/학술 저장소](https://lavalle.pl/planning/)
- 로컬 원문: [T02_2006_LaValle_Planning_Algorithms.pdf](00_Textbooks_and_Tutorials/T02_2006_LaValle_Planning_Algorithms.pdf) · 512 PDF쪽 · 13,370,045 bytes
- 실제 다운로드: [원문 URL](https://lavalle.pl/planning/book.pdf)
- 판본 주의: 저자 사이트 제공, 현재 저장본은 인쇄용 2-up 배치.

### T03 · Temporal Planning

- 저자: Arthur Bit-Monnot; Andrea Micheli
- 연도·출처: 2020 · ICAPS 2020 Summer School
- 자료 유형: slides
- 읽기 메모: 입문 첫 자료. 시간 표현, 제약, temporal planning의 큰 구조.
- 출처 페이지: [공식/저자/학술 저장소](https://homepages.laas.fr/abitmonnot/talk/20-summer-school/)
- 로컬 원문: [T03_2020_BitMonnot_Micheli_Temporal_Planning.pdf](00_Textbooks_and_Tutorials/T03_2020_BitMonnot_Micheli_Temporal_Planning.pdf) · 163 PDF쪽 · 4,115,342 bytes
- 실제 다운로드: [원문 URL](https://icaps20subpages.icaps-conference.org/wp-content/uploads/2020/10/Temporal-Planning.pdf)

### T04 · Deliberation in Planning and Acting: Temporal Models

- 저자: Malik Ghallab; Dana Nau; Paolo Traverso
- 연도·출처: 2017 · ICAPS 2017 Tutorial
- 자료 유형: slides
- 읽기 메모: 교재와 함께 시간 모델·실행 관점 정리.
- 출처 페이지: [공식/저자/학술 저장소](https://www.cs.umd.edu/users/nau/apa/icaps-2017-tutorial/)
- 로컬 원문: [T04_2017_APA_Temporal_Models.pdf](00_Textbooks_and_Tutorials/T04_2017_APA_Temporal_Models.pdf) · 71 PDF쪽 · 6,278,532 bytes
- 실제 다운로드: [원문 URL](https://www.cs.umd.edu/users/nau/apa/icaps-2017-tutorial/3.%20Temporal%20Models.pdf)

### T05 · Deliberation in Planning and Acting: Nondeterministic Models

- 저자: Malik Ghallab; Dana Nau; Paolo Traverso
- 연도·출처: 2017 · ICAPS 2017 Tutorial
- 자료 유형: slides
- 읽기 메모: 시간 불확실성과 상태/행동 결과 불확실성의 차이를 이해하는 보조 자료.
- 출처 페이지: [공식/저자/학술 저장소](https://www.cs.umd.edu/users/nau/apa/icaps-2017-tutorial/)
- 로컬 원문: [T05_2017_APA_Nondeterministic_Models.pdf](00_Textbooks_and_Tutorials/T05_2017_APA_Nondeterministic_Models.pdf) · 50 PDF쪽 · 14,237,342 bytes
- 실제 다운로드: [원문 URL](https://www.cs.umd.edu/users/nau/apa/icaps-2017-tutorial/4.%20Nondeterministic%20Models.pdf)

### T06 · Temporal and Hierarchical Models for Planning and Acting in Robotics

- 저자: Arthur Bit-Monnot
- 연도·출처: 2016 · Doctoral thesis, Institut National Polytechnique de Toulouse
- 자료 유형: thesis
- 읽기 메모: 시간과 계층적 모델을 통해 로봇 planning/acting을 연결하는 심화 학위논문.
- 출처 페이지: [공식/저자/학술 저장소](https://theses.hal.science/tel-01444926v2)
- 로컬 원문: [T06_2016_BitMonnot_Thesis.pdf](00_Textbooks_and_Tutorials/T06_2016_BitMonnot_Thesis.pdf) · 200 PDF쪽 · 2,677,239 bytes
- 실제 다운로드: [원문 URL](https://theses.hal.science/tel-01444926v2/document)

### T07 · When is Temporal Planning Really Temporal?

- 저자: William Cushing
- 연도·출처: 2012 · Doctoral dissertation, Arizona State University
- 자료 유형: thesis
- 읽기 메모: 동시성이 본질적으로 필요한 문제와 scheduling으로 분리 가능한 문제의 구별.
- 출처 페이지: [공식/저자/학술 저장소](https://rakaposhi.eas.asu.edu/cushing-dissertation.pdf)
- **PDF 미확보**: curl: (56) The requested URL returned error: 530; curl: (6) Could not resolve host: rakaposhi.asu.edu
- 같은 제목의 2007년 논문 F04는 확보했다.

### T08 · Algorithms for Decision Making

- 저자: Mykel J. Kochenderfer; Tim A. Wheeler; Kyle H. Wray
- 연도·출처: 2022 · MIT Press
- 자료 유형: book
- 읽기 메모: 보조교재. state uncertainty/POMDP 및 multiagent systems를 formulation 관점에서 읽기.
- 출처 페이지: [공식/저자/학술 저장소](https://algorithmsbook.com/)
- 로컬 원문: [T08_2022_Kochenderfer_Algorithms_for_Decision_Making.pdf](00_Textbooks_and_Tutorials/T08_2022_Kochenderfer_Algorithms_for_Decision_Making.pdf) · 700 PDF쪽 · 12,110,527 bytes
- 실제 다운로드: [원문 URL](https://drive.google.com/uc?export=download&id=1drcYW3iJz4wnnCqjuVwQyc5a6eC7i6cu)
- 판본 주의: CC BY-NC-ND 공개본. 저장본 본문 개정 시각 2026-09-20; 책 출판 연도 2022.

## 기초와 형식화

### F01 · Temporal Constraint Networks

- 저자: Rina Dechter; Itay Meiri; Judea Pearl
- 연도·출처: 1991 · Artificial Intelligence 49, 61–95
- 자료 유형: paper
- 읽기 메모: STP/STN 기초. 사건 시점 사이의 수치 시간 제약. 행동 선택이나 belief 자체를 정의하는 모델은 아님.
- 출처 페이지: [공식/저자/학술 저장소](https://ics.uci.edu/~dechter/new_site/publications.html)
- 로컬 원문: [F01_1991_Dechter_Temporal_Constraint_Networks.pdf](01_Foundations_and_Formalisms/F01_1991_Dechter_Temporal_Constraint_Networks.pdf) · 35 PDF쪽 · 3,617,988 bytes
- 실제 다운로드: [원문 URL](https://www.ics.uci.edu/~csp/r10.pdf)
- 판본 주의: 저자 사이트 공개 스캔본. 텍스트 검색이 되지 않아 표지를 이미지로 확인.

### F02 · PDDL2.1: An Extension to PDDL for Expressing Temporal Planning Domains

- 저자: Maria Fox; Derek Long
- 연도·출처: 2003 · JAIR 20, 61–124
- 자료 유형: paper
- 읽기 메모: durative action, 시작/종료 조건, 구간 invariant, numeric fluent의 표준 출발점. 2011은 arXiv 등록 연도.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1106.4561)
- 로컬 원문: [F02_2003_Fox_Long_PDDL2_1.pdf](01_Foundations_and_Formalisms/F02_2003_Fox_Long_PDDL2_1.pdf) · 64 PDF쪽 · 513,190 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1106.4561)

### F03 · Modelling Mixed Discrete-Continuous Domains for Planning

- 저자: Maria Fox; Derek Long
- 연도·출처: 2006 · JAIR 27, 235–297
- 자료 유형: paper
- 읽기 메모: PDDL+: 자율 process/event와 연속 변화. 시간 흐름 중 상태 변화가 필요한 경우.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1110.2200)
- 로컬 원문: [F03_2006_Fox_Long_PDDL_Plus.pdf](01_Foundations_and_Formalisms/F03_2006_Fox_Long_PDDL_Plus.pdf) · 63 PDF쪽 · 704,868 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1110.2200)

### F04 · When is Temporal Planning Really Temporal?

- 저자: William Cushing; Subbarao Kambhampati; Mausam; Daniel S. Weld
- 연도·출처: 2007 · IJCAI 2007
- 자료 유형: paper
- 읽기 메모: required concurrency를 통해 temporal planning의 표현력과 탐색 가정 검토.
- 출처 페이지: [공식/저자/학술 저장소](https://www.cse.iitd.ac.in/~mausam/papers/ijcai07b.pdf)
- 로컬 원문: [F04_2007_Cushing_Required_Concurrency.pdf](01_Foundations_and_Formalisms/F04_2007_Cushing_Required_Concurrency.pdf) · 8 PDF쪽 · 1,436,345 bytes
- 실제 다운로드: [원문 URL](https://www.cse.iitd.ac.in/~mausam/papers/ijcai07b.pdf)

## 대표 temporal planner

### P01 · Sapa: A Multi-objective Metric Temporal Planner

- 저자: Minh B. Do; Subbarao Kambhampati
- 연도·출처: 2003 · JAIR 20, 155–194
- 자료 유형: paper
- 읽기 메모: duration, 자원 제약, deadline과 cost/makespan의 다목적 휴리스틱 탐색.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1106.5260)
- 로컬 원문: [P01_2003_Do_Kambhampati_SAPA.pdf](02_Temporal_Planners/P01_2003_Do_Kambhampati_SAPA.pdf) · 40 PDF쪽 · 546,363 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1106.5260)

### P02 · Forward-Chaining Partial-Order Planning

- 저자: Amanda J. Coles; Andrew I. Coles; Maria Fox; Derek Long
- 연도·출처: 2010 · ICAPS 2010
- 자료 유형: paper
- 읽기 메모: 전방 탐색 중 필요한 순서만 유지하는 temporal planner. planning.wiki가 제공하는 원논문 사본.
- 출처 페이지: [공식/저자/학술 저장소](https://kclpure.kcl.ac.uk/portal/en/publications/forward-chaining-partial-order-planning/)
- 로컬 원문: [P02_2010_Coles_POPF.pdf](02_Temporal_Planners/P02_2010_Coles_POPF.pdf) · 8 PDF쪽 · 732,856 bytes
- 실제 다운로드: [원문 URL](https://planning.wiki/_citedpapers/popf2010.pdf)

### P03 · COLIN: Planning with Continuous Linear Numeric Change

- 저자: Amanda J. Coles; Andrew I. Coles; Maria Fox; Derek Long
- 연도·출처: 2012 · JAIR 44, 1–96
- 자료 유형: paper
- 읽기 메모: 시간에 따른 연속 선형 자원 변화와 temporal planning 결합. 2014는 arXiv 등록 연도.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1401.5857)
- 로컬 원문: [P03_2012_Coles_COLIN.pdf](02_Temporal_Planners/P03_2012_Coles_COLIN.pdf) · 96 PDF쪽 · 1,043,470 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1401.5857)

### P04 · Temporal Planning with Preferences and Time-Dependent Continuous Costs

- 저자: J. Benton; Amanda Coles; Andrew Coles
- 연도·출처: 2012 · ICAPS 2012
- 자료 유형: paper
- 읽기 메모: makespan 외 선호, soft deadline, 시간 의존 비용.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/ICAPS/article/view/13509)
- 로컬 원문: [P04_2012_Benton_Coles_OPTIC.pdf](02_Temporal_Planners/P04_2012_Benton_Coles_OPTIC.pdf) · 9 PDF쪽 · 453,740 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/ICAPS/article/download/13509/13358)

### P05 · FAPE: a Constraint-based Planner for Generative and Hierarchical Temporal Planning

- 저자: Arthur Bit-Monnot; Malik Ghallab; Félix Ingrand; David E. Smith
- 연도·출처: 2020 · arXiv:2010.13121
- 자료 유형: paper
- 읽기 메모: ANML 기반 generative/hierarchical temporal planning. 긴 작업을 분해하는 표현 관점.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2010.13121)
- 로컬 원문: [P05_2020_BitMonnot_FAPE.pdf](02_Temporal_Planners/P05_2020_BitMonnot_FAPE.pdf) · 71 PDF쪽 · 671,040 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2010.13121)

### P06 · Using the Context-Enhanced Additive Heuristic for Temporal and Numeric Planning

- 저자: Patrick Eyerich; Robert Mattmüller; Gabriele Röger
- 연도·출처: 2009 · ICAPS 2009
- 자료 유형: paper
- 읽기 메모: TFD: temporal state-space 탐색과 numeric heuristic. 구현 baseline의 역사적 출발점.
- 출처 페이지: [공식/저자/학술 저장소](https://tfd.informatik.uni-freiburg.de/)
- 로컬 원문: [P06_2009_Eyerich_Temporal_Fast_Downward.pdf](02_Temporal_Planners/P06_2009_Eyerich_Temporal_Fast_Downward.pdf) · 8 PDF쪽 · 572,415 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/ICAPS/article/download/13373/13221/16890)

### P07 · Planning Through Stochastic Local Search and Temporal Action Graphs in LPG

- 저자: Alfonso Gerevini; Alessandro Saetti; Ivan Serina
- 연도·출처: 2003 · JAIR 20, 239–290
- 자료 유형: paper
- 읽기 메모: Temporal action graph와 stochastic local search. stochastic search가 확률적 환경을 뜻하지는 않음.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1106.5265)
- 로컬 원문: [P07_2003_Gerevini_LPG.pdf](02_Temporal_Planners/P07_2003_Gerevini_LPG.pdf) · 52 PDF쪽 · 711,391 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1106.5265)

## 온라인 계획과 실행

### O01 · Interleaving Temporal Planning and Execution in Robotics Domains

- 저자: Solange Lemai; Félix Ingrand
- 연도·출처: 2004 · AAAI 2004
- 자료 유형: paper
- 읽기 메모: IxTeT 기반 planning/execution interleaving. online이라는 말이 무엇을 뜻하는지 읽기.
- 출처 페이지: [공식/저자/학술 저장소](https://aaai.org/Papers/AAAI/2004/AAAI04-098.pdf)
- 로컬 원문: [O01_2004_Lemai_Ingrand_Interleaving.pdf](03_Online_Planning_and_Execution/O01_2004_Lemai_Ingrand_Interleaving.pdf) · 6 PDF쪽 · 252,175 bytes
- 실제 다운로드: [원문 URL](https://aaai.org/Papers/AAAI/2004/AAAI04-098.pdf)

### O02 · Implementing BDI Continual Temporal Planning for Robotic Agents

- 저자: Alex Zanetti; Devis Dal Moro; Redi Vreto; Marco Robol; Marco Roveri; Paolo Giorgini
- 연도·출처: 2023 · arXiv:2309.00327
- 자료 유형: paper
- 읽기 메모: BDI와 continual temporal planning의 로봇 통합. 실행 아키텍처 관점.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2309.00327)
- 로컬 원문: [O02_2023_Zanetti_BDI_Continual_Planning.pdf](03_Online_Planning_and_Execution/O02_2023_Zanetti_BDI_Continual_Planning.pdf) · 8 PDF쪽 · 1,524,366 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2309.00327)

### O03 · Transforming Robotic Plans with Timed Automata to Solve Temporal Platform Constraints

- 저자: Tarik Viehmann; Till Hofmann; Gerhard Lakemeyer
- 연도·출처: 2021 · IJCAI 2021
- 자료 유형: paper
- 읽기 메모: 작업 계획과 플랫폼의 시간 제약을 연결. 가사/물류 예제와 실행 제약 확인.
- 출처 페이지: [공식/저자/학술 저장소](https://kbsg.rwth-aachen.de/papers/ijcai21-ta-transformation.pdf)
- 로컬 원문: [O03_2021_Timed_Automata_Platform_Constraints.pdf](03_Online_Planning_and_Execution/O03_2021_Timed_Automata_Platform_Constraints.pdf) · 7 PDF쪽 · 189,399 bytes
- 실제 다운로드: [원문 URL](https://kbsg.rwth-aachen.de/papers/ijcai21-ta-transformation.pdf)

### O04 · Deliberative Acting, Planning and Learning with Hierarchical Operational Models

- 저자: Sunandita Patra; James Mason; Malik Ghallab; Dana Nau; Paolo Traverso
- 연도·출처: 2021 · Artificial Intelligence 299, 103523
- 자료 유형: paper
- 읽기 메모: RAE와 UCT 기반 anytime UPOM의 계층적 online task refinement. 실행 중 외생 이벤트와 확률적 행동 결과를 다루나 시간 모델은 다루지 않는다고 명시. 외생 변화는 rollout 중 예측하지 않고 실행 계층에서 처리.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2010.01909v3)
- 로컬 원문: [O04_2021_Patra_RAE_UPOM.pdf](03_Online_Planning_and_Execution/O04_2021_Patra_RAE_UPOM.pdf) · 68 PDF쪽 · 4,467,171 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2010.01909v3)
- 판본 주의: 저자 공개 원고 arXiv:2010.01909v3(2021-11-15). 원고 제목에는 Online이 포함되며, 학술지 인용 제목에는 없음. 학술지 출판사 조판본과 구분.

## 시간 불확실성과 실행 가능성

### U01 · Dynamic Control Of Plans With Temporal Uncertainty

- 저자: Paul Morris; Nicola Muscettola; Thierry Vidal
- 연도·출처: 2001 · IJCAI 2001, 494–499 (original proceedings)
- 자료 유형: paper
- 읽기 메모: STNU dynamic controllability의 고전. 지속 시간 관측에 적응하는 실행 가능성. 상태 belief와 별개.
- 출처 페이지: [공식/저자/학술 저장소](https://www.ijcai.org/Proceedings/01/IJCAI-2001-e.pdf)
- 로컬 원문: [U01_2001_Morris_Dynamic_Control_Proceedings_Section.pdf](04_Temporal_Uncertainty/U01_2001_Morris_Dynamic_Control_Proceedings_Section.pdf#page=76) · 100 PDF쪽 · 2,032,070 bytes
- 실제 다운로드: [원문 URL](https://www.ijcai.org/Proceedings/01/IJCAI-2001-e.pdf)
- 판본 주의: IJCAI 2001 Planning 절 원본 합본(100 PDF쪽). 이 논문은 PDF 76–81쪽(인쇄 494–499쪽). 일부 서지 DB의 494–502와 달라 원본을 우선함.

### U02 · Probabilistic Temporal Planning with Uncertain Durations

- 저자: Mausam; Daniel S. Weld
- 연도·출처: 2006 · AAAI 2006
- 자료 유형: paper
- 읽기 메모: 확률적 결과·지속 시간과 동시 행동. 불확실성이 있다는 사실과 부분 관측이라는 사실을 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://homes.cs.washington.edu/~weld/papers/mausam-aaai06.pdf)
- 로컬 원문: [U02_2006_Mausam_Weld_Uncertain_Durations.pdf](04_Temporal_Uncertainty/U02_2006_Mausam_Weld_Uncertain_Durations.pdf) · 8 PDF쪽 · 326,846 bytes
- 실제 다운로드: [원문 URL](https://homes.cs.washington.edu/~weld/papers/mausam-aaai06.pdf)

### U03 · The Dynamic Controllability of Conditional STNs with Uncertainty

- 저자: Luke Hunsberger; Roberto Posenato; Carlo Combi
- 연도·출처: 2012 · PlanEx 2012 workshop / arXiv:1212.2005
- 자료 유형: paper
- 읽기 메모: 관측에 따른 조건 분기와 uncontrollable duration 결합. 일반 확률 belief planner와 다름.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1212.2005)
- 로컬 원문: [U03_2012_Hunsberger_CSTNU.pdf](04_Temporal_Uncertainty/U03_2012_Hunsberger_CSTNU.pdf) · 8 PDF쪽 · 376,102 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1212.2005)

### U04 · A faster algorithm for converting simple temporal networks with uncertainty into dispatchable form

- 저자: Luke Hunsberger; Roberto Posenato
- 연도·출처: 2023 · Information and Computation 293, 105063
- 자료 유형: paper
- 읽기 메모: 실제 실행 시 사용할 수 있는 dispatchable STNU를 효율적으로 만드는 알고리즘.
- 출처 페이지: [공식/저자/학술 저장소](https://www.cs.vassar.edu/~hunsberg/__papers__/stnu_dispatchability_journal_2023.pdf)
- 로컬 원문: [U04_2023_Hunsberger_Posenato_Dispatchability.pdf](04_Temporal_Uncertainty/U04_2023_Hunsberger_Posenato_Dispatchability.pdf) · 21 PDF쪽 · 681,908 bytes
- 실제 다운로드: [원문 URL](https://www.cs.vassar.edu/~hunsberg/__papers__/stnu_dispatchability_journal_2023.pdf)

### U05 · Foundations of Dispatchability for Simple Temporal Networks with Uncertainty

- 저자: Luke Hunsberger; Roberto Posenato
- 연도·출처: 2024 · ICAART 2024
- 자료 유형: paper
- 읽기 메모: DC 판정과 실행용 dispatchability의 차이를 이해하는 심화 자료.
- 출처 페이지: [공식/저자/학술 저장소](https://www.cs.vassar.edu/~hunsberg/__papers__/icaart-2024.pdf)
- 로컬 원문: [U05_2024_Hunsberger_Posenato_Foundations.pdf](04_Temporal_Uncertainty/U05_2024_Hunsberger_Posenato_Foundations.pdf) · 12 PDF쪽 · 431,081 bytes
- 실제 다운로드: [원문 URL](https://www.cs.vassar.edu/~hunsberg/__papers__/icaart-2024.pdf)

### U06 · Conditional Simple Temporal Networks with Uncertainty and Resources

- 저자: Carlo Combi; Roberto Posenato; Luca Viganò; Matteo Zavatteri
- 연도·출처: 2019 · JAIR 64, 931–985
- 자료 유형: paper
- 읽기 메모: 조건·시간 불확실성·자원을 함께 다루는 모델. 로봇/도구의 가용 자원 표현을 생각할 연결점.
- 출처 페이지: [공식/저자/학술 저장소](https://jair.org/index.php/jair/article/view/11453)
- 로컬 원문: [U06_2019_Combi_CSTNU_Resources.pdf](04_Temporal_Uncertainty/U06_2019_Combi_CSTNU_Resources.pdf) · 55 PDF쪽 · 1,589,648 bytes
- 실제 다운로드: [원문 URL](https://jair.org/index.php/jair/article/download/11453/26491)

### U07 · Planning with Durative Actions in Stochastic Domains

- 저자: Mausam; Daniel S. Weld
- 연도·출처: 2008 · Journal of Artificial Intelligence Research 31, 33–82
- 자료 유형: paper
- 읽기 메모: 동시 실행·확률적 duration/effects를 확장 상태·행동 공간에서 다루는 MDP. U02(2006)와 별도 논문이며 일반 POMDP는 아님.
- 출처 페이지: [공식/저자/학술 저장소](https://jair.org/index.php/jair/article/view/10527)
- 로컬 원문: [U07_2008_Mausam_Weld_Durative_Stochastic.pdf](04_Temporal_Uncertainty/U07_2008_Mausam_Weld_Durative_Stochastic.pdf) · 50 PDF쪽 · 453,185 bytes
- 실제 다운로드: [원문 URL](https://jair.org/index.php/jair/article/download/10527/25211)
- 판본 주의: JAIR 2008 논문, 50 PDF쪽. 초록·모델·주요 접근과 SMDP 비교 절을 중심으로 확인.

## 부분 관측과 belief

### B01 · Planning and acting in partially observable stochastic domains

- 저자: Leslie Pack Kaelbling; Michael L. Littman; Anthony R. Cassandra
- 연도·출처: 1998 · Artificial Intelligence 101, 99–134
- 자료 유형: paper
- 읽기 메모: belief와 정책의 기본 교재급 논문. 연속 실제 시간 scheduling을 바로 해결하는 자료는 아님.
- 출처 페이지: [공식/저자/학술 저장소](https://cs.brown.edu/courses/csci2951-k/papers/kaelbling98.pdf)
- 로컬 원문: [B01_1998_Kaelbling_Littman_Cassandra_POMDP.pdf](05_Partial_Observability/B01_1998_Kaelbling_Littman_Cassandra_POMDP.pdf) · 36 PDF쪽 · 2,667,408 bytes
- 실제 다운로드: [원문 URL](https://cs.brown.edu/courses/csci2951-k/papers/kaelbling98.pdf)

### B02 · Temporal Planning with Incomplete Knowledge and Perceptual Information

- 저자: Yaniel Carreno; Yvan Petillot; Ronald P. A. Petrick
- 연도·출처: 2022 · EPTCS 362 (AREA 2022), 37–53
- 자료 유형: paper
- 읽기 메모: TraCE: 불완전 지식·지각·temporal contingent planning. set-valued belief, 알려진 제어 가능한 duration 등의 가정 확인.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2207.09709)
- 로컬 원문: [B02_2022_Carreno_TraCE.pdf](05_Partial_Observability/B02_2022_Carreno_TraCE.pdf) · 17 PDF쪽 · 481,116 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2207.09709)

### B03 · Decentralized Control of Partially Observable Markov Decision Processes using Belief Space Macro-actions

- 저자: Shayegan Omidshafiei; Ali-akbar Agha-mohammadi; Christopher Amato; Jonathan P. How
- 연도·출처: 2015 · ICRA 2015 / arXiv:1502.06030
- 자료 유형: paper
- 읽기 메모: Dec-POSMDP: 다중 에이전트, 부분 관측, 가변 길이 macro-action. hard deadline 보장과는 별도.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1502.06030)
- 로컬 원문: [B03_2015_Omidshafiei_DecPOSMDP.pdf](05_Partial_Observability/B03_2015_Omidshafiei_DecPOSMDP.pdf) · 10 PDF쪽 · 590,571 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1502.06030)

### B04 · Dynamic Controllability of Partially Observable Temporal Plans

- 저자: Arthur Bit-Monnot; Paul H. Morris
- 연도·출처: 2020 · NASA/TM–2020–220480; ARC-E-DAA-TN77329
- 자료 유형: paper
- 읽기 메모: 관측 가능한/불가능한 시간 사건을 함께 다루는 DC. POMDP의 일반 hidden world state와 같은 의미의 PO인지 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://ntrs.nasa.gov/citations/20200003134)
- 로컬 원문: [B04_2020_BitMonnot_Morris_PO_Temporal_Plans.pdf](05_Partial_Observability/B04_2020_BitMonnot_Morris_PO_Temporal_Plans.pdf) · 34 PDF쪽 · 360,434 bytes
- 실제 다운로드: [원문 URL](https://ntrs.nasa.gov/api/citations/20200003134/downloads/20200003134.pdf)

### B05 · Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions

- 저자: Majid Khonji; Duoaa Khalifa
- 연도·출처: 2023 · AAAI 37(12), 14927–14936
- 자료 유형: paper
- 읽기 메모: 부분 관측·durative model·비용/위험 제약을 함께 다루는 정책 탐색. HILP가 history And-Or tree와 partial ILP를 결합. 일반 concurrent PDDL planner나 online 실행기는 아님.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/26743)
- 로컬 원문: [B05_2023_Khonji_Khalifa_Durative_POMDP.pdf](05_Partial_Observability/B05_2023_Khonji_Khalifa_Durative_POMDP.pdf) · 10 PDF쪽 · 313,662 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/26743/26515)
- 판본 주의: AAAI 2023 공식 10쪽 PDF. §2의 history별 τ와 horizon 종료 조건을 개별 task deadline과 구별. §3–5의 smoothing·HILP·실험 범위를 확인.

### B06 · PUMA: Planning Under Uncertainty with Macro-Actions

- 저자: Ruijie He; Emma Brunskill; Nicholas Roy
- 연도·출처: 2010 · AAAI 24(1), 1089–1095
- 자료 유형: paper
- 읽기 메모: POMDP의 open-loop macro-action 생성과 observation-trajectory sampling, anytime refinement. 탐색상의 macro 경계 분기와 primitive action 실행 후 재계획을 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/7749)
- 로컬 원문: [B06_2010_He_Brunskill_Roy_PUMA.pdf](05_Partial_Observability/B06_2010_He_Brunskill_Roy_PUMA.pdf) · 7 PDF쪽 · 252,820 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/7749/7609)
- 판본 주의: AAAI 2010 공식 7쪽 PDF. §Forward Search Using Macro-Actions에서 첫 primitive action 실행 후 관측·재계획을 확인. Anytime 수렴 정리는 관측 분기 커버리지 가정 포함.

### B07 · Strong planning under partial observability

- 저자: Piergiorgio Bertoli; Alessandro Cimatti; Marco Roveri; Paolo Traverso
- 연도·출처: 2006 · Artificial Intelligence 170(4–5), 337–384
- 자료 유형: paper
- 읽기 메모: 비결정적 부분 관측에서 모든 가능한 실행의 유한 종료와 목표 도달을 보장하는 strong conditional planning. Belief 집합의 AND/OR 탐색과 BDD.
- 출처 페이지: [공식/저자/학술 저장소](https://doi.org/10.1016/j.artint.2006.01.004)
- **PDF 미확보**: curl: (56) The requested URL returned error: 406; curl: (56) The requested URL returned error: 403
- 판본 주의: 2006년 AIJ 논문. 같은 해의 Towards Strong Cyclic Planning under Partial Observability와 다른 논문.

### B08 · Online Replanning in Belief Space for Partially Observable Task and Motion Problems

- 저자: Caelan Reed Garrett; Chris Paxton; Tomás Lozano-Pérez; Leslie Pack Kaelbling; Dieter Fox
- 연도·출처: 2020 · IEEE ICRA 2020, 5678–5684
- 자료 유형: paper
- 읽기 메모: Hybrid belief의 deterministic cost-sensitive task/motion planning과 관측 후 온라인 재계획. 미실행 plan skeleton 재사용과 실패 시 fallback을 읽는다.
- 출처 페이지: [공식/저자/학술 저장소](https://dspace.mit.edu/entities/publication/185f37a7-34f9-46c1-a5f6-c684c04cb034)
- 로컬 원문: [B08_2020_Garrett_Belief_Space_Replanning.pdf](05_Partial_Observability/B08_2020_Garrett_Belief_Space_Replanning.pdf) · 8 PDF쪽 · 812,471 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1911.04577v2)
- 판본 주의: MIT 기관 저장소의 공개 원고, arXiv:1911.04577v2(2020-03-23), 8 PDF쪽. 학회 최종본의 인쇄쪽수와 구별. MIT 게시 MD5와 일치.

## 멀티로봇 할당·스케줄링·능력

### M01 · A Taxonomy for Task Allocation Problems with Temporal and Ordering Constraints

- 저자: Ernesto Nunes; Marie Manner; Hakim Mitiche; Maria Gini
- 연도·출처: 2017 · Robotics and Autonomous Systems 90, 55–70
- 자료 유형: paper
- 읽기 메모: 멀티로봇 분류부터 읽기. 작업 관계, 시간/순서 제약에 따른 문제 정의. 공개 원고는 2016일 수 있음.
- 출처 페이지: [공식/저자/학술 저장소](https://www-users.cse.umn.edu/~gini/papers/NunesRAS.pdf)
- 로컬 원문: [M01_2017_Nunes_Temporal_Allocation_Taxonomy.pdf](06_Multi_Robot_Allocation_and_Scheduling/M01_2017_Nunes_Temporal_Allocation_Taxonomy.pdf) · 47 PDF쪽 · 436,529 bytes
- 실제 다운로드: [원문 URL](https://www-users.cse.umn.edu/~gini/papers/NunesRAS.pdf)

### M02 · Multi-Robot Auctions for Allocation of Tasks with Temporal Constraints

- 저자: Ernesto Nunes; Maria Gini
- 연도·출처: 2015 · AAAI 2015
- 자료 유형: paper
- 읽기 메모: 시간 제약을 포함한 경매 기반 task allocation. 링크에서 원문 PDF를 확인.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/9440)
- 로컬 원문: [M02_2015_Nunes_Gini_Temporal_Auctions.pdf](06_Multi_Robot_Allocation_and_Scheduling/M02_2015_Nunes_Gini_Temporal_Auctions.pdf) · 7 PDF쪽 · 1,115,034 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/9440/9299)

### M03 · Dynamic Multi-Robot Task Allocation under Uncertainty and Temporal Constraints

- 저자: Shushman Choudhury; Jayesh K. Gupta; Mykel J. Kochenderfer; Dorsa Sadigh; Jeannette Bohg
- 연도·출처: 2022 · Autonomous Robots (2022); arXiv preprint 2020
- 자료 유형: paper
- 읽기 메모: SCoBA: 동적 할당・확률적 작업 수행·시간 제약. 일반 상태 belief를 유지하는지 별도 점검.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2005.13109)
- 로컬 원문: [M03_2022_Choudhury_SCoBA.pdf](06_Multi_Robot_Allocation_and_Scheduling/M03_2022_Choudhury_SCoBA.pdf) · 17 PDF쪽 · 1,852,173 bytes
- 실제 다운로드: [원문 URL](https://iliad.stanford.edu/pdfs/publications/choudhury2022dynamic.pdf)

### M04 · Simultaneous Task Allocation and Planning Under Uncertainty

- 저자: Fatma Faruq; Bruno Lacerda; Nick Hawes; David Parker
- 연도·출처: 2018 · IROS 2018
- 자료 유형: paper
- 읽기 메모: 할당과 행동 계획을 결합한 확률적 모델. temporal logic 제약과 수치 deadline의 차이 확인.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1803.02906)
- 로컬 원문: [M04_2018_Faruq_STAP_Uncertainty.pdf](06_Multi_Robot_Allocation_and_Scheduling/M04_2018_Faruq_STAP_Uncertainty.pdf) · 14 PDF쪽 · 570,444 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1803.02906)

### M05 · Right Place, Right Time: Proactive Multi-Robot Task Allocation Under Spatiotemporal Uncertainty

- 저자: Charlie Street; Bruno Lacerda; Manuel Mühlig; Nick Hawes
- 연도·출처: 2024 · JAIR 79, 137–171
- 자료 유형: paper
- 읽기 메모: 미래 작업·공간·시간 불확실성을 고려한 proactive allocation. online 대응과 예측의 역할 비교.
- 출처 페이지: [공식/저자/학술 저장소](https://www.robots.ox.ac.uk/~nickh/papers/street24jair.pdf)
- 로컬 원문: [M05_2024_Street_Proactive_MRTA.pdf](06_Multi_Robot_Allocation_and_Scheduling/M05_2024_Street_Proactive_MRTA.pdf) · 35 PDF쪽 · 7,934,631 bytes
- 실제 다운로드: [원문 URL](https://www.robots.ox.ac.uk/~nickh/papers/street24jair.pdf)

### M06 · Adaptive Bi-Level Multi-Robot Task Allocation and Learning under Uncertainty with Temporal Logic Constraints

- 저자: Xiaoshan Lin; Roberto Tron
- 연도·출처: 2025 · AAMAS 2025
- 자료 유형: paper
- 읽기 메모: 학습·할당·temporal logic 결합. metric time 표현 범위는 본문에서 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2502.10062)
- 로컬 원문: [M06_2025_Lin_Tron_Adaptive_Bilevel.pdf](06_Multi_Robot_Allocation_and_Scheduling/M06_2025_Lin_Tron_Adaptive_Bilevel.pdf) · 9 PDF쪽 · 2,019,337 bytes
- 실제 다운로드: [원문 URL](https://www.ifaamas.org/Proceedings/aamas2025/pdfs/p1336.pdf)

### M07 · Adaptive Task Allocation for Heterogeneous Multi-Robot Teams with Evolving and Unknown Robot Capabilities

- 저자: Yousef Emam; Siddharth Mayya; Gennaro Notomista; Addison Bohannon; Magnus Egerstedt
- 연도·출처: 2020 · arXiv:2003.03344
- 자료 유형: paper
- 읽기 메모: 이종 로봇 능력이 변하거나 알려져 있지 않을 때의 allocation. temporal planner 자체보다는 capability 모델 참고.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2003.03344)
- 로컬 원문: [M07_2020_Emam_Unknown_Capabilities.pdf](06_Multi_Robot_Allocation_and_Scheduling/M07_2020_Emam_Unknown_Capabilities.pdf) · 7 PDF쪽 · 5,861,649 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2003.03344)

### M08 · A Sampling-based Approach for Heterogeneous Coalition Scheduling with Temporal Uncertainty

- 저자: Andrew Messing; Jacopo Banfi; Martina Stadler; Ethan Stump; Harish Ravichandar; Nicholas Roy; Seth Hutchinson
- 연도·출처: 2023 · Robotics: Science and Systems 2023
- 자료 유형: paper
- 읽기 메모: 이종 로봇 coalition과 불확실한 시간의 scheduling 연결.
- 출처 페이지: [공식/저자/학술 저장소](https://star-lab.cc.gatech.edu/papers/messing-hcstu/)
- 로컬 원문: [M08_2023_Messing_Coalition_Temporal_Uncertainty.pdf](06_Multi_Robot_Allocation_and_Scheduling/M08_2023_Messing_Coalition_Temporal_Uncertainty.pdf) · 10 PDF쪽 · 2,123,300 bytes
- 실제 다운로드: [원문 URL](https://www.roboticsproceedings.org/rss19/p107.pdf)

### M09 · A Framework for Task Planning in Heterogeneous Multi Robot Systems Based on Robot Capabilities

- 저자: Jennifer Buehler; Maurice Pagnucco
- 연도·출처: 2014 · AAAI 2014
- 자료 유형: paper
- 읽기 메모: 로봇 A/B의 능력을 어떻게 모델에 넣을지 참고.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/9056)
- 로컬 원문: [M09_2014_Buehler_Capability_Planning.pdf](06_Multi_Robot_Allocation_and_Scheduling/M09_2014_Buehler_Capability_Planning.pdf) · 7 PDF쪽 · 847,086 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/9056/8915)

## 가사·로봇 적용 사례

### R01 · An Online Task-Planning Framework Using Mixed Integer Programming for Multiple Cooking Tasks Using a Dual-Arm Robot

- 저자: June-sup Yi; Tuan Anh Luong; Hosik Chae; Min Sung Ahn; Donghun Noh; Huy Nguyen Tran; Myeongyun Doh; Eugene Auh; Nabih Pico; Francisco Yumbla; Dennis Hong; Hyungpil Moon
- 연도·출처: 2022 · Applied Sciences 12(8), 4018
- 자료 유형: paper
- 읽기 메모: 가장 직접적인 요리 사례. 두 팔, 병렬 조리와 온라인 MIP. 가사 전체의 PO 문제를 푼 것으로 해석하지 않기.
- 출처 페이지: [공식/저자/학술 저장소](https://www.mdpi.com/2076-3417/12/8/4018)
- 로컬 원문: [R01_2022_Yi_Online_Multiple_Cooking.pdf](07_Household_and_Robot_Applications/R01_2022_Yi_Online_Multiple_Cooking.pdf) · 18 PDF쪽 · 5,414,100 bytes
- 실제 다운로드: [원문 URL](https://mdpi-res.com/d_attachment/applsci/applsci-12-04018/article_deploy/applsci-12-04018.pdf)

### R02 · Multi-Robot Learning-Informed Task Planning Under Uncertainty

- 저자: Abhish Khanal; Abhishek Paudel; Hung Pham; Gregory J. Stein
- 연도·출처: 2026 · arXiv:2603.20544 (preprint)
- 자료 유형: paper
- 읽기 메모: 가정 환경 물체 탐색, 동종 로봇·중앙 제어. scLTL 순서와 실제 시각 deadline을 구분. full cooking 실험은 아님.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2603.20544)
- 로컬 원문: [R02_2026_Khanal_Learning_Informed_MR_Planning.pdf](07_Household_and_Robot_Applications/R02_2026_Khanal_Learning_Informed_MR_Planning.pdf) · 8 PDF쪽 · 4,678,806 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2603.20544)

## 최근 temporal-numeric 연구

### N01 · Temporal Numeric Planning with Patterns

- 저자: Matteo Cardellini; Enrico Giunchiglia
- 연도·출처: 2024 · arXiv:2412.09101
- 자료 유형: paper
- 읽기 메모: 최근 temporal-numeric encoding 계열. 기존 numeric 관심과의 연결은 선택적으로 읽기.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2412.09101)
- 로컬 원문: [N01_2024_Cardellini_Giunchiglia_Temporal_Patterns.pdf](08_Recent_Temporal_Numeric_Work/N01_2024_Cardellini_Giunchiglia_Temporal_Patterns.pdf) · 9 PDF쪽 · 180,985 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2412.09101)

### N02 · Symbolic Pattern Temporal Numeric Planning with Intermediate Conditions and Effects

- 저자: Matteo Cardellini; Enrico Giunchiglia
- 연도·출처: 2026 · arXiv:2602.09798 (preprint)
- 자료 유형: paper
- 읽기 메모: 행동 중간 시점 조건·효과를 다루는 최근 작업. 제목/저자는 PDF 기준으로 검증.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2602.09798)
- 로컬 원문: [N02_2026_Intermediate_Conditions_Effects.pdf](08_Recent_Temporal_Numeric_Work/N02_2026_Intermediate_Conditions_Effects.pdf) · 54 PDF쪽 · 1,578,100 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2602.09798)

## 운영시간·동적 업무·확률적 실행의 로봇 계획

### Q01 · Online Planning in MDPs with Stochastic Durative Actions

- 저자: Tal Berman; Ronen I. Brafman; Erez Karpas
- 연도·출처: 2025 · IJCAI 2025, 8465–8473
- 자료 유형: paper
- 읽기 메모: Symbolic concurrent durative actions와 online MCTS. duration은 deterministic, effects는 stochastic. TIL 지원도 확인.
- 출처 페이지: [공식/저자/학술 저장소](https://www.ijcai.org/proceedings/2025/941)
- 로컬 원문: [Q01_2025_Berman_TP_MCTS.pdf](09_Bounded_Continual_Robot_Planning/Q01_2025_Berman_TP_MCTS.pdf) · 9 PDF쪽 · 177,312 bytes
- 공식 원문(기존 로컬 파일 등록): [원문 URL](https://www.ijcai.org/proceedings/2025/0941.pdf)
- 판본 주의: 학회 공식 9쪽 PDF. 기존 04 폴더의 같은 제목 PDF와 동일본. PDF 첫 저자는 Tali, 공식 학회 서지는 Tal로 표기.

### Q02 · Time-bounded planning with uncertain task duration distributions

- 저자: Michal Staniaszek; Lara Brudermüller; Yang You; Raunak Bhattacharyya; Bruno Lacerda; Nick Hawes
- 연도·출처: 2025 · Robotics and Autonomous Systems 186, 104926
- 자료 유형: paper
- 읽기 메모: 근무시간에 가까운 time budget, context별 stochastic duration, task reward. 고정된 위치 집합과 동적 goal 유입을 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://ora.ox.ac.uk/objects/uuid%3A756ee734-6d39-40bf-b017-884bcf0f313d)
- 로컬 원문: [Q02_2025_Staniaszek_Time_Bounded.pdf](09_Bounded_Continual_Robot_Planning/Q02_2025_Staniaszek_Time_Bounded.pdf) · 14 PDF쪽 · 3,470,682 bytes
- 실제 다운로드: [원문 URL](https://ora.ox.ac.uk/objects/uuid:756ee734-6d39-40bf-b017-884bcf0f313d/files/rrf55z923m)

### Q03 · Time-Bounded Mission Planning in Time-Varying Domains with Semi-MDPs and Gaussian Processes

- 저자: Paul Duckworth; Bruno Lacerda; Nick Hawes
- 연도·출처: 2021 · CoRL 2020; PMLR 155 (2021), 1654–1668
- 자료 유형: paper
- 읽기 메모: Time-varying dynamics 아래 duration/outcome belief와 online time-bounded mission planning. 일반 symbolic concurrency와 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://proceedings.mlr.press/v155/duckworth21a.html)
- 로컬 원문: [Q03_2021_Duckworth_SMDP_GP.pdf](09_Bounded_Continual_Robot_Planning/Q03_2021_Duckworth_SMDP_GP.pdf) · 15 PDF쪽 · 1,577,657 bytes
- 실제 다운로드: [원문 URL](https://proceedings.mlr.press/v155/duckworth21a/duckworth21a.pdf)

### Q04 · Multi-Objective Policy Generation for Mobile Robots under Probabilistic Time-Bounded Guarantees

- 저자: Bruno Lacerda; David Parker; Nick Hawes
- 연도·출처: 2017 · ICAPS 2017, 504–512
- 자료 유형: paper
- 읽기 메모: Care-home delivery, stochastic execution time, soft goals와 제한시간 내 성공 확률. 적용 환경과 보장 정의의 직접 비교.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/ICAPS/article/view/13865)
- 로컬 원문: [Q04_2017_Lacerda_Care_Home.pdf](09_Bounded_Continual_Robot_Planning/Q04_2017_Lacerda_Care_Home.pdf) · 9 PDF쪽 · 952,459 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/ICAPS/article/download/13865/13714)

### Q05 · Replanning for Situated Robots

- 저자: Michael Cashmore; Andrew Coles; Bence Cserna; Erez Karpas; Daniele Magazzeni; Wheeler Ruml
- 연도·출처: 2019 · ICAPS 2019, 665–673
- 자료 유형: paper
- 읽기 메모: 이미 실행 중인 action의 보존, TIL, 안전한 중단을 위한 bail-out action. 확률적 duration과는 다른 time-dependent duration.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/ICAPS/article/view/3534)
- 로컬 원문: [Q05_2019_Cashmore_Situated_Replanning.pdf](09_Bounded_Continual_Robot_Planning/Q05_2019_Cashmore_Situated_Replanning.pdf) · 9 PDF쪽 · 3,091,143 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/ICAPS/article/download/3534/3402)

### Q06 · Choosing the Initial State for Online Replanning

- 저자: Maximilian Fickert; Ivan Gavran; Ivan Fedotov; Jörg Hoffmann; Rupak Majumdar; Wheeler Ruml
- 연도·출처: 2021 · AAAI 2021, 12311–12319
- 자료 유형: paper
- 읽기 메모: 계획을 계산하는 동안 실행이 진행될 때 새 계획이 시작될 상태를 탐색 중 선택. 계산시간을 환경시간에 반영.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/17461)
- 로컬 원문: [Q06_2021_Fickert_Online_Replanning.pdf](09_Bounded_Continual_Robot_Planning/Q06_2021_Fickert_Online_Replanning.pdf) · 9 PDF쪽 · 177,613 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/17461/17268)

### Q07 · Anticipation of goals in automated planning

- 저자: Raquel Fuentetaja; Daniel Borrajo; Tomás de la Rosa
- 연도·출처: 2018 · AI Communications 31(2), 117–135
- 자료 유형: paper
- 읽기 메모: Continual planning and anticipation of future goal arrivals. Publisher abstract verified; durative action and concurrency support unverified because full text is unavailable.
- 출처 페이지: [공식/저자/학술 저장소](https://doi.org/10.3233/AIC-180753)
- **PDF 미확보**: curl: (56) The requested URL returned error: 404; curl: (6) Could not resolve host: www.plg.inf.uc3m.es; curl: (6) Could not resolve host: www.ia.uc3m.es; curl: (56) The requested URL returned error: 403

### Q08 · Continuous Mission Execution over Infinite Time Horizon

- 저자: Ian Lee
- 연도·출처: 2026 · MIT, Master of Engineering in EECS thesis, February 2026
- 자료 유형: mastersthesis
- 읽기 메모: CRTE*: 새 plan으로 전환하면서 execution history 보존. Rubato용 conflict extraction은 별도 기여. 새 symbolic goal로부터의 plan 생성과 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://dspace.mit.edu/entities/publication/05033d17-e1eb-4088-a33d-55d77992d110)
- 로컬 원문: [Q08_2026_Lee_Continuous_Mission.pdf](09_Bounded_Continual_Robot_Planning/Q08_2026_Lee_Continuous_Mission.pdf) · 66 PDF쪽 · 10,616,258 bytes
- 실제 다운로드: [원문 URL](https://dspace.mit.edu/server/api/core/bitstreams/9f7e1139-8861-4ffb-9f7c-79804efa28a4/content)
- 판본 주의: MIT MEng 학위논문(석사), 66 PDF쪽. 원문 표지에서 학위와 2026년 2월 확인. CRTE*와 Rubato conflict extraction은 별도 기여.

### Q09 · Robust Execution of Probabilistic Temporal Plans

- 저자: Kyle Lund; Sam Dietrich; Scott Chow; James C. Boerkoel Jr.
- 연도·출처: 2017 · AAAI 2017, 3597–3604
- 자료 유형: paper
- 읽기 메모: 주어진 probabilistic temporal network에서 static/dynamic dispatch의 실행 성공률. task action synthesis와 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/11019)
- 로컬 원문: [Q09_2017_Lund_Robust_Execution.pdf](09_Bounded_Continual_Robot_Planning/Q09_2017_Lund_Robust_Execution.pdf) · 8 PDF쪽 · 934,860 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/11019/10878)

### Q10 · Robust Execution of Probabilistic STNs

- 저자: Luke Hunsberger; Roberto Posenato
- 연도·출처: 2024 · TIME 2024, LIPIcs 318, 12:1–12:19
- 자료 유형: paper
- 읽기 메모: PSTN을 STNU로 근사하고 실행 중 관측과 interval 밖 duration에 대응. 미완료라는 관측의 활용도 비교.
- 출처 페이지: [공식/저자/학술 저장소](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TIME.2024.12)
- 로컬 원문: [Q10_2024_Hunsberger_Robust_PSTN.pdf](09_Bounded_Continual_Robot_Planning/Q10_2024_Hunsberger_Robust_PSTN.pdf) · 19 PDF쪽 · 935,023 bytes
- 실제 다운로드: [원문 URL](https://drops.dagstuhl.de/storage/00lipics/lipics-vol318-time2024/LIPIcs.TIME.2024.12/LIPIcs.TIME.2024.12.pdf)

### Q11 · An Approach to Temporal Planning and Scheduling in Domains with Predictable Exogenous Events

- 저자: Alfonso Gerevini; Alessandro Saetti; Ivan Serina
- 연도·출처: 2006 · Journal of Artificial Intelligence Research 25, 187–231
- 자료 유형: paper
- 읽기 메모: 예정된 외생 이벤트가 만드는 action time windows와 temporal planning. 갑작스러운 미지의 event arrival와 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/1110.2728)
- 로컬 원문: [Q11_2006_Gerevini_Exogenous_Events.pdf](09_Bounded_Continual_Robot_Planning/Q11_2006_Gerevini_Exogenous_Events.pdf) · 45 PDF쪽 · 697,852 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/1110.2728)
- 판본 주의: 논문 출판 2006; arXiv 업로드 2011. 연도를 혼동하지 않음.

### Q12 · Proactive and Reactive Constraint Programming for Stochastic Project Scheduling with Maximal Time-Lags

- 저자: Kim van den Houten; Léon Planken; Esteban Freydell; David M. J. Tax; Mathijs de Weerdt
- 연도·출처: 2025 · AAAI 2025, 26534–26541
- 자료 유형: paper
- 읽기 메모: Stochastic duration, resource constraints, maximal time lags 아래 proactive CP, online rescheduling, STNU 비교. scheduling baseline 후보.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/34854)
- 로컬 원문: [Q12_2025_Houten_Stochastic_Project_Scheduling.pdf](09_Bounded_Continual_Robot_Planning/Q12_2025_Houten_Stochastic_Project_Scheduling.pdf) · 8 PDF쪽 · 161,620 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/34854/37009)

## 확률적 행동 결과·온라인 탐색·외생 이벤트

### E01 · PROST: Probabilistic Planning Based on UCT

- 저자: Thomas Keller; Patrick Eyerich
- 연도·출처: 2012 · ICAPS 2012, 119–127
- 자료 유형: paper
- 읽기 메모: RDDL factored MDP의 온라인 UCT. 모델 안의 확률적 외생 효과를 예측하며, 비모델링 교란의 회복과 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/ICAPS/article/view/13518)
- 로컬 원문: [E01_2012_Keller_PROST.pdf](11_Online_Stochastic_Exogenous_Planning/E01_2012_Keller_PROST.pdf) · 9 PDF쪽 · 495,783 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/ICAPS/article/download/13518/13367)

### E02 · OnPlan: A Framework for Simulation-Based Online Planning

- 저자: Lenz Belzner; Rolf Hennicker; Martin Wirsing
- 연도·출처: 2016 · FACS 2015 revised selected papers, LNCS 9539 (2016), 1–30
- 자료 유형: paper
- 읽기 메모: 온라인 시뮬레이션 기반 MCTS/CE planning. 모델의 확률적 전이와 모델 밖 교란을 구분해 원문 확인.
- 출처 페이지: [공식/저자/학술 저장소](https://link.springer.com/chapter/10.1007/978-3-319-28934-2_1)
- 로컬 원문: [E02_2016_Belzner_OnPlan.pdf](11_Online_Stochastic_Exogenous_Planning/E02_2016_Belzner_OnPlan.pdf) · 30 PDF쪽 · 1,542,925 bytes
- 실제 다운로드: [원문 URL](https://link.springer.com/content/pdf/10.1007/978-3-319-28934-2_1.pdf)
- 판본 주의: Springer 출판사 PDF, 30쪽. 행사명 FACS 2015와 출판연도 2016을 구분.

### E03 · Relational Reinforcement Learning for Planning with Exogenous Effects

- 저자: David Martínez; Guillem Alenyà; Tony Ribeiro; Katsumi Inoue; Carme Torras
- 연도·출처: 2017 · Journal of Machine Learning Research 18(78), 1–44
- 자료 유형: paper
- 읽기 메모: 관계형 확률적 행동 효과와 외생 효과를 분리 학습하고 model-based RL·온라인 계획에 사용. 로봇 식기 정리 사례.
- 출처 페이지: [공식/저자/학술 저장소](https://www.jmlr.org/papers/v18/16-326.html)
- 로컬 원문: [E03_2017_Martinez_Exogenous_Effects.pdf](11_Online_Stochastic_Exogenous_Planning/E03_2017_Martinez_Exogenous_Effects.pdf) · 44 PDF쪽 · 2,343,953 bytes
- 실제 다운로드: [원문 URL](https://www.jmlr.org/papers/volume18/16-326/16-326.pdf)

### E04 · Probabilistic Planning for Robotics with ROSPlan

- 저자: Gerard Canal; Michael Cashmore; Senka Krivić; Guillem Alenyà; Daniele Magazzeni; Carme Torras
- 연도·출처: 2019 · TAROS 2019, LNCS 11649, 236–250
- 자료 유형: paper
- 읽기 메모: ROSPlan에 RDDL·PROST의 매 결정 온라인 계획과 관측을 연결. 일반 확률 효과 지원과 프린터 실험의 외생 불확실성 범위를 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://upcommons.upc.edu/entities/publication/8713fe6f-85c3-4524-a6b2-fa71a68c9bee)
- 로컬 원문: [E04_2019_Canal_Probabilistic_ROSPlan.pdf](11_Online_Stochastic_Exogenous_Planning/E04_2019_Canal_Probabilistic_ROSPlan.pdf) · 12 PDF쪽 · 1,250,383 bytes
- 실제 다운로드: [원문 URL](https://upcommons.upc.edu/bitstream/handle/2117/180760/2190-Probabilistic-Planning-for-Robotics-with-ROSPlan.pdf)
- 판본 주의: UPC 기관 저장소 저자 공개 원고, 12 PDF쪽. 학회 조판본 236–250쪽과 구분.

### E05 · Acting and Planning Using Operational Models

- 저자: Sunandita Patra; Malik Ghallab; Dana Nau; Paolo Traverso
- 연도·출처: 2019 · AAAI 2019, 7691–7698
- 자료 유형: paper
- 읽기 메모: RAEplan: operational methods와 확률적 command 결과의 Monte Carlo rollout. 이벤트 대응은 실행 RAE와 결합. UPOM의 선행 연구.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/AAAI/article/view/4764)
- 로컬 원문: [E05_2019_Patra_RAEplan.pdf](11_Online_Stochastic_Exogenous_Planning/E05_2019_Patra_RAEplan.pdf) · 8 PDF쪽 · 925,578 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/AAAI/article/download/4764/4642)

### E06 · Integrating Acting, Planning, and Learning in Hierarchical Operational Models

- 저자: Sunandita Patra; James Mason; Amit Kumar; Malik Ghallab; Paolo Traverso; Dana Nau
- 연도·출처: 2020 · ICAPS 2020, 478–487
- 자료 유형: paper
- 읽기 메모: UPOM의 UCT 기반 anytime search와 학습. RAEplan 2019·AIJ 2021과 같은 연구 계열로 비교.
- 출처 페이지: [공식/저자/학술 저장소](https://ojs.aaai.org/index.php/ICAPS/article/view/6743)
- 로컬 원문: [E06_2020_Patra_UPOM.pdf](11_Online_Stochastic_Exogenous_Planning/E06_2020_Patra_UPOM.pdf) · 10 PDF쪽 · 1,537,355 bytes
- 실제 다운로드: [원문 URL](https://ojs.aaai.org/index.php/ICAPS/article/download/6743/6597)

### E07 · Enhancing Operational Deliberation in a Refinement Acting Engine with Continuous Planning

- 저자: Jérémy Turi; Arthur Bit-Monnot; Félix Ingrand
- 연도·출처: 2023 · ICAPS 2023 IntEx workshop
- 자료 유형: paper
- 읽기 메모: 시간·자원·병렬 refinement의 OMPAS 후속 연구. §6의 실험은 Plan-Exec 구현이며 continuous planning은 미완성. 확률적 탐색·외생 교란 실험으로 세지 않음.
- 출처 페이지: [공식/저자/학술 저장소](https://icaps23.icaps-conference.org/program/workshops/intex/)
- 로컬 원문: [E07_2023_Turi_OMPAS.pdf](11_Online_Stochastic_Exogenous_Planning/E07_2023_Turi_OMPAS.pdf) · 9 PDF쪽 · 199,371 bytes
- 실제 다운로드: [원문 URL](https://icaps23.icaps-conference.org/papers/intex/IntEx2023_paper_1.pdf)

### E08 · Towards Plug’n Play Task-Level Autonomy for Robotics Using POMDPs and Generative Models

- 저자: Or Wertheim; Dan R. Suissa; Ronen I. Brafman
- 연도·출처: 2022 · AREA 2022 / EPTCS 362, 98–111
- 자료 유형: paper
- 읽기 메모: AOS 공개 선행판: POMCP 온라인 탐색, 확률적 skill 결과, 별도 외생 전이를 한 모델에서 지원. 2024 RA-L 후속판과 판본을 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2207.09713)
- 로컬 원문: [E08_2022_Wertheim_AOS.pdf](11_Online_Stochastic_Exogenous_Planning/E08_2022_Wertheim_AOS.pdf) · 14 PDF쪽 · 1,388,571 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2207.09713)
- 판본 주의: 2022 워크숍 선행판. 제목이 다른 RA-L 9(1), 587–594 (2024), DOI 10.1109/LRA.2023.3334682의 최종본으로 취급하지 않는다.

### E09 · Acting and Planning with Hierarchical Operational Models on a Mobile Robot: A Study with RAE+UPOM

- 저자: Oscar Lima; Marc Vinci; Sunandita Patra; Sebastian Stock; Joachim Hertzberg; Martin Atzmüller; Malik Ghallab; Dana Nau; Paolo Traverso
- 연도·출처: 2025 · ECMR 2025; arXiv:2507.11345
- 자료 유형: paper
- 읽기 메모: 2025 실제 모바일 로봇 RAE+UPOM. 100 rollouts/선택 약 1초, 확률적 행동 실패 대응. 별도의 외생 상태 교란 실험까지 입증한 것으로 세지 않음.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2507.11345)
- 로컬 원문: [E09_2025_Lima_RAE_Mobile_Robot.pdf](11_Online_Stochastic_Exogenous_Planning/E09_2025_Lima_RAE_Mobile_Robot.pdf) · 6 PDF쪽 · 3,065,186 bytes
- 실제 다운로드: [원문 URL](https://www.cs.umd.edu/~nau/papers/lima2025acting.pdf)
- 사용자 제공 동일 해시 사본: [E09_2025_Lima_RAE_Mobile_Robot_arXiv_v1.pdf](11_Online_Stochastic_Exogenous_Planning/E09_2025_Lima_RAE_Mobile_Robot_arXiv_v1.pdf) · 6 PDF쪽

### E10 · ExoPredicator: Learning Abstract Models of Dynamic Worlds for Robot Planning

- 저자: Yichao Liang; Dat Nguyen; Cambridge Yang; Tianyang Li; Joshua B. Tenenbaum; Carl Edward Rasmussen; Adrian Weller; Zenna Tavares; Tom Silver; Kevin Ellis
- 연도·출처: 2026 · ICLR 2026; arXiv:2509.26255v3, revised 2026-03-15
- 자료 유형: paper
- 읽기 메모: ICLR 2026. 지연이 확률적인 행동·외생 causal process를 학습하고 A*로 계획. Online learning과 실행 도중 매 결정 재탐색을 구분.
- 출처 페이지: [공식/저자/학술 저장소](https://arxiv.org/abs/2509.26255v3)
- 로컬 원문: [E10_2026_Liang_ExoPredicator.pdf](11_Online_Stochastic_Exogenous_Planning/E10_2026_Liang_ExoPredicator.pdf) · 41 PDF쪽 · 10,523,525 bytes
- 실제 다운로드: [원문 URL](https://arxiv.org/pdf/2509.26255v3)
- 사용자 제공 별도 판본: [E10_2026_Liang_ExoPredicator_ICLR.pdf](11_Online_Stochastic_Exogenous_Planning/E10_2026_Liang_ExoPredicator_ICLR.pdf) · 41 PDF쪽
- 판본 주의: 기존 arXiv v3(2026-03-15, 41쪽)와 사용자 제공 ICLR 2026 PDF(41쪽)를 함께 보관. SHA-256은 다르며 추출 텍스트 차이는 표지 arXiv 표기와 Section→Appendix 참조 표기 5개 쪽에서 확인.

### E11 · Hierarchical online automated planning for a flexible manufacturing system

- 저자: Xiaoting Dong; Guangxi Wan; Peng Zeng; Chunhe Song; Shijie Cui; Yiyang Liu
- 연도·출처: 2024 · Robotics and Computer-Integrated Manufacturing 90, 102807
- 자료 유형: paper
- 읽기 메모: HOPS: 확률적 pick 결과의 MAP 학습·single-outcome compilation + FF 온라인 재탐색 + 외생 사건 대응. 이벤트는 예측 탐색 대상이 아닌 재탐색 trigger. ARIAC 12개 시나리오 검증.
- 출처 페이지: [공식/저자/학술 저장소](https://www.sciencedirect.com/science/article/pii/S0736584524000942)
- 로컬 원문: [E11_2024_Dong_Flexible_Manufacturing.pdf](11_Online_Stochastic_Exogenous_Planning/E11_2024_Dong_Flexible_Manufacturing.pdf) · 9 PDF쪽 · 2,276,147 bytes
- 입수 경로: 사용자 제공 로컬 PDF.
- 판본 주의: 사용자 제공 출판사 조판본 9쪽. 이전 네트워크 403 실패 이력은 downloads.json에 보존하고 로컬 확보로 갱신.

### E12 · FLAP: Fireworks algorithm based probabilistic planning

- 저자: Dongning Rao; Shanzhen Yi; Zhihua Jiang
- 연도·출처: 2025 · Applied Soft Computing 171, 112808
- 자료 유형: paper
- 읽기 메모: RDDL 확률적 전이·외생 효과와 병렬 look-ahead MCTS. §4.1은 best-median 상태를 서버에 update_state하는 구조. 표준 실제 관측 기반 온라인 실행과 같은 전제로 단정하지 않음.
- 출처 페이지: [공식/저자/학술 저장소](https://www.sciencedirect.com/science/article/abs/pii/S156849462500119X)
- 로컬 원문: [E12_2025_Rao_FLAP.pdf](11_Online_Stochastic_Exogenous_Planning/E12_2025_Rao_FLAP.pdf) · 19 PDF쪽 · 2,021,969 bytes
- 입수 경로: 사용자 제공 로컬 PDF.
- 판본 주의: 사용자 제공 2025 학술지 조판본 19쪽. 이전 SSRN 선행판 대신 최종 학술지판으로 본문 검토.
