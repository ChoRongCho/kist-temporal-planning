# 논문별 정리

조사 기준일: 2026-10-14. **확인한 내용**과 **우리 연구에 연결할 질문**을 구분한다. 확인 범위가 초록인 항목은 본문 전체를 읽은 것으로 간주하지 않는다.

<a id="r01"></a>
## R01 · Learning Action Duration and Synergy in Task Planning for Human-Robot Collaboration

- **저자·발표:** Samuele Sandrini, Marco Faroni, Nicola Pedrocchi · IEEE ETFA 2022.
- **출처:** [arXiv](https://arxiv.org/abs/2210.11660), [DOI](https://doi.org/10.1109/ETFA52439.2022.9921721), [본문](https://arxiv.org/pdf/2210.11660).
- **문제:** 동시에 일하는 다른 agent 때문에 작업시간이 달라지는 상황에서 좋은 할당·계획을 찾는다.
- **학습:** 과거 실행의 시간과 겹침 정보를 이용해 평균 지속시간과 작업 쌍의 synergy 계수를 추정한다. 계수 추정은 회귀 문제로 구성한다.
- **Planning 연결:** 동시 작업에 따른 시간 변화를 작업 할당·전체 수행시간 목적에 반영한다. 실행이 쌓이면 추정을 반복적으로 갱신하는 사용 방식도 설명한다.
- **실험:** 사람과 로봇이 공유 공간에서 pick-and-place하는 시뮬레이션. 근접 작업에 따른 로봇 감속을 다룬다.
- **확인 범위:** 초록과 본문 II~IV절, PDF 2~4쪽.
- **우리 주제와의 관계:** 시간 학습과 동시성의 직접 선행연구다. 성공·실패 로그 저장과 성공 확률 모델의 학습은 서로 다른 사항이므로, 이 논문이 두 확률 모델까지 제안한다고 확대 해석하지 않는다.

<a id="r02"></a>
## R02 · Learning action models for the improved execution of navigation plans

- **저자·발표:** Thorsten Belker, Michael Beetz, Armin B. Cremers · Robotics and Autonomous Systems 38(3–4), 137–148, 2002.
- **출처:** [DOI](https://doi.org/10.1016/S0921-8890(02)00163-X), [출판사 초록·본문 preview](https://www.sciencedirect.com/science/article/abs/pii/S092188900200163X).
- **문제:** 전역 navigation 계획을 현장의 로컬 행동으로 어떻게 실행할 것인가?
- **학습:** 실행 경험으로 navigation 행동의 실패 확률과 예상 수행시간에 관한 모델을 얻는다. 신경망·회귀트리를 사용한다.
- **Planning 연결:** MDP에서 유도한 행동 선택 함수가 학습 모델을 이용해 빠르고 신뢰할 수 있는 실행 행동을 고른다.
- **실험:** 시뮬레이션과 RWI B21 이동 로봇.
- **확인 범위:** 출판사 검색 결과에 제공된 초록·서론 preview와 서지. 원문 전체는 미검토.
- **우리 주제와의 관계:** 시간·실패 모델을 경험에서 학습해 의사결정에 쓰는 직접 선행연구다. 조작 skill의 병렬 scheduling으로 넓힐 때 무엇이 추가되는지 비교할 대상이다.

<a id="r03"></a>
## R03 · Learning compositional models of robot skills for task and motion planning

- **저자·발표:** Zi Wang, Caelan Reed Garrett, Leslie Pack Kaelbling, Tomás Lozano-Pérez · IJRR 2020. 확인한 arXiv 판본은 2021년 개정본.
- **출처:** [arXiv 및 출판 정보](https://arxiv.org/abs/2006.06444).
- **문제:** 여러 primitive를 새 조합으로 사용해 긴 조작 작업을 수행한다.
- **학습:** 적은 실행 예제로 skill 효과가 성립하는 조건을 Gaussian process와 능동 학습·sampling으로 모델링한다.
- **Planning 연결:** TAMP가 학습된 조건과 연속 제어 파라미터 후보를 사용하고, 이를 motion planner의 목표로 전달한다.
- **실험:** 시뮬레이션과 실제 조작 작업.
- **확인 범위:** 저자 arXiv 초록·서지.
- **우리 주제와의 관계:** 학습된 skill 모델을 planner에 전달하는 연결 구조의 주요 문헌이다. 명시적인 시간 분포와 병렬 scheduling의 범위는 추가 본문 검토 대상이다.

<a id="r04"></a>
## R04 · Optimizing Sequences of Probabilistic Manipulation Skills Learned from Demonstration

- **저자·발표:** Lukas Schwenkel, Meng Guo, Mathias Bürger · CoRL 2019, PMLR 100:273–282, 출판 2020.
- **출처:** [학회·서지](https://proceedings.mlr.press/v100/schwenkel20a.html), [본문](https://proceedings.mlr.press/v100/schwenkel20a/schwenkel20a.pdf).
- **학습:** 소수 시연으로 task-parameterized skill, 전제·효과와 실행 confidence를 구성한다.
- **Planning 연결:** 주어진 skill sequence에서 물체 배치 등 연속 파라미터를 최적화한다. 앞 skill이 바꾼 상태를 뒤 skill의 confidence 계산에 반영한다.
- **실험:** 7자유도 로봇 팔의 조작·조립 작업.
- **확인 범위:** 초록, 본문 4.2~5절과 Algorithm 1, PDF 5~7쪽.
- **핵심 구분:** 본문은 confidence가 확률밀도에 기반한 상대 척도이며, 새 상황의 정확한 성공률을 직접 알려주는 확률은 아니라고 명시한다. Algorithm 1은 skill sequence를 입력으로 받는다.
- **우리 주제와의 관계:** 학습된 skill의 전제·효과와 연결 가능성을 읽을 때 중요하다. confidence 기반 파라미터 최적화를 곧바로 순서·시작 시점·동시성의 최적화로 해석하지 않는다.

<a id="r05"></a>
## R05 · ScheduleStream: Temporal Planning with Samplers for GPU-Accelerated Multi-Arm Task and Motion Planning & Scheduling

- **저자·발표:** Caelan Garrett, Fabio Ramos · ICRA 2026. 최초 preprint는 2025년, 확인 판본은 2026-05-28 v2.
- **출처:** [논문](https://arxiv.org/abs/2511.04758), [공식 프로젝트](https://schedulestream.github.io/), [공식 코드](https://github.com/NVlabs/ScheduleStream).
- **모델:** 연속 파라미터에 따라 지속시간이 정해지는 hybrid durative action과 sampling 연산을 결합한다.
- **Planning 연결:** 비동기 시작·병렬 arm motion이 가능한 계획과 일정을 생성한다. 연속 공간의 motion·할당·타이밍을 함께 고려한다.
- **실험:** 시뮬레이션 비교와 실제 양팔 로봇 작업을 보고한다.
- **확인 범위:** arXiv 초록·학회 정보, 공식 프로젝트 설명과 코드 공개 여부.
- **우리 주제와의 관계:** temporal planning·motion sampling·scheduling을 결합하는 주요 기반이다. 확인한 설명만으로 실행 로그에서 지속시간 분포·실패 확률을 학습하는 방법까지 포함한다고 판단하지 않는다.

<a id="r06"></a>
## R06 · Optimal task and motion planning and execution for human-robot multi-agent systems in dynamic environments

- **저자:** Marco Faroni, Alessandro Umbrico, Manuel Beschi, Andrea Orlandini, Amedeo Cesta, Nicola Pedrocchi.
- **판본:** IEEE Transactions on Cybernetics에 2023년 채택됐다고 표시된 공개 원고. 정식 권·호 출판 연도는 여기서 별도로 확정하지 않았다.
- **출처:** [arXiv](https://arxiv.org/abs/2303.14874), [DOI](https://doi.org/10.1109/TCYB.2023.3263380), [본문](https://arxiv.org/pdf/2303.14874).
- **Planning 연결:** 상위 timeline planner가 시간 변동·할당을 다루고, 하위 online motion planner가 기하학적인 실현을 선택한다. 추상 task와 실제 action을 분리한다.
- **실험:** 모자이크 조립. 검토한 실험 설명에서는 인간 작업자를 mannequin으로 모델링하며, 실제 인간 작업자 검증은 후속 과제로 둔다.
- **확인 범위:** 초록, 실험 설명 VII절과 결론 VIII절, PDF 7~11쪽.
- **우리 주제와의 관계:** 시간 제약과 motion 실행을 분리해 연결하는 구조를 참고할 수 있다. 실행 경험으로 모델을 개선하는 learning은 결론에서 향후 과제로 설명한다. R01의 시간·synergy 학습을 참고 문헌으로 연결한다.

<a id="r07"></a>
## R07 · Robustness in Probabilistic Temporal Planning

- **저자·발표:** Jeb Brooks, Emilia Reed, Alexander Gruver, James Boerkoel · AAAI 2015.
- **출처:** [학회 공식 문서](https://ojs.aaai.org/index.php/AAAI/article/view/9663), [DOI](https://doi.org/10.1609/aaai.v29i1.9663).
- **모델:** 행동의 불확실한 지속시간을 확률밀도함수로 표현한다.
- **Planning 연결:** temporal plan의 성공 가능성을 robustness라는 척도로 평가한다. 시간적 flexibility만 보는 방법과 비교한다.
- **실험:** 멀티로봇 temporal planning 평가.
- **확인 범위:** 학회 공식 초록·서지.
- **우리 주제와의 관계:** 학습한 시간 분포로 계획을 평가할 때의 이론적 연결점이다. 시간 제약 만족 확률과 조작 skill의 자체 실패 확률은 구분해야 한다. 분포 학습의 데이터·추정 방법은 추가 검토 대상이다.

<a id="r08"></a>
## R08 · Right Place, Right Time: Proactive Multi-Robot Task Allocation Under Spatiotemporal Uncertainty

- **저자·발표:** Charlie Street, Bruno Lacerda, Manuel Mühlig, Nick Hawes · JAIR 79, 137–171, 2024.
- **출처:** [저자 공개 원고](https://www.robots.ox.ac.uk/~nickh/papers/street24jair.pdf), [기존 로컬 PDF](../literature/06_Multi_Robot_Allocation_and_Scheduling/M05_2024_Street_Proactive_MRTA.pdf).
- **모델:** 작업이 언제·어디서 발생할지 CTMC로 나타내고, 이동시간도 분포로 표현한다.
- **Planning 연결:** 요청 전에 로봇을 선제 할당하고, 관측으로 모델 정보가 바뀌면 재할당한다. 목적은 작업 발생부터 서비스 시작까지의 기대 대기시간 감소다.
- **실험:** 시뮬레이션.
- **확인 범위:** 초록·서지, 2.2절 및 3절의 모델 정의.
- **우리 주제와의 관계:** 확률 모델을 소비하는 할당과 실행 중 갱신의 참고 사례다. 핵심 불확실성은 작업 발생·이동이며, 조작 skill의 성공 확률 학습과 동일한 문제는 아니다. 기존 문헌 ID는 M05다.

<a id="r09"></a>
## R09 · Multi-Robot Multi-Goal Motion Planning with Stochastic Skills

- **저자·판본:** William Schnyder, Valentin N. Hartmann, Stelian Coros · 2026-10-06 공개 preprint. 확인 페이지에 학회 게재 정보는 없다.
- **출처:** [arXiv](https://arxiv.org/abs/2610.07784), [저자 프로젝트·코드 안내](https://vhartmann.com/stochastic-skills).
- **모델:** skill의 변동 수행시간과 불확실한 연속 궤적을 multi-modal composite roadmap의 MDP에 연결한다.
- **Planning 연결:** 다른 로봇의 skill 실행에 반응해 움직임을 조정하는 정책을 구한다. 사후 scheduling과 구분되는 planning 시점의 uncertainty 처리를 강조한다.
- **확인 범위:** 저자 arXiv 초록·서지와 프로젝트 페이지.
- **우리 주제와의 관계:** 불확실한 skill과 동시 실행의 가까운 최신 문헌이다. skill 불확실성 모델을 실제 데이터에서 학습하는지, 어떤 실패·자원 조건을 다루는지는 본문 검토가 필요하다.

<a id="r10"></a>
## R10 · STeP: Signal Temporal Logic for Precise Specifications for Action Generation with Vision Language Models

- **저자·판본:** Kasra Torshizi, Anukriti Singh, Sidharth Mathur, Khuzema Habib, Leo Du, Pratap Tokekar · 2026 preprint. 확인 판본은 2026-09-28 v2.
- **출처:** [arXiv](https://arxiv.org/abs/2607.18580).
- **모델:** 시간·공간·논리 요구를 Signal Temporal Logic(STL) 명세로 표현한다.
- **Planning 연결:** 고수준 언어 reasoning과 하위 실행 사이의 명세를 분해·검사하고, 실행 중 모니터링 결과를 재계획에 전달한다.
- **실험:** LIBERO 계열 benchmark와 실제 tabletop 작업을 보고한다.
- **확인 범위:** 저자 arXiv 초록·판본 정보.
- **우리 주제와의 관계:** VLA 등과 비교하면서 명시적 시간·논리 요구를 실행에 연결하는 인접 문헌이다. skill 시간·성공 분포의 데이터 학습과 scheduling은 별도로 확인해야 한다.

<a id="r11"></a>
## R11 · Do As I Can, Not As I Say: Grounding Language in Robotic Affordances — SayCan

- **저자·발표:** Michael Ahn 외 · CoRL 2022.
- **출처:** [arXiv](https://arxiv.org/abs/2204.01691), [공식 코드·설명](https://github.com/google-research/google-research/blob/master/saycan/README.md), [학회 원고](https://openreview.net/pdf?id=bdHkMjBJG_w).
- **모델:** 미리 학습한 skill의 value function으로 현재 환경에서의 실행 가능성을 제공한다.
- **Planning 연결:** 언어 모델의 작업 적절성과 skill의 수행 가능성을 결합해 다음 skill을 선택한다.
- **실험:** 실제 이동형 조작 로봇과 공개된 tabletop 예제.
- **확인 범위:** arXiv 초록, 공식 저장소 설명, 학회 원고의 발표 정보.
- **우리 주제와의 관계:** 언어–skill 모델 연결의 비교 대상으로 유용하다. 긴 작업 지시를 다룬다는 사실만으로 명시적인 durative action·시간창·병렬 scheduling을 다룬다고 해석하지 않는다. value를 실제 성공 확률로 사용할 때도 정의와 보정을 확인해야 한다.
