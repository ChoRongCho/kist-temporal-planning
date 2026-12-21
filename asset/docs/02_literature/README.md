# Temporal Planning 문헌 자료집

논문을 찾을 때는 아래 주제별 목록에서 시작한다. PDF는 Git에서 제외되므로 각 폴더의 수집 기록과 이 컴퓨터에 저장된 원문 수가 다를 수 있다.

| 주제 | 자료 | 로컬 원문 폴더 |
|---|---|---|
| Potential Heuristics | [분류와 추천 읽기 순서](16_Potential_Heuristics/README.md) | [학회·저널](16_Potential_Heuristics/papers/) · [워크숍](16_Potential_Heuristics/workshops/) |
| 반복 행동과 가치 추정 | [관련 연구](15_Repetition_in_Symbolic_MDP_POMDP/REVIEW.md) · [추가 분석](15_Repetition_in_Symbolic_MDP_POMDP/REVIEW_20261210.md) | [PDF](15_Repetition_in_Symbolic_MDP_POMDP/papers/) |
| TP-MCTS와 Temporal Heuristics | [휴리스틱별 문헌](14_Temporal_Heuristic_Comparisons/README.md) | [PDF](14_Temporal_Heuristic_Comparisons/papers/) · [TP-MCTS](13_Online_PO_Temporal_Heuristics/papers/H10_2025_TP_MCTS_Online_Planning_Stochastic_Durative_Actions.pdf) |
| 부분관측 온라인 계획 | [휴리스틱 비교](13_Online_PO_Temporal_Heuristics/REVIEW.md) | [PDF](13_Online_PO_Temporal_Heuristics/papers/) |

## 연구 주제별 리뷰

- [부분관측 온라인 시간계획과 휴리스틱 — 2026-11-17](13_Online_PO_Temporal_Heuristics/README.md): HCP·POMCP symbolic rollout·TraCE·HILP·SPARROW·SS-Replan·TP-MCTS·SDR·temporal landmark·cost partitioning의 [통합 정리](13_Online_PO_Temporal_Heuristics/REVIEW.md). 핵심 출판물 13개 항목 중 PDF 11편과 별도 2015 보충 원고 1편을 확보했다. HILP·IJRR 2017은 이번 체크아웃에서 미확보이며, 과거 기록과 구분한다.
- [부분관측 temporal planning 여섯 편](12_Partially_Observable_Temporal_Planning/README.md): TraCE·durative POMDP(AIJ·AAAI 2023)·POSTNU·Dec-POSMDP·Garrett의 [통합 리뷰](12_Partially_Observable_Temporal_Planning/review.md). AIJ는 사용자 제공 24쪽 PDF로 확인했고 AAAI와 공통 HILP·이론 분석 차이를 기록했다. IJRR 2017은 원문 미확보다.
- [확률적 시간 계획과 부분 관측 논문 6편](10_Temporal_and_Belief_Planning/README.md): 요청한 논문 묶음과 [본문 기반 한글 리뷰](10_Temporal_and_Belief_Planning/REVIEW.md). PDF 5편 확보, Bertoli 2006은 원문 미확보로 초록 검토만 포함.
- [부분 관측과 stochastic duration 연결](../03_review/05_부분_관측과_확률적_실행시간.md): 확장 상태 MDP·제약 POMDP·online temporal search 비교.
- [Temporal Planning의 계보와 네 축](../03_review/03_시간_계획의_계보와_연구_지도.md): Action·Timeline·시간 네트워크를 연결하고 논문을 비교하는 입문 안내. [클릭형 지도](../../review/html/temporal_research_map.html).
- [문제 정의](../03_review/02_연구_문제와_환경_정의.md): 요양원·급식소의 근무시간, 동적 업무, stochastic duration, 관측과 무실패의 의미.
- [집중 문헌 리뷰](09_Bounded_Continual_Robot_Planning/REVIEW.md): 가까운 연구와 모델·보장의 경계, 첨부 글의 정정 사항.
- [관련 연구 한글 초안](../03_review/06_관련_연구_한글_정리.md): 연구 흐름을 엮은 Related Work 형식의 본문과 참고문헌.
- [Q01–Q12 PDF 목록](09_Bounded_Continual_Robot_Planning/README.md): 집중 항목 12개 중 PDF 11개 확보.
- [자료집 점검](../03_review/07_문헌_자료집_점검_기록.md): T08 복구, T01 해시 변경, TP-MCTS·TraCE 중복 관계.

## 자료 구성

00–12의 수량은 각 문서 작성 당시의 기록이다.

| 폴더 | 내용 | 수집 기록 및 원문 |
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
| [11_Online_Stochastic_Exogenous_Planning](11_Online_Stochastic_Exogenous_Planning/README.md) | 확률적 행동 결과·온라인 탐색·외생 이벤트, 최근 2022–2026 원문 검토 | PDF 12개 + 기존 O04 링크 |
| [12_Partially_Observable_Temporal_Planning](12_Partially_Observable_Temporal_Planning/README.md) | 부분관측·belief·시간·온라인 계획의 여섯 편 비교 | 요청 PDF 5편 확보 + 2015 보충, IJRR 2017 미확보; 기존 링크·AAAI 사본은 중복 집계 제외 |
| [13_Online_PO_Temporal_Heuristics](13_Online_PO_Temporal_Heuristics/README.md) | PO 온라인 시간·symbolic planning, landmark·belief rollout·시간 평가 | 핵심 11편 + 별도 2015 보충 1편; HILP·IJRR 2017 미확보. 기존 모음과의 논문 중복은 전체 누적 수에 더하지 않음 |
| [14_Temporal_Heuristic_Comparisons](14_Temporal_Heuristic_Comparisons/README.md) | Temporal heuristic 비교 | [원문](14_Temporal_Heuristic_Comparisons/papers/) |
| [15_Repetition_in_Symbolic_MDP_POMDP](15_Repetition_in_Symbolic_MDP_POMDP/REVIEW.md) | Symbolic MDP와 POMDP의 반복 행동 | [원문](15_Repetition_in_Symbolic_MDP_POMDP/papers/) |
| [16_Potential_Heuristics](16_Potential_Heuristics/README.md) | Potential heuristic과 관련 연구 | 학회·저널 40편과 별도 워크숍 3편 |
| [17_Online_Temporal_Planning](17_Online_Temporal_Planning/README.md) | 온라인 계획과 replanning·repair | [논문별 정리](17_Online_Temporal_Planning/PAPERS.md) · [수집 기록](17_Online_Temporal_Planning/DOWNLOADS.md) |
| [18_Learned_Skills](18_Learned_Skills/README.md) | 실행 데이터로 학습한 skill 모델 | [논문 11편](18_Learned_Skills/PAPERS.md) |

기초부터 공부하려면 T03(Temporal Planning 강의) → T01 4장(Automated Planning and Acting) → F01·F02 순서로 읽고 [기존 읽기 안내](READING_GUIDE.md)를 따른다. 현재 문제의 직접 비교는 Q02/Q04 → M03/M05 → U02/U07/Q01 → B01/B05 → Q08/Q09/Q10 순서를 권한다. 이는 이 프로젝트에서의 독서 제안이다.

## 서지와 수집 기록

[기본 서지](references.bib)에는 초기 자료집과 16번의 서지가 포함된다. 16번만 인용할 때는 [본 목록](16_Potential_Heuristics/references.bib)과 [추가 목록](16_Potential_Heuristics/supplement.bib)을 사용할 수 있다. [13번](13_Online_PO_Temporal_Heuristics/references.bib), [17번](17_Online_Temporal_Planning/references.bib), [18번](18_Learned_Skills/references.bib)은 폴더별로 서지를 관리한다.

[SOURCES.md](SOURCES.md)에 항목별 원문 출처·판본·메모가 있고, [catalog.csv](catalog.csv)는 초기 자료의 서지와 수집 기록을 담는다. 원문 경로는 이 폴더 기준이다. 수집 대상은 [_metadata/sources.json](_metadata/sources.json), 확보·실패 기록은 [_metadata/downloads.json](_metadata/downloads.json)에 있다. 이전 날짜의 수집·검증 JSON은 당시 기록으로 보존한다.

프로젝트 루트에서 실행한다.

```bash
python3 tools/download_literature.py --only Q07
python3 asset/docs/02_literature/_tools/build_catalog.py
```

기존 파일은 기본 형식 확인 후 건너뛰며, 재수집에는 네트워크와 curl이 필요하다. 2026-10-18의 PDF 열기·page count·SHA-256 점검 결과는 [_metadata/targeted_review_validation_2026-10-18.json](_metadata/targeted_review_validation_2026-10-18.json)에 있다. 2026-10-20 추가한 U07/B05의 PDFKit 쪽 수·크기·SHA-256은 현재 다운로드 기록에 반영했다. PDF는 `.gitignore`에 따라 로컬에 두고 서지·문서·도구는 버전 관리한다.

U01은 proceedings 합본의 [PDF 76–81쪽](https://www.ijcai.org/Proceedings/01/IJCAI-2001-e.pdf#page=76)에 해당 논문이 있다. F01은 스캔본, T02는 2-up 배치다. T01은 개인 열람용이며 재배포 금지다. 다운로드 가능 여부와 재배포 권한은 별개다. 공개 원문 링크는 [SOURCES.md](SOURCES.md), 추가 교재·구현 링크는 [LINKS.md](LINKS.md)를 본다.

## 2026년 10월 수집 이력

2026-10-26 기준 **75개 항목, 정식 PDF 72개, 미확보 3개(T07·Q07·B07)**. 교재·강의·학위논문·연구논문이 섞인 선별 모음이다. 전체 분야의 전수조사나 실험 재현을 완료한 목록은 아니다. 기존 별도 원고·중복 PDF는 정식 확보 수에 추가하지 않는다.

2026-10-26에는 RAE+UPOM의 저자 공개 원고(O04, arXiv v3, 68쪽)를 추가하고, IxTeT-EXEC(O01, 6쪽)의 기존 PDF를 재검증했다. [저자 설명의 페이지별 확인](../04_연구노트/20261026.md#8-온라인-task-planning-관련-원문-확인)은 연구노트에, 파일·해시·PDFKit 검증은 [_metadata/online_task_planning_validation_2026-10-26.json](_metadata/online_task_planning_validation_2026-10-26.json)에 기록했다.

같은 날 [확률적 행동 결과·온라인 탐색·외생 이벤트 모음](11_Online_Stochastic_Exogenous_Planning/README.md)에 PROST·OnPlan·관계형 모델 학습·ROSPlan·RAE 계열의 새 PDF 6편을 추가하고 기존 O04를 연결했다. [연구노트 §9](../04_연구노트/20261026.md#9-확률적-행동-결과온라인-탐색외생-이벤트-논문-모음)에 논문별 문제·입력·출력·방법·원문 근거를 정리했다. 같은 연구 계열과 재사용한 플래너를 구분한다.

이어 [연구노트 §10](../04_연구노트/20261026.md#10-최근-연구-보완-20222026)에 2022–2026 연구를 보완했다. AOS 2022·OMPAS 2023·RAE 실제 로봇 2025·ExoPredicator ICLR 2026의 PDF 4편에 더해, 사용자가 제공한 제조 시스템 2024·FLAP 2025의 출판사 PDF를 등록하고 본문 검토를 갱신했다. HOPS의 온라인 symbolic 재탐색과 외생 대응, FLAP의 서버 대표 상태 선택 전제를 구분한다. 함께 제공된 RAE 사본과 ExoPredicator 학회판은 중복 논문으로 세지 않는다.

이 모음의 [13편 통합 문헌 리뷰](11_Online_Stochastic_Exogenous_Planning/review.md)는 전체 비교와 논문별 상세 리뷰를 한 문서에 담았다. 문제·입력·출력·방법, 외생 이벤트 처리 위치, 실험의 검증 범위와 우리 문제와의 관계를 비교한다.
