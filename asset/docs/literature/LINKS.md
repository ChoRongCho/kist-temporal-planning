# 추가 교재·강의·구현 링크

2026-10-12 확인. 아래 항목은 **PDF 확보 개수에 포함하지 않은 링크 자료**다. 코드 설치·빌드·로봇 연결이나 성능 검증은 수행하지 않았다.

## 추가 교재

| 자료 | 읽는 목적 | 접근 상태 |
|---|---|---|
| Michael L. Pinedo, *Scheduling: Theory, Algorithms, and Systems*, 6판, 2022 — [출판사](https://link.springer.com/book/10.1007/978-3-031-05921-6) | machine/resource scheduling, deterministic·stochastic 모델, release date, 실제 scheduling 시스템을 OR 관점에서 공부 | 유료·기관 구독 교재. 전체 PDF 미수집 |
| Rina Dechter, *Constraint Processing*, 2003 — [저자 안내·목차](https://ics.uci.edu/~dechter/books/about.html) | CSP의 consistency, propagation, search와 temporal constraint networks | 교재 소개 링크. 전체 PDF 미수집 |
| ICAPS 2023, *Recent Advances in Temporal Networks for Planning and Scheduling* — [튜토리얼](https://icaps23.icaps-conference.org/program/tutorials/tnetworks/) | STN 이후 조건·불확실성·확률적 시간 네트워크의 연구 흐름 | 강의 소개 링크. 슬라이드 미수집 |
| William Cushing, *When is Temporal Planning Really Temporal?*, 2012 — [공개 학위논문](https://rakaposhi.eas.asu.edu/cushing-dissertation.pdf) | required concurrency와 temporal planning 표현력 심화 | T07. 서버 접속 실패로 PDF 미확보 |

공개 교재 3권은 이미 로컬에 있다: T01 *Automated Planning and Acting*, T02 *Planning Algorithms*, T08 *Algorithms for Decision Making*. [로컬 목록](00_Textbooks_and_Tutorials/README.md)

## 구현과 문제 표현

| 공식 프로젝트 | 역할과 연결 논문 |
|---|---|
| [Aries](https://github.com/plaans/aries) | 제약 기반 planning·scheduling 구현. PDDL/HDDL 및 Unified Planning 연동을 살펴볼 후보 |
| [Unified Planning](https://github.com/aiplan4eu/unified-planning) | 문제 모델링·planner 연동 라이브러리. 모든 backend가 같은 temporal 기능을 지원한다고 가정하지 않기 |
| [FAPE](https://github.com/laas/fape) | ANML 기반 temporal/hierarchical planner. P05 및 T06과 함께 보기 |
| [VAL](https://github.com/KCL-Planning/VAL) | 계획 검증 도구. planner 출력과 모델 의미론을 대조할 때 참고 |
| [Temporal Fast Downward](https://tfd.informatik.uni-freiburg.de/downloads.html) | P06 구현과 공개 benchmark. 오래된 Python·빌드 환경 요구를 확인한 뒤 사용 |
| [COLIN 저자 자료](https://nms.kcl.ac.uk/amanda.coles/ContinuousPlanning) | P03에 연결되는 continuous numeric planning 자료 |

라이브러리의 `temporal` 지원과 POMDP, STNU, online repair 지원은 별도다. 후보를 정하면 지원 fragment, 실행기 인터페이스, 라이선스, 유지보수 상태부터 확인한다.

## 문헌 탐색을 이어갈 검색어

| 범위 | 검색어 |
|---|---|
| 기초 표현 | `durative actions`, `required concurrency`, `temporal planning PDDL2.1`, `timeline-based planning`, `chronicle planning`, `ANML` |
| 온라인 실행 | `interleaving temporal planning and execution`, `continual temporal planning`, `temporal plan repair`, `dispatchable temporal networks` |
| 시간 불확실성 | `STNU dynamic controllability`, `CSTNU`, `probabilistic temporal networks`, `chance-constrained scheduling` |
| 부분 관측 | `temporal contingent planning`, `temporal planning incomplete knowledge`, `Dec-POSMDP`, `asynchronous macro-actions` |
| 멀티로봇 | `MRTA temporal ordering constraints`, `heterogeneous coalition scheduling`, `robot capability task allocation`, `online stochastic task allocation` |
| 가사 적용 | `multi-task cooking robot scheduling`, `household robot temporal planning`, `concurrent task execution robot` |

새 논문에서는 초록의 키워드보다 문제 정의의 시간 모델, 관측 모델, task 생성 범위, 로봇의 동질성, 실행 중 갱신하는 변수를 먼저 확인한다. 독서 기록 양식은 [READING_GUIDE.md](READING_GUIDE.md)에 있다.
