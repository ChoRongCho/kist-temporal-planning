# Temporal Planning for Robotics

실제 시간, 동시 작업, 실행 중 관측과 불확실성, 멀티로봇 작업 할당·스케줄링을 다루는 연구 공간이다. 현재는 temporal planning의 기본 모델과 기존 연구를 공부하고, 가사·로봇 환경에 적용할 때의 가정과 한계를 비교하는 단계다.

## 읽기 자료

- [문헌 모음](docs/literature/README.md): 교재·강의·논문 45개 항목, 공개 PDF 44개.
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

## 로컬 공통 자료

```text
53_KIST_Research/
├── 00_ASSET/05_TemporalPlanning/   # 원문 PDF·수집 기록
├── 01_NUMERIC/                   # 기존 numeric 저장소
└── 02_TEMPORAL/                  # 이 저장소
    └── asset -> ../00_ASSET
```

`docs/literature/`는 초기 문헌 모음의 스냅샷이다. 원문 PDF는 공통 자료 폴더에 보관하고, Git에는 자체 문서와 서지 기록을 포함한다. 서지 JSON·CSV의 원문 경로는 `00_ASSET/05_TemporalPlanning/`을 기준으로 한다. GitHub에서 로컬 PDF 링크를 열 수 없을 때는 SOURCES의 공개 원문 URL을 사용한다.

Clone한 저장소에서 공통 자료를 연결하려면 다음 명령을 실행한다.

```bash
ln -s ../00_ASSET asset
```

공통 자료 폴더는 저장소와 같은 상위 디렉터리에 있어야 한다.
