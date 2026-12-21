# Potential Heuristics

[40편 한글 리뷰와 논문별 근거 쪽수](../../03_review/11_Potential_Heuristics_40편_리뷰.md) · [12월 21일 연구노트](../../04_연구노트/20261221.md)

2026년 12월 21일 기준으로 AI planning 문헌을 선별했다. [학회·저널 논문 40편](papers/)과 [BibTeX](references.bib)를 함께 제공한다. [원문 출처와 SHA-256](downloads.json)에는 PDF의 실제 출처와 출판 기록을 구분해 기록했다.

| 분류 | 수 | 선정 기준 |
|---|---:|---|
| PH01–PH21 | 21 | potential heuristic의 정의, 계산, 표현력, 확장 또는 이론적 성질을 직접 연구 |
| PH22–PH27 | 6 | 다른 알고리즘에서 적용·비교하거나 수학적 관계와 제약을 분석 |
| PH28–PH40 | 13 | feature 설계, LP, 순위 학습, 확률적 계획 등에 관한 배경 연구 |
| W01–W03 및 S01 | 별도 | 워크숍 원문 3편과 서지만 확보한 SoCS 논문 1편을 [별도 BibTeX](supplement.bib)에 수록 |

최근 게재 논문부터 조사한 뒤 2015년의 원 논문과 주요 후속 연구까지 범위를 넓혔다. 분류별로 최신순이다. 40편 중 21편이 2022–2026년에 출판되었다. 고전 계획에서 사용하는 potential heuristic과 관련된 연구를 대상으로 했으며 로봇 경로 계획의 artificial potential field는 제외했다.

## MDP에서 반복 행동을 연구할 때 먼저 읽을 논문

1. **상태에 점수를 어떻게 부여하는가?** [PH20](papers/PH20_pommerening2015CostPartitioning.pdf)의 *Potential Heuristics* 절은 현재 상태에서 참인 fact의 가중치를 합산한다. [PH21](papers/PH21_seipp2015Optimization.pdf)은 같은 제약을 사용해도 LP에서 어떤 상태를 중요하게 다루는지에 따라 가중치가 어떻게 달라지는지 설명한다.
2. **진척과 왕복을 구분하는 데 어떤 feature가 필요한가?** [PH14](papers/PH14_frances2019Generalized.pdf)는 목표가 아닌 상태에서 값이 감소하는 후속 상태의 존재와 dead end 회피를 구분한다. [PH17](papers/PH17_pommerening2017HigherDimensional.pdf)과 [PH04](papers/PH04_dold2024DimensionLowerBound.pdf)는 여러 fact의 조합이 필요해지는 조건을 다룬다.
3. **전이가 확률적이면 어떤 제약을 쓰는가?** [PH07](papers/PH07_klossner2022Stochastic.pdf)의 *Approximate Linear Programming and Potential Heuristics* 절은 stochastic shortest path에서 다음 상태의 기대값을 사용해 가중치에 제약을 둔다. [PH02](papers/PH02_lauer2025WeakerConsistency.pdf)에서 다루는 consistency 완화는 고전 계획의 결과여서 전이 가정을 함께 확인해야 한다.

**Temporal planning에 적용할 때 남는 질문**은 같은 fact 집합을 가진 두 상태에서 다음 Timed Initial Literal(TIL)까지 남은 시간과 진행 중인 action의 남은 duration을 어떤 feature로 표현할 것인가이다. 이 조건에서 TP-MCTS의 반복 행동이 줄어드는지는 별도 실험으로 검증해야 한다.

## 수집 및 확인 기준

- 저자·연도·게재처는 DOI 등록 정보와 논문을 대조했다. PH18은 IJCAI proceedings를 기준으로 삼았다. DOI 링크는 출판 기록으로, 제목은 로컬 PDF로 연결된다. Git에서 PDF를 제외하므로 원문을 다시 받을 수 있도록 공개 출처도 표시했다.
- 학회판과 저널 확장판은 별개 출판물로 집계했다. PH03은 PH10과 PH11을 통합해 확장한 논문이다. PH15와 PH29는 출판된 논문의 저자 공개본을 arXiv에서 받았다. 같은 논문의 사전 공개본을 한 편 더 세지 않았다.
- 논문 제목, PDF 페이지 수, 파일 해시를 검사했다. 아래 한 줄 설명은 주제와의 연결점을 요약한다. 모든 논문의 실험을 재현한 자료는 아니다.

## Potential heuristic을 직접 다룬 연구

| ID | 연도·게재처 | 논문 | 선정 이유 | 출처 |
|---|---|---|---|---|
| PH01 | 2026 ICAPS | [Potential Heuristics as Real-Valued Multilinear Polynomials](papers/PH01_correa2026Polynomials.pdf) | potential function의 다중선형 다항식 표현과 차원을 분석한다. | [DOI](https://doi.org/10.1609/icaps.v36i1.42848) · [원문](https://ai.dmi.unibas.ch/papers/correa-et-al-icaps2026.pdf) |
| PH02 | 2025 ICAPS | [Potential Heuristics: Weakening Consistency Constraints](papers/PH02_lauer2025WeakerConsistency.pdf) | consistency 제약 일부를 완화할 수 있는 조건을 분석한다. | [DOI](https://doi.org/10.1609/icaps.v35i1.36121) · [원문](https://fai.cs.uni-saarland.de/lauer/papers/icaps25-potentials.pdf) |
| PH03 | 2024 AIJ | [Boosting optimal symbolic planning: Operator-potential heuristics](papers/PH03_fiser2024SymbolicPlanning.pdf) | 두 2022년 논문의 전방·양방향 symbolic search 방법을 통합하고 확장한 저널판이다. | [DOI](https://doi.org/10.1016/j.artint.2024.104174) · [원문](https://fai.cs.uni-saarland.de/fiser/papers/aij24-symbolic-planning-operator-potential.pdf) |
| PH04 | 2024 ICAPS | [Higher-Dimensional Potential Heuristics: Lower Bound Criterion and Connection to Correlation Complexity](papers/PH04_dold2024DimensionLowerBound.pdf) | 주어진 feature 차원으로 표현 가능한 potential의 한계를 correlation complexity와 연결한다. | [DOI](https://doi.org/10.1609/icaps.v34i1.31471) · [원문](https://ai.dmi.unibas.ch/papers/dold-helmert-icaps2024.pdf) |
| PH05 | 2024 AAAI | [Novelty vs. Potential Heuristics: A Comparison of Hardness Measures for Satisficing Planning](papers/PH05_dold2024Novelty.pdf) | satisficing planning에서 novelty와 potential heuristic이 측정하는 난이도를 비교한다. | [DOI](https://doi.org/10.1609/aaai.v38i18.30056) · [원문](https://ai.dmi.unibas.ch/papers/dold-helmert-aaai2024.pdf) |
| PH06 | 2024 ICAPS | [Towards Feasible Higher-Dimensional Potential Heuristics](papers/PH06_fiser2024HigherDimensional.pdf) | 여러 fact의 조합을 feature로 쓰는 potential heuristic의 계산 비용을 다룬다. | [DOI](https://doi.org/10.1609/icaps.v34i1.31478) · [원문](https://hal.science/hal-04703786/document) |
| PH07 | 2022 ICAPS | [Cost Partitioning Heuristics for Stochastic Shortest Path Problems](papers/PH07_klossner2022Stochastic.pdf) | stochastic shortest path에서 approximate linear programming과 potential heuristic의 수학적 관계를 설명한다. | [DOI](https://doi.org/10.1609/icaps.v32i1.19802) · [원문](https://ai.dmi.unibas.ch/papers/kloessner-et-al-icaps2022.pdf) |
| PH08 | 2022 ICAPS | [Detecting Unsolvability Based on Separating Functions](papers/PH08_christen2022Separating.pdf) | 도달 가능한 상태와 목표를 분리하는 함수를 구성하고 potential function을 이용해 불가능성을 증명한다. | [DOI](https://doi.org/10.1609/icaps.v32i1.19784) · [원문](https://ai.dmi.unibas.ch/papers/christen-et-al-icaps2022.pdf) |
| PH09 | 2022 ICAPS | [On the Complexity of Heuristic Synthesis for Satisficing Classical Planning: Potential Heuristics and Beyond](papers/PH09_helmert2022Synthesis.pdf) | 목표 방향으로 값이 감소하는 휴리스틱을 합성하는 문제의 계산 복잡도를 분석한다. | [DOI](https://doi.org/10.1609/icaps.v32i1.19793) · [원문](https://ai.dmi.unibas.ch/papers/helmert-et-al-icaps2022.pdf) |
| PH10 | 2022 AAAI | [Operator-Potential Heuristics for Symbolic Search](papers/PH10_fiser2022OperatorPotential.pdf) | 상태별 potential 차이를 operator에 대응시켜 symbolic search에 사용한다. | [DOI](https://doi.org/10.1609/aaai.v36i9.21210) · [원문](https://ai.dmi.unibas.ch/research/reading_group/fiser-et-al-aaai2022.pdf) |
| PH11 | 2022 ICAPS | [Operator-Potentials in Symbolic Search: From Forward to Bi-directional Search](papers/PH11_fiser2022Bidirectional.pdf) | operator potential을 양방향 symbolic search로 확장한다. | [DOI](https://doi.org/10.1609/icaps.v32i1.19788) · [원문](https://homes.cs.aau.dk/~alto/papers/icaps22d.pdf) |
| PH12 | 2020 ICAPS | [Strengthening Potential Heuristics with Mutexes and Disambiguations](papers/PH12_fiser2020Mutex.pdf) | 함께 성립할 수 없는 fact 정보를 사용해 potential에 부여하는 제약을 개선한다. | [DOI](https://doi.org/10.1609/icaps.v30i1.6653) · [원문](https://danfis.cz/pdfpaper/icaps20-potential-mutex.pdf) |
| PH13 | 2019 ICAPS | [An Empirical Study of Perfect Potential Heuristics](papers/PH13_correa2019Perfect.pdf) | 최적 비용을 정확히 표현하는 잠재함수에 어떤 feature가 필요한지 실험한다. | [DOI](https://doi.org/10.1609/icaps.v29i1.3466) · [원문](https://ai.dmi.unibas.ch/papers/correa-pommerening-icaps2019.pdf) |
| PH14 | 2019 IJCAI | [Generalized Potential Heuristics for Classical Planning](papers/PH14_frances2019Generalized.pdf) | 도메인의 여러 문제에 공통으로 쓸 feature와 가중치를 구한다. 목표에 가까워지는 선택과 dead end 회피의 조건을 명시한다. | [DOI](https://doi.org/10.24963/ijcai.2019/771) · [원문](https://ai.dmi.unibas.ch/papers/frances-et-al-ijcai2019.pdf) |
| PH15 | 2019 CP | [Reward Potentials for Planning with Learned Neural Network Transition Models](papers/PH15_say2019Reward.pdf) | 학습한 전이 모델에서 feature별 potential로 보상의 상한을 구한다. 비용 최소화와 구분해 읽어야 한다. | [DOI](https://doi.org/10.1007/978-3-030-30048-7_39) · [원문](https://arxiv.org/pdf/1904.09366) |
| PH16 | 2018 IJCAI | [LP Heuristics over Conjunctions: Compilation, Convergence, Nogood Learning](papers/PH16_steinmetz2018Conjunctions.pdf) | conjunction을 도입한 계획 문제에서 potential heuristic이 최적 비용에 도달하는 조건을 다룬다. | [DOI](https://doi.org/10.24963/ijcai.2018/672) · [원문](https://www.ijcai.org/proceedings/2018/0672.pdf) |
| PH17 | 2017 AAAI | [Higher-Dimensional Potential Heuristics for Optimal Classical Planning](papers/PH17_pommerening2017HigherDimensional.pdf) | 단일 fact에서 fact들의 conjunction으로 feature를 확장하고 consistency 검사 비용을 분석한다. | [DOI](https://doi.org/10.1609/aaai.v31i1.11023) · [원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-aaai2017.pdf) |
| PH18 | 2016 IJCAI | [Correlation Complexity of Classical Planning Domains](papers/PH18_seipp2016Correlation.pdf) | 목표까지 진척할 수 있는 휴리스틱에 필요한 fact 간 상호작용을 분석한다. | [학회](https://www.ijcai.org/proceedings/2016/459) · [원문](https://ai.dmi.unibas.ch/papers/seipp-et-al-ijcai2016.pdf) |
| PH19 | 2016 ICAPS | [Potential Heuristics for Multi-Agent Planning](papers/PH19_stolba2016MultiAgent.pdf) | 여러 agent가 비공개 정보를 가진 조건에서 potential을 계산하는 방법을 제안한다. | [DOI](https://doi.org/10.1609/icaps.v26i1.13757) · [원문](https://cdn.aaai.org/ojs/13757/13757-40-17275-1-2-20201228.pdf) |
| PH20 | 2015 AAAI | [From Non-Negative to General Operator Cost Partitioning](papers/PH20_pommerening2015CostPartitioning.pdf) | potential heuristic을 도입하고 fact 가중치의 합과 operator cost partitioning의 관계를 보인다. | [DOI](https://doi.org/10.1609/aaai.v29i1.9668) · [원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-aaai2015.pdf) |
| PH21 | 2015 ICAPS | [New Optimization Functions for Potential Heuristics](papers/PH21_seipp2015Optimization.pdf) | 동일한 제약에서 어떤 상태의 값을 크게 할지에 따라 달라지는 LP 목적함수를 비교한다. | [DOI](https://doi.org/10.1609/icaps.v25i1.13714) · [원문](https://ai.dmi.unibas.ch/papers/seipp-et-al-icaps2015.pdf) |

## 적용·비교 및 이론적 관계

| ID | 연도·게재처 | 논문 | 선정 이유 | 출처 |
|---|---|---|---|---|
| PH22 | 2025 JAIR | [Symbolic Search for Cost-Optimal Planning with Expressive Model Extensions](papers/PH22_speck2025Expressive.pdf) | 조건부 효과가 있는 문제로 operator potential을 확장할 때 필요한 추가 계산을 설명한다. | [DOI](https://doi.org/10.1613/jair.1.16869) · [원문](https://speckdavid.github.io/assets/pdf/speck-et-al-jair2025.pdf) |
| PH23 | 2022 SoCS | [On Bidirectional Heuristic Search in Classical Planning: An Analysis of BAE*](papers/PH23_hu2022BAE.pdf) | 양방향 탐색에서 diverse potentials를 실제 비교 휴리스틱으로 사용한다. | [DOI](https://doi.org/10.1609/socs.v15i1.21756) · [원문](https://speckdavid.github.io/assets/pdf/hu-speck-socs2022.pdf) |
| PH24 | 2022 AAMAS journal | [Privacy leakage of search-based multi-agent planning algorithms](papers/PH24_stolba2022Privacy.pdf) | 분산형 potential heuristic으로 탐색할 때 비공개 상태 정보가 노출되는 문제를 분석한다. | [DOI](https://doi.org/10.1007/s10458-022-09568-4) · [원문](https://link.springer.com/content/pdf/10.1007/s10458-022-09568-4.pdf) |
| PH25 | 2020 JAIR | [Saturated Cost Partitioning for Optimal Classical Planning](papers/PH25_seipp2020Saturated.pdf) | 다양한 potential heuristic의 최댓값을 사용하는 방법을 비교 실험에 포함한다. | [DOI](https://doi.org/10.1613/jair.1.11673) · [원문](https://ai.dmi.unibas.ch/papers/seipp-et-al-jair2020.pdf) |
| PH26 | 2019 ICAPS | [Lagrangian Decomposition for Optimal Cost Partitioning](papers/PH26_pommerening2019Lagrangian.pdf) | potential과 LP의 dual 관계를 이용해 분해 방법과 비교한다. | [DOI](https://doi.org/10.1609/icaps.v29i1.3496) · [원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-icaps2019.pdf) |
| PH27 | 2017 IJCAI | [Towards Certified Unsolvability in Classical Planning](papers/PH27_roger2017Certificates.pdf) | potential을 사용한 unsolvability 판정과 검증 가능한 증명의 관계를 설명한다. | [DOI](https://doi.org/10.24963/ijcai.2017/738) · [원문](https://www.ijcai.org/proceedings/2017/0738.pdf) |

## 관련 방법과 수학적 배경

| ID | 연도·게재처 | 논문 | 선정 이유 | 출처 |
|---|---|---|---|---|
| PH28 | 2026 ICAPS | [Operator-Counting Heuristics for Domain-Independent Dynamic Programming](papers/PH28_singh2026OperatorCounting.pdf) | net change 제약으로 계산하는 bound를 potential로 근사하는 방안을 후속 연구로 논의한다. | [DOI](https://doi.org/10.1609/icaps.v36i1.42839) · [원문](https://ai.dmi.unibas.ch/papers/singh-et-al-icaps2026.pdf) |
| PH29 | 2025 ECAI | [Weisfeiler-Leman Features for Planning: A 1,000,000 Sample Size Hyperparameter Study](papers/PH29_chen2025WLFeatures.pdf) | feature 기반 휴리스틱을 학습할 때 그래프 표현과 학습 설정에 따른 차이를 분석한다. | [DOI](https://doi.org/10.3233/faia251370) · [원문](https://arxiv.org/pdf/2508.18515) |
| PH30 | 2024 Inteligencia Artificial | [Automated feature extraction for planning state representation](papers/PH30_sapena2024Features.pdf) | generalized potential에서 사용하는 논리 feature의 표현력과 자동 추출 문제를 다룬다. | [DOI](https://doi.org/10.4114/intartif.vol27iss74pp227-242) · [원문](https://journal.iberamia.org/index.php/intartif/article/download/1777/235) |
| PH31 | 2024 NeurIPS | [Graph Learning for Numeric Planning](papers/PH31_chen2024Numeric.pdf) | generalized potential의 LP와 비교해 학습할 상태 쌍을 plan trace에서 선택하는 방법을 설명한다. | [DOI](https://doi.org/10.52202/079017-2893) · [원문](https://proceedings.neurips.cc/paper_files/paper/2024/file/a5c47c1b7adf19e8dc633812a4acf6d2-Paper-Conference.pdf) |
| PH32 | 2024 ICAPS | [Return to Tradition: Learning Reliable Heuristics with Classical Machine Learning](papers/PH32_chen2024Learning.pdf) | 논리 feature를 이용한 휴리스틱 학습과 그래프 feature를 이용한 학습을 비교한다. | [DOI](https://doi.org/10.1609/icaps.v34i1.31462) · [원문](https://users.cecs.anu.edu.au/~thiebaux/papers/icaps24-wl.pdf) |
| PH33 | 2023 NeurIPS | [Optimize Planning Heuristics to Rank, not to Estimate Cost-to-Goal](papers/PH33_chrestien2023Ranking.pdf) | 행동 순위 학습과 문제마다 LP로 계산하는 potential의 목적 차이를 설명한다. | [DOI](https://doi.org/10.52202/075280-1110) · [원문](https://proceedings.neurips.cc/paper_files/paper/2023/file/50ea4dbd1cff6bd3daef939eff10c092-Paper-Conference.pdf) |
| PH34 | 2023 ECAI | [Sensitivity Analysis for Saturated Post-Hoc Optimization in Classical Planning](papers/PH34_hoft2023Sensitivity.pdf) | 샘플 상태에서 여러 LP 해를 미리 계산하는 방식을 potential heuristic과 비교한다. | [DOI](https://doi.org/10.3233/faia230377) · [원문](https://mrlab.ai/papers/hoeft-et-al-ecai2023.pdf) |
| PH35 | 2021 ICAPS | [Dantzig-Wolfe Decomposition for Cost Partitioning](papers/PH35_pommerening2021DantzigWolfe.pdf) | projection 기반 cost partitioning과 potential heuristic의 관계를 논의한다. | [DOI](https://doi.org/10.1609/icaps.v31i1.15971) · [원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-icaps2021.pdf) |
| PH36 | 2021 IJCAI | [Learning Generalized Unsolvability Heuristics for Classical Planning](papers/PH36_stahlberg2021Unsolvability.pdf) | generalized potential heuristic과 관련된 논리 feature를 이용해 풀 수 없는 상태를 분류한다. | [DOI](https://doi.org/10.24963/ijcai.2021/574) · [원문](https://www.ijcai.org/proceedings/2021/0574.pdf) |
| PH37 | 2020 ICAPS | [When Perfect Is Not Good Enough: On the Search Behaviour of Symbolic Heuristic Search](papers/PH37_speck2020SymbolicSearch.pdf) | symbolic search에서 정확도와 표현 크기의 관계를 분석하며 potential의 표현 크기를 논의한다. | [DOI](https://doi.org/10.1609/icaps.v30i1.6670) · [원문](https://speckdavid.github.io/assets/pdf/speck-etal-icaps2020.pdf) |
| PH38 | 2018 IJCAI | [Advances and Challenges in Privacy Preserving Planning](papers/PH38_shani2018PrivacySurvey.pdf) | 분산형 potential heuristic을 포함해 비공개 정보를 보호하는 계획 방법을 정리한 survey다. | [DOI](https://doi.org/10.24963/ijcai.2018/816) · [원문](https://www.ijcai.org/proceedings/2018/0816.pdf) |
| PH39 | 2018 IJCAI | [Operator Counting Heuristics for Probabilistic Planning](papers/PH39_trevizan2018OperatorCounting.pdf) | 확률적 전이의 기대 operator 횟수로 LP를 구성한다. stochastic shortest path의 LP 배경이다. | [DOI](https://doi.org/10.24963/ijcai.2018/758) · [원문](https://www.ijcai.org/proceedings/2018/0758.pdf) |
| PH40 | 2017 ICAPS | [Occupation Measure Heuristics for Probabilistic Planning](papers/PH40_trevizan2017Occupation.pdf) | 확률적 계획에서 상태와 행동의 기대 방문량으로 비용 하한을 구성한다. stochastic shortest path의 LP 배경이다. | [DOI](https://doi.org/10.1609/icaps.v27i1.13840) · [원문](https://cdn.aaai.org/ojs/13840/13840-40-17358-1-2-20201228.pdf) |

## 추가 자료 · ICAPS HSDIP 워크숍

| ID | 연도·게재처 | 논문 | 선정 이유 | 출처 |
|---|---|---|---|---|
| W01 | 2026 HSDIP | [Compact Representatives of Potential Heuristics](workshops/W01_dold2026Compact.pdf) | 탐색에서 유사한 역할을 하는 potential의 간결한 표현을 연구한다. | [원문](https://ai.dmi.unibas.ch/papers/dold-helmert-icaps2026wshsdip.pdf) |
| W02 | 2026 HSDIP | [Computing Potential Heuristics Without Grounding PDDL Actions](workshops/W02_lauer2026Lifted.pdf) | PDDL action 전체를 grounding하는 비용을 줄이는 방법을 제안한다. | [원문](https://fai.cs.uni-saarland.de/lauer/papers/hsdip2026.pdf) |
| W03 | 2022 HSDIP | [Mechanically Proving Guarantees of Generalized Heuristics: First Results and Ongoing Work](workshops/W03_abdulaziz2022Proof.pdf) | generalized potential heuristic이 보장하는 성질을 정리 증명기로 검증한다. | [원문](https://abcorrea.github.io/assets/pdf/abdulaziz-et-al-icaps2022wshsdip.pdf) |

## 추가 자료 · 서지 확인

[SoCS 2026 채택 목록](https://socs26.search-conference.org/accepted-papers) 및 DOI에 등재되어 있다. 출판사 PDF 요청에서 HTTP 520이 발생해 로컬 원문 40편에 포함하지 않았다.

| ID | 연도·게재처 | 논문 | 선정 이유 | 출처 |
|---|---|---|---|---|
| S01 | 2026 SoCS | Symbolic Greedy Best-First Search with Operator-Potential Heuristics | operator potential을 greedy best-first search에 적용한다. 서지와 학회 채택 목록을 확인했다. | [DOI](https://doi.org/10.1609/socs.v19i1.43071) · [출판사 PDF](https://ojs.aaai.org/index.php/SOCS/article/download/43071/50631) |
