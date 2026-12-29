# Potential heuristic의 feature 정의와 weight 최적화

[문헌 40편 리뷰](11_Potential_Heuristics_40편_리뷰.md) · [12월 21일 연구노트](../04_연구노트/20261221.md) · [Python 예제](../../../code/heuristic_example/README.md)

Potential heuristic은 상태의 특성을 나타내는 함수들의 선형결합이다. **Feature**는 구별 가능한 상태를 결정하고, **weight**는 각 feature의 기여도를 결정한다. 주어진 feature에 대해 선형계획법(Linear Programming, LP)으로 weight를 최적화할 수 있다.

## 1. Feature와 상태 표현

상태 공간을 $\mathcal S$라 하자. **Feature**는 상태의 특정 속성을 나타내는 실숫값 함수 $\phi_i\colon\mathcal S\to\mathbb R$이다. **Feature value**는 상태 $s$에서의 함숫값 $\phi_i(s)$이다.

주어진 $m$개 feature의 함숫값을 모은 벡터를 **feature vector** $\phi(s)$라 한다. 각 feature의 계수 $w_i$로 구성한 **weight vector** $w\in\mathbb R^m$과 $\phi(s)$의 내적이 potential heuristic이다.

$$
\begin{aligned}
\phi(s)&=(\phi_1(s),\ldots,\phi_m(s))^\top,\\
h_w(s)&=w^\top\phi(s)=\sum_{i=1}^{m}w_i\phi_i(s).
\end{aligned}
$$

고전 계획에서는 상태 $s$에서 참인 fact의 집합을 $F(s)$로 두고, 조건의 성립 여부를 지시함수 $\mathbf{1}[\cdot]$로 표현한다. 지시함수는 조건이 참이면 1, 거짓이면 0을 반환한다.

| Feature | 정의 | Barman 예시 |
|---|---|---|
| 단일 fact $f$ | $\phi_f(s)=\mathbf{1}[f\in F(s)]$ | 로봇이 잔을 들고 있다. |
| Fact 집합 $C$의 논리곱 | $\phi_C(s)=\mathbf{1}[C\subseteq F(s)]$ | 로봇이 잔을 들고 있고 그 잔에 주문한 음료가 들어 있다. |

단일 fact에 대한 feature는 grounding 결과에서 생성할 수 있다. [Pommerening 등(2017)](https://arxiv.org/abs/1909.12142)은 하나의 feature를 구성하는 fact 수의 최댓값을 휴리스틱의 *차원*으로 정의한다. 따라서 단일 fact만 사용하면 벡터의 길이 $m$과 무관하게 1차원이다.

[Fišer와 Steinmetz(2024), Algorithm 1](https://openreview.net/pdf?id=gjMdaoliyG)은 크기가 작은 논리곱부터 후보에 추가하고 weight를 다시 최적화한다. 목적함수 값이 개선된 경우에만 해당 조합을 채택한다.

## 2. 고전 계획의 비용 하한

결정론적 계획 문제에서 초기 상태를 $s_0$, 목표 상태 집합을 $\mathcal G$, 행동 $a$의 비용을 $c(a)\ge 0$이라 하자. 상태 $s$에서 목표까지의 최소 비용을 $h^\star(s)$라 할 때, *admissibility*는 모든 상태에서 $h_w(s)\le h^\star(s)$가 성립하는 조건이다.

[Pommerening 등(2015), Definition 4](https://rlplab.com/papers/pommerening-et-al-aaai2015.pdf#page=5)의 제약을 전이별로 나타내면 다음 LP를 얻는다. 목적함수는 초기 상태의 비용 하한을 최대화한다.

$$
\begin{aligned}
\max_w\quad & w^\top\phi(s_0)\\
\text{subject to}\quad
& w^\top\phi(g)\le 0 && \forall g\in\mathcal G,\\
& w^\top\bigl(\phi(s)-\phi(s')\bigr)\le c(a)
&& \forall\,s\xrightarrow{a}s'.
\end{aligned}
$$

첫 제약은 목표 상태의 추정값을 0 이하로 제한한다(*goal-awareness*). 두 번째 제약은 전이 전후의 추정값 감소량을 행동 비용 이하로 제한한다(*consistency*). 목표까지의 경로를 따라 두 번째 부등식을 합하면 중간 상태의 항이 소거된다. 첫 제약을 적용하면 $h_w(s)$는 모든 목표 도달 경로의 비용 이하이므로 admissibility가 성립한다.

[Seipp 등(2015)](https://ai.dmi.unibas.ch/papers/seipp-et-al-icaps2015.pdf#page=2)은 여러 상태에 대한 비용 하한의 평균을 최대화하는 목적함수도 비교했다. 동일한 feature와 제약에서도 목적함수에 따라 최적 weight가 달라질 수 있다.

## 3. Barman의 결정론적 전이와 최적 weight

[결정론적 예제](../../../code/heuristic_example/01_potential.py)에서는 음료가 완성된 후의 순차 실행을 가정한다. 모든 행동은 2초 후 성공하며 서빙 기한은 없다. 두 feature는 각각 잔이 테이블에 있는지, 서빙이 미완료인지 나타낸다.

| 상태 | $\phi_1(s)$ · 테이블 위 | $\phi_2(s)$ · 서빙 미완료 | $h_w(s)$ |
|---|---:|---:|---:|
| A · 테이블에 놓인 잔 | 1 | 1 | $w_1+w_2$ |
| B · 손에 든 잔 | 0 | 1 | $w_2$ |
| G · 서빙 완료 | 0 | 0 | $0$ |

목표 상태 G에서는 모든 weight에 대해 goal-awareness가 성립한다. 세 전이에 대한 consistency 제약은 다음과 같다.

| 전이 | $h_w(s)-h_w(s')$ | 제약 |
|---|---|---|
| `grasp` · A → B | $(w_1+w_2)-w_2$ | $w_1\le 2$ |
| `leave` · B → A | $w_2-(w_1+w_2)$ | $-w_1\le 2$ |
| `serve` · B → G | $w_2-0$ | $w_2\le 2$ |

초기 상태 A의 하한 $w_1+w_2$를 최대화하면 $w_1=w_2=2$이다. 상태 B에서 각 행동의 비용과 후속 상태의 추정값을 합산하면 `leave`는 $2+4=6$초, `serve`는 $2+0=2$초다.

영벡터 $w=(0,0)^\top$도 모든 제약을 만족하지만 두 행동의 추정 비용은 모두 2초다. 따라서 **goal-awareness와 consistency만으로는 행동 간 엄격한 선호 순위를 보장할 수 없다.**

## 4. Temporal planning의 상태 표현과 전이 비용

동일한 fact 집합에서도 현재 시각과 진행 중인 행동에 따라 실행 가능한 후속 계획이 달라진다. 여기서는 상태를 $x=(s,t,\mathcal A_{\mathrm{active}},\mathcal N)$으로 정의한다. 각 성분은 순서대로 논리·자원 상태, 현재 시각, 진행 중인 행동 집합, 시작·종료 시각의 제약을 나타내는 Simple Temporal Network(STN)다.

Timed Initial Literal(TIL)은 지정된 시각에 fact의 진릿값을 설정한다. 다음은 시간 제약과 자원 점유를 반영하기 위해 제안하는 **feature 후보**다.

| 평가 대상 | Feature value | 산출 근거 |
|---|---|---|
| 목표 진척도 | 미달성 목표 수 | 목표 조건과 현재 fact |
| 진행 중인 행동 | 필수 효과의 최초 발생 가능 시각 | 행동의 종료 효과와 STN |
| 전제조건의 유효성 | 요구 시점 또는 구간에서 조건이 성립하면 1 | TIL과 행동의 시작·유지·종료 조건 |
| 자원 경합 | 마지막 시작 가능 시각까지 자원을 확보할 수 있으면 1 | 자원 점유 상태와 해제 가능 시각 |
| 재시도 가능성 | 실패 후 기한 내 재시도가 가능하면 1 | 실패 효과, 재준비 시간, 행동 소요 시간 |

각 상태에서 $\phi(x)$가 $w$와 독립적으로 정해지면, 시간에 대해 비선형인 feature를 사용해도 $w^\top\phi(x)$는 **weight에 대해 선형**이다. 따라서 2절의 LP를 적용할 수 있다. 연속 시간에서 전이가 무한히 많으면 제약을 유한하게 표현하거나 근사해야 한다.

전체 작업의 잔여 완료 시간(remaining makespan)을 추정할 때는 결정론적 전이 $x\to x'$의 경과 시간 $\Delta t$를 비용으로 둔다. 이때 consistency 제약은 $h_w(x)-h_w(x')\le\Delta t$이다. 두 행동이 동시에 시작해 2초 후 함께 종료하면 경과 시간은 2초다. 시각이 변하지 않는 시작 이벤트의 비용은 0이며, 미완료 행동은 후속 상태에 포함한다.

## 5. 확률적 전이와 LP의 목적함수

전이 확률을 $T(x'\mid x,a)$라 하자. 확률적 전이에서는 후속 상태의 추정값을 전이 확률로 가중평균한다. 부등식의 방향은 추정 대상이 최소 비용인지 최대 성공 확률인지에 따라 달라진다.

### 5.1. 최소 기대 비용의 하한

[Klößner 등(2022), LP 6](https://ai.dmi.unibas.ch/papers/kloessner-et-al-icaps2022.pdf#page=8)은 확률적 최단 경로 문제에서 목표 상태의 값을 0으로 고정하고, 상태별 비용 하한의 가중합을 최대화한다. 즉시 기대 비용이 $c(x,a)$일 때 각 상태와 허용 행동에 대한 제약은 다음과 같다.

$$
h_w(x)\le c(x,a)+\sum_{x'}T(x'\mid x,a)\,h_w(x').
$$

후속 상태가 확률 1로 결정되면 이 부등식은 2절의 consistency 제약과 일치한다.

### 5.2. 기한 내 최대 성공 확률의 상한

시간 제약이 있는 유한 마르코프 결정 과정(Markov Decision Process, MDP)에서 기한 내 목표 달성 확률을 최대화한다고 가정한다. 다음은 [Kariotoglou 등의 reach-avoid LP, 식 (8)–(10)](https://arxiv.org/pdf/1411.5925#page=6)를 이 문제에 적용한 정식화다.

상태에 남은 결정 횟수를 포함하고 전이마다 한 번씩 차감한다. 비종료 상태 집합을 $\mathcal X_N$, 성공·실패 종료 상태 집합을 각각 $\mathcal X_G,\mathcal X_F$로 둔다. 각 상태의 선택 집합 $A(x)$는 행동과 실행 시각의 쌍으로 구성한다.

비종료 상태에서 성공 확률의 상한을 $U_w(x)=w^\top\phi(x)$로 나타낸다. 상태별 가중치 $\rho(x)>0$를 고정하고 상한의 가중합을 최소화하는 $w$를 구한다.

$$
\begin{aligned}
\min_w\quad & \sum_{x\in\mathcal X_N}\rho(x)U_w(x)\\
\text{subject to}\quad
& U_w(x)\ge \sum_{x'}T(x'\mid x,a)U_w(x')
&& \forall x\in\mathcal X_N,\ a\in A(x),\\
& U_w(x)=1 && \forall x\in\mathcal X_G,\\
& U_w(x)=0 && \forall x\in\mathcal X_F.
\end{aligned}
$$

첫 제약은 모든 행동과 실행 시각에 대해 현재 상태의 상한이 후속 상태 상한의 기댓값 이상임을 요구한다. 종료 상태에서 역으로 귀납하면 $U_w$가 최적 성공 확률의 상한임을 보일 수 있다. 일부 전이만 표본으로 검사하면 전체 상태에 대한 상한은 보장되지 않는다.

## 6. Barman의 재시도 확률과 feature의 표현력

[확률적 예제](../../../code/heuristic_example/02_serve.py)는 [Barman p1](../../../benchmark/02_mdp/03_barman/instance/p1.yaml#L18)에서 서빙만 남은 상태를 다룬다. [`serve`](../../../benchmark/02_mdp/03_barman/domain.yaml#L771)의 소요 시간은 2초, 매 시도의 조건부 성공 확률은 0.9다. 실패 후 즉시 재시도하며 60초 전에 종료되는 시도만 센다.

서빙 전 상태는 남은 시도 횟수 $k$로 표현한다. 각 feature를 $\phi_i(k)=\mathbf{1}[k\ge i]$로 정의한다. 모든 시도가 실패할 확률은 $0.1^k$이므로 기한 내 성공 확률은 $1-0.1^k$이다.

| 시작 시각 | 남은 시도 횟수 $k$ | $(\phi_1(k),\phi_2(k))$ | 정확한 성공 확률 |
|---|---:|---:|---:|
| 59초 | 0 | (0, 0) | 0% |
| 57초 | 1 | (1, 0) | 90% |
| 55초 | 2 | (1, 1) | 99% |
| 53초 | 3 | (1, 1) | 99.9% |

먼저 최대 두 번의 시도를 허용한다. 상태 $k$의 상한을 $U_k$로 표기하면 $U_0=0$, $U_1=w_1$, $U_2=w_1+w_2$이다. 성공 시 값은 1이고 실패 시 남은 시도 횟수가 하나 감소하므로 5.2절의 LP는 다음과 같이 축소된다.

$$
\min_w\ U_1+U_2
\quad\text{subject to}\quad
U_k\ge 0.9+0.1U_{k-1}\quad(k=1,2).
$$

최적해는 $U_1=0.90$, $U_2=0.99$이다. 따라서 $w_1=0.90$이고 $w_2=U_2-U_1=0.09$이다. 두 번째 계수는 첫 시도에서 실패하고 두 번째 시도에서 성공할 결합확률 $0.1\times 0.9$와 같다.

53초와 55초의 feature vector는 모두 $(1,1)^\top$이다. 따라서 어떤 weight를 선택해도 $U_3=U_2$이다.

| 평가 방법 | 55초 | 53초 | 해석 |
|---|---:|---:|---|
| 기존 두 계수 유지 | 99% | 99% | 53초의 성공 확률을 과소평가한다. |
| 두 feature로 LP 재최적화 | 100% | 100% | $U_2=U_3\ge 0.9+0.1U_2$이므로 $U_2\ge 1$이다. |
| 세 번째 feature 추가 | 99% | 99.9% | $\phi_3(k)=\mathbf{1}[k\ge3]$에 $w_3=0.009$를 부여하면 두 값을 정확히 표현한다. |

## 7. Temporal MDP에서의 검증 기준

동일한 weight를 적용한 두 비종료 상태 $x_1,x_2$의 추정값 차이는 다음과 같다.

$$
U_w(x_1)-U_w(x_2)=w^\top\bigl(\phi(x_1)-\phi(x_2)\bigr).
$$

| 검증 대상 | 판정 기준 |
|---|---|
| 표현력 | 두 상태의 최적 성공 확률이 달라도 feature vector가 같으면 모든 weight에서 추정값이 같다. |
| 최적화 | Feature vector가 다른데도 추정값이 같으면 각 항의 기여도와 LP 목적함수를 분석한다. |
| 행동 선택 | Leaf 평가와 최종 행동 순위가 다르면 후속 전이, 할인, `rootInterval` 집계의 영향을 구분한다. |

도메인 독립적 설계의 핵심 과제는 필수 전제조건의 유효 구간과 실패 후 복구 가능성을 문제 정의에서 자동으로 추출하는 것이다. 특정 경로가 시간 제약을 위반해도 대체 경로가 있거나 전제조건이 다시 성립할 수 있다. 따라서 단일 경로의 실패만으로 해당 상태를 dead end로 판정할 수 없다.

5.2절의 LP는 연구 단계의 정식화다. TP-MCTS에서의 효과는 아직 검증하지 않았다.
