# PDF 확보 현황

> 확인일: 2026-10-15 · 49편 중 47편 확보, 2편 미확보

[연구 지도](README.md) · [초기 논문별 설명](PAPERS.md) · [추가 14편 설명](REPLANNING_AND_REPAIR.md) · [서지](references.bib)

새로 내려받은 PDF 39편과 기존 로컬 자료에서 가져온 8편을 `pdfs/`에 모았다. 이번 temporal replanning·repair 추가 자료 14편(P34–P47)은 모두 확보했다. 총 77.6 MiB이며, 각 PDF의 형식·쪽 수·제목을 확인하고 SHA-256을 기록했다. 이 검증은 파일 확인이며 논문 전체를 정독하거나 실험을 재현했다는 뜻은 아니다.

## 미확보 자료

- **P27 · Recent algorithmic advances in simple temporal networks with uncertainty (2025):** 공개 접근 논문이지만 대학 저장소와 출판사 PDF 주소가 HTTP 403, 출판사 API가 HTTP 406을 반환했다. 원문을 확보하지 못했다. [대학 저장소 원문 주소](https://iris.univr.it/retrieve/15a4fb96-a853-43fa-966f-0806da440c5c/1-s2.0-S0890540125000926-main.pdf).

- **S01 · Automated Planning for Robotics (2020):** 출판사 주소에서 HTTP 403을 반환했고, 확인한 대학 저장소와 SSRN에는 내려받을 공개 원문이 없었다. [출판사](https://doi.org/10.1146/annurev-control-082619-100135) · [SSRN의 다운로드 불가 안내](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3601596).

## 판본과 편집 범위

- **P12:** 기존 공식 proceedings 합본에서 해당 논문인 PDF 76–81쪽(인쇄 494–499쪽)만 추출한 6쪽 PDF다. 원본 합본은 그대로 보존했다.

- **P24:** TU Delft 대학 저장소의 표지 1쪽을 포함한 25쪽 공개본이다.

- **P25:** 조사에 사용한 arXiv v2를 저장했다. **P26:** arXiv v1을 저장했다.

- **S02:** 저널 PDF 대신 저자 공개 preprint [arXiv:2505.04493](https://arxiv.org/abs/2505.04493)를 저장했다. Preprint 제목은 *Model-Based AI planning and Execution Systems for Robotics*이며 저널 제목의 *platforms*와 다르다. 저널 최종본과 내용이 완전히 같다고 확인한 것은 아니다.


이번 추가 자료 중 P36은 UPV 공개 원고(표지 포함 19쪽), P37은 HAL 저자 원고(표지 포함 29쪽), P40은 저자 공개 TIME 2021 preprint, P43은 저자 공개 T-RO preprint다. P41·P44는 ICAPS 2026 system demonstration 3쪽 논문이며, P47은 오류 수정 후 arXiv v4(2026-10-06)다. 출판사 최종본과 공개 원고를 혼동하지 않도록 서지·수집 기록에 판본을 남겼다.

## 전체 목록

| ID | 논문 | PDF | 쪽 수 | 판본·출처 |
|---|---|---|---:|---|
| [P01](PAPERS.md#p01) | Replanning for Situated Robots | [열기](pdfs/P01_2019_Replanning_for_Situated_Robots.pdf) | 9 | 공개 원문 다운로드 |
| [P02](PAPERS.md#p02) | Online Planning in MDPs with Stochastic Durative Actions | [열기](pdfs/P02_2025_Online_Planning_in_MDPs_with_Stochastic_Durative_Actions.pdf) | 9 | 공개 원문 다운로드 |
| [P03](PAPERS.md#p03) | Time-Bounded Mission Planning in Time-Varying Domains with Semi-MDPs and Gaussian Processes | [열기](pdfs/P03_2021_Time_Bounded_Mission_Planning_in_Time_Varying_Domains_with_Semi_MDPs_and_Gaussian_Processes.pdf) | 15 | 공개 원문 다운로드 |
| [P04](PAPERS.md#p04) | Interleaving Temporal Planning and Execution in Robotics Domains | [열기](pdfs/P04_2004_Interleaving_Temporal_Planning_and_Execution_in_Robotics_Domains.pdf) | 6 | 기존 로컬 자료 |
| [P05](PAPERS.md#p05) | Implementing BDI Continual Temporal Planning for Robotic Agents | [열기](pdfs/P05_2023_Implementing_BDI_Continual_Temporal_Planning_for_Robotic_Agents.pdf) | 8 | 기존 로컬 자료 |
| [P06](PAPERS.md#p06) | Temporal Planning while the Clock Ticks | [열기](pdfs/P06_2018_Temporal_Planning_while_the_Clock_Ticks.pdf) | 8 | 공개 원문 다운로드 |
| [P07](PAPERS.md#p07) | Situated Temporal Planning Using Deadline-aware Metareasoning | [열기](pdfs/P07_2021_Situated_Temporal_Planning_Using_Deadline_aware_Metareasoning.pdf) | 9 | 공개 원문 다운로드 |
| [P08](PAPERS.md#p08) | Planning and Acting While the Clock Ticks | [열기](pdfs/P08_2024_Planning_and_Acting_While_the_Clock_Ticks.pdf) | 9 | 공개 원문 다운로드 |
| [P09](PAPERS.md#p09) | Concurrent Planning and Execution Using Dispatch-Dependent Values | [열기](pdfs/P09_2025_Concurrent_Planning_and_Execution_Using_Dispatch_Dependent_Values.pdf) | 8 | 공개 원문 다운로드 |
| [P10](PAPERS.md#p10) | Probabilistic Temporal Planning with Uncertain Durations | [열기](pdfs/P10_2006_Probabilistic_Temporal_Planning_with_Uncertain_Durations.pdf) | 8 | 기존 로컬 자료 |
| [P11](PAPERS.md#p11) | Planning with Durative Actions in Stochastic Domains | [열기](pdfs/P11_2008_Planning_with_Durative_Actions_in_Stochastic_Domains.pdf) | 50 | 공개 원문 다운로드 |
| [P12](PAPERS.md#p12) | Dynamic Control Of Plans With Temporal Uncertainty | [열기](pdfs/P12_2001_Dynamic_Control_Of_Plans_With_Temporal_Uncertainty.pdf) | 6 | Official proceedings, printed pages 494–499; extract PDF pages 76–81. |
| [P13](PAPERS.md#p13) | A faster algorithm for converting simple temporal networks with uncertainty into dispatchable form | [열기](pdfs/P13_2023_A_faster_algorithm_for_converting_simple_temporal_networks_with_uncertainty_into_dispatchable_form.pdf) | 21 | 기존 로컬 자료 |
| [P14](PAPERS.md#p14) | Robust Execution of Probabilistic Temporal Plans | [열기](pdfs/P14_2017_Robust_Execution_of_Probabilistic_Temporal_Plans.pdf) | 8 | 공개 원문 다운로드 |
| [P15](PAPERS.md#p15) | DREAM: An Algorithm for Mitigating the Overhead of Robust Rescheduling | [열기](pdfs/P15_2019_DREAM_An_Algorithm_for_Mitigating_the_Overhead_of_Robust_Rescheduling.pdf) | 10 | 공개 원문 다운로드 |
| [P16](PAPERS.md#p16) | Time-bounded planning with uncertain task duration distributions | [열기](pdfs/P16_2025_Time_bounded_planning_with_uncertain_task_duration_distributions.pdf) | 14 | 공개 원문 다운로드 |
| [P17](PAPERS.md#p17) | Multi-Objective Policy Generation for Mobile Robots Under Probabilistic Time-Bounded Guarantees | [열기](pdfs/P17_2017_Multi_Objective_Policy_Generation_for_Mobile_Robots_Under_Probabilistic_Time_Bounded_Guarantees.pdf) | 9 | 공개 원문 다운로드 |
| [P18](PAPERS.md#p18) | ROSPlan: Planning in the Robot Operating System | [열기](pdfs/P18_2015_ROSPlan_Planning_in_the_Robot_Operating_System.pdf) | 9 | 공개 원문 다운로드 |
| [P19](PAPERS.md#p19) | Transforming Robotic Plans with Timed Automata to Solve Temporal Platform Constraints | [열기](pdfs/P19_2021_Transforming_Robotic_Plans_with_Timed_Automata_to_Solve_Temporal_Platform_Constraints.pdf) | 7 | 기존 로컬 자료 |
| [P20](PAPERS.md#p20) | An Online Task-Planning Framework Using Mixed Integer Programming for Multiple Cooking Tasks Using a Dual-Arm Robot | [열기](pdfs/P20_2022_An_Online_Task_Planning_Framework_Using_Mixed_Integer_Programming_for_Multiple_Cooking_Tasks_Using_a_Dual_Arm_Robot.pdf) | 18 | 기존 로컬 자료 |
| [P21](PAPERS.md#p21) | A Signal Temporal Logic approach for task-based coordination of multi-aerial systems: A wind turbine inspection case study | [열기](pdfs/P21_2025_A_Signal_Temporal_Logic_approach_for_task_based_coordination_of_multi_aerial_systems_A_wind_turbine_inspection_case_study.pdf) | 16 | 공개 원문 다운로드 |
| [P22](PAPERS.md#p22) | Online Planning of Uncertain MDPs under Temporal Tasks and Safe-Return Constraints | [열기](pdfs/P22_2023_Online_Planning_of_Uncertain_MDPs_under_Temporal_Tasks_and_Safe_Return_Constraints.pdf) | 6 | 공개 원문 다운로드 |
| [P23](PAPERS.md#p23) | Sampling-based path planning under temporal logic constraints with real-time adaptation | [열기](pdfs/P23_2023_Sampling_based_path_planning_under_temporal_logic_constraints_with_real_time_adaptation.pdf) | 7 | 공개 원문 다운로드 |
| [P24](PAPERS.md#p24) | SpaTiaL: monitoring and planning of robotic tasks using spatio-temporal logic specifications | [열기](pdfs/P24_2023_SpaTiaL_monitoring_and_planning_of_robotic_tasks_using_spatio_temporal_logic_specifications.pdf) | 25 | 공개 원문 다운로드 |
| [P25](PAPERS.md#p25) | STeP: Signal Temporal Logic for Precise Specifications for Action Generation with Vision Language Models | [열기](pdfs/P25_2026_STeP_Signal_Temporal_Logic_for_Precise_Specifications_for_Action_Generation_with_Vision_Language_Models.pdf) | 9 | Surveyed arXiv v2 (2026-09-28). |
| [P26](PAPERS.md#p26) | DAG-STL: A Hierarchical Framework for Zero-Shot Trajectory Planning under Signal Temporal Logic Specifications | [열기](pdfs/P26_2026_DAG_STL_A_Hierarchical_Framework_for_Zero_Shot_Trajectory_Planning_under_Signal_Temporal_Logic_Specifications.pdf) | 44 | 공개 원문 다운로드 |
| [P27](PAPERS.md#p27) | Recent algorithmic advances in simple temporal networks with uncertainty: From faster controllability checking to faster execution | 미확보 | — | 접근 상태는 위 설명 참고 |
| [P28](PAPERS.md#p28) | Assignment-Preserving Replanning for Dynamic Task Allocation in Multi-UAV Systems | [열기](pdfs/P28_2026_Assignment_Preserving_Replanning_for_Dynamic_Task_Allocation_in_Multi_UAV_Systems.pdf) | 45 | 공개 원문 다운로드 |
| [P29](PAPERS.md#p29) | Concurrent Planning and Execution in Lifelong Multi-Agent Path Finding with Delay Probabilities | [열기](pdfs/P29_2025_Concurrent_Planning_and_Execution_in_Lifelong_Multi_Agent_Path_Finding_with_Delay_Probabilities.pdf) | 8 | 공개 원문 다운로드 |
| [P30](PAPERS.md#p30) | Planning with Concurrency under Resources and Time Uncertainty | [열기](pdfs/P30_2010_Planning_with_Concurrency_under_Resources_and_Time_Uncertainty.pdf) | 6 | 공개 원문 다운로드 |
| [P31](PAPERS.md#p31) | Prottle: A Probabilistic Temporal Planner | [열기](pdfs/P31_2005_Prottle_A_Probabilistic_Temporal_Planner.pdf) | 6 | 공개 원문 다운로드 |
| [P32](PAPERS.md#p32) | Planning, Execution, and Adaptation for Multi-Robot Systems using Probabilistic and Temporal Planning | [열기](pdfs/P32_2022_Planning_Execution_and_Adaptation_for_Multi_Robot_Systems_using_Probabilistic_and_Temporal_Planning.pdf) | 9 | 공개 원문 다운로드 |
| [P33](PAPERS.md#p33) | Temporal Planning with Incomplete Knowledge and Perceptual Information | [열기](pdfs/P33_2022_Temporal_Planning_with_Incomplete_Knowledge_and_Perceptual_Information.pdf) | 17 | 기존 로컬 자료 |
| [S01](PAPERS.md#s01) | Automated Planning for Robotics | 미확보 | — | 접근 상태는 위 설명 참고 |
| [S02](PAPERS.md#s02) | Model-based AI planning and execution platforms for robotics | [열기](pdfs/S02_2025_Model_based_AI_planning_and_execution_platforms_for_robotics.pdf) | 17 | Public author preprint arXiv:2505.04493; preprint title uses Systems, journal title uses platforms. |
| [P34](REPLANNING_AND_REPAIR.md#p34) | Dynamic Online Planning and Scheduling Using a Static Invariant-Based Evaluation Model | [열기](pdfs/P34_2013_Dynamic_Online_Planning_and_Scheduling_Using_a_Static_Invariant_Based_Evaluation_Model.pdf) | 9 | 공개 원문 다운로드 |
| [P35](REPLANNING_AND_REPAIR.md#p35) | Temporal Plan Quality Improvement and Repair using Local Search | [열기](pdfs/P35_2014_Temporal_Plan_Quality_Improvement_and_Repair_using_Local_Search.pdf) | 10 | 공개 원문 다운로드 |
| [P36](REPLANNING_AND_REPAIR.md#p36) | Plan commitment: Replanning versus plan repair | [열기](pdfs/P36_2023_Plan_commitment_Replanning_versus_plan_repair.pdf) | 19 | University repository author manuscript; publisher version is identified by DOI. |
| [P37](REPLANNING_AND_REPAIR.md#p37) | Hybrid planning and distributed iterative repair for multi-robot missions with communication losses | [열기](pdfs/P37_2020_Hybrid_planning_and_distributed_iterative_repair_for_multi_robot_missions_with_communication_losses.pdf) | 29 | HAL author manuscript, 29 PDF pages including repository cover; journal volume year 2020, first online 2019. Author name follows publisher/manuscript (Barbier), not HAL cover (Barbieri). |
| [P38](REPLANNING_AND_REPAIR.md#p38) | Autonomous Recovery from Spacecraft Plan Failures by Regulatory Repair While Retaining Operability | [열기](pdfs/P38_2022_Autonomous_Recovery_from_Spacecraft_Plan_Failures_by_Regulatory_Repair_While_Retaining_Operability.pdf) | 18 | 공개 원문 다운로드 |
| [P39](REPLANNING_AND_REPAIR.md#p39) | Robustness Envelopes for Temporal Plans | [열기](pdfs/P39_2019_Robustness_Envelopes_for_Temporal_Plans.pdf) | 8 | 공개 원문 다운로드 |
| [P40](REPLANNING_AND_REPAIR.md#p40) | Efficient Anytime Computation and Execution of Decoupled Robustness Envelopes for Temporal Plans | [열기](pdfs/P40_2021_Efficient_Anytime_Computation_and_Execution_of_Decoupled_Robustness_Envelopes_for_Temporal_Plans.pdf) | 14 | Author-hosted preprint of the TIME 2021 paper, as stated on the first page. |
| [P41](REPLANNING_AND_REPAIR.md#p41) | Janeway: A Temporally Flexible Plan Executive | [열기](pdfs/P41_2026_Janeway_A_Temporally_Flexible_Plan_Executive.pdf) | 3 | System demonstration paper, not a main-track full paper. Author spelling follows the PDF; program page spells Misquita. |
| [P42](REPLANNING_AND_REPAIR.md#p42) | Temporal State-Aware Task Replanning for Multi-UAV Coordination | [열기](pdfs/P42_2026_Temporal_State_Aware_Task_Replanning_for_Multi_UAV_Coordination.pdf) | 14 | 공개 원문 다운로드 |
| [P43](REPLANNING_AND_REPAIR.md#p43) | Heterogeneous Multirobot Task Allocation for Long-Endurance Missions in Dynamic Scenarios | [열기](pdfs/P43_2025_Heterogeneous_Multirobot_Task_Allocation_for_Long_Endurance_Missions_in_Dynamic_Scenarios.pdf) | 20 | Author-hosted preprint; the published title uses Multirobot while this preprint uses Multi-robot. |
| [P44](REPLANNING_AND_REPAIR.md#p44) | An Open-Source Framework for Closed-Loop Multi-UAV Planning and Execution | [열기](pdfs/P44_2026_An_Open_Source_Framework_for_Closed_Loop_Multi_UAV_Planning_and_Execution.pdf) | 3 | System demonstration paper, not a main-track full paper. |
| [P45](REPLANNING_AND_REPAIR.md#p45) | Plan Stability: Replanning versus Plan Repair | [열기](pdfs/P45_2006_Plan_Stability_Replanning_versus_Plan_Repair.pdf) | 10 | 공개 원문 다운로드 |
| [P46](REPLANNING_AND_REPAIR.md#p46) | Olisipo: A Probabilistic Approach to the Adaptable Execution of Deterministic Temporal Plans | [열기](pdfs/P46_2021_Olisipo_A_Probabilistic_Approach_to_the_Adaptable_Execution_of_Deterministic_Temporal_Plans.pdf) | 15 | 공개 원문 다운로드 |
| [P47](REPLANNING_AND_REPAIR.md#p47) | Precomputing Multi-Agent Path Replanning Using Temporal Flexibility | [열기](pdfs/P47_2026_Precomputing_Multi_Agent_Path_Replanning_Using_Temporal_Flexibility.pdf) | 11 | arXiv v4 corrects code/results relative to SoCS 2026 proceedings, as explained in the author comments. Adjacent MAPF/path-replanning setting, not a general symbolic temporal planner. |

## 재수집과 기록

이 폴더에서 실행한다. Python 3, curl, Poppler(`pdfinfo`, `pdftotext`, `pdfseparate`, `pdfunite`)와 네트워크가 필요하다. 기존 정상 PDF는 다시 받지 않는다.

```bash
python3 _tools/download.py
# 확인된 다른 공개 PDF 주소로 재시도
python3 _tools/download.py --only P27 --extra-url P27 PUBLIC_PDF_URL
```

- [sources.json](_metadata/sources.json): 수집 대상, 공개 주소, 기존 자료와 판본 정보.

- [downloads.json](_metadata/downloads.json): 실제 확보 여부, 출처, 쪽 수, 크기, SHA-256, 실패·재시도 기록.

PDF는 저장소의 기존 `*.pdf` ignore 규칙에 따라 로컬에 보관한다.

