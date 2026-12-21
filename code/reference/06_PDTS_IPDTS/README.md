# 06_PDTS_IPDTS — 전역 임무와 임시 요청을 함께 다루는 reactive planning

논문 원문: [PDTS_IPDTS.pdf](PDTS_IPDTS.pdf) · [7편 통합 비교](../../../asset/docs/03_review/10_온라인_계획_baseline_7편_통합_리뷰.md#comparison) · [출처·검증 정보](metadata.json) · [전체 안내](../../README.md).

## 논문 정보

| 항목 | 내용 |
|---|---|
| 제목 | *Real-time reactive task allocation and planning of large heterogeneous multi-robot systems with temporal logic specifications* |
| 저자 | Ziyang Chen; Zhen Kan |
| 출판 | The International Journal of Robotics Research, **2025** |
| 로컬 원문 | [PDTS_IPDTS.pdf](PDTS_IPDTS.pdf), **25쪽 OnlineFirst 판본**. 첫 페이지는 2024, Vol. 0(0), pp. 1–25로 표시 |
| 다운로드 출처 | [저자 연구실 PDF](https://ustc-icr.github.io/Papers/Journals/%5B0%5D_IJRR.pdf) |

DOI: [10.1177/02783649241278372](https://doi.org/10.1177/02783649241278372).

OnlineFirst 공개 연도 2024와 최종 권·호 출판연도 2025를 구분한다. 이 문서의 페이지 링크는 로컬 PDF 기준이다.

## 풀려는 문제

이질적 능력을 가진 다수 로봇이 전역 임무를 수행하면서, 환경·작업 요구 변화, 로봇 고장, 갑작스러운 국소 임시 요청에도 빠르게 대응하도록 작업 배정과 수행 계획을 생성한다.

**입력:** 로봇 유형·현재 상태, 관심 영역과 task별 능력·인원 요구, 전역 LTL 명세, 실행 중 관측한 변경과 국소 co-safe LTL 요청.

**출력:** 전역 임무와 임시 요청을 만족하도록 구성한 로봇 배정·수행 계획.

## 방법론

- Planning Decision Tree(PDT)에 작업 진행과 배정 정보를 저장한다.
- PDTS가 전역 계획을 생성하고 변경 후 재탐색에도 사용된다.
- IPDTS가 전역 임무와 임시 요청의 관계를 다루는 탐색을 지원한다.
- 모든 로봇의 거대한 product automaton 대신 task progression 구조를 활용한다.

관련 원문: [문제 정의, PDF 4–6쪽 시작](PDTS_IPDTS.pdf#page=4) · [PDTS의 근시안적 선택 논의, PDF 15쪽](PDTS_IPDTS.pdf#page=15) · [Reactive 실험, PDF 19–20쪽 시작](PDTS_IPDTS.pdf#page=19).

## 우리 문제와의 비교 범위

기존 임무와 갑작스러운 요청을 함께 만족시키려는 문제 구성이 가깝다. 다만 LTL의 순서·반복 요구와 수치적인 deadline·durative start/overall/end 조건은 구분해야 한다. 일반적인 확률적 action outcome과 cleanup·처음부터 재시작을 통합했다고 확인한 것은 아니다. 완전성·실행 가능성 논의도 원문 모델의 가정 아래 해석한다.

## 공통 temporal 입력 연결（2026-10-28）

기본 진입점은 `code/data`의 공통 PDDL/config를 받는다. 아래 전용 ATS·자동자 JSON은 `--native`로 선택한다.

```bash
python3 code/reference/06_PDTS_IPDTS/main.py --instance paper/03_hosting_1
python3 code/reference/06_PDTS_IPDTS/main.py --instance paper/03_hosting_1 --check-input
```

[temporal_adapter.py](pdts_ipdts/temporal_adapter.py)는 결정론적 입력의 **사실·현재 시각·진행 중 행동·현재 목표**를 명시적인 상태 그래프로 만들고 NBA로 옮긴다. 목표 달성 상태에 종료용 수용 self-loop를 붙인 뒤 기존 `pdts`를 호출한다. 선택된 전이는 원 temporal model에서 다시 실행해 목표와 makespan을 검사한다. Native 탐색의 시간 계산을 유지하기 위해 시각마다 가상 clock robot을 사용한다. 실제 로봇의 배정·동작을 새로 가정한다는 뜻은 아니다.

상태 그래프에는 start/overall/end 조건, 동시 실행, deadline, resource, 조건부 cleanup·재시작이 반영된다. 미래 외생 이벤트 목록은 컴파일하지 않는다. 실행 중 관측과 예측이 달라지면 현재 상태에서 PDTS를 다시 호출한다. 이 경로는 **IPDTS의 local NFA 알고리즘을 사용하지 않는다.** 확률적 행동 효과는 `unsupported`로 보고한다.

이 연결은 **논문에 없는 temporal 상태 그래프 컴파일을 추가한 변형**이다. 원문 PDF 7–9쪽은 전체 시스템 상태 공간을 열거하지 않는 compact ATS 탐색을 핵심으로 삼으므로, 이 변형의 비용과 성능을 원 논문 수치와 동일시하지 않는다. 상태 열거는 지수적으로 커질 수 있다. 컴파일과 PDTS 모두 결정당 wall time에 포함하며, 상태·깊이·시간 제한으로 그래프가 잘리면 `compilation_complete: false`와 이유를 trace에 저장한다. 잘린 그래프에서 witness를 못 찾은 것은 원 문제의 불가능성 증명이 아니다.

기존 25개 입력 중 7개는 결정론적이어서 이 변환 대상으로 판정했고, 18개는 확률 효과로 지원하지 않는다. 이 수치는 지원 범위 검사이며 7개 모두를 풀었다는 뜻은 아니다. [공통 연결 결과](../reports/COMMON_INPUT_STATUS.md)를 참고한다.

## Native Python 구현과 실행

**논문 기반 Python 재구현**이다. 저자 GitHub 구현은 확인하지 못했으며, MATLAB 원본을 실행하거나 번역한 것으로 표기하지 않는다. Python 3.9 이상과 표준 라이브러리만 사용한다. MATLAB·Docker·외부 solver가 필요하지 않다.

```bash
python3 code/reference/06_PDTS_IPDTS/main.py --native
python3 code/reference/06_PDTS_IPDTS/main.py --native \
  --instance baselines/pdts_ipdts/coupled_request.json \
  --output results/pdts_ipdts_coupled.json
python3 -m unittest discover -s code/reference/06_PDTS_IPDTS/tests -v
```

`--native`의 기본 입력은 [공통 data의 nominal.json](../../data/baselines/pdts_ipdts/nominal.json)이다. `--instance`는 `code/data` 기준이고, `--scenario /path/to/input.json`으로 파일을 직접 지정할 수 있다. 입력·결과 경로는 현재 작업 디렉터리에 의존하지 않는다. `--check-input`은 입력 검증만 한다.

[입력 형식과 예제](../../data/baselines/pdts_ipdts/README.md) · [검증 결과](verification.json) · [실행 진입점](main.py).

## 원문 알고리즘과 코드의 대응

| 원문 구성 | 구현 | 동작 |
|---|---|---|
| PDT, Def. 3 | [model.py](pdts_ipdts/model.py), [search.py](pdts_ipdts/search.py)의 Node | 자동자 상태·선택한 작업·배정·로봇별 예상 위치와 완료 시각·부모·진행 단계를 저장 |
| PDTS, Alg. 1–2 | `pdts` | 자동자 전이와 ATS 작업을 전개하고 prefix·transition·suffix 수용 순환을 찾음 |
| Request_Response, Alg. 3 | `request_response` | 유형별로 예상 도착 시각이 빠른 로봇을 요구 수만큼 고르고, 선택한 로봇들의 완료 시각을 동기화 |
| Bound, Alg. 4, Def. 4 | `Tree.add`, `advance_phase`, 방문 상태 집합 | 같은 자동자 상태·단계에서 비용이 큰 분기와 단계 내 반복을 제한. suffix 시작 상태에 돌아오면 종료 |
| Get_Plan, §5.2.4 | 부모 추적, Plan, `verify_plan` | prefix·transition·비어 있지 않은 suffix를 복원하고, suffix가 닫힌 수용 순환인지 검사 |
| IPDTS, Alg. 6 | `ipdts` | 먼저 local NFA를 전개. 전역 자동자와 충돌할 때만 global-only 작업을 후보에 추가. local 완료 뒤 PDTS로 전역 임무를 연결 |
| 고장·환경·요구 변경, Remark 1 | [simulation.py](pdts_ipdts/simulation.py) | 관측한 현재 위치·현재 전역 자동자 상태로 root를 만들고, prefix가 끝났다면 transition 단계로 돌아가 재계획 |

관련 원문: [PDT·PDTS, PDF 7–10쪽](PDTS_IPDTS.pdf#page=7), [IPDTS, PDF 11–12쪽](PDTS_IPDTS.pdf#page=11), [관측과 재계획·예상 시각의 의미, PDF 13쪽](PDTS_IPDTS.pdf#page=13), [근시안적 배정의 한계, PDF 15쪽](PDTS_IPDTS.pdf#page=15).

검색 노드는 예상 최대 완료 시각의 비용 순으로 꺼내며, 같은 비용은 먼저 생성한 분기를 유지한다. 원문 pseudocode의 전체 tree 순회와 동일한 방문 순서나 저자 MATLAB 결과의 수치 재현을 보장하지 않는다. 배정은 현재 작업에 대한 greedy 선택이므로 전역 최적이라고 주장하지 않는다.

## 입력과 구현 범위

`pdts-ipdts-1`은 로봇 유형·위치·속도, ATS 작업의 위치와 유형별 요구 인원, 명시적인 global Büchi 자동자와 local NFA를 받는다. 자동자의 각 전이는 하나의 ATS 명제에 대해 정의한다. NBA의 여러 초기 상태와 비결정적 전이도 탐색한다. 실행 예제의 local NFA는 초기 상태가 하나다.

**범용 LTL 문자열→자동자 변환은 아직 포함하지 않았다.** 자동자를 생성하는 계층과 PDTS/IPDTS 탐색을 구분하며, 입력한 자동자가 별도로 제시한 LTL 문자열과 동치인지까지 증명하지 않는다. 원문도 LTL→자동자 변환과 저수준 경로 계획에는 기존 기법을 사용한다.

예상 시각은 직선 거리/속도로 계산한 탐색용 값이다. 실행 예제는 현재 위치에서 작업 목표까지 직선 이동한 뒤 다음 추상 작업을 디스패치한다. 따라서 탐색 비용과 실제 예제의 경과시간은 다를 수 있다. 장애물 회피·충돌 회피·실제 로봇 제어는 포함하지 않는다.

외생 이벤트는 실행 계층에만 저장하고, 도착한 변경과 현재 상태만 탐색기에 전달한다. 예제의 이벤트는 **작업 완료 경계 `after_steps`**에서 발생한다. 동시에 진행하는 local 요청은 하나이며, 임의 행동 실행 중 중단·cleanup·전체 재시작·확률적 primitive 효과·수치 deadline을 구현한 것은 아니다. 위 문단은 native 모드의 범위다. 공통 PDDL 비교에는 별도의 상태 그래프 변환을 사용한다.

## 예산과 성공 판정

`--search-time`은 한 계획 호출의 soft wall-clock 예산이고, `--max-nodes`는 생성 후보 수의 상한이다. IPDTS와 뒤따르는 PDTS는 같은 예산을 공유한다. 예산 안에 witness를 못 찾으면 `search_limit`, 탐색을 끝내고도 못 찾으면 `no_plan`으로 구분한다. witness를 찾고 예산이 끝났다면 수용 순환은 검사하되 탐색 완료로 표기하지 않는다.

정적 계획의 성공은 prefix·transition 뒤에 반복 가능한 수용 suffix와 유형별 작업 배정이 존재한다는 뜻이다. 실행 예제의 성공은 유한한 실행 구간에서 관측한 local 요청을 모두 완료했고, 마지막 현재 상태에서도 전역 수용 순환이 남아 있음을 뜻한다. 무한 실행 자체나 미래 외생 이벤트 전체에 대한 성공 보장은 아니다.

## 실제 검증

**Python 테스트 28개 통과.** 유형별 도착 시각 배정, 협력 조건, 수용 순환, 충돌 시 global 작업 삽입, 원래 임무 복귀, 고장 로봇 제외, 요구 변경, 제한 예산, 미래 이벤트 비공개, 실제 CLI 실행을 검사했다.

| 예제 | 실제 Python 실행 결과 |
|---|---|
| 정상 계획 | 성공: `ap1 → ap2 → ap3`의 prefix·transition·suffix 생성 |
| 전역 순서와 겹치는 임시 요청 | 성공: 필요한 global-only 작업을 끼워 넣어 요청 완료 후 전역 임무 유지 |
| 로봇 고장 | 성공: 실패한 `r1`을 이후 배정에서 제외 |
| 요구 인원 변경 | 성공: `ap2`에 유형 A 2대·B 1대 배정 |
| 필수 구역 차단 | 예상대로 `no_plan`. 실패를 성공으로 처리하지 않음 |

이 예제들은 직접 만든 기능 검증용 입력이다. 논문의 MATLAB benchmark·실제 로봇 실험·다른 baseline과의 성능 비교를 재현한 결과는 아니다.
