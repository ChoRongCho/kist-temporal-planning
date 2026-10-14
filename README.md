# Temporal Planning for Robotics

실제 시간, 동시 작업, 실행 중 관측과 불확실성, 멀티로봇 작업 할당·스케줄링을 다루는 연구 공간이다. 현재는 temporal planning의 기본 모델과 기존 연구를 공부하고, 가사·로봇 환경에 적용할 때의 가정과 한계를 비교하는 단계다.

## 읽기 자료

- [문헌 모음](docs/literature/README.md): 교재·강의·논문 45개 항목, 현재 로컬 PDF 43개.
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

## 로컬 PDF

이 체크아웃의 원문 PDF는 [`docs/literature/`](docs/literature/)에 분야별로 저장한다. 문헌 목록과 BibLaTeX의 PDF 링크도 이 위치를 가리킨다. PDF는 Git에서 제외한다.

**2026-10-13 재수집:** 45개 중 43개 PDF(약 101 MiB)를 저장하고 PDFKit으로 열림과 쪽 수를 확인했다. T07(Cushing 학위논문)은 서버 HTTP 530 오류, T08(*Algorithms for Decision Making*)은 TLS 연결 오류로 미확보다.

프로젝트 루트에서 재다운로드:

```bash
python3 tools/download_literature.py
```

Python 3, `curl`, 네트워크 접근이 필요하다. 기존 PDF는 기본 형식을 확인한 뒤 건너뛴다. 특정 항목만 재시도하려면 `--only T07 T08`을 사용한다.

실제 다운로드 결과·오류·SHA-256은 `docs/literature/_metadata/downloads.json`에 기록한다. 초기 수집 기록은 `_metadata/downloads_2026-10-12.json`에 보관하며, `catalog.csv`도 2026-10-12 기준이다. 현재 확보 여부는 `downloads.json`을 기준으로 한다. 서지 JSON·CSV의 원문 경로는 `docs/literature/` 기준이다. GitHub에서는 [SOURCES.md](docs/literature/SOURCES.md)의 공개 원문 URL을 사용한다.

초기 문헌 모음은 `53_KIST_Research/00_ASSET/05_TemporalPlanning/` 공통 자료에서 가져온 스냅샷이다. 이 체크아웃에서는 프로젝트 내부에 PDF를 보관하므로 같은 상위 폴더에 다른 저장소를 둘 필요가 없다.
