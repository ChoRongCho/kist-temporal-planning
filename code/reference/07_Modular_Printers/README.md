# 07_Modular_Printers — 시간·자원 제약의 온라인 계획과 실행 중 재계획

논문 원문: [Modular_Printers.pdf](Modular_Printers.pdf) · [7편 통합 비교](../../../asset/docs/03_review/10_온라인_계획_baseline_7편_통합_리뷰.md#comparison) · [출처·검증 정보](metadata.json) · [전체 안내](../../README.md).

## 논문 정보

| 항목 | 내용 |
|---|---|
| 제목 | *On-line Planning and Scheduling: An Application to Controlling Modular Printers* |
| 저자 | Wheeler Ruml; Minh Binh Do; Rong Zhou; Markus P. J. Fromherz |
| 출판 | Journal of Artificial Intelligence Research, Vol. 40, pp. 415–468, **2011** |
| DOI | [10.1613/jair.3184](https://doi.org/10.1613/jair.3184) |
| 로컬 원문 | [Modular_Printers.pdf](Modular_Printers.pdf), **54쪽 저널 논문**. 첫 페이지에 저널·권·쪽수·2011년이 표시됨 |
| 다운로드 출처 | [arXiv:1401.3875 PDF](https://arxiv.org/pdf/1401.3875) |

arXiv 등록은 2014년이지만 논문 출판은 2011년이다. 같은 제목의 2008년 학회 단축본과도 구분한다. `Modular_Printers`는 이 폴더의 문헌 식별명이다.

## 풀려는 문제

여러 인쇄 작업이 장비를 공유하며 실행되는 동안 새 작업이 계속 도착한다. 시간·자원 제약을 만족할 행동과 schedule을 충분히 빨리 생성하고, 장비 고장·종이 걸림이 발생하면 이미 움직이는 작업의 계획을 다시 구성해야 한다.

**입력:** Symbolic precondition·deterministic effect·duration·자원 점유를 가진 장비 행동 모델, 도착한 인쇄 목표, 기존 계획의 시간·자원 약속, 실행 관측과 고장 상태.

**출력:** 새 목표를 달성할 행동열·시간 배치와 실행 중 작업의 수정된 계획.

## 방법론

- Heuristic state-space planning과 partial-order scheduling을 결합한다.
- 시간 제약으로 기존 작업의 유연성을 유지하며 새 작업을 계획한다.
- 실행 중 고장에서는 재계획에 걸릴 시간을 고려해 미래 초기 상태를 예측한다.
- 움직이는 종이들을 새 목표로 재계획하고, 보존할 수 있는 작업을 다시 연결한다.

관련 원문: [온라인 환경, PDF 5–7쪽 시작](Modular_Printers.pdf#page=5) · [행동·자원 표현, PDF 14–15쪽 시작](Modular_Printers.pdf#page=14) · [In-flight replanning, PDF 37–40쪽 시작](Modular_Printers.pdf#page=37).

## 우리 문제와의 비교 범위

실행 중에도 새 symbolic 목표가 도착하고, 탐색 속도가 실제 실행 성능에 영향을 주는 temporal online planning의 직접 비교 후보다. 정상 행동 효과는 결정적이다. 일반적인 확률적 결과의 정책 평가와 조건부 cleanup·전체 duration 재시작은 별도 모델링이 필요하다. 실행 중 종이의 경로 변경을 임의 primitive action의 중단·재시작과 동일시하지 않는다.

## 원본 코드와 현재 상태

이번 확인에서는 원본 공개 구현 저장소를 특정하지 못했다. 공개 코드가 없다고 단정하는 뜻은 아니다.

**구현 보류 (2026-10-27): 해당 논문의 원본 GitHub 구현 저장소를 확인하지 못했다. “GitHub 구현이 없으면 보류”라는 사용자 요청에 따라 재구현하지 않는다.**

현재는 **알고리즘 구현 보류** 상태다. 2026-10-28에 `main.py`를 추가해 다른 baseline과 같은 PDDL/config를 읽고 SHA-256과 `unimplemented` 상태를 반환하게 했다. 탐색 알고리즘이나 실행 가능한 planner를 추가한 것은 아니며, 성능 평가의 실행 방법 수에 포함하지 않는다. 재구현 시 원문의 시간 추론·탐색·실행 중 상태 예측과 우리 확장을 구분해야 한다.


## 원문 재확인과 공통 입력

PDF 18–25쪽은 regression search·시간 제약과 자원 순서 결정·planning graph heuristic을, 37–40쪽은 미래 실행 상태 예측과 여러 진행 중 sheet를 위한 Chained Best-First Search를 설명한다. 범용 forward search나 단순 재시도 정책을 이 논문의 구현으로 대체할 수 없다. 원문 50쪽도 자체 모델을 temporal STRIPS와 temporal PDDL 사이의 표현으로 설명한다.

```bash
python3 code/reference/07_Modular_Printers/main.py --instance paper/03_hosting_1 --check-input
```

결과는 `status: unimplemented`, `success: null`, exit 3이다. 이전의 “GitHub 구현이 없으면 보류” 요청을 유지했다. [검증 보고서](../reports/COMMON_INPUT_STATUS.md)에 다른 방법과 함께 기록한다.
