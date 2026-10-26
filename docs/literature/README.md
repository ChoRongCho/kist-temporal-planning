# Temporal Planning 문헌 자료집

2026-10-26 기준 **69개 항목, 정식 PDF 66개, 미확보 3개(T07·Q07·B07)**. 교재·강의·학위논문·연구논문이 섞인 선별 모음이다. 전체 분야의 전수조사나 실험 재현을 완료한 목록은 아니다. 기존 별도 원고·중복 PDF는 정식 확보 수에 추가하지 않는다.

2026-10-26에는 RAE+UPOM의 저자 공개 원고(O04, arXiv v3, 68쪽)를 추가하고, IxTeT-EXEC(O01, 6쪽)의 기존 PDF를 재검증했다. [저자 설명의 페이지별 확인](../연구노트/20261026.md#8-온라인-task-planning-관련-원문-확인)은 연구노트에, 파일·해시·PDFKit 검증은 [_metadata/online_task_planning_validation_2026-10-26.json](_metadata/online_task_planning_validation_2026-10-26.json)에 기록했다.

같은 날 [확률적 행동 결과·온라인 탐색·외생 이벤트 모음](11_Online_Stochastic_Exogenous_Planning/README.md)에 PROST·OnPlan·관계형 모델 학습·ROSPlan·RAE 계열의 새 PDF 6편을 추가하고 기존 O04를 연결했다. [연구노트 §9](../연구노트/20261026.md#9-확률적-행동-결과온라인-탐색외생-이벤트-논문-모음)에 논문별 문제·입력·출력·방법·원문 근거를 정리했다. 같은 연구 계열과 재사용한 플래너를 구분한다.

## 이번 연구 문제부터 읽기

- [확률적 시간 계획과 부분 관측 논문 6편](10_Temporal_and_Belief_Planning/README.md): 요청한 논문 묶음과 [본문 기반 한글 리뷰](10_Temporal_and_Belief_Planning/REVIEW.md). PDF 5편 확보, Bertoli 2006은 원문 미확보로 초록 검토만 포함.
- [부분 관측과 stochastic duration 연결](../review/05_부분_관측과_확률적_실행시간.md): 확장 상태 MDP·제약 POMDP·online temporal search 비교.
- [Temporal Planning의 계보와 네 축](../review/03_시간_계획의_계보와_연구_지도.md): Action·Timeline·시간 네트워크를 연결하고 논문을 비교하는 입문 안내. [클릭형 지도](../../asset/review/html/temporal_research_map.html).
- [문제 정의](../review/02_연구_문제와_환경_정의.md): 요양원·급식소의 근무시간, 동적 업무, stochastic duration, 관측과 무실패의 의미.
- [집중 문헌 리뷰](09_Bounded_Continual_Robot_Planning/REVIEW.md): 가까운 연구와 모델·보장의 경계, 첨부 글의 정정 사항.
- [관련 연구 한글 초안](../review/06_관련_연구_한글_정리.md): 연구 흐름을 엮은 Related Work 형식의 본문과 참고문헌.
- [Q01–Q12 PDF 목록](09_Bounded_Continual_Robot_Planning/README.md): 집중 항목 12개 중 PDF 11개 확보.
- [자료집 점검](../review/07_문헌_자료집_점검_기록.md): T08 복구, T01 해시 변경, TP-MCTS·TraCE 중복 관계.

## 자료 구성

| 폴더 | 내용 | 확보 PDF |
|---|---|---:|
| [00_Textbooks_and_Tutorials](00_Textbooks_and_Tutorials/README.md) | 교재·강의·학위논문 | 7 |
| [01_Foundations_and_Formalisms](01_Foundations_and_Formalisms/README.md) | STN, PDDL2.1, PDDL+, required concurrency | 4 |
| [02_Temporal_Planners](02_Temporal_Planners/README.md) | SAPA, POPF, COLIN, OPTIC, FAPE, TFD, LPG | 7 |
| [03_Online_Planning_and_Execution](03_Online_Planning_and_Execution/README.md) | 계획·실행 교차, continual planning, 플랫폼 시간 제약, RAE+UPOM | 4 |
| [04_Temporal_Uncertainty](04_Temporal_Uncertainty/README.md) | STNU, CSTNU, controllability, dispatchability, 확률적 시간 행동 | 7 |
| [05_Partial_Observability](05_Partial_Observability/README.md) | POMDP, TraCE, Dec-POSMDP, durative 제약 정책, PUMA, belief 재계획 | 7 |
| [06_Multi_Robot_Allocation_and_Scheduling](06_Multi_Robot_Allocation_and_Scheduling/README.md) | 시간 제약 할당, 확률적 실행, 미래 task 대비 | 9 |
| [07_Household_and_Robot_Applications](07_Household_and_Robot_Applications/README.md) | 온라인 조리, 가정 내 로봇 계획 | 2 |
| [08_Recent_Temporal_Numeric_Work](08_Recent_Temporal_Numeric_Work/README.md) | 최근 temporal-numeric planning | 2 |
| [09_Bounded_Continual_Robot_Planning](09_Bounded_Continual_Robot_Planning/README.md) | 운영시간·동적 의무·확률적 duration·실행 신뢰성 | 11 |
| [10_Temporal_and_Belief_Planning](10_Temporal_and_Belief_Planning/README.md) | 논문 6편의 비교 리뷰와 원문 바로가기 | 5개 링크, 중복 집계 제외 |
| [11_Online_Stochastic_Exogenous_Planning](11_Online_Stochastic_Exogenous_Planning/README.md) | 확률적 행동 결과·온라인 탐색·외생 이벤트의 처리 방식 | 새 PDF 6개 + 기존 O04 링크 |

기초부터 공부하려면 T03(Temporal Planning 강의) → T01 4장(Automated Planning and Acting) → F01·F02 순서로 읽고 [기존 읽기 안내](READING_GUIDE.md)를 따른다. 현재 문제의 직접 비교는 Q02/Q04 → M03/M05 → U02/U07/Q01 → B01/B05 → Q08/Q09/Q10 순서를 권한다. 이는 이 프로젝트에서의 독서 제안이다.

## 서지와 수집 기록

[SOURCES.md](SOURCES.md)에 항목별 원문 출처·판본·메모가 있고, [catalog.csv](catalog.csv)와 [references.bib](references.bib)는 서지 내보내기다. 원문 경로는 이 폴더 기준이다. 수집 대상은 [_metadata/sources.json](_metadata/sources.json), 확보·실패 기록은 [_metadata/downloads.json](_metadata/downloads.json)에 있다. 이전 날짜의 수집·검증 JSON은 당시 기록으로 보존한다.

프로젝트 루트에서 실행한다.

```bash
python3 tools/download_literature.py --only Q07
python3 docs/literature/_tools/build_catalog.py
```

기존 파일은 기본 형식 확인 후 건너뛰며, 재수집에는 네트워크와 curl이 필요하다. 2026-10-18의 PDF 열기·page count·SHA-256 점검 결과는 [_metadata/targeted_review_validation_2026-10-18.json](_metadata/targeted_review_validation_2026-10-18.json)에 있다. 2026-10-20 추가한 U07/B05의 PDFKit 쪽 수·크기·SHA-256은 현재 다운로드 기록에 반영했다. PDF는 `.gitignore`에 따라 로컬에 두고 서지·문서·도구는 버전 관리한다.

U01은 proceedings 합본의 [PDF 76–81쪽](04_Temporal_Uncertainty/U01_2001_Morris_Dynamic_Control_Proceedings_Section.pdf#page=76)에 해당 논문이 있다. F01은 스캔본, T02는 2-up 배치다. T01은 개인 열람용이며 재배포 금지다. 다운로드 가능 여부와 재배포 권한은 별개다. 공개 원문 링크는 [SOURCES.md](SOURCES.md), 추가 교재·구현 링크는 [LINKS.md](LINKS.md)를 본다.
