# Temporal Planning 읽기 자료

2026-10-14 로컬 확인 기준, **교재·강의·학위논문·연구논문 45개 항목을 정리했고 44개 PDF를 저장했다.** 기초부터 온라인 실행, 시간 불확실성, 부분 관측, 멀티로봇까지 공부하기 위한 선별 모음이다. 분야 전체의 전수조사나 각 방법의 성능 검증을 완료한 목록은 아니다.

| 폴더 | 내용 | 확보 PDF |
|---|---|---:|
| [00_Textbooks_and_Tutorials](00_Textbooks_and_Tutorials/README.md) | 공개 교재 3권, 강의 3개, 학위논문 1개 | 7 |
| [01_Foundations_and_Formalisms](01_Foundations_and_Formalisms/README.md) | STN, PDDL2.1, PDDL+, required concurrency | 4 |
| [02_Temporal_Planners](02_Temporal_Planners/README.md) | SAPA, POPF, COLIN, OPTIC, FAPE, TFD, LPG | 7 |
| [03_Online_Planning_and_Execution](03_Online_Planning_and_Execution/README.md) | 계획·실행 교차, continual planning, 플랫폼 시간 제약 | 3 |
| [04_Temporal_Uncertainty](04_Temporal_Uncertainty/README.md) | STNU, CSTNU, controllability, dispatchability, 자원 | 6 |
| [05_Partial_Observability](05_Partial_Observability/README.md) | POMDP, TraCE, Dec-POSMDP, 관측 불가능한 시간 사건 | 4 |
| [06_Multi_Robot_Allocation_and_Scheduling](06_Multi_Robot_Allocation_and_Scheduling/README.md) | 시간 제약 할당, 확률적 실행, 이종 로봇 능력·coalition | 9 |
| [07_Household_and_Robot_Applications](07_Household_and_Robot_Applications/README.md) | 온라인 요리 스케줄링, 가정 내 멀티로봇 탐색 | 2 |
| [08_Recent_Temporal_Numeric_Work](08_Recent_Temporal_Numeric_Work/README.md) | 2024·2026 temporal-numeric pattern planning | 2 |

## 여기서 시작

1. **[T03 · ICAPS 2020 Temporal Planning 강의](00_Textbooks_and_Tutorials/T03_2020_BitMonnot_Micheli_Temporal_Planning.pdf)** — 전체 지도.
2. **[T01 · Automated Planning and Acting](00_Textbooks_and_Tutorials/T01_2016_Ghallab_Automated_Planning_and_Acting.pdf)** — 4장 *Deliberation with Temporal Models*를 주교재로 읽기.
3. **[F01 · Temporal Constraint Networks](01_Foundations_and_Formalisms/F01_1991_Dechter_Temporal_Constraint_Networks.pdf)** + **[F02 · PDDL2.1](01_Foundations_and_Formalisms/F02_2003_Fox_Long_PDDL2_1.pdf)** — 시간 제약과 행동 모델을 각각 이해하기.
4. 이후 **[읽기 안내](READING_GUIDE.md)**에서 온라인 실행 / 불확실성·belief / 멀티로봇 경로를 선택.

## 목록과 관리

- [SOURCES.md](SOURCES.md): 전 항목의 제목, 저자, 연도, 읽을 이유, 출처, PDF 링크와 판본 주의사항.
- [READING_GUIDE.md](READING_GUIDE.md): 읽는 순서, formulation 비교, 가사 사례에 연결할 질문.
- [LINKS.md](LINKS.md): 추가 교재·강의와 구현·벤치마크의 공식 링크.
- [catalog.csv](catalog.csv): 정렬·필터용 목록. [references.bib](references.bib): UTF-8 BibLaTeX용 기본 서지.
- [_metadata/sources.json](_metadata/sources.json): 수집 대상과 출처. [_metadata/downloads.json](_metadata/downloads.json): 실제 다운로드 URL, 파일 크기, PDF쪽 수, SHA-256, 실패 기록.

**미확보 1개:** T07, William Cushing의 2012년 학위논문. 공개 서버의 접속 실패로 링크만 남겼다. 같은 제목의 2007년 IJCAI 논문 F04는 저장했다.

**판본 특이사항:** U01은 학회에서 제공하는 Planning 절 합본 원본이다. 해당 Morris 논문은 [PDF 76–81쪽](04_Temporal_Uncertainty/U01_2001_Morris_Dynamic_Control_Proceedings_Section.pdf#page=76)에 있다. F01은 스캔 PDF여서 텍스트 검색이 되지 않는다. T02는 인쇄용 2-up 배치다. arXiv 업로드 연도와 출판 연도는 같지 않을 수 있다.

문헌 안내, 서지 기록, PDF 원본과 관리 도구를 이 `docs/literature/` 폴더에 함께 보관한다. PDF는 `.gitignore`에 따라 로컬 자료로 유지한다. 특히 T01은 저자가 개인 열람만 허용하고 재배포를 금지한 공개 원고다. 출처 사이트의 다운로드 허용이 재배포 허용을 뜻하지 않는다.

프로젝트 루트에서 재수집은 `python3 tools/download_literature.py`, 목록 재생성은 `python3 docs/literature/_tools/build_catalog.py`로 실행한다. 재수집에는 Python 3, `curl`, 네트워크가 필요하며, 특정 항목은 `--only T07`로 재시도할 수 있다. 기본 형식을 확인한 기존 PDF는 다시 다운로드하지 않는다. Poppler로 검증하는 별도 수집 도구는 `_tools/download.py`이며 `requests`, `pdfinfo`, `pdftotext`가 필요하다.

문서, 서지 기록과 관리 도구는 temporal 저장소에서 버전 관리한다. 위 명령은 `02_TEMPORAL/`에서 실행한다. 현재 파일 기록은 `_metadata/downloads.json`, 초기 수집 기록은 `_metadata/downloads_2026-10-12.json`, 다른 체크아웃의 2026-10-13 재수집 기록은 `_metadata/downloads_2026-10-13.json`에 보관한다. 당시에는 T08의 TLS 오류로 43개를 확보했으며, 현재는 공통 자료에서 복구한 T08을 포함해 44개를 보관한다. `catalog.csv`는 현재 기록을 기준으로 재생성한다.
