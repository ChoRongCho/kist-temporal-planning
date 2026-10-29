# Temporal Planning for Robotics

실제 시간, 동시 작업, 실행 중 관측과 불확실성, 멀티로봇 작업 할당·스케줄링을 다루는 연구 공간이다. 현재는 temporal planning의 기본 모델과 기존 연구를 공부하고, 가사·로봇 환경에 적용할 때의 가정과 한계를 비교하는 단계다.

[구현·실행 안내](code/README.md): `00_changmin`은 유지하고, 01–07은 공통 `code/data` 입력·지원 여부를 확인한다. 실행 가능한 변형과 미지원·미구현 상태를 분리한다. [공통 입력 검증 결과](code/COMMON_INPUT_STATUS.md).

## 읽기 자료

- [리뷰 읽기 안내](docs/review/01_읽기_안내.md): 번호순으로 정리한 한글 리뷰 문서와 그림·지도 안내.
- [Temporal Planning의 계보와 네 축](docs/review/03_시간_계획의_계보와_연구_지도.md): Action·Timeline·시간 네트워크의 연결부터 보기. [클릭형 지도](asset/review/html/temporal_research_map.html).
- [현재 문제 정의](docs/review/02_연구_문제와_환경_정의.md): 정해진 근무시간, 동적 업무·외생 이벤트, 확률적 실행시간과 관측.
- [직접 관련 문헌 비교](docs/literature/09_Bounded_Continual_Robot_Planning/REVIEW.md): 연구별 가정과 보장의 경계.
- [문헌 모음](docs/literature/README.md): 2026-10-26 기준 교재·강의·논문 75개 항목, 정식 PDF 72개.
- [읽는 순서](docs/literature/READING_GUIDE.md): 기초 → 온라인 실행 → 불확실성·부분 관측 → 멀티로봇.
- [출처·판본 목록](docs/literature/SOURCES.md): 제목, 저자, 연도와 원문 출처.
- [추가 교재·구현 링크](docs/literature/LINKS.md).
- [CSV](docs/literature/catalog.csv) · [BibLaTeX](docs/literature/references.bib).

처음에는 ICAPS 2020 Temporal Planning 강의(T03)와 *Automated Planning and Acting* 4장(T01)을 읽는다. 이후 STN, PDDL2.1, online execution을 공부하고, 부분 관측과 멀티로봇을 연결해 본다.

## 검토할 문제

1. 실제 시각, 지속 시간, deadline, 구간 조건, 동시성을 어떻게 표현할 것인가?
2. 실행 중 새로운 관측이 들어오면 plan·schedule·belief 중 무엇을 갱신할 것인가?
3. 동종·이종 로봇의 능력, 작업 분담, 도구·공간 자원을 어떻게 정의할 것인가?
4. 식재료의 상태처럼 관측 전에는 알 수 없는 정보를 어떻게 유지할 것인가?

가사 사례는 세탁 중 요리, 가열 중 감시, 정해진 하교 시각, 재료 부패 발견 후 작업 변경 등을 포함한다. 사람에게 묻는 질의는 현재 범위에서 제외하며, 로봇의 작업 중 지각·관측은 고려한다. 문제 정의와 관련 연구를 확인하면서 연구 범위를 구체화한다.

## 문헌 자료 보관

`docs/literature/`에 문헌 안내, 서지 기록, PDF 원본과 관리 도구를 함께 보관한다.
CSV·JSON과 BibLaTeX의 원문 경로는 이 폴더를 기준으로 한 상대경로다.
문서·서지·도구는 Git에서 관리하며, PDF는 `.gitignore`에 따라 로컬에 보관하고 별도로 백업한다.

**2026-10-20 추가:** U07(Mausam–Weld 2008)과 B05(Khonji–Khalifa 2023) 공식 PDF를 추가하여 현재 59개 항목·PDF 57개다. [부분 관측·시간·온라인 결정 연결](docs/review/05_부분_관측과_확률적_실행시간.md)을 함께 정리했다.

**2026-10-18 로컬 확인:** 57개 항목 중 PDF 55개를 확보했다. T08의 누락 파일을 복구했고, T07(Cushing 학위논문)과 Q07(goal anticipation 논문)은 미확보다. PDFKit 열기·쪽 수, 파일 형식·크기·SHA-256을 확인했다. T01의 과거 해시 불일치와 기존 비정식 파일의 중복 관계는 [점검 기록](docs/review/07_문헌_자료집_점검_기록.md)에 남겼다.

프로젝트 루트에서 실행한다.

```bash
# 재수집: Python 3, curl, 네트워크 필요
python3 tools/download_literature.py
# 특정 항목만 재시도
python3 tools/download_literature.py --only T07
# 현재 다운로드 기록으로 문서·CSV·BibLaTeX 재생성
python3 docs/literature/_tools/build_catalog.py
```

기존 PDF는 기본 형식을 확인한 뒤 건너뛴다. Poppler로 검증하는 별도 수집 도구는
`docs/literature/_tools/download.py`이며, `requests`, `pdfinfo`, `pdftotext`가 필요하다.

현재 파일의 확보 여부와 해시는 `docs/literature/_metadata/downloads.json`에서 확인한다.
초기 수집 기록은 `downloads_2026-10-12.json`, 다른 체크아웃의 2026-10-13 재수집 기록은
`downloads_2026-10-13.json`에 보존한다. 해당 체크아웃에서는 T08의 TLS 오류로 43개를 확보했으며,
당시 PDFKit 검사 결과는 `_metadata/pdf_validation.json`에 있다.
`catalog.csv`와 서지 문서는 현재 기록을 기준으로 재생성한다.
GitHub에서 로컬 PDF를 열 수 없을 때는 [SOURCES.md](docs/literature/SOURCES.md)의 원문 출처 URL을 사용한다. 현재 확인 결과는 `_metadata/targeted_review_validation_2026-10-18.json`에도 보관한다.
