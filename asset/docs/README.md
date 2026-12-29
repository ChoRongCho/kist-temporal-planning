# Temporal Planning 연구 문서

| 찾는 자료 | 바로가기 |
|---|---|
| 논문 원문과 서지 | [주제별 문헌 목록](02_literature/README.md) · [BibTeX](02_literature/references.bib) |
| 실험 조건과 결과 | [날짜별 연구노트 및 실험 보고서](04_연구노트/README.md) |
| 연구 배경과 문제 정의 | [한글 리뷰 읽기 순서](03_review/01_읽기_안내.md) · [초기 연구 주제](04_연구노트/연구주제.md) |
| 실행 환경과 도메인 | [프로젝트 구조](01_guideline/PROJECT_LAYOUT.md) · [Docker](01_guideline/DOCKER_RECIPE.md) · [실행 명령](../../README.md) |

## 연구 주제별로 찾기

| 질문 | 관련 문헌 | 프로젝트 기록 |
|---|---|---|
| TP-MCTS에서 action을 어떻게 평가하는가? | [TP-MCTS 한글 번역](02_literature/10_Temporal_and_Belief_Planning/04_2025_Berman_TP_MCTS_한글번역.md) · [Temporal heuristics](02_literature/14_Temporal_Heuristic_Comparisons/README.md) | [Leaf 평가와 action 선택](04_연구노트/20261210_TP-MCTS_decision_분석보고서.md) |
| 왜 같은 작업 상태로 되돌아가는가? | [반복 행동의 원인과 기존 방법](02_literature/15_Repetition_in_Symbolic_MDP_POMDP/REVIEW_20261210.md) | [반복 행동과 deadline](04_연구노트/20261210.md) |
| 상태의 어떤 특성을 평가해야 하는가? | [Potential Heuristics 40편 리뷰](03_review/11_Potential_Heuristics_40편_리뷰.md) · [원문과 서지](02_literature/16_Potential_Heuristics/README.md) · [PDF 40편](02_literature/16_Potential_Heuristics/papers/) | [Feature 선택과 LP로 weight 구하기](03_review/12_Potential_Heuristic과_선형계획법.md) · [남은 시간과 재시도 기회](04_연구노트/20261221.md) · [전체 목표 달성 실험](04_연구노트/20261217.md) |
| 관측에 따라 다음 행동을 어떻게 바꾸는가? | [부분관측과 온라인 계획](02_literature/13_Online_PO_Temporal_Heuristics/REVIEW.md) | [POMCP와 belief 갱신](04_연구노트/20261119.md) |

## 도메인별 가이드

- [Tomato POMDP 실행](01_guideline/TOMATO_PO_EXECUTION.md)
- [양팔 동시 실행 MDP](01_guideline/STOCHASTIC_FO_DUAL_ARM.md) · [양팔 동시 실행 POMDP](01_guideline/PARTIALLY_OBSERVED_DUAL_ARM.md)
- [외생 이벤트와 LTL](01_guideline/LTL_EXOGENOUS_EVENTS.md)

## 연구 배경

[초기 연구 구상](03_review/08_초기_연구_구상_기록.md) · [외생 이벤트가 있는 온라인 계획](02_literature/17_Online_Temporal_Planning/PROBLEM_SETTING.md) · [학습한 skill과 시간 계획](02_literature/18_Learned_Skills/README.md)

[시간 계획 연구 지도](../review/html/temporal_research_map.html) · [로봇 업무별 연구 질문](../review/html/temporal_operational_questions.html)
