# Potential Heuristics 문헌 40편 리뷰

[문헌 목록과 서지](../02_literature/16_Potential_Heuristics/README.md) · [12월 21일 연구노트](../04_연구노트/20261221.md) · [리뷰 읽기 안내](01_읽기_안내.md)

**두 상태의 모든 feature 값이 같으면 weight를 어떻게 조정해도 potential은 같다.** 따라서 반복 행동을 분석할 때는 먼저 휴리스틱이 같은 작업 상태에서 남은 시간의 차이를 구별할 수 있는지 확인한다. 두 상태를 구별할 수 있더라도 남은 비용의 하한을 최대화하는 것과 진척하는 action을 우선하는 것은 서로 다른 목표다.

이번 리뷰는 [수집 기록](../02_literature/16_Potential_Heuristics/downloads.json)의 PH01–PH40을 다룬다. PH01–21은 potential 자체를 다룬 21편, PH22–27은 적용·비교·이론적 관계를 다룬 6편, PH28–40은 관련 방법을 다룬 13편이다. PH03은 PH10과 PH11을 통합·확장한 저널판이므로 같은 결과를 독립된 세 번의 검증으로 세지 않는다. PH15와 PH29의 쪽수는 보관한 저자 공개본 기준이다. 워크숍 자료와 서지만 확보한 문헌은 제외했다.

## 문헌 번호로 찾기

| 검토 범위 | 해당 문헌 |
|---|---|
| Potential 직접 연구 | [PH01](#ph01) · [PH02](#ph02) · [PH03](#ph03) · [PH04](#ph04) · [PH05](#ph05) · [PH06](#ph06) · [PH07](#ph07) |
|  | [PH08](#ph08) · [PH09](#ph09) · [PH10](#ph10) · [PH11](#ph11) · [PH12](#ph12) · [PH13](#ph13) · [PH14](#ph14) |
|  | [PH15](#ph15) · [PH16](#ph16) · [PH17](#ph17) · [PH18](#ph18) · [PH19](#ph19) · [PH20](#ph20) · [PH21](#ph21) |
| 적용·비교·이론적 관계 | [PH22](#ph22) · [PH23](#ph23) · [PH24](#ph24) · [PH25](#ph25) · [PH26](#ph26) · [PH27](#ph27) |
| 관련 방법과 수학적 배경 | [PH28](#ph28) · [PH29](#ph29) · [PH30](#ph30) · [PH31](#ph31) · [PH32](#ph32) · [PH33](#ph33) · [PH34](#ph34) |
|  | [PH35](#ph35) · [PH36](#ph36) · [PH37](#ph37) · [PH38](#ph38) · [PH39](#ph39) · [PH40](#ph40) |

## 질문에 따른 읽기 순서

| 질문 | 먼저 읽을 논문 | 확인할 차이 |
|---|---|---|
| Weight는 어떻게 계산하는가? | [PH20](#ph20) → [PH21](#ph21) → [PH02](#ph02) | LP의 제약, 목적함수, 탐색에 실제 전달되는 값 |
| Fourier expansion은 무엇을 유일하게 만드는가? | [PH01](#ph01) → [PH13](#ph13) | 함수가 주어진 경우의 계수와 함수를 찾는 문제 |
| 왜 반복을 막기 어려운가? | [PH18](#ph18) → [PH14](#ph14) → [PH09](#ph09) | 개선되는 후속 상태의 존재, dead end 회피, 두 성질을 갖춘 함수의 합성 |
| 어떤 feature를 추가할 것인가? | [PH17](#ph17) → [PH06](#ph06) → [PH04](#ph04) | 단일 fact의 한계, conjunction 선택 비용, 필요한 최소 차원 |
| 확률적 전이는 식의 어디에 들어가는가? | [PH07](#ph07) → [PH40](#ph40) → [PH39](#ph39) | 후속 상태 값의 기대값과 action 사용 횟수의 기댓값 |
| 언제 dead end라고 확정할 수 있는가? | [PH08](#ph08) → [PH27](#ph27) → [PH36](#ph36) | 분리 조건, 검증 가능한 증명, 학습한 분류의 차이 |
| 평가가 정확해지면 탐색도 좋아지는가? | [PH37](#ph37) → [PH33](#ph33) → [PH34](#ph34) | 표현 비용, 상태 순위, 반복되는 LP 계산 비용 |

각 논문 제목은 출판 기록으로 연결된다. **PDF 쪽수는 파일 첫 장을 1쪽으로 센다.** 본문은 원문이 다룬 문제와 결과를 정리하며, 절 끝의 **우리 연구에 적용할 때**는 temporal MDP에 대한 해석이다. 논문에서 보고한 수치는 해당 논문의 실험 조건에만 해당한다.

<a id="weights"></a>

## 1. Weight를 구할 때 무엇을 제한하고 무엇을 최대화하는가?

고전 계획에서는 상태 $s$를 평가할 때 남은 최적 비용 $h^*(s)$을 추정한다. 비용이 작을수록 목표에 가깝다. 상태의 참·거짓 특성을 나타내는 feature를 $\phi_i(s)$, 그 계수를 $w_i$라 두면 potential은 다음과 같다.

$$
h_w(s)=\sum_{i=1}^{m}w_i\phi_i(s).
$$

이 절에서 **차원**은 한 feature가 동시에 요구하는 fact의 최대 개수다. 전체 feature가 1,000개여도 각각 하나의 fact만 검사하면 1차원이다. 여러 fact가 모두 참일 때만 1이 되는 조건을 conjunction이라 한다.

<a id="ph20"></a>

### PH20 · 같은 action의 비용을 여러 추정값에 어떻게 나눌까?

[From Non-Negative to General Operator Cost Partitioning](https://doi.org/10.1609/aaai.v29i1.9668)

Pommerening · Helmert · Röger · Seipp · AAAI 2015 · [PDF 5–7쪽](../02_literature/16_Potential_Heuristics/papers/PH20_pommerening2015CostPartitioning.pdf#page=5) · [공개 원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-aaai2015.pdf#page=5)

여러 하한을 그냥 더하면 같은 action의 비용을 여러 번 셀 수 있다. 저자들은 각 부분 문제에 배정하는 비용에 음수도 허용하되, action별 배정 총합이 원래 비용을 넘지 않게 했다. 이 연구에서 **fact별 weight의 합**으로 상태를 평가하는 potential heuristic을 도입했다.

초기 상태를 $s_0$, 목표 상태 집합을 $G$, 결정론적 전이를 $s\xrightarrow{a}s'$, action 비용을 $c(a)$로 쓰자. 원 논문의 Definition 4를 상태와 전이 수준에서 쓰고, 논문 실험에서 선택한 목적함수를 쓰면 다음과 같다.

$$
\begin{aligned}
\max_w\quad & h_w(s_0)\\
\text{subject to}\quad & h_w(g)\le 0 && (g\in G),\\
 & h_w(s)-h_w(s')\le c(a) && (s\xrightarrow{a}s').
\end{aligned}
$$

첫 제약은 goal-awareness, 두 번째는 consistency다. 전이 부등식을 목표까지 더하면 중간 상태의 값은 소거되고 시작 값은 그 경로의 비용 이하가 된다. 원문은 전후 값이 바뀌는 변수만 남겨 operator 단위로 선형계획법(Linear Programming, LP) 제약을 만든다. 이때 목표 상태는 하나이고 각 operator가 바꾸는 변수의 이전 값도 전제조건에 지정돼 있다고 가정한다. 이 가정 아래 단일 fact를 feature로 사용하면 초기 상태의 최댓값은 state equation heuristic과 일치한다. 같은 weight를 다른 상태에도 쓰면 매번 LP를 풀 필요가 없지만, 그 상태에서도 최댓값을 준다는 보장은 없다.

<a id="ph21"></a>

### PH21 · 어떤 상태에서 하한을 크게 만들 것인가?

[New Optimization Functions for Potential Heuristics](https://doi.org/10.1609/icaps.v25i1.13714)

Seipp · Pommerening · Helmert · ICAPS 2015 · [PDF 2–4, 8쪽](../02_literature/16_Potential_Heuristics/papers/PH21_seipp2015Optimization.pdf#page=2) · [공개 원문](https://ai.dmi.unibas.ch/papers/seipp-et-al-icaps2015.pdf#page=2)

초기 상태에 없는 fact의 weight는 초기 상태의 목적함수에 직접 등장하지 않는다. 저자들은 제약을 고정하고 초기 상태, 가능한 변수 할당 전체, 도달 가능한 상태 표본 등 목적함수의 대상을 바꿨다. 서로 다른 표본에 유리한 weight 조합을 여러 개 구하고 상태마다 가장 큰 하한을 쓰는 방법도 비교했다.

전체 할당에는 도달 불가능한 상태가 섞인다. 논문 실험에서는 도달 가능한 상태 표본을 사용하고 상호 보완적인 함수를 고르는 방식이 유리했다. 해가 없는 상태가 목적함수를 무한히 키울 수 있어서 weight에 상한을 두는 방법도 실험했다. 여러 상태의 평균 하한을 올려도 특정 decision에서 두 후보의 순서까지 맞는지는 별도로 측정해야 한다.

<a id="ph12"></a>

### PH12 · 불가능한 fact 조합까지 고려하면 어떤 손해가 생기는가?

[Strengthening Potential Heuristics with Mutexes and Disambiguations](https://doi.org/10.1609/icaps.v30i1.6653)

Fišer · Horčík · Komenda · ICAPS 2020 · [PDF 3–4, 7, 9쪽](../02_literature/16_Potential_Heuristics/papers/PH12_fiser2020Mutex.pdf#page=3) · [공개 원문](https://danfis.cz/pdfpaper/icaps20-potential-mutex.pdf#page=3)

동시에 참일 수 없는 fact 관계를 mutex라고 한다. 목표나 전제조건에 명시되지 않은 변수의 값을 mutex로 좁히면 실제로 일어날 수 없는 조합 때문에 생겼던 LP 제약을 줄일 수 있다. 저자들은 이 기법을 disambiguation이라 부른다. mutex로 상태 수를 추정해 목적함수의 가중치를 바꾸는 방법도 따로 시험했다.

여러 fact를 함께 사용한 disambiguation으로 각 설정의 전체 해결 건수가 1.6–3.8% 증가했다. 반면 가능한 상태 수를 추정해 얻은 일부 개선은 두 도메인에 집중됐다. **도달 불가능한 조합을 제약에서 제외하는 효과와, 목적함수에서 상태를 얼마나 중요하게 보는 효과를 분리했다**는 점이 중요하다.

<a id="ph02"></a>

### PH02 · 실제로 탐색에 쓰는 값에만 consistency를 요구하면 어떻게 될까?

[Potential Heuristics: Weakening Consistency Constraints](https://doi.org/10.1609/icaps.v35i1.36121)

Lauer · Fišer · ICAPS 2025 · [PDF 1–4쪽](../02_literature/16_Potential_Heuristics/papers/PH02_lauer2025WeakerConsistency.pdf#page=1) · [공개 원문](https://fai.cs.uni-saarland.de/lauer/papers/icaps25-potentials.pdf#page=1)

음수 potential을 허용하는 구현은 종종 $h^+(s)=\max(0,h_w(s))$를 사용한다. 두 상태의 원래 값이 모두 음수라면 탐색에서 둘 다 0으로 보인다. 이때 원래 음수들 사이의 차이까지 일관되도록 요구하면 사용할 수 있는 weight가 줄어든다.

저자들은 $h^+$에 consistency를 요구하도록 제약을 바꿨다. 일부 문제에서 더 큰 하한을 얻었지만 혼합정수계획법(Mixed Integer Programming, MIP)이 필요해 계산 시간과 메모리 사용량도 늘었다. 이 결과가 대상으로 삼는 변환은 0에서 값을 자르는 연산이다. TP-MCTS에서 쓰는 역수 변환이나 할인 후의 값까지 같은 성질을 갖는다고 볼 수 없다.

<a id="ph17"></a>

### PH17 · 두 fact의 결합까지 허용해도 weight를 구할 수 있는가?

[Higher-Dimensional Potential Heuristics for Optimal Classical Planning](https://doi.org/10.1609/aaai.v31i1.11023)

Pommerening · Helmert · Bonet · AAAI 2017 · [PDF 2–5, 7쪽](../02_literature/16_Potential_Heuristics/papers/PH17_pommerening2017HigherDimensional.pdf#page=2) · [공개 원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-aaai2017.pdf#page=2)

단일 fact만으로는 한 조건이 다른 조건의 효과를 바꾸는 현상을 표현하기 어렵다. 저자들은 두 fact로 된 feature까지 고려하고, action이 바꾸지 않는 변수의 가능한 값에 따라 potential 차이가 얼마나 커질 수 있는지 LP 보조 변수로 제한했다.

2차원까지는 다항 크기의 제약을 구성할 수 있다. 3차원부터 일반적인 consistency 판정은 coNP-complete다. 다만 변수들의 상호 의존 구조를 나타내는 그래프의 treewidth가 작으면 계산을 줄일 수 있다. 이 결과는 이론적 복잡도에 관한 것이며, 모든 쌍을 실제 planner에서 저렴하게 다룰 수 있다는 의미까지 포함하지 않는다.

<a id="ph06"></a>

### PH06 · 일부 conjunction만 골라도 효과가 있는가?

[Towards Feasible Higher-Dimensional Potential Heuristics](https://doi.org/10.1609/icaps.v34i1.31478)

Fišer · Steinmetz · ICAPS 2024 · [PDF 2, 9–11쪽](../02_literature/16_Potential_Heuristics/papers/PH06_fiser2024HigherDimensional.pdf#page=2) · [공개 원문](https://hal.science/hal-04703786/document#page=2)

모든 fact 쌍을 추가하면 2차원에서도 계산량이 커진다. 저자들은 선택한 conjunction을 새로운 fact로 표현하는 두 가지 compilation을 비교했다. 작은 conjunction을 하나씩 시험하고 초기 상태의 하한을 높이는 것만 채택한 뒤, 변환한 문제에서 1차원 potential을 구했다.

소수의 conjunction으로 추정값과 해결 건수가 개선되는 경우가 있었다. 다만 초기 상태의 하한을 올리는 선택이 탐색 중 자주 만나는 상태에도 유용한지, symbolic search의 자료구조까지 효율적으로 만드는지는 남은 문제다. 결합할 후보를 사전에 잘 찾는 방법도 이 논문이 열어 둔 질문이다.

<a id="ph16"></a>

### PH16 · Conjunction을 늘리면 언제 정확한 비용에 도달하는가?

[LP Heuristics over Conjunctions: Compilation, Convergence, Nogood Learning](https://doi.org/10.24963/ijcai.2018/672)

Steinmetz · Hoffmann · IJCAI 2018 · [PDF 2–4, 6–7쪽](../02_literature/16_Potential_Heuristics/papers/PH16_steinmetz2018Conjunctions.pdf#page=2) · [공개 원문](https://www.ijcai.org/proceedings/2018/0672.pdf#page=2)

LP가 개별 fact의 변화는 만족하지만 실제로 함께 성립할 수 없는 조합까지 해로 인정할 수 있다. 저자들은 일부 변수를 합치는 방식과 conjunction을 명시하는 compilation을 비교했다. 적절한 conjunction 집합을 쓰면 state equation heuristic이 최적 비용에 도달하며, 변형한 compilation에서는 consistent potential로도 이를 표현할 수 있음을 보였다.

실험에서는 conjunction을 추가해 불가능성을 드러내고, 해가 없는 상태에 공통된 부분 할당인 nogood를 학습했다. 제거할 fact를 고르는 순서에 따라 성능이 크게 달라졌다. 정확한 표현이 존재한다는 정리와 그 표현을 탐색 중 빠르게 찾는 방법 사이에는 차이가 남는다.

**우리 연구에 적용할 때.** 먼저 두 후보에서 달라지는 feature를 확인한다. 값이 모두 같으면 LP 목적함수를 바꿔도 두 상태의 차이는 0이다. 서로 다를 때는 weight가 그 차이를 살리는지, 마지막으로 TP-MCTS에 넣는 score 변환이 순서를 어떻게 바꾸는지 확인한다. [PH21](#ph21)의 목적함수 변경과 [PH06](#ph06)의 feature 추가는 각각 별도 실험으로 다룰 수 있다.

<a id="progress"></a>

## 2. 정확한 거리, 진척하는 방향, 불가능성 판정은 무엇이 다른가?

목표에 도달할 수 있는 방향을 찾는 일과 모든 상태의 최적 비용을 맞히는 일은 요구하는 정보가 다르다. 앞의 두 편은 함수를 표현하는 문제를, 다음 다섯 편은 개선되는 경로를 찾는 조건을, 마지막 두 편은 해가 없다고 판단할 근거를 다룬다.

<a id="ph01"></a>

### PH01 · Fourier expansion에서 무엇이 유일한가?

[Potential Heuristics as Real-Valued Multilinear Polynomials](https://doi.org/10.1609/icaps.v36i1.42848)

Corrêa · Dold · Helmert · ICAPS 2026 · [PDF 1, 3–4쪽](../02_literature/16_Potential_Heuristics/papers/PH01_correa2026Polynomials.pdf#page=1) · [공개 원문](https://ai.dmi.unibas.ch/papers/correa-et-al-icaps2026.pdf#page=1)

서로 다른 feature 목록과 weight가 같은 함수를 나타낼 수 있다. 저자들은 Boolean 변수 $x_1,\dots,x_n$에 대한 실숫값 함수를 한 변수의 지수가 1을 넘지 않는 다중선형 다항식으로 나타냈다. 논문의 0/1 표현에서 공집합에 해당하는 항은 상수 1이다.

$$
h(x)=\sum_{S\subseteq\{1,\dots,n\}}\widehat h(S)\prod_{i\in S}x_i.
$$

변수와 basis를 고정하고 **모든 Boolean 입력에서 함수값이 정해졌을 때** 각 계수가 유일하다. Example 4에서는 네 상태의 값을 보간해 $3-2x-y$를 얻는다. 따라서 $xy$의 계수는 0이다. 논문은 또 변수를 $-1,+1$로 표현했을 때의 평균과 분산, 유의미한 계수가 소수에 집중될 때의 학습 가능성을 다룬다.

**한계.** 관측한 상태에서만 값이 같으면 여러 다항식이 그 표본을 똑같이 설명할 수 있다. 유일성으로부터 LP의 최적해가 하나이거나, 모르는 $h^*$의 값이 자동으로 계산된다는 결론은 나오지 않는다. 연속적인 시각에 적용하려면 입력을 어떻게 표현할지도 정해야 한다.

<a id="ph13"></a>

### PH13 · 정확한 최적 비용을 내려면 몇 개의 fact를 함께 봐야 하는가?

[An Empirical Study of Perfect Potential Heuristics](https://doi.org/10.1609/icaps.v29i1.3466)

Corrêa · Pommerening · ICAPS 2019 · [PDF 3–5쪽](../02_literature/16_Potential_Heuristics/papers/PH13_correa2019Perfect.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/correa-pommerening-icaps2019.pdf#page=3)

저자들은 상태 공간을 열거할 수 있는 작은 International Planning Competition(IPC) 문제에서 최적 비용을 구한 뒤, 그 값을 표현하는 데 필요한 feature 차원을 LP로 분석했다. 별도로 feature를 추가할 때 절대 오차가 얼마나 줄어드는지도 조사했다.

psr-small의 03번 문제는 상태가 512개인데도 크기 7의 feature가 필요했다. 일부 문제에서는 소수의 큰 feature가 오차를 크게 줄였다. 해가 없는 상태를 구분하는 데 필요한 차원이 유한한 최적 비용을 모두 맞히는 데 필요한 차원보다 낮은 경우도 있었다. 작은 문제에서 실제 최적값을 알고 분석한 결과이므로 대규모 문제의 feature 선택법까지 제공하지는 않는다.

<a id="ph18"></a>

### PH18 · 어떤 성질을 갖춰야 진척하는 방향을 따라갈 수 있는가?

[Correlation Complexity of Classical Planning Domains](https://www.ijcai.org/proceedings/2016/459)

Seipp · Pommerening · Röger · Helmert · IJCAI 2016 · [PDF 3–5, 8쪽](../02_literature/16_Potential_Heuristics/papers/PH18_seipp2016Correlation.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/seipp-et-al-ijcai2016.pdf#page=3)

저자들은 초기 상태에서 도달 가능하고, 목표까지 갈 수 있으며, 아직 목표가 아닌 상태를 *alive*라고 부른다. 이런 상태 $s$에서 한 번에 갈 수 있는 후속 상태 집합을 $\mathrm{Succ}(s)$라 하자. 작은 값이 선호되는 휴리스틱에 다음 두 조건을 요구한다.

| 성질 | 조건 | 제외하는 문제 |
|---|---|---|
| Descending | $\exists s'\in\mathrm{Succ}(s)\colon h(s')<h(s)$ | 모든 후보가 현재와 동점이거나 더 나쁨 |
| Dead-end avoiding | $h(s')<h(s)$인 모든 후속 상태 $s'$에서 목표에 도달할 수 있음 | 값은 좋아졌지만 목표에 갈 수 없는 상태로 진입 |

두 조건을 합쳐 DDA라고 한다. 유한한 결정론적 상태 공간에서 **매번 엄격히 감소하는 전이**를 선택하면 같은 상태로 돌아올 수 없다. 저자들은 DDA를 갖춘 potential의 최소 차원을 correlation complexity로 정의한다. Gripper를 포함해 분석한 여러 도메인에서 2차원이 충분했다. 다음 논문은 이 결과가 모든 도메인으로 확장되지 않는 이유를 보인다.

<a id="ph04"></a>

### PH04 · 차원을 고정해도 모든 문제에서 진척을 구별할 수 있는가?

[Higher-Dimensional Potential Heuristics: Lower Bound Criterion and Connection to Correlation Complexity](https://doi.org/10.1609/icaps.v34i1.31471)

Dold · Helmert · ICAPS 2024 · [PDF 3–5, 9쪽](../02_literature/16_Potential_Heuristics/papers/PH04_dold2024DimensionLowerBound.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/dold-helmert-icaps2024.pdf#page=3)

저자들은 작은 부분집합으로 투영하면 개별적으로 구분하기 어려운 여러 상태를 묶고, 각 전이에서 요구되는 엄격한 감소 부등식을 더한다. 저차원 항이 모두 소거되면 엄격한 감소를 동시에 만족할 수 없다. 이를 이용해 필요한 차원의 하한을 증명하는 기준을 제시했다.

Correlation complexity가 임의로 커지는 문제군을 구성했다. 그러므로 어떤 고정 차원도 임의의 고전 계획 문제에서 단순 hill climbing의 성공을 보장하지 않는다. 특정 벤치마크에서 관측한 두 상태가 동점인 것만으로 그 문제에 높은 차원이 필요하다고 결론지을 수는 없다.

<a id="ph05"></a>

### PH05 · 모든 상태에서 좋은 방향을 알아야 하는가?

[Novelty vs. Potential Heuristics: A Comparison of Hardness Measures for Satisficing Planning](https://doi.org/10.1609/aaai.v38i18.30056)

Dold · Helmert · AAAI 2024 · [PDF 4, 6–7쪽](../02_literature/16_Potential_Heuristics/papers/PH05_dold2024Novelty.pdf#page=4) · [공개 원문](https://ai.dmi.unibas.ch/papers/dold-helmert-aaai2024.pdf#page=4)

전체 alive 상태에 대한 요구를 줄여서, 초기 상태에서 값이 엄격히 감소하는 경로로 도달할 수 있는 상태에 집중한다. 저자들은 이 조건을 달성하는 데 필요한 최소 차원을 river measure로 정의하고, 새로운 fact 조합을 얼마나 크게 봐야 하는지를 재는 novelty width와 비교했다.

River measure는 correlation complexity 이하이고 novelty width에 1을 더한 값 이하이기도 하다. 또 계획 길이에 따라 보조 변수를 도입하는 재표현이 필요한 차원을 바꿀 수 있음을 보였다. 어떤 상태를 방문할지와 상태를 어떤 변수로 표현할지에 따라 같은 과제의 난이도 측정값이 달라질 수 있다.

<a id="ph09"></a>

### PH09 · DDA를 만족하는 weight를 찾는 일은 얼마나 어려운가?

[On the Complexity of Heuristic Synthesis for Satisficing Classical Planning: Potential Heuristics and Beyond](https://doi.org/10.1609/icaps.v32i1.19793)

Helmert · Sievers · Rovner · Corrêa · ICAPS 2022 · [PDF 4–5, 7–9쪽](../02_literature/16_Potential_Heuristics/papers/PH09_helmert2022Synthesis.pdf#page=4) · [공개 원문](https://ai.dmi.unibas.ch/papers/helmert-et-al-icaps2022.pdf#page=4)

[PH18](#ph18)에서 요구한 조건을 판정하려면 어떤 상태가 도달 가능하고, 그곳에서 해가 존재하는지 알아야 한다. 한 상태의 potential을 합산하는 데 드는 연산과 제약을 검사할 모든 상태를 찾아내는 데 드는 연산은 크게 다르다.

저자들은 1차원 potential로 제한해도 DDA 검증과 합성이 모두 PSPACE-complete임을 보였다. 검사 대상에 대한 가정을 바꾼 변형에서는 복잡도가 낮아진다. 표본으로 제약을 만드는 방법은 계산량을 줄이지만, 검사하지 않은 상태에 대한 보장은 따로 증명해야 한다.

<a id="ph14"></a>

### PH14 · 작은 문제에서 학습한 weight를 다른 크기의 문제에도 쓸 수 있는가?

[Generalized Potential Heuristics for Classical Planning](https://doi.org/10.24963/ijcai.2019/771)

Francès · Corrêa · Geissmann · Pommerening · IJCAI 2019 · [PDF 3, 5–7쪽](../02_literature/16_Potential_Heuristics/papers/PH14_frances2019Generalized.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/frances-et-al-ijcai2019.pdf#page=3)

개별 물체 이름 대신 어떤 논리 조건을 만족하는 물체의 개수를 feature로 만든다. 작은 학습 문제의 상태에 대해 해가 있는지 판정한 뒤, 모든 alive 상태에서 적어도 한 후속 상태의 값이 1 이상 작아지고 해가 없는 후속 상태의 값은 작아지지 않게 한다. 정수 weight를 사용하며 선택된 feature의 논리적 복잡도 합을 최소화한다.

Table 2의 Gripper, Miconic, Spanner, VisitAll에서는 각각 5, 4, 5, 3개 feature에 0이 아닌 weight가 남았다. Gripper에서 최종 함수는 작았지만 학습 시간은 평균 약 8시간이었다. 학습 표본에 대한 제약 충족과 도메인 전체에 대한 정리를 구분해야 한다. 특히 확률적 action에서는 같은 action에 좋은 결과와 나쁜 결과가 함께 있을 수 있다.

<a id="ph08"></a>

### PH08 · 어떤 상태에 도달할 수 없음을 수치로 보일 수 있는가?

[Detecting Unsolvability Based on Separating Functions](https://doi.org/10.1609/icaps.v32i1.19784)

Christen · Eriksson · Pommerening · Helmert · ICAPS 2022 · [PDF 2–3, 6–8쪽](../02_literature/16_Potential_Heuristics/papers/PH08_christen2022Separating.pdf#page=2) · [공개 원문](https://ai.dmi.unibas.ch/papers/christen-et-al-icaps2022.pdf#page=2)

어떤 함수의 값이 모든 합법적 전이에서 보존된다면, 그 값이 다른 두 상태 사이에는 경로가 없다. 저자들은 등식과 부등식을 포함하는 분리 조건을 정의하고, fact 쌍으로 만든 potential에서 이를 계산하는 방법을 연구했다. 대표적인 응용은 두 값으로 연산하는 유한체에서 퍼즐의 홀짝성을 이용하는 것이다.

Sliding Tiles에서는 각 타일이 동시에 두 위치에 있을 수 없다는 mutex 정보가 중요했다. 그 정보를 제거한 실험에서는 같은 방식으로 분리 함수를 찾지 못했다. 분리에 성공하면 불가능성을 증명할 수 있다. 선택한 feature로 분리하지 못한 경우에는 해의 존재 여부를 알 수 없다.

<a id="ph27"></a>

### PH27 · 해가 없다는 planner의 결론을 어떻게 검증하는가?

[Towards Certified Unsolvability in Classical Planning](https://doi.org/10.24963/ijcai.2017/738)

Röger · IJCAI 2017 · [PDF 2–4쪽](../02_literature/16_Potential_Heuristics/papers/PH27_roger2017Certificates.pdf#page=2) · [공개 원문](https://www.ijcai.org/proceedings/2017/0738.pdf#page=2)

초기 상태를 포함하고, 모든 가능한 전이에 대해 닫혀 있으며, 목표를 하나도 포함하지 않는 상태 집합을 제시하면 해가 없음을 검증할 수 있다. 논문은 이러한 귀납적 집합과 반대 방향의 구성, potential 등 여러 탐색 방법에서 얻을 수 있는 근거를 검토했다.

서로 다른 방법이 만든 근거를 하나의 집합으로 압축하기 어려운 상황에 대해 증명 규칙을 조합하는 방향을 제안했다. 이 논문의 기여는 검증 절차의 설계다. 탐색이 제한 시간에 종료됐다는 기록에는 이런 근거가 없다.

**우리 연구에 적용할 때.** 같은 fact가 다시 나타나도 시각과 진행 중인 action이 다르면 temporal state는 다르다. DDA의 엄격한 감소가 막는 것은 동일한 **전체 상태**로의 복귀다. 또한 MCTS는 개선된 모든 후속 상태 중 하나를 골라 그대로 실행하는 알고리즘이 아니다. 반복이 관측되면 feature의 구별 능력, 후속 상태의 순위, 최종 action 선택을 각각 검사해야 한다.

<a id="stochastic"></a>

## 3. 확률이 있으면 어떤 식이 달라지는가?

기대 비용을 줄이는 stochastic shortest path(SSP), 제한 시각 내 성공 확률을 높이는 문제, 보상 상한으로 탐색을 줄이는 문제는 최적화 대상이 다르다. 아래 다섯 편에서는 LP의 변수가 무엇인지부터 구분한다.

<a id="ph07"></a>

### PH07 · 결정론적 potential의 전이 제약을 확률적 전이로 옮길 수 있는가?

[Cost Partitioning Heuristics for Stochastic Shortest Path Problems](https://doi.org/10.1609/icaps.v32i1.19802)

Klößner · Pommerening · Keller · Röger · ICAPS 2022 · [PDF 7–9쪽](../02_literature/16_Potential_Heuristics/papers/PH07_klossner2022Stochastic.pdf#page=7) · [공개 원문](https://ai.dmi.unibas.ch/papers/kloessner-et-al-icaps2022.pdf#page=7)

SSP에서 상태 $s$의 action $a$가 비용 $c(s,a)$를 발생시키고, 다음 상태 $s'$가 나올 확률이 $T(s'\mid s,a)$라고 하자. 목표 상태는 $g$다. 상태별 중요도를 $\rho(s)$라고 할 때 논문의 approximate linear programming(ALP) 식은 다음과 같다. 원문의 LP 6, 식 (12)–(13)에 해당한다.

$$
\begin{aligned}
\max_w\quad &\sum_s\rho(s)h_w(s)\\
\text{subject to}\quad &h_w(g)=0,\\
&h_w(s)\le c(s,a)+\sum_{s'}T(s'\mid s,a)h_w(s')
\qquad(\forall s,\ a\in A(s)).
\end{aligned}
$$

한 action에 대한 부등식 하나가 가능한 여러 결과를 확률에 따라 합친다. 결정론적 전이에서는 확률 1인 후속 상태 하나만 남는다. Theorem 6은 추상 상태의 indicator를 basis로 쓰는 경우 이 최적화와 transition cost partitioning의 관계를 증명한다. Theorem 5는 특정 정규형에서 [PH40](#ph40)의 두 LP가 같은 값을 준다는 앞선 질문에도 답한다.

**한계.** 이 식은 목표까지 기대 비용의 하한에 관한 식이다. 성공하지 못한 채 deadline이 지난 경우를 어떻게 계산할지 정의하지 않으면, 이 값을 그대로 제한 시간 내 목표 달성 확률로 읽을 수 없다.

<a id="ph40"></a>

### PH40 · 실패 때문에 action을 몇 번 실행하게 될까?

[Occupation Measure Heuristics for Probabilistic Planning](https://doi.org/10.1609/icaps.v27i1.13840)

Trevizan · Thiébaux · Haslum · ICAPS 2017 · [PDF 3–5, 8–9쪽](../02_literature/16_Potential_Heuristics/papers/PH40_trevizan2017Occupation.pdf#page=3) · [공개 원문](https://cdn.aaai.org/ojs/13840/13840-40-17358-1-2-20201228.pdf#page=3)

Occupation measure는 한 정책을 따를 때 상태 $s$에서 action $a$를 실행하는 횟수의 기댓값이다. 저자들은 각 상태에 들어오고 나가는 기대 횟수가 맞도록 제약을 만들고, 전체 상태 대신 개별 변수에 투영한 문제들이 같은 action의 실행 횟수를 공유하도록 했다. 이 방법이 projection occupation measure heuristic이다.

논문은 더 작은 LP로 구성하는 regrouped operator counting도 비교했다. 해당 실험에서는 후자가 실행 시간과 처리 가능한 문제 크기에서 유리했다. 이후 [PH07](#ph07)은 transition normal form에서 둘의 **추정값**이 같음을 증명했다. 같은 값을 주는 LP도 변수와 제약의 개수가 달라 계산 시간은 달라질 수 있다.

<a id="ph39"></a>

### PH39 · 확률을 넣었는데도 왜 dead end를 더 늦게 발견할 수 있는가?

[Operator Counting Heuristics for Probabilistic Planning](https://doi.org/10.24963/ijcai.2018/758)

Trevizan · Thiébaux · Haslum · IJCAI 2018 · [PDF 1–4쪽](../02_literature/16_Potential_Heuristics/papers/PH39_trevizan2018OperatorCounting.pdf#page=1) · [공개 원문](https://www.ijcai.org/proceedings/2018/0758.pdf#page=1)

[PH40](#ph40)의 한 기여를 집중적으로 설명한 논문이다. action $a$의 기대 횟수를 $X_a$, 결과 $e$의 확률을 $p(e\mid a)$라 하면 해당 결과의 기대 횟수는 $p(e\mid a)X_a$가 된다. 이 관계를 추가하면 플래너가 유리한 outcome만 원하는 횟수만큼 선택한다고 가정할 수 없다.

Blocks World에서는 확률 제약을 뺀 net change 방식 대비 2–56배 빨라진 경우가 있었다. 반면 Exploding Blocks World에서는 목표에 필요한 전제조건의 소실을 일찍 발견하는 $h_{\max}$와 LM-cut이 유리했다. 저자들은 $h_{\max}$를 dead end 판정에만 사용하고 나머지 상태는 확률적 횟수로 평가해 성능이 개선됨을 확인했다. **확률을 반영하는 능력과 필수 전제조건의 소실을 알아내는 능력을 별도로 비교한 실험**이다.

<a id="ph15"></a>

### PH15 · 학습한 전이 모델에서 보상의 상한을 어떻게 좁힐까?

[Reward Potentials for Planning with Learned Neural Network Transition Models](https://doi.org/10.1007/978-3-030-30048-7_39)

Say · Sanner · Thiébaux · CP 2019 · [PDF 5–8, 13–15쪽](../02_literature/16_Potential_Heuristics/papers/PH15_say2019Reward.pdf#page=5) · [공개 원문](https://arxiv.org/pdf/1904.09366#page=5)

연속 상태와 action을 가진 문제에서 신경망이 다음 상태를 예측한다. 이를 혼합정수 선형계획으로 풀 때 정수성 제약을 풀어 얻는 보상의 상한이 지나치게 높으면 branch-and-bound에서 많은 후보를 남긴다. 저자들은 hidden unit의 활성 상태를 feature로 삼고, 기존 상한을 위반하는 할당을 찾아 제약을 추가하면서 reward potential을 구했다.

Navigation 실험에서는 이 상한을 미리 계산해 긴 계획에서 탐색한 노드 수를 줄였다. 이 상한은 학습한 전이 모델을 기준으로 한다. 모델 자체의 오차나 실제 deadline 내 완료 확률을 보장하지 않는다. 상태별 보상을 직접 바꾸는 reward shaping과도 목적이 다르다.

<a id="ph28"></a>

### PH28 · 변수의 변화량을 자동으로 계산할 수 있는가?

[Operator-Counting Heuristics for Domain-Independent Dynamic Programming](https://doi.org/10.1609/icaps.v36i1.42839)

Singh · Pommerening · Schindler · Beck · Helmert · ICAPS 2026 · [PDF 3–5, 7–8쪽](../02_literature/16_Potential_Heuristics/papers/PH28_singh2026OperatorCounting.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/singh-et-al-icaps2026.pdf#page=3)

Domain-Independent Dynamic Programming(DIDP)에서는 사용자가 문제별로 목적함수의 bound를 제공하는 경우가 많다. 저자들은 operator가 각 feature를 얼마나 바꿀 수 있는지 Satisfiability Modulo Theories(SMT)로 계산하고, 도달 가능한 값의 범위를 좁히는 불변조건을 추가해 operator-counting LP를 만들었다.

외판원 문제와 bin packing 등에서 알려진 수작업 bound를 재현했다. 그러나 operator와 feature의 조합마다 최대 64개의 SMT 문제를 풀어야 하는 전처리 비용이 병목이었다. 논문은 potential로 계산을 줄이는 방법을 후속 연구로 제안했다. 이 논문의 실험 결과는 operator-counting 방식에 해당한다.

**우리 연구에 적용할 때.** [PH39](#ph39)에서 전제조건이 사라지는 이유는 action의 효과다. 우리 문제에서는 미리 정해진 시각에 fact를 바꾸는 Timed Initial Literal(TIL)도 같은 결과를 만들 수 있다. 전제조건이 다시 성립할 수 있는지 먼저 따지고, 가능한 경우에 한해 성공과 실패 이후의 남은 기회를 평가하자는 가설을 얻는다. 이 가설의 temporal MDP 검증은 아직 남아 있다.

<a id="search"></a>

## 4. 같은 potential도 탐색 방식에 따라 효과가 달라지는 이유

여기서 symbolic search는 Binary Decision Diagram(BDD) 등의 자료구조로 **상태 집합을 한꺼번에 처리하는 탐색**을 가리킨다. 우리 TP-MCTS는 상태를 fact로 기술하지만 MCTS iteration에서 개별 경로를 따라간다. 앞의 여섯 편은 상태를 묶거나 양방향으로 탐색할 때의 비용을, 뒤의 세 편은 여러 agent가 계산을 나눌 때의 비용을 설명한다.

<a id="ph37"></a>

### PH37 · 최적 거리를 정확히 알아도 탐색이 더 비싸질 수 있는가?

[When Perfect Is Not Good Enough: On the Search Behaviour of Symbolic Heuristic Search](https://doi.org/10.1609/icaps.v30i1.6670)

Speck · Geißer · Mattmüller · ICAPS 2020 · [PDF 3–5, 8쪽](../02_literature/16_Potential_Heuristics/papers/PH37_speck2020SymbolicSearch.pdf#page=3) · [공개 원문](https://speckdavid.github.io/assets/pdf/speck-etal-icaps2020.pdf#page=3)

BDD에서는 더 작은 상태 집합을 저장하는 데 더 큰 자료구조가 필요할 수 있다. 저자들은 BDDA\*가 heuristic 값별로 상태 집합을 나눌 때, 압축이 잘되던 규칙적인 집합에서 일부 상태만 남기면 구조가 복잡해질 수 있음을 보였다.

완벽한 거리 정보와 휴리스틱 정보가 없는 경우를 비교해 BDD 확장 비용이 어느 방향으로든 지수적으로 달라지는 문제군을 구성했다. 이 정리가 TP-MCTS에서의 순위 역전을 설명하지는 않는다. 다만 상태 수와 그 상태들을 처리하는 비용을 따로 측정할 명확한 이유를 제공한다.

<a id="ph10"></a>

### PH10 · 상태를 하나씩 꺼내지 않고 potential을 갱신할 수 있는가?

[Operator-Potential Heuristics for Symbolic Search](https://doi.org/10.1609/aaai.v36i9.21210)

Fišer · Torralba · Hoffmann · AAAI 2022 · [PDF 3–5, 7쪽](../02_literature/16_Potential_Heuristics/papers/PH10_fiser2022OperatorPotential.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/research/reading_group/fiser-et-al-aaai2022.pdf#page=3)

어떤 operator가 바꾸는 변수의 이전 값과 이후 값이 모두 결정되면, 그 operator에 의한 potential 변화량은 상태마다 다시 계산할 필요가 없다. 초기 값에 operator별 변화량을 누적하면 같은 operator를 적용한 상태 집합을 함께 다룰 수 있다.

실수 변화량을 개별적으로 반올림하면 같은 상태도 거쳐 온 경로에 따라 값이 달라져 consistency가 깨질 수 있다. 저자들은 정수 변화량을 요구하는 조건을 MIP에 넣어 이 문제를 다뤘다. 기존 symbolic search와 비교해 유리한 도메인이 있었고, 정수 해를 구하는 시간이 늘어난 문제도 있었다.

<a id="ph11"></a>

### PH11 · 목표에서 거꾸로 탐색할 때도 같은 계산이 유리한가?

[Operator-Potentials in Symbolic Search: From Forward to Bi-directional Search](https://doi.org/10.1609/icaps.v32i1.19788)

Fišer · Torralba · Hoffmann · ICAPS 2022 · [PDF 2, 4–5, 7–9쪽](../02_literature/16_Potential_Heuristics/papers/PH11_fiser2022Bidirectional.pdf#page=2) · [공개 원문](https://homes.cs.aau.dk/~alto/papers/icaps22d.pdf#page=2)

목표가 부분 할당이면 이를 만족하는 여러 상태의 potential이 다를 수 있다. 저자들은 이런 목표 집합을 다루는 방법과 전방·후방 탐색에 각각 heuristic을 적용하는 조합을 비교했다.

실험에서 전체 해결 건수가 가장 높았던 조합은 전방에 operator potential을 쓰고 후방에는 heuristic을 쓰지 않는 방식이었다. 두 방향에서 발생하는 상태 분할과 계산 비용이 다르기 때문이다. 목표에서 뒤로 추론하는 이점과 두 방향에서 같은 평가 함수를 쓰는 이점을 따로 볼 수 있다.

<a id="ph03"></a>

### PH03 · Operator별 변화량을 언제 일관되게 재사용할 수 있는가?

[Boosting optimal symbolic planning: Operator-potential heuristics](https://doi.org/10.1016/j.artint.2024.104174)

Fišer · Torralba · Hoffmann · AIJ 2024 · [PDF 2–3, 30쪽](../02_literature/16_Potential_Heuristics/papers/PH03_fiser2024SymbolicPlanning.pdf#page=2) · [공개 원문](https://fai.cs.uni-saarland.de/fiser/papers/aij24-symbolic-planning-operator-potential.pdf#page=2)

[PH10](#ph10)과 [PH11](#ph11)의 내용을 통합한 저널판이다. 바뀌는 변수의 이전 값이 불명확한 경우를 정리하고, mutex로 값을 좁히거나 문제를 transition normal form으로 변환하는 방법을 비교했다. 후방에서는 시작점이 되는 여러 목표 상태를 potential별로 분할한다.

실험에서는 전방 탐색의 개선이 컸고 후방의 개선은 작았다. 논문은 다른 abstraction heuristic에서도 특정 operator가 만드는 값의 변화가 항상 일정하다고 가정하기 어렵다고 지적한다. 시간까지 feature에 넣으면 같은 action도 시작 시각에 따라 다른 조건을 통과하므로, 이 계산을 재사용할 수 있는 범위를 다시 확인해야 한다.

<a id="ph22"></a>

### PH22 · 같은 operator가 상태에 따라 다른 효과를 내면 어떻게 되는가?

[Symbolic Search for Cost-Optimal Planning with Expressive Model Extensions](https://doi.org/10.1613/jair.1.16869)

Speck · Seipp · Torralba · JAIR 2025 · [PDF 16, 30, 45–46쪽](../02_literature/16_Potential_Heuristics/papers/PH22_speck2025Expressive.pdf#page=16) · [공개 원문](https://speckdavid.github.io/assets/pdf/speck-et-al-jair2025.pdf#page=16)

조건부 효과, 공리로 유도되는 변수, 상태 의존적인 action 비용을 decision diagram으로 나타내는 방법을 이론과 실험으로 비교했다. 조건부 효과가 있는 도메인에서는 효과가 발생할 조건까지 표현해 다음 상태 집합을 구한다.

이 논문은 세 확장을 지원하는 symbolic search를 평가했다. 45쪽에서 operator potential을 가능한 후속 연구로 제시하며, 세 가지 모델 확장에 맞는 potential 계산이 더 필요하다고 밝힌다. 이 논문을 확률적 outcome마다 potential을 이미 검증한 사례로 인용할 수는 없다.

<a id="ph23"></a>

### PH23 · Potential을 양방향 탐색에 넣으면 언제 이득인가?

[On Bidirectional Heuristic Search in Classical Planning: An Analysis of BAE\*](https://doi.org/10.1609/socs.v15i1.21756)

Hu · Speck · SoCS 2022 · [PDF 3–5, 7–8쪽](../02_literature/16_Potential_Heuristics/papers/PH23_hu2022BAE.pdf#page=3) · [공개 원문](https://speckdavid.github.io/assets/pdf/hu-speck-socs2022.pdf#page=3)

명시적으로 상태를 하나씩 다루는 양방향 탐색 BAE\*에는 후방 탐색의 출발점이 필요하다. 목표 조건이 일부 변수만 고정하면 가능한 출발점 수가 지수적으로 커질 수 있다. 저자들은 mutex와 도달 가능성 분석으로 목표 상태 수를 줄였고, diverse potentials 등 여러 heuristic으로 전방·후방·양방향을 비교했다.

여러 도메인에서 BAE\*가 확장 수를 줄여 더 많은 문제를 풀었지만 전체 해결 건수에서는 전방 A\*가 우세했다. 역방향 문제를 생성하는 시간도 실행 시간에 포함됐다. Potential 자체의 효과를 보려면 같은 탐색 방향과 같은 전처리 조건에서 비교해야 한다.

<a id="ph19"></a>

### PH19 · 여러 agent가 매번 서로에게 질의하지 않고 전체 값을 구할 수 있는가?

[Potential Heuristics for Multi-Agent Planning](https://doi.org/10.1609/icaps.v26i1.13757)

Štolba · Fišer · Komenda · ICAPS 2016 · [PDF 4–5, 7–8쪽](../02_literature/16_Potential_Heuristics/papers/PH19_stolba2016MultiAgent.pdf#page=4) · [공개 원문](https://cdn.aaai.org/ojs/13757/13757-40-17275-1-2-20201228.pdf#page=4)

한 agent의 action이 다른 agent의 비공개 변수에 영향을 주지 않는 모델을 이용했다. 공개 fact와 행동한 agent의 비공개 fact에 대한 값만 갱신하고, 바뀌지 않은 나머지 부분은 이전 상태의 값을 재사용한다. 이를 분산 A\*에 맞게 구현했다.

논문의 분산 실험에서는 분산 potential 방식이 분산 LM-cut을 앞섰지만 중앙집중식 비교에서는 순서가 바뀌었다. 계산과 통신이 차지하는 비중이 달라진다. 이 재사용은 어떤 변수가 변하지 않는지 알 수 있을 때 성립한다. 한 로봇이 관측하지 못한 변수에 어떤 값이 있는지 추론하는 문제와는 가정이 다르다.

<a id="ph24"></a>

### PH24 · 비공개 fact를 전송하지 않아도 다른 정보가 드러나는가?

[Privacy leakage of search-based multi-agent planning algorithms](https://doi.org/10.1007/s10458-022-09568-4)

Štolba · Urbanovská · Komenda · Autonomous Agents and Multi-Agent Systems 2022 · [PDF 12, 23, 29–30쪽](../02_literature/16_Potential_Heuristics/papers/PH24_stolba2022Privacy.pdf#page=12) · [공개 원문](https://link.springer.com/content/pdf/10.1007/s10458-022-09568-4.pdf#page=12)

저자들은 다른 agent의 비공개 전이 구조에 대해 탐색 중 주고받은 정보로 무엇을 알 수 있는지 측정했다. 분산 potential과 각 agent가 볼 수 있는 부분만으로 계산한 방식, 상태를 보내는 시점과 범위를 바꾼 조건을 비교했다.

220문제와 5분 제한을 사용한 Table 5에서 분산 방식은 설정별 25–30개, 투영한 방식은 6–8개를 풀었다. 해당 실험에서는 분산 방식이 정보 노출도 줄였다. 논문은 확장 수가 많아지면 노출도 항상 늘어난다는 일반화에는 근거가 부족하다고 지적한다.

<a id="ph38"></a>

### PH38 · 협력 계획에서 어떤 정보를 공유할 것인가?

[Advances and Challenges in Privacy Preserving Planning](https://doi.org/10.24963/ijcai.2018/816)

Shani · IJCAI 2018 · [PDF 2–4쪽](../02_literature/16_Potential_Heuristics/papers/PH38_shani2018PrivacySurvey.pdf#page=2) · [공개 원문](https://www.ijcai.org/proceedings/2018/0816.pdf#page=2)

공동 목표를 달성하면서 각 agent의 비공개 정보를 보호하는 계획 연구를 정리한 survey다. 공개된 공동 계획을 먼저 만들고 각자 비공개 action을 채우는 방법과, 여러 agent가 탐색 도중 상태를 주고받는 방법을 비교한다. 어떤 정보를 보호한다고 약속하는지에 따라 평가 기준도 달라진다.

분산 potential은 협력 비용을 줄이는 방법 중 하나로 다뤄진다. 계획 길이와 병렬 실행을 가정한 makespan을 비교할 수 있다고 설명하지만, 특정 시각에 사라지는 전제조건을 potential로 평가하는 실험은 이 논문의 범위에 없다.

**우리 연구에 적용할 때.** Weight를 한 번 구해 두면 합산은 빠르다. 그러나 leaf마다 STN에서 시각을 구하거나 모든 outcome을 확인한다면 그 계산이 더 오래 걸릴 수 있다. 전처리 시간, feature 계산 시간, weight 합산 시간, decision당 MCTS iteration 수를 분리해야 어느 단계가 실제 병목인지 알 수 있다.

<a id="partition"></a>

## 5. 여러 하한을 결합할 때 계산 비용을 어떻게 줄이는가?

두 휴리스틱이 같은 action의 비용을 각각 반영하면 단순 합은 남은 비용을 과대평가할 수 있다. Cost partitioning은 각 action의 비용을 여러 추정값에 배분한다. 아래 네 편은 배분 순서, 계산 방법, 이전 결과의 재사용 조건을 다룬다.

<a id="ph25"></a>

### PH25 · 남는 비용을 다음 휴리스틱에 넘기면 순서가 왜 중요한가?

[Saturated Cost Partitioning for Optimal Classical Planning](https://doi.org/10.1613/jair.1.11673)

Seipp · Keller · Helmert · JAIR 2020 · [PDF 7–11, 26, 29–30쪽](../02_literature/16_Potential_Heuristics/papers/PH25_seipp2020Saturated.pdf#page=7) · [공개 원문](https://ai.dmi.unibas.ch/papers/seipp-et-al-jair2020.pdf#page=7)

Saturated cost partitioning은 현재 휴리스틱의 추정값을 유지하는 데 필요한 비용만 배정하고 나머지를 다음 휴리스틱에 넘긴다. 먼저 배정받은 휴리스틱이 무엇이냐에 따라 뒤의 휴리스틱이 사용할 수 있는 비용이 달라진다. 저자들은 순서를 탐욕적으로 만들고, 순서를 조금씩 바꾸며 개선하고, 서로 보완되는 순서에서 얻은 하한의 최댓값을 취했다.

Table 8에서 1,827개 문제 중 여러 순서를 사용한 방식은 1,145개, 비교한 diverse potentials는 937개를 풀었다. 결과는 논문에서 선택한 구성 전체의 비교다. 두 heuristic score를 곱하는 방식에 cost partitioning의 하한 보장이 따라오지는 않는다.

<a id="ph26"></a>

### PH26 · 최적 비용 배분을 한 번에 풀기 어려우면 어떻게 하는가?

[Lagrangian Decomposition for Optimal Cost Partitioning](https://doi.org/10.1609/icaps.v29i1.3496)

Pommerening · Röger · Helmert · Cambazard · Rousseau · Salvagnin · ICAPS 2019 · [PDF 3–5, 7–9쪽](../02_literature/16_Potential_Heuristics/papers/PH26_pommerening2019Lagrangian.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-icaps2019.pdf#page=3)

큰 LP를 각 추상 문제로 분해하고, 부분 문제들을 연결하는 라그랑주 승수를 비용 배분으로 해석했다. 각 추상 문제의 최단 경로에서 operator를 사용한 횟수를 이용해 배분을 갱신한다. 중간에 멈춰도 그때까지 찾은 가장 좋은 유효 배분을 사용할 수 있다.

비음수 비용 배분에 대해 LP solver 없이 최적값으로 수렴하는 방법을 제시했다. 실험에서는 적은 반복으로 최적값에 가까워지는 경우가 많았지만, 어느 시점에 최적값에 도달했는지를 확인하는 일은 별개다. 다음 논문은 이 부분을 직접 다룬다.

<a id="ph35"></a>

### PH35 · 더 계산할 필요가 없다는 사실을 어떻게 판별하는가?

[Dantzig-Wolfe Decomposition for Cost Partitioning](https://doi.org/10.1609/icaps.v31i1.15971)

Pommerening · Keller · Halasi · Seipp · Sievers · Helmert · ICAPS 2021 · [PDF 3–6, 9쪽](../02_literature/16_Potential_Heuristics/papers/PH35_pommerening2021DantzigWolfe.pdf#page=3) · [공개 원문](https://ai.dmi.unibas.ch/papers/pommerening-et-al-icaps2021.pdf#page=3)

Dantzig–Wolfe decomposition을 사용해 일부 후보만 포함한 작은 LP를 풀고, 현재 해에 빠진 조건을 드러내는 열이 있는지 각 추상 문제에서 찾는다. 개선에 기여하는 열을 추가하고 더 필요한 열이 없는지 검사해 최적성을 판정한다.

[PH26](#ph26)에서 다룬 비음수 배분보다 넓은 비용 함수를 지원하며 실험에서 기존 방식보다 빠르게 최적 배분을 구했다. 중간 근사값도 유용했지만, 매 반복에서 몇 개의 추상 문제를 확인할지에 따라 전체 반복 횟수가 달라진다. 이 방법의 전제는 결합할 추상 문제와 그 비용 구조를 이미 정의했다는 것이다.

<a id="ph34"></a>

### PH34 · 다른 상태에서 푼 LP 해를 언제 그대로 쓸 수 있는가?

[Sensitivity Analysis for Saturated Post-Hoc Optimization in Classical Planning](https://doi.org/10.3233/faia230377)

Höft · Speck · Seipp · ECAI 2023 · [PDF 3–4, 6–7쪽](../02_literature/16_Potential_Heuristics/papers/PH34_hoft2023Sensitivity.pdf#page=3) · [공개 원문](https://mrlab.ai/papers/hoeft-et-al-ecai2023.pdf#page=3)

Saturated Post-hoc Optimization(SPhO)에서는 상태에 따라 목적함수의 계수가 달라진다. 저자들은 LP 민감도 분석을 이용해 계수 변화가 기존 최적해를 유지하는 범위에 들어오는지 검사했다. 충분조건이 맞을 때는 LP를 다시 풀지 않고도 해당 상태에 대한 원래 추정값을 얻는다.

Mystery에서는 LP 호출 수가 약 1,000분의 1로 줄어든 반면 VisitAll에서는 이런 재사용이 거의 불가능했다. 논문의 offline 근사 방식은 가장 좋은 정확 계산 방식보다 더 많은 문제를 풀었다. 재사용 가능한 상태의 빈도와 저장된 해를 검사하는 비용을 함께 측정해야 한다.

**우리 연구에 적용할 때.** 모든 leaf에 공통된 weight를 한 번 구해 쓰는 방법과 각 leaf에서 최적인 weight를 다시 구하는 방법은 비교 기준이 다르다. 전자는 새 상태에서 최적일 필요가 없다. 후자는 이전 해를 그대로 쓰려면 [PH34](#ph34)와 같이 최적성이 유지되는 근거가 필요하다. 먼저 한 벌의 weight로 후보를 구분할 수 있는지 측정하면 추가 LP 호출이 필요한지 판단할 수 있다.

<a id="learning"></a>

## 6. 어떤 feature를 만들고 무엇을 학습시키는가?

아래 연구는 해가 없는 상태의 분류, 다음에 확장할 상태의 순위, 남은 비용의 추정을 구분한다. 각 목표에 필요한 학습 자료와 틀렸을 때의 위험도 서로 다르다.

<a id="ph36"></a>

### PH36 · 작은 문제에서 찾은 불가능성 조건을 더 큰 문제에 쓸 수 있는가?

[Learning Generalized Unsolvability Heuristics for Classical Planning](https://doi.org/10.24963/ijcai.2021/574)

Ståhlberg · Francès · Seipp · IJCAI 2021 · [PDF 3–6쪽](../02_literature/16_Potential_Heuristics/papers/PH36_stahlberg2021Unsolvability.pdf#page=3) · [공개 원문](https://www.ijcai.org/proceedings/2021/0574.pdf#page=3)

작은 문제의 상태 공간을 열거해 각 상태에서 목표에 도달할 수 있는지 표시하고, 도메인의 predicate로부터 논리 feature를 만들었다. 학습한 논리식이나 결정 트리가 새로운 문제에서도 해가 없는 상태를 구별하는지 평가했다.

Spanner에서는 조이지 않은 너트 수와 앞으로 사용할 수 있는 스패너 수를 비교하는 조건이 도메인 전체에서 정확함을 보일 수 있었다. 다른 도메인에서는 학습 자료에서 오판하지 않은 식도 새 문제에서 오류를 냈다. 이 결과는 **해가 있는 상태를 잘못 제거하는 오류**와 **해가 없는 상태를 탐색에 남겨 두는 오류**를 나누어 보고해야 하는 이유를 보여 준다.

<a id="ph33"></a>

### PH33 · 정확한 남은 비용을 학습하는 것과 탐색 순서를 학습하는 것은 어떻게 다른가?

[Optimize Planning Heuristics to Rank, not to Estimate Cost-to-Goal](https://doi.org/10.52202/075280-1110)

Chrestien · Edelkamp · Komenda · Pevny · NeurIPS 2023 · [PDF 4–5, 8–9쪽](../02_literature/16_Potential_Heuristics/papers/PH33_chrestien2023Ranking.pdf#page=4) · [공개 원문](https://proceedings.neurips.cc/paper_files/paper/2023/file/50ea4dbd1cff6bd3daef939eff10c092-Paper-Conference.pdf#page=4)

저자들은 최종 최적 경로 위에 있는 상태만 확장하려면 아직 확장하지 않은 후보 목록에서 어떤 순서가 유지돼야 하는지 분석했다. A\*는 누적 비용 $g$와 추정 비용 $h$의 합을, greedy best-first search(GBFS)는 $h$를 기준으로 순위를 매긴다. 이에 맞춰 서로 다른 ranking loss를 정의했다.

8개 도메인 실험에서 탐색 방식과 맞는 순위 학습이 비용 회귀보다 유리했다. 반대로 GBFS용으로 학습한 함수를 A\*에 사용했을 때 성능이 떨어질 수 있었다. A\*나 GBFS의 후보 목록에 관한 정리를 MCTS의 root action 순위에 그대로 적용할 수는 없다.

<a id="ph30"></a>

### PH30 · 물체 수가 달라도 입력 크기를 고정할 수 있는가?

[Automated feature extraction for planning state representation](https://doi.org/10.4114/intartif.vol27iss74pp227-242)

Sapena · Onaindia · Marzal · Inteligencia Artificial 2024 · [PDF 7–10, 12–14쪽](../02_literature/16_Potential_Heuristics/papers/PH30_sapena2024Features.pdf#page=7) · [공개 원문](https://journal.iberamia.org/index.php/intartif/article/download/1777/235#page=7)

물체 type별로 동시에 만족할 수 있는 속성 조합을 찾아 물체가 놓일 수 있는 상황을 구분한다. 현재 상태와 목표에서 각 상황에 해당하는 물체 수를 세면 문제마다 물체 수가 달라도 같은 길이의 벡터를 얻는다. 저자들은 이 벡터로 신경망 휴리스틱을 학습해 nnPLAN에서 사용했다.

논문은 여섯 도메인에서 LAPKT-DUAL-BFWS보다 좋은 결과를 보고했다. 수량이 같아도 개별 물체의 관계가 중요한 문제에서는 어떤 조합을 구별했는지 확인해야 한다. 논문은 numeric variable과 temporal action을 후속 확장으로 명시했다. 개수를 수치로 나타냈다는 것만으로 temporal 모델을 사용한 실험이 되지는 않는다.

<a id="ph32"></a>

### PH32 · 관계 정보를 학습 전에 계산해 둘 수 있는가?

[Return to Tradition: Learning Reliable Heuristics with Classical Machine Learning](https://doi.org/10.1609/icaps.v34i1.31462)

Chen · Trevizan · Thiébaux · ICAPS 2024 · [PDF 3–4, 6–8쪽](../02_literature/16_Potential_Heuristics/papers/PH32_chen2024Learning.pdf#page=3) · [공개 원문](https://users.cecs.anu.edu.au/~thiebaux/papers/icaps24-wl.pdf#page=3)

WL-GOOSE는 물체, predicate, 목표 관계를 그래프로 만든 뒤 Weisfeiler–Leman(WL) 알고리즘으로 이웃 구조를 구분하고 각 구조의 출현 횟수를 센다. 이렇게 만든 feature에 support vector regression이나 Gaussian process regression을 적용해 도메인별 휴리스틱을 학습했다.

논문에서 LAMA와 동률 이상인 도메인은 해결 건수 기준 10개 중 4개, 계획 품질 기준 10개 중 7개였다. 평가 지표에 따라 우수한 도메인 수가 달라진다. 그래프 feature를 만드는 절차는 여러 문제에 쓸 수 있지만 학습한 weight가 도메인 간에 그대로 이전된다는 결과는 아니다.

<a id="ph29"></a>

### PH29 · 그래프의 이웃을 더 멀리 보면 실제로 더 잘 푸는가?

[Weisfeiler-Leman Features for Planning: A 1,000,000 Sample Size Hyperparameter Study](https://doi.org/10.3233/faia251370)

Chen · ECAI 2025 · [PDF 5–7, 11쪽](../02_literature/16_Potential_Heuristics/papers/PH29_chen2025WLFeatures.pdf#page=5) · [공개 원문](https://arxiv.org/pdf/2508.18515#page=5)

WL 변형, 반복 수, feature 제거, 이웃 집계, 상태 표현, 학습 방법을 바꿔 비교했다. 제목의 100만은 1,152개 설정과 900개 시험 문제를 조합한 최대 약 104만 건의 계획 평가를 가리킨다. 하나의 모델에 입력한 서로 다른 상태 100만 개를 뜻하지 않는다.

전체적으로 기본 WL을 한 번 적용하고 순위를 학습한 support vector machine을 사용한 구성이 유리했다. 일부 도메인에서는 다른 설정이 나았다. 회귀에는 최적 경로 위의 상태를, 순위 학습에는 그 상태의 형제 후보까지 사용했으므로 두 조건의 차이에는 학습 자료 범위도 포함된다.

<a id="ph31"></a>

### PH31 · 논리 관계와 연속 수치가 동시에 있으면 어떻게 표현하는가?

[Graph Learning for Numeric Planning](https://doi.org/10.52202/079017-2893)

Chen · Thiébaux · NeurIPS 2024 · [PDF 4–6, 9–10쪽](../02_literature/16_Potential_Heuristics/papers/PH31_chen2024Numeric.pdf#page=4) · [공개 원문](https://proceedings.neurips.cc/paper_files/paper/2024/file/a5c47c1b7adf19e8dc633812a4acf6d2-Paper-Conference.pdf#page=4)

수치 계획에서 물체의 관계와 연속 변수를 함께 표현할 수 있도록 범주형·연속형 속성을 처리하는 WL 그래프 커널을 만들었다. 남은 비용을 예측하는 방식과 계획 경로의 상태를 다른 후보보다 앞세우는 방식을 비교하고, 그래프 신경망과도 대조했다.

논문의 CPU 실험에서는 커널 방식의 평가 속도가 유리했다. 다수의 조건에서 WL 반복 수나 신경망 층 수를 0 또는 1로 둔 구성이 가장 많은 문제를 풀었다. 저자들은 더 깊은 표현의 평가 시간과 과적합 가능성을 함께 논의한다. 일반 수치 변수의 처리 결과만으로 TIL 전후의 action 실행 가능성을 보장할 수는 없다.

**우리 연구에 적용할 때.** 실행 가능한 경로를 제거할지 결정하려면 잘못 제거한 비율을, 행동의 우선순위를 정하려면 같은 decision에서 후보 순위를, 제한된 계산 시간의 영향을 보려면 전처리·평가 시간과 전체 성공률을 측정한다. 한 지표에서 좋아진 부분이 다른 지표에서도 유지되는지가 실험 질문이다.

<a id="summary"></a>

## 7. 이 40편에서 얻은 결론

| 확인한 사실 | TP-MCTS에서 아직 확인해야 할 것 |
|---|---|
| [PH01](#ph01)의 유일성은 주어진 함수의 표현에 관한 결과다. | 같은 fact와 다른 시각을 가진 상태에 어떤 값을 부여할지 결정해야 한다. |
| [PH20](#ph20)의 consistency는 하한을 보장한다. [PH18](#ph18)은 진척에 추가 조건을 요구한다. | 전제조건이 사라지기 전에 필요한 action과 지연시키는 action을 구별하는가? |
| [PH07](#ph07)은 확률을 후속 상태 값의 기댓값에 넣는다. [PH39](#ph39)에서는 전제조건 소실을 확인하는 별도 검사가 유효했다. | 재시도 가능한 실패, 다른 방법으로 복구 가능한 상태, 모든 경로가 막힌 상태를 구별하는가? |
| [PH33](#ph33)에서는 탐색 방식에 맞춘 순위가 중요했다. [PH37](#ph37)에서는 정확한 추정에도 계산량이 커질 수 있었다. | Leaf에서 구별한 두 후보가 root에서 어떻게 평가되며, 같은 time limit에서 실제로 얼마나 탐색할 수 있는가? |

이번 40편에서 **진행 중인 durative action의 남은 시간과 TIL로 변하는 전제조건을 함께 사용해 확률적 temporal MDP의 action을 고르는 potential heuristic**을 검증한 사례는 확인하지 못했다. 이 범위는 프로젝트에 보관한 40편이다. 분야 전체의 선행 연구 부재나 최초성을 주장할 근거로 쓰지 않는다.

[연구노트에서 식과 검증 순서 보기](../04_연구노트/20261221.md) · [논문 40편의 BibTeX](../02_literature/16_Potential_Heuristics/references.bib)
