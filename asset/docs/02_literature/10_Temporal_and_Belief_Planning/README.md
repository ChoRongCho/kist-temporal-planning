# 확률적 시간 계획과 부분 관측 논문 모음

요청한 논문 6편을 함께 읽는 묶음이다. **PDF 5편을 확보했고, Bertoli 등 2006은 원문 미확보 상태다.** [한글 리뷰](REVIEW.md)에서 모델, 탐색과 실행 방식, 보장 및 벤치마크 적용을 비교한다. 확인일은 2026-10-20이다.

TP-MCTS는 [논문 전체 한글 번역본](04_2025_Berman_TP_MCTS_한글번역.md)도 제공한다. 수식과 기호를 유지하고 알고리즘, 실험 표, 각주를 함께 수록했다.

## 논문과 원문

| 번호 | 자료집 ID | 논문 | 저장 상태 |
|---|---|---|---|
| 01 | U07 | [Mausam와 Weld 2008](01_2008_Mausam_Weld_Stochastic_Durative.pdf) — Planning with Durative Actions in Stochastic Domains | JAIR 공식 PDF, 50쪽 |
| 02 | B06 | [He 등 2010 PUMA](02_2010_He_PUMA.pdf) — Planning Under Uncertainty with Macro-Actions | AAAI 공식 PDF, 7쪽 |
| 03 | B05 | [Khonji와 Khalifa 2023](03_2023_Khonji_Durative_POMDP.pdf) — Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions | AAAI 공식 PDF, 10쪽 |
| 04 | Q01 | [Berman 등 2025 TP-MCTS](04_2025_Berman_TP_MCTS.pdf) — Online Planning in MDPs with Stochastic Durative Actions | IJCAI 공식 PDF, 9쪽 |
| 05 | B07 | [Bertoli 등 2006](https://doi.org/10.1016/j.artint.2006.01.004) — Strong planning under partial observability | PDF 미확보, 서지·출판사 초록 기반 검토 |
| 06 | B08 | [Garrett 등 2020](06_2020_Garrett_Belief_Replanning.pdf) — Online Replanning in Belief Space for Partially Observable Task and Motion Problems | MIT 공개 원고, arXiv v2, 8쪽 |

Bertoli 논문의 출판사 PDF는 HTTP 403을 반환했고, FBK 저장소도 접근을 거부했다. [Trento 기관 서지](https://iris.unitn.it/handle/11572/258694)는 첨부 파일이 없다고 표시한다. 같은 해의 *Towards Strong Cyclic Planning under Partial Observability*는 다른 논문이므로 대체하지 않았다. 본문과 실험을 읽었다고 표시하지 않는다.

## 읽는 순서

먼저 **U07과 Q01**을 비교해 확률적 duration과 확률적 effects, 그리고 행동을 시작할 수 있는 시점을 구분한다. 이어 **B06과 B08**에서 행동열을 탐색하면서도 관측에 따라 온라인으로 다시 결정하는 두 방식을 읽는다. **B05**는 duration과 누적 비용·위험을 관측별 정책에 연결하는 관점에서 읽는다. **B07**은 확률 최적화와 모든 가능한 실행에 대한 strong 보장의 차이를 확인할 항목으로 남긴다.

## 파일과 수집 기록

이 폴더의 PDF는 기존 주제별 보관본을 가리키는 상대 심볼릭 링크다. U07·B05·Q01은 기존 PDF를 재검증했고, B06·B08은 새로 내려받았다. 복제본을 정식 논문 수에 더하지 않는다. 이 폴더만 다른 위치로 복사할 때에는 링크 대상 파일도 함께 가져가야 한다.

- [원문 확인과 실패 기록](../_metadata/temporal_belief_review_2026-10-20.json): PDF 쪽수, 크기, SHA-256, B07의 접근 결과.
- [전체 서지](../SOURCES.md) · [CSV](../catalog.csv) · [BibLaTeX](../references.bib).
- 재다운로드: 프로젝트 루트에서 `python3 tools/download_literature.py --only U07 B05 Q01 B06 B07 B08`.

Garrett 원고는 MIT 게시 MD5와 일치하며, 본문에 arXiv v2와 2020-03-23이 표시된다. ICRA 최종본의 인쇄 페이지 수와 공개 원고의 PDF 쪽수는 구분한다. TP-MCTS의 첫 저자는 학회 서지에서 Tal, PDF 표지에서 Tali로 표기된다.
