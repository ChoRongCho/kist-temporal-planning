# Temporal heuristic 비교에 사용한 문헌

현재 실험에서 쓰는 점수의 출처와 추가로 검토한 temporal planning 방법을 모았다. PDF는 `papers/`에 있다. 로컬 값의 정규화, 확률적 효과의 처리, MCTS에 연결하는 방식은 실험 구현에서 정했다.

| 문헌 | 이번 실험과의 관계 |
|---|---|
| Berman, Brafman & Karpas (IJCAI 2025), *Online Planning in MDPs with Stochastic Durative Actions* | PTRPG와 `rootInterval`의 출처. [PDF](papers/01_Berman_2025_TP_MCTS.pdf) · [IJCAI](https://www.ijcai.org/proceedings/2025/0941.pdf) |
| Karpas, Wang, Williams & Haslum (ICAPS 2015), *Temporal Landmarks: What Must Happen, and When* | 사실·행동 landmark의 시간 구간과 기한 전파. 실험의 `temporal_landmark`는 공통 전제와 가장 긴 필수 경로를 사용하는 축소 구현이다. [PDF](papers/02_Karpas_2015_Temporal_Landmarks.pdf) · [저자 공개본](https://groups.csail.mit.edu/mers/publication_uploads/Publications/2015/Karpas_Wang_Williams_Haslum_ICAPS_2015/TemporalLandmarks_ICAPS_2015.pdf) |
| Benton, Coles & Coles (ICAPS 2012), *Temporal Planning with Preferences and Time-Dependent Continuous Costs* | OPTIC의 시간 계획 및 평가 계보. 실험의 `optic`은 temporal relaxed plan의 endpoint 수만 사용한다. [PDF](papers/03_Benton_2012_OPTIC.pdf) · [AAAI](https://ojs.aaai.org/index.php/ICAPS/article/download/13509/13358) |
| Do & Kambhampati (ECP 2001, JAIR 2003), *Sapa* | max-span, deadline slack, relaxed plan의 sum-duration과 sum-action. 실험 이름 `sapa_sumspan`은 목표별 시간 지연 합을 쓰는 프로젝트 대조군이다. [ECP PDF](papers/11_Do_2001_Sapa.pdf) · [JAIR PDF](papers/04_Do_2003_Sapa.pdf) · [arXiv](https://arxiv.org/abs/1106.5260) |
| Do & Kambhampati (AIPS 2002), *Planning Graph-based Heuristics for Cost-sensitive Temporal Planning* | 시간에 따라 달라지는 fact 비용과 cost propagation을 설명한다. 현재 실험의 endpoint 수 및 잔여 duration 합은 추출한 계획을 측정한다. [PDF](papers/05_Do_2002_Temporal_Cost_Propagation.pdf) · [저자 공개본](https://rakaposhi.eas.asu.edu/aips02-minh.pdf) |
| Gerevini, Saetti & Serina (IJCAI 2005), *Integrating Planning and Temporal Reasoning for Domains with Durations and Time Windows* | LPG-td의 time threat와 timed precondition. 실험은 추출한 계획에서 기한을 넘긴 작업을 센다. [PDF](papers/06_Gerevini_2005_LPG_Time_Threats.pdf) · [저자 공개본](https://lpg.unibs.it/lpg/pubblications/ijcai05.pdf) |
| Allard, Gretton & Haslum (ICAPS 2018), *A TIL-Relaxed Heuristic for Planning with Time Windows* | 시간 창과 인과 순서를 고정하고 duration 변경량을 최소화하는 아이디어. 실험은 선택된 그래프와 창에 적용한다. [PDF](papers/07_Allard_2018_TIL_Relaxed.pdf) · [AAAI](https://cdn.aaai.org/ojs/13884/13884-40-17402-1-2-20201228.pdf) |
| Silver & Veness (NeurIPS 2010), *Monte-Carlo Planning in Large POMDPs* | PO의 history tree, particle sampling, tree belief update 기준선. [PDF](papers/08_Silver_2010_POMCP.pdf) · [NeurIPS](https://papers.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf) |
| Eyerich, Mattmüller & Röger (ICAPS 2009), *Using the Context-enhanced Additive Heuristic for Temporal and Numeric Planning* | Temporal Fast Downward는 다중값 상태 변수와 context를 이용해 비용을 추정한다. 이식 후보 문헌이다. [PDF](papers/09_Eyerich_2009_TFD.pdf) · [저자 공개본](https://gki.informatik.uni-freiburg.de/papers/eyerich-etal-icaps09.pdf) |
| Valentini, Micheli & Cimatti (AAAI 2020), *Temporal Planning with Intermediate Conditions and Effects* | 행동 중간의 조건·효과를 포함하는 temporal relaxation. 이식 후보 문헌이다. [PDF](papers/10_Valentini_2020_ICE.pdf) · [AAAI](https://cdn.aaai.org/ojs/6553/6553-13-9778-1-10-20200519.pdf) |
| Brandão, Coles, Coles & Eifler (JAIR 2026), *Generalised Merge and Shrink Abstractions for Temporal Planning* | 실행 변수를 포함한 surrogate, temporal merge-and-shrink, goal-makespan formula의 출처다. TP-MCTS의 15번 temporal_merge_and_shrink는 미래 outcome을 샘플링한 leaf를 평가한다. [PDF](papers/12_Brandao_2026_Generalised_Temporal_Merge_and_Shrink.pdf) · [JAIR](https://doi.org/10.1613/jair.1.18212) |

`window_work`, `duration_work`, `work_slack`, `work_threats`, `work_til`은 같은 temporal graph에서 작업량과 마감을 대조하기 위한 실험용 점수다. `duration_work`는 Sapa의 sum-duration을 잔여 duration으로 적용한다.
