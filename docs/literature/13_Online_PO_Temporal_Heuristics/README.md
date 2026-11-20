# 부분관측 온라인 시간계획·휴리스틱 논문 모음

작성: 2026-11-17. [통합 정리](REVIEW.md) · [PDF 폴더](papers/) · [서지·수집 URL](sources.json) · [다운로드 검증](downloads.json) · [BibTeX](references.bib) · [전체 문헌 안내](../README.md)

부분관측 온라인 시간계획을 우선 검토하고, durative·concurrent 지원이 다른 PO 온라인 symbolic planning과 휴리스틱 기반 연구까지 비교했다. 문서에는 기능 비교, 논문별 방법·한계, 휴리스틱의 적용 위치, 벤치마크 후보, tomato·butler에 적용할 설계 질문을 정리했다.

**핵심 출판물 13개 항목 중 PDF 11편 확보, 2편 미확보. 별도 2015 보충 원고 1편을 더해 실제 PDF는 총 12개다.** 출판물 수와 독립 알고리즘 수는 다르다. H01·H02는 HCP의 학회판·저널판이고, S01은 H08 계열의 선행 원고다.

## 먼저 읽을 자료

1. **H01 → H02:** PO 온라인에서 landmark로 다음 관측을 고르는 HCP.
2. **H03:** POMCP에 state·belief 기반 symbolic rollout 휴리스틱을 넣는 방법.
3. **H12 → H13:** Temporal landmark와 cost partitioning의 기반 및 보장 조건.
4. **H10:** 현재 TP-MCTS의 FO temporal search·PTRPG와 연결할 지점.
5. **H04·H07:** Relaxed belief plan과 실제 경과시간을 반영한 leaf 평가.

전체 비교는 [REVIEW.md §3](REVIEW.md#3-요구-기능-비교), 새 휴리스틱 설계 질문은 [§10](REVIEW.md#10-우리-문제에-연결할-설계-질문)을 본다.

## 논문과 실제 파일

| ID | 논문 | 출판연도·자료 | 로컬 PDF | 확보 판본·상태 |
|---|---|---|---|---|
| H01 | [Partially Observable Online Contingent Planning Using Landmark Heuristics](https://doi.org/10.1609/icaps.v24i1.13632) | 2014 · ICAPS | [PDF](papers/H01_2014_HCP_Landmark_Online_Contingent_Planning.pdf) | 학회판, 9쪽 |
| H02 | [Landmark-based heuristic online contingent planning](https://doi.org/10.1007/s10458-018-9389-9) | 2018 · Autonomous Agents and Multi-Agent Systems | [PDF](papers/H02_2018_HCP_Landmark_Based_Online_Contingent_Planning.pdf) | 저널판, 33쪽; H01과 같은 HCP 계열 |
| H03 | [Domain independent heuristics for online stochastic contingent planning](https://doi.org/10.1007/s10472-024-09947-5) | 2025 · Annals of Mathematics and Artificial Intelligence | [PDF](papers/H03_2025_Domain_Independent_Heuristics_Online_Stochastic_Contingent_Planning.pdf) | 저널판, 22쪽; 2024 온라인 공개·2025 권호. 2023 선행 원고와 중복 집계하지 않음 |
| H04 | [Heuristics for Partially Observable Stochastic Contingent Planning](https://doi.org/10.3233/FAIA240983) | 2024 · ECAI | [PDF](papers/H04_2024_Heuristics_Partially_Observable_Stochastic_Contingent_Planning.pdf) | arXiv v1 저자 원고, 14쪽; ECAI 2024 출판과 판본 구분 |
| H05 | [Temporal Planning with Incomplete Knowledge and Perceptual Information](https://doi.org/10.4204/EPTCS.362.6) | 2022 · AREA / EPTCS 362 | [PDF](papers/H05_2022_TraCE_Temporal_Planning_Incomplete_Knowledge_Perceptual_Information.pdf) | arXiv v1 / EPTCS 원고, 17쪽 |
| H06 | [Heuristic Search in Dual Space for Constrained Fixed-Horizon POMDPs with Durative Actions](https://doi.org/10.1609/aaai.v37i12.26743) | 2023 · AAAI | **미확보** | 공식 PDF가 봇 차단 HTML을 반환해 미확보 |
| H07 | [SPARROW: Survival-POMCP for Adaptive Robot Routing, Observation, and Waiting](https://arxiv.org/abs/2609.21008) | 2026 · arXiv preprint; peer review not established here | [PDF](papers/H07_2026_SPARROW_Survival_POMCP.pdf) | arXiv v1, 8쪽; 2026 사전공개 원고 |
| H08 | [Decentralized control of multi-robot partially observable Markov decision processes using belief space macro-actions](https://doi.org/10.1177/0278364917692864) | 2017 · The International Journal of Robotics Research | **미확보** | 출판사 HTTP 403; 저자 목록에도 다운로드 링크 없음 |
| H09 | [Online Replanning in Belief Space for Partially Observable Task and Motion Problems](https://doi.org/10.1109/ICRA40945.2020.9196681) | 2020 · ICRA | [PDF](papers/H09_2020_SS_Replan_Online_Belief_Space_Task_Motion.pdf) | arXiv v2 저자 원고, 8쪽 |
| H10 | [Online Planning in MDPs with Stochastic Durative Actions](https://doi.org/10.24963/ijcai.2025/941) | 2025 · IJCAI | [PDF](papers/H10_2025_TP_MCTS_Online_Planning_Stochastic_Durative_Actions.pdf) | IJCAI 2025 본문, 9쪽; 보충본과 구분 |
| H11 | [Replanning in Domains with Partial Information and Sensing Actions](https://doi.org/10.1613/jair.3711) | 2012 · Journal of Artificial Intelligence Research 45, 565–600 | [PDF](papers/H11_2012_SDR_Replanning_Partial_Information_Sensing_Actions.pdf) | JAIR 2012 원문, 36쪽; arXiv 업로드는 2014 |
| H12 | [Temporal Landmarks: What Must Happen, and When](https://groups.csail.mit.edu/mers/publication_uploads/Publications/2015/Karpas_Wang_Williams_Haslum_ICAPS_2015/TemporalLandmarks_ICAPS_2015.pdf) | 2015 · ICAPS | [PDF](papers/H12_2015_Temporal_Landmarks_What_Must_Happen_and_When.pdf) | 학회판, 9쪽 |
| H13 | [Cost-Optimal Planning with Landmarks](https://www.ijcai.org/Proceedings/09/Papers/288.pdf) | 2009 · IJCAI | [PDF](papers/H13_2009_Cost_Optimal_Planning_with_Landmarks.pdf) | 학회판, 6쪽 |
| S01 | [Decentralized Control of Partially Observable Markov Decision Processes using Belief Space Macro-actions](https://arxiv.org/abs/1502.06030) | 2015 · ICRA / arXiv author manuscript | [PDF](papers/S01_2015_Dec_POSMDP_Earlier_Four_Author_Manuscript.pdf) | 2015년 네 저자 선행 원고, 10쪽. H08의 2017 저널판이 아님 |

## 판본과 검토 범위

- **H03:** 저널 제목은 *Domain independent heuristics for online stochastic contingent planning*. 2023년 *Rollout Heuristics for Online Stochastic Contingent Planning*은 선행 원고이며, 이번에는 확보한 저널 PDF를 대표본으로 저장했다.
- **H04:** 확보 파일은 14쪽 arXiv 원고다. ECAI 출판사 PDF를 확보한 것으로 표시하지 않는다.
- **H07:** 2026년 arXiv 사전공개 원고다. 심사 완료된 학회·저널 논문이라고 확정하지 않는다.
- **H08 / S01:** 2017년 여섯 저자 IJRR 논문은 미확보다. 2015년 네 저자 원고는 별도 파일로만 제공한다.
- **H10:** 이번 파일은 IJCAI 본문 9쪽이다. 과거 문헌 폴더에 기록된 다른 길이의 PDF를 재사용한 것이 아니다. 공식 웹 서지의 `Tal Berman`과 본문 표기 `Tali Berman`에 차이가 있어, 이번 sources/BibTeX는 PDF의 `Tali`를 사용했다.
- **H11:** 출판연도는 2012년, arXiv 업로드연도는 2014년이다.

H06·H08의 공식 초록과 이전 검토 내용을 활용하되, 이번 체크아웃에서 해당 PDF를 확보하거나 전부 재검토했다고 주장하지 않는다. H06은 봇 차단 페이지가 PDF 대신 반환되었고, H08은 출판사 접근이 거절되었다. HTML 오류 응답은 `.pdf`로 저장하지 않았다. 기존 문헌 폴더의 과거 확보 기록과 이번 실제 파일 상태를 구분한다.

이번 파일들은 이 폴더에서 직접 열 수 있는 물리 PDF다. `%PDF` 서명, `pdfinfo` 파싱·쪽수, 첫 두 쪽 텍스트 추출 및 첫 페이지의 제목·저자를 확인했다. 바이트 수·SHA-256·출처 URL·실패 이력은 `downloads.json`에 있다. 문헌 내용의 검토는 실험 재현이나 알고리즘 성능 검증과 다르다.

## 파일 구조

```text
13_Online_PO_Temporal_Heuristics/
├── README.md       # 논문·PDF·판본 안내
├── REVIEW.md       # 한국어 통합 정리
├── sources.json    # 저자·연도·공식 출처·수집 URL
├── references.bib  # 이번 모음의 서지
├── downloads.json  # 다운로드 성공/실패·쪽수·SHA-256
└── papers/         # 검증된 PDF 12개
```

PDF는 프로젝트의 기존 `*.pdf` ignore 규칙에 따라 **로컬에 저장**된다. README·리뷰·서지·수집 기록은 버전 관리 대상이며, 이 체크아웃의 PDF가 Git pull만으로 다른 컴퓨터에 전달되는 것은 아니다. 기존 문헌 모음의 파일과 전역 카탈로그는 재작성하지 않았다.
