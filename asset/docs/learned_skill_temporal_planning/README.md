# 실행 데이터 기반 Skill 모델과 Temporal Planning

조사일: **2026-10-14**

**실행 데이터로 얻은 skill의 시간·성공 가능성을 이용해 순서·동시성·재계획을 결정하는 temporal planning**의 관련 문헌을 모았다. Planning을 연구의 중심으로 두고, 로봇 skill이나 VLA를 실행 모델·수행기로 연결하는 방향을 검토한다.

- [논문별 정리](PAPERS.md): 11편의 목적, 학습 대상, planning 연결, 확인 범위와 우리 주제와의 차이.
- [서지 기록](references.bib): 제목·저자·연도·출처. 공개 원고와 학회 출판 연도가 다른 경우를 표시했다.
- [기존 temporal planning 문헌](../README.md#기초-문헌-모음): STN/STNU, 온라인 실행, 부분 관측, 멀티로봇의 기본 자료.

## 1. 먼저 확인된 선행연구

**실행 경험에서 시간·실패 모델을 얻어 planning에 쓰는 발상에는 직접적인 선행연구가 있다.** 평균 수행시간과 동시 작업의 영향은 [Sandrini 등의 연구](https://arxiv.org/abs/2210.11660), 예상 수행시간과 실패 확률의 학습은 [Belker 등의 연구](https://doi.org/10.1016/S0921-8890(02)00163-X)에서 다룬다.

따라서 현재는 이 방향의 독창성을 확정하는 단계가 아니라, 어떤 모델·의사결정·실행 피드백을 추가로 다룰지 확인하는 단계다. 아래는 1차 선별 목록이며 전수조사가 아니다. 논문별 확인 범위는 [PAPERS.md](PAPERS.md)에 기록했다.

## 2. 논문 지도

| ID | 문헌 · 연도 | 실행·학습 모델 | Planning과의 연결 |
|---|---|---|---|
| [R01](PAPERS.md#r01) | Sandrini — Duration & Synergy · 2022 | 실행에서 평균 시간과 동시 작업의 영향 학습 | 어떤 작업을 같이 수행할지, 할당·전체 시간에 반영 |
| [R02](PAPERS.md#r02) | Belker — Navigation Action Models · 2002 | 경험에서 실패 확률·예상 수행시간 모델 학습 | MDP 기반 navigation 실행 행동 선택 |
| [R03](PAPERS.md#r03) | Wang — Compositional Skill Models · 2020 | 데이터에서 skill의 효과가 성립하는 조건 학습 | 학습된 조건·연속 파라미터를 TAMP에서 사용 |
| [R04](PAPERS.md#r04) | Schwenkel — Probabilistic Manipulation Skills · CoRL 2019 / PMLR 2020 | 시연에서 skill의 전제·효과·confidence 학습 | 주어진 skill sequence의 연속 파라미터 최적화 |
| [R05](PAPERS.md#r05) | ScheduleStream · ICRA 2026 | 파라미터에 따른 지속시간과 연속 샘플러 | 비동기 시작·병렬 실행을 포함한 TAMP·scheduling |
| [R06](PAPERS.md#r06) | Faroni — Dynamic Human–Robot TAMP · 2023 공개 원고 | 지속시간 변동과 기하학적 실행 가능성 | Timeline planning과 online motion planning 결합 |
| [R07](PAPERS.md#r07) | Brooks — Probabilistic Temporal Robustness · 2015 | 불확실한 지속시간의 확률분포 | 시간 제약을 만족할 확률로 temporal plan 평가 |
| [R08](PAPERS.md#r08) | Street — Proactive MRTA · 2024 | 작업 발생 시공간과 이동시간의 확률 모델 | 선제 할당·관측에 따른 재할당 |
| [R09](PAPERS.md#r09) | Schnyder — Stochastic Skills · 2026 preprint | 불확실한 skill 시간·궤적 | MDP 기반 반응적 멀티로봇 coordination |
| [R10](PAPERS.md#r10) | STeP · 2026 preprint | 시간·공간·논리 요구의 명시적 명세 | 실행 모니터링과 재계획 피드백 |
| [R11](PAPERS.md#r11) | SayCan · 2022 | 학습된 skill의 value function | 언어의 적절성과 실행 가능성에 근거한 skill 선택 |

위 표의 ‘실행·학습 모델’에는 데이터를 학습하는 방법과 이미 주어진 모델을 소비하는 방법이 함께 있다. **R05·R07처럼 시간 모델을 이용하는 논문을 곧바로 실행 데이터 학습 논문으로 분류하지 않는다.** R10·R11은 foundation model과 실행을 연결하는 인접 문헌이다.

## 3. 우선 읽을 순서

| 순서 | 논문 | 확인할 질문 |
|---|---|---|
| 1 | R01 · Duration & Synergy | 실행 로그에서 시간을 어떻게 얻으며, 동시 작업이 시간을 바꾸는 것을 어떻게 모델링하는가? |
| 2 | R02 · Navigation Action Models | 시간과 실패 확률이 함께 있을 때 행동 선택은 어떻게 달라지는가? |
| 3 | R05 · ScheduleStream | 지속시간·연속 파라미터·병렬 실행을 하나의 planning 문제로 어떻게 표현하는가? |
| 4 | R04 · Probabilistic Manipulation Skills | 시연으로 얻은 confidence는 실제 성공 확률과 어떻게 다른가? |
| 5 | R07 · Probabilistic Temporal Robustness | 평균 시간만 쓰는 계획과 시간 제약 만족 확률을 보는 계획은 어떻게 다른가? |

내일 미팅에서 방향만 설명한다면 R01·R02·R05부터 본다. 이후 학습된 skill 모델은 R03·R04, 실행 불확실성과 적응은 R06·R08·R09, 명세·foundation model 연결은 R10·R11로 확장한다.

## 4. 혼동하지 않을 개념

| 개념 | 뜻 | 이번 주제에서의 주의점 |
|---|---|---|
| Skill 수행시간 | 물리적인 skill이 완료되는 데 걸리는 시간 | 모델의 token/sec·명세 생성 시간과 별도 |
| 평균 시간 / 시간 분포 | 대표 수행시간 / 지연의 변동까지 나타내는 모델 | 평균만으로 deadline 만족 확률을 정할 수 없음 |
| Skill 성공 확률 | 특정 상태·조건에서 skill 효과가 실제로 달성될 가능성 | 관측 성공·실패와 확률값의 일치 여부를 평가해야 함 |
| Confidence / value | 시연 유사도나 학습된 수행 가치 등 | 별도의 근거 없이 보정된 성공 확률로 읽지 않음 |
| Temporal plan의 robustness | 시간 불확실성 아래 계획의 시간 제약이 만족될 가능성 | 집기 실패 등 skill 자체의 실패와 구분 |
| 관측 후 적응 | 지연·실패·환경 변화에 대응해 일정·행동을 바꾸는 것 | 재계획, 재스케줄링, 반응적 정책 중 무엇인지 명시 |

R04는 confidence가 정확한 성공 확률이 아니라고 본문에서 명시한다. R07의 성공 가능성은 probabilistic temporal plan의 시간 제약 만족 관점이다. [R04 본문 · 4~5절](https://proceedings.mlr.press/v100/schwenkel20a/schwenkel20a.pdf), [R07 공식 초록](https://ojs.aaai.org/index.php/AAAI/article/view/9663)

## 5. 관련 연구를 읽으며 남길 질문

다음은 문헌에서 이미 해결됐다고 주장하는 내용이 아니라, 우리 문제를 좁히기 위한 검토 질문이다.

- **모델:** 상태·물체·실행 파라미터·동시 작업에 따라 시간과 결과가 어떻게 달라지는가? 평균을 쓸 것인가, 분포를 쓸 것인가?
- **연결:** 학습 결과를 duration, precondition/effect, 비용, 확률 전이, 연속 파라미터 제약 중 어떤 형태로 planner에 전달하는가?
- **의사결정:** 작업 순서뿐 아니라 시작 시점·동시성·공유 자원·skill 대안을 선택하는가?
- **피드백:** 작업이 오래 걸리고 있다는 사실만으로 남은 시간 추정을 바꾸는가? 실패 후 어떤 계획·일정을 수정하는가?
- **데이터:** 성공 사례 외에 실패·중단·timeout 기록도 있는가? 새로운 scene·object·skill 조합에 일반화하는가?
- **평가:** 모델 예측이 좋아졌는지와 planner의 결과가 좋아졌는지를 구분하는가? Makespan, deadline·제약 만족, task 성공, 재계획 비용을 함께 보는가?

차별화 후보는 동시성에 따른 시간·성공 모델, 모델 불확실성을 고려한 계획, 실행 중 모델 갱신과 재계획의 결합이다. 각각의 기존 해결 범위는 추가 본문 검토가 필요하다.

## 6. 기존 자료와 이어 읽기

- R08은 기존 목록의 M05다. [기존 문헌 설명](../literature/SOURCES.md#m05--right-place-right-time-proactive-multi-robot-task-allocation-under-spatiotemporal-uncertainty)과 [로컬 PDF](../literature/06_Multi_Robot_Allocation_and_Scheduling/M05_2024_Street_Proactive_MRTA.pdf)를 활용한다.
- 시간 불확실성과 실행 가능성은 기존 [Temporal Uncertainty](../literature/04_Temporal_Uncertainty/README.md), 관측·belief는 [Partial Observability](../literature/05_Partial_Observability/README.md)와 연결한다.
- 새 문헌의 원문은 각 논문의 공식 출처로 연결했다. 이번 정리는 문헌 조사이며 논문 구현·성능 재현은 수행하지 않았다.
