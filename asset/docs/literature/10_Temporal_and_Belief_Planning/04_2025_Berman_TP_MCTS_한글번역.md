# 확률적 결과를 갖는 지속시간 행동이 있는 MDP의 온라인 계획

*Online Planning in MDPs with Stochastic Durative Actions*

Tali Berman¹, Ronen I. Brafman¹, Erez Karpas²  
¹ Ben-Gurion University · ² Technion  
IJCAI 2025, pp. 8465–8473

bermant@post.bgu.ac.il · brafman@bgu.ac.il · karpase@technion.ac.il

[원문 PDF](04_2025_Berman_TP_MCTS.pdf) · [학회 논문 페이지](https://www.ijcai.org/proceedings/2025/941) · [코드와 도메인](https://github.com/taliBerman5/TP_MCTS)

초록과 본문 전체, 알고리즘, 표, 각주를 번역했다. 수식과 기호는 원문 표기를 유지했으며, 참고문헌의 서지 정보는 원문으로 수록했다.

## 초록

확률적 계획 문제는 일반적으로 마르코프 의사결정 과정(Markov Decision Process, MDP)으로 모델링하며, 여기서는 행동이 순간적으로 일어나고 순차적으로 적용된다고 가정한다. 그러나 현실의 행동은 흔히 지속시간을 가지며 동시에 실행된다. 이 논문에서는 확률적 결과를 갖는 지속시간 행동을 처리할 수 있는 온라인 계획 접근법을 제시한다. 우리의 접근법은 새로운 역전파 절차를 갖춘 몬테카를로 트리 탐색(Monte Carlo Tree Search, MCTS)과 시간 추론 기법에 기반한다. 이를 통해 어떤 행동을 실행할지뿐 아니라 언제 실행할지도 선택해야 하는 문제를 다룬다. 또한 시간과 확률에 대한 추론을 결합한 새로운 휴리스틱을 제안한다. 종합하면, 확률적 시간 계획을 위한 최초의 온라인 플래너를 제시하며, 기존 연구보다 표현력이 풍부한 문제를 해결하면서도 실험적으로 최고 수준의 성능을 달성한다.

## 1. 서론

다양한 응용에서 제어 대상 시스템은 여러 지속시간 행동, 즉 순간적이지 않은 행동을 동시에 수행할 수 있다. 여러 액추에이터를 가진 로봇, 협력적 다중 에이전트 시스템, 스마트 홈 등이 그 예다. 이러한 시스템은 흔히 마감시한(식사는 오후 5시까지 준비되어야 한다)과 시간 창(상점은 오전 10시부터 오후 6시까지 영업한다) 같은 시간 제약을 지켜야 한다. 이 제약들은 성공적인 계획에서 행동의 상대적인 실행 시점과 절대적인 실행 시점을 모두 제한한다. 고전적 시간 계획은 이러한 문제를 다룬다 [Long and Fox, 2003; Schoenauer et al., 2006; Vidal and Geffner, 2006; Coles et al., 2010b; Bit-Monnot et al., 2020; Panjkovic and Micheli, 2023]. 다만 행동의 효과가 결정적이라고 가정한다. 그러나 많은 응용에서 행동은 여러 방식으로 실패하거나 부수 효과를 일으킬 수 있다. 마르코프 의사결정 과정(MDP)은 확률적 행동을 표현하지만, 행동이 순차적으로 적용되고 효과가 순간적으로 발생한다고 가정하며, 일반적으로 시간 제약은 고려하지 않는다. MDP의 다중 에이전트 확장은 동시에 수행되는 공동 행동을 허용하지만 [Bernstein et al., 2002], 이러한 행동도 순간적이며 동기화되어 있다.

지속시간 행동과 확률적 효과가 결합하면 시간 제약, 성공 확률, 실패 양상 사이의 상호작용을 고려해야 한다. 성공 확률은 높지만 실패하면 막다른 상태(dead-end state)에 이르는 짧고 위험한 행동과, 성공 확률은 낮지만 실패해도 재시도할 수 있는 더 길고 안전한 행동 중 하나를 선택해야 한다고 하자. 마감시한이 없다면 최적 정책은 대체로 안전한 행동이 성공할 때까지 반복 적용하는 것이다. 그러나 안전한 행동을 충분히 여러 번 시도할 시간이 없다면 위험한 행동이 더 낫다. 이 경우 최적 정책을 찾으려면 시간 제약에 대한 추론으로 마감시한을 파악하고, 확률적 효과에 대한 추론으로 위험한 행동이 막다른 상태로 이어질 가능성을 파악해야 한다.

확률적 지속시간 행동을 갖는 계획은 기존 연구 [Little et al., 2005; Buffet and Aberdeen, 2009; Mausam and Weld, 2008]에서도 다루었지만, 오프라인 설정에 한정되었다. 이는 확장성을 크게 제한하며 명시적인 모델을 요구한다. 또한 기존 알고리즘은 어떤 행동의 실행이 끝나는 시점인 **피벗 시점(pivot point)**에만 행동을 삽입한다. 따라서 필수 동시 실행(required concurrency)과 복잡한 시간 제약을 가진 문제를 해결할 수 없다 [Mausam and Weld, 2008].

이 논문에서는 MDP에 결정적 지속시간을 갖는 행동, 동시 실행, 시간 제약을 추가한 모델인 CoMDP+를 정의한다. 주요 기여는 몬테카를로 트리 탐색(MCTS) [Coulom, 2006; Kocsis and Szepesvári, 2006]과 고전적 시간 계획 기법을 결합한 알고리즘 **TP-MCTS(Temporal Planning MCTS)**다. TP-MCTS는 피벗 시점에 한정되지 않는 임의의 시점에 행동을 배치할 수 있는 온라인 알고리즘으로, 확장성과 시간적 유연성 문제를 다룬다. 행동의 지속시간에 관한 정보와 행동을 샘플링할 수 있는 능력만을 요구한다. 우리가 아는 한, 이러한 성질을 가진 최초의 계획 알고리즘이다.

TP-MCTS의 알고리즘상 기여는 다음과 같다.

1. 마감시한과 같은 시간 정보를 고려하면서 주어진 노드에서 계획이 성공할 확률을 추정하는 새로운 휴리스틱 **PTRPG(probabilistic temporal relaxed planning graph, 확률적 시간 완화 계획 그래프)**를 개발한다. 시간 제약이 존재할 때 노드의 가치에 대해 충분한 정보를 주지 못하는 롤아웃을 이 휴리스틱으로 대체한다.
2. 스칼라 값 대신 시간 구간에 관한 정보를 관리하는 새로운 MCTS 역전파 방법을 개발한다.
3. 위 두 방법을 결합하여 어떤 행동을 실행할지뿐 아니라 언제 실행에 투입할지도 결정하는 새로운 알고리즘을 개발한다.

종합하면, 이 논문은 다음을 제시한다.

- **(A)** 동시에 실행되는 지속시간 행동을 갖는 확률적 계획을 위한 최초의 온라인 알고리즘.
- **(B)** 온라인과 오프라인을 통틀어 피벗이 아닌 시점에 행동을 삽입할 수 있는 최초의 알고리즘. 이를 통해 기존 방법으로 해결할 수 없는 문제를 해결한다.
- **(C)** 기존 플래너보다 나은 확장성.
- **(D)** 기존 및 새로운 도메인을 포함하고 기존 연구보다 규모가 큰 문제 집합을 대상으로 한 종합적인 실험 평가. 이를 통해 향상된 확장성과 적용 범위를 보인다.

코드, 도메인, 추가 결과와 논의는 [GitHub 저장소](https://github.com/taliBerman5/TP_MCTS)에서 확인할 수 있다.

## 2. 배경

### 인수 분해된 마르코프 의사결정 과정

우리는 PPDDL [Younes and Littman, 2004]의 변형으로 명세하는 목표 지향적 인수 분해 MDP(factored MDP, fMDP) [Boutilier et al., 2000]에 초점을 맞춘다. fMDP는 상태를 변수에 대한 값의 할당으로 가정한다. 목표 지향 MDP는 종료 상태인 목표 상태들의 집합을 가정한다. 이를 다음과 같은 4-튜플로 모델링한다.

$$
\langle \mathcal{P},\mathcal{A},\mathcal{G},s_0\rangle
$$

$\mathcal{P}$는 명제 변수의 집합이며, 이 변수들에 대한 모든 진릿값 할당으로 이루어진 상태 공간 $S$를 유도한다.[^1] $s_0$는 초기 상태다. $\mathcal{G}\subseteq\mathcal{P}$는 목표 리터럴들의 집합이다.

$\mathcal{A}$는 행동의 집합이다. 각 행동 $a\in\mathcal{A}$는 쌍 $(Pre,Eff)$로 구성된다. $Pre\subseteq\mathcal{P}$는 $a$의 사전조건이며, $Eff$는 $a$의 효과로서 삼중항 $(C,E,p)$들의 집합이다. $C$와 $E$는 각각 맥락(context)과 효과를 나타내는 리터럴들의 논리곱이다. $p\in(0,1]$는 해당 효과의 확률이다. $Eff$ 내의 맥락들은 서로 배타적이며 모든 경우를 포괄한다. 각 맥락 $C$에 대해 서로 다른 효과 $E$들의 확률 합은 1이다.

행동 $a=(Pre,Eff)$는 $s\models Pre$일 때에만 상태 $s$에서 적용할 수 있다. $s\models C$이고 $s\models Pre$인 $Eff$의 모든 삼중항을 $(C,E_1,p_1),\ldots,(C,E_k,p_k)$라고 하자. $s$에서 $a$를 적용하면 효과 $E_i$가 확률 $p_i$로 발생한다. 결과 상태 $s'$에서, $E_i$에 긍정 또는 부정 형태로 등장하지 않는 명제 $q\in\mathcal{P}$의 값은 $s$에서와 동일하며, 나머지 명제에는 $E_i$에 나타난 값이 할당된다. 각 행동에 비용을 부여할 수도 있다. $\mathcal{G}$를 만족하는 상태는 종료 상태이며 목표 상태로 간주한다.

### 몬테카를로 트리 탐색

MCTS [Coulom, 2006; Kocsis and Szepesvári, 2006]는 순차적 의사결정 문제를 위한 온라인, 애니타임(anytime), 샘플링 기반 탐색 알고리즘들의 한 부류다. 의사결정에 할당된 시간 동안 경로를 샘플링하는 반복을 여러 번 수행한다. 이후 다음에 수행할 행동을 선택하고 실행한 다음, 이 과정을 반복한다.

각 반복에서 MCTS는 현재 트리의 루트에서 아래로 내려가며 아직 확장하지 않은 자식이 있는 노드나 종료 상태에 도달할 때까지 탐색한다(**선택, selection**). 이 말단 노드에 새로운 자식 노드를 추가한다(**확장, expansion**). 어떤 기본 정책을 실행하여 추가한 노드의 가치를 추정한다(**롤아웃/시뮬레이션, rollout/simulation**). 마지막으로 그 가치를 트리 위쪽으로 역전파하면서 루트에 이르는 경로의 모든 노드 가치를 갱신한다(**역전파, back-propagation**).

### 시간 계획의 개념

**단순 시간 네트워크(simple temporal network, STN)** [Dechter et al., 1991]는 사건 사이의 시간 제약을 모델링하며 효율적인 추론 알고리즘을 지원한다. STN은 쌍 $S=(T,C)$다. $T$는 시간 변수, 즉 사건들의 집합이며, $C$는 $T$에 대한 유한한 이항 제약 집합이다. 각 제약의 형태는 다음과 같다.

$$
Y-X\leq\delta,\qquad X,Y\in T,\quad\delta\in\mathbb{R}
$$

STN $S$의 해를 **스케줄(schedule)**이라고 한다. 이는 $C$의 모든 제약을 만족하도록 $T$의 각 사건에 시점을 할당하는 함수 $\sigma:T\rightarrow\mathbb{R}^{+}$다. 이러한 스케줄이 존재하면 STN이 **일관적(consistent)**이라고 한다.

행동을 동시에 적용해야만 해결할 수 있는 시간 계획(TP) 문제를 **필수 동시 실행을 갖는 문제**라고 한다 [Cushing et al., 2007]. 예를 들어, 마감시한을 맞추려면 더 짧은 메이크스팬(makespan), 즉 계획 실행 길이가 필수일 수 있다. 또 다른 고전적 예는 Match-Cellar다. 조명을 고치려면 퓨즈를 교체해야 한다. 퓨즈 수리에도 빛이 필요하며, 성냥을 켜서 빛을 얻을 수 있다. 이 예에는 시작 효과와 종료 효과가 모두 있는 행동이 필요하다. 성냥에 불을 붙이면 빛이 켜지고, 성냥이 다 타면 빛이 꺼진다. 또한 퓨즈 수리를 시작하기 전에 성냥을 켜야 하지만, 수리 행동의 전체 지속시간 동안 빛이 유지되어야 하므로 너무 일찍 켜서도 안 된다.

### CoMDP

CoMDP [Mausam and Weld, 2008]는 각 행동에 결정적 지속시간을 부여하고 서로 상호작용하지 않는 행동의 동시 실행을 허용하여 fMDP를 확장한다. 행동의 사전조건은 시작 시점에 성립해야 하며, 효과는 종료 시점에 얻어진다. 행동 $a$와 $a'$는 다음 중 하나를 만족하면 상호작용한다.

1. 두 행동의 사전조건이 서로 모순된다.
2. 두 행동의 효과가 서로 모순된다.
3. $a$의 사전조건이 $a'$의 가능한 효과와 모순된다.
4. $a$의 효과가 $a'$의 전이 확률에 영향을 주는 명제를 변경한다.

우리는 이 모델에 시작 효과, 실행 전체 구간 조건(overall condition), 종료 조건, 마감시한을 추가한다.

## 3. 관련 연구

(고전적) 시간 계획(TP)은 결정적 지속시간 또는 특정 구간으로 제한된 지속시간을 가진 행동을 동시에 실행하는 계획 문제를 해결한다 [Fox and Long, 2003]. 최근 연구는 탐색을 사용하여 결정적 행동과 비결정적 센싱을 갖는 조건부 도메인을 해결한다 [Carreno et al., 2022]. TP-MCTS는 부분 관측을 다루지 않는다. 대신 확률적 행동 효과를 모델링하며, 시간 정보를 탐색 트리에 유지하는 다른 탐색 기법을 사용한다.

고전적 방법과 달리, 마르코프 의사결정 과정(MDP) [Puterman, 2005]은 확률적 행동을 모델링한다. 준마르코프 의사결정 과정(semi-MDP, SMDP)은 이를 확장하여 확률적 지속시간을 갖는 확률적 행동을 모델링한다. 그러나 SMDP에서 행동은 순차적으로 실행되는 반면, 우리는 동시 실행을 모델링하고 마감시한을 비롯한 시간 제약을 처리하고자 한다.

제약 MDP(CMDP) [Altman, 1999]와 제약 SMDP [Beutler and Ross, 1986]는 MDP/SMDP를 확장하여 제약을 만족하면서 기대 누적 보상을 최대화하려 한다. 일반적으로 제약은 기댓값에 대해서만 만족시킨다. 제약은 $g:S\times A\times S\rightarrow\mathbb{R}$에 대해 정의된다. 여기서 $S$는 시스템 상태, $A$는 행동이며, $g(s,a,s')$는 $a\in A$를 사용하여 $s\in S$에서 $s'\in S$로 전이하는 비용이다. 전이 비용을 행동의 지속시간과 같게 설정하고 그 합에 제약을 부여하면 지속시간 행동과 마감시한을 표현할 수 있다. 그러나 이 모델도 순차 실행만을 표현한다. 또한 시간 제약에는 고유한 특성이 있다. TP-MCTS는 STN을 사용하고 역전파 단계를 변경하여 이러한 특성을 활용하면서 동시 실행을 허용한다.

동시에 실행되는 확률적 지속시간 행동의 도메인을 다루는 연구는 드물며, 모두 오프라인 설정을 다룬다. **Prottle** [Little et al., 2005]은 현재 행동이나 사건과 동시에 행동 또는 사건을 추가하거나, 다음 사건이나 행동이 발생하는 시점으로 시간을 전진시키면서 AND/OR 트리를 구축한다. 행동 명세에는 고정된 중간 시점의 효과와, 결과에 따라 서로 다른 지속시간을 허용한다. 우리의 구현은 이러한 확장을 지원하지 않으며, 고전적 TP처럼 행동의 시작과 종료 시점에만 효과가 발생하고 서로 다른 결과에 대해서도 동일한 결정적 지속시간을 갖는 경우만 고려한다. 다만 우리의 알고리즘은 이러한 특성을 처리하도록 쉽게 확장할 수 있다. Prottle은 의사결정 시점을 피벗 시점으로 제한하므로 일반적인 경우에는 불완전하다 [Mausam and Weld, 2008]. **FPG** [Buffet and Aberdeen, 2009]는 인수 분해 정책 경사(factored policy gradient)를 사용하며, 이 방법도 행동 삽입을 피벗 시점으로 제한한다.

Foss and Onder (2005)는 우리처럼 STN을 사용하여 시간 제약을 표현하지만, 불확실성이 확률적이지 않으며 시간에만 존재한다. Beaudry, Kabanza, and Michaud (2010)는 STN보다 일반적인 베이지안 네트워크를 구축하지만, 불확실성은 효과가 아니라 지속시간에 존재한다. 또한 이들의 RPG 휴리스틱 변형은 이러한 특성에 맞추어져 있는 반면, 우리의 변형은 불확실한 효과를 대상으로 한다.

**MW**라고 부르는 [Mausam and Weld, 2008]의 플래너는 우리의 설정과 가장 가까운 문제를 다룬다. MW는 CoMDP를 MDP로 환원한다. 이 MDP의 행동은 상호작용하지 않는 CoMDP 행동들의 집합이며, 그 수가 지수적으로 증가할 수 있어 분기 계수가 크게 커진다. 상태에는 현재 실행 중인 행동의 남은 실행시간을 나타내는 변수가 추가된다. 현재 실행 중인 행동 집합에서 어떤 행동이 종료될 때에만 새로운 행동을 적용할 수 있다. 이들은 실시간 동적 계획법(real-time dynamic programming, RTDP) [Barto et al., 1995]으로 이 MDP를 푼다. TP-MCTS의 컴파일은 행동 집합의 크기를 두 배로만 늘리며, 피벗에 제한되지 않는 유연한 행동 스케줄링을 허용하고 표현력이 더 풍부한 CoMDP+ 모델을 지원한다.

## 4. 모델

목표 지향 CoMDP+는 튜플 $\langle\mathcal{P},\mathcal{A},\mathcal{G},s_0,D\rangle$다. 여기서 $\mathcal{P},\mathcal{G},s_0$는 fMDP에서와 같이 정의한다. $D\in\mathbb{R}^{+}$는 마감시한이다.[^2] $\mathcal{A}$는 지속시간 행동들의 집합이며, 각 행동은 $a=(P,E,d)$로 정의한다.

- $P=(P_S,P_O,P_E)$는 $a$의 조건을 정의한다. 행동 $a$의 적용 가능성을 결정하는 세 명제 집합으로 구성되며, 각각 **시작 조건(start condition)**, **실행 전체 구간 조건(overall condition)**, **종료 조건(end condition)**이라고 한다.
- $E=(E_S,E_E)$에서 $E_S$와 $E_E$는 각각 $a$의 **시작 효과(start effects)**와 **종료 효과(end effects)**다. $E_S$와 $E_E$는 fMDP처럼 삼중항 $(c,e,p)$들의 집합으로 정의하며, 맥락 $c$들의 집합과 그 확률에는 동일한 종류의 제약을 부여한다. $E_S$의 어떤 효과도 $P_O$와 모순되지 않는다고 가정한다.
- $d$는 행동의 지속시간이다.

$a$를 시각 $t$에 적용하면 시스템의 상태는 두 차례 순간적으로 변한다. 시각 $t$ 직후에는 $E_S$에 따라 변한다. $a$가 종료되는 $t+d$ 직후에는 $E_E$에 따라 변한다. 두 경우 모두 fMDP의 효과 정의와 같은 방식으로 상태가 변한다.

동시에 적용되는 행동의 의미론은 명확하게 정의되어야 한다. 이를 위해 충돌할 가능성이 있는 두 행동의 결과를 명시적으로 지정하거나, 그러한 동시 적용을 제한할 수 있다. 전자는 상당히 번거로울 수 있으며, 행동의 실행 시점이 효과에 영향을 줄 수 있다면 더욱 그렇다. 우리는 고전적 TP처럼 후자를 선택한다. 특정 행동들이 **상호 배타적(mutually exclusive, mutex)**이어야 한다고 요구하며 [Smith and Weld, 1999], 그 외에는 한 행동의 효과가 다른 행동의 영향을 받지 않는다고 가정한다. 설명을 단순화하기 위해 우리의 mutex 정의는 전역적이며 맥락을 고려하지 않는다. 더 약한 상태 의존적 mutex를 정의하거나, 모순된 효과를 계획 실패로 처리하는 것도 쉽게 정의할 수 있지만, 우리의 코드는 이를 지원하지 않는다.

**Mutex.**[^3] 행동 $a=(P,E,d)$와 $a'=(P',E',d')$는 다음 중 하나가 성립하면 mutex다.

- $E_S$와 $P'_O$가 모순된다.
- $E'_S$와 $P_O$가 모순된다.
- $E_S\cup E_E$와 $E'_S\cup E'_E$가 모순된다.

즉, $a$의 시작 효과가 $a'$의 실행 전체 구간 조건과 모순되거나 그 반대인 경우다. 또는 어떤 상태 $s$에서 $a$와 $a'$가 서로 모순되는 잠재적 효과를 갖는 경우다.

**Soft mutex.** $E'_E$가 $P_O$와 모순되면 $a'=(P',E',d')$는 $a=(P,E,d)$에 대해 soft mutex다. 즉, $a'$의 종료 효과가 $a$의 실행 전체 구간 조건을 위반한다.

행동 $a=(P,E,d)$는 시각 $t$에서 $P_S$가 만족되고, 구간 $(t,t+d)$에서 $P_O$가 만족되며, $t+d$에서 $P_E$가 만족되고, 구간 $[t,t+d]$ 내에서 $a$와 mutex인 어떤 행동 $a'$도 실행되지 않는다면 시각 $t$에 적용할 수 있다. 구간 $(t,t+d)$에서 $P_O$가 만족되려면, $a$와 실행 구간이 겹치면서 $a$에 대해 soft mutex인 모든 행동 $a'$가 $a$의 종료 **이후**에 종료되어야 한다. 따라서 사전조건이 만족되는 행동은 실행 중인 행동의 종료 조건과 실행 전체 구간 조건에 충돌하거나 이를 훼손하지 않는 한, 동시 실행을 포함하여 어느 시점에나 적용할 수 있다.

마지막으로 $q\in P_O$를 성립시키는 $E_S$의 모든 효과는 결정적이라고 가정한다. CoMDP+에 보상 함수를 추가할 수도 있지만, 우리는 시간 제약을 만족하면서 목표 달성 확률을 최대화하는 목표 지향 문제에 초점을 맞춘다.

## 5. TP-MCTS

TP-MCTS는 두 단계로 동작한다. **오프라인:** CoMDP+ 도메인을 순간적 행동을 갖는 fMDP와 시간 제약으로 변환한다. **온라인:** 현재 상태에 대응하는 루트에서 탐색 트리를 확장하여 행동과 실행 시점을 선택한다. 선택한 시점에 행동을 적용하고, 이를 반복한다.

TP-MCTS는 다음과 같은 가정하에 동작한다.

1. 모든 명제 $g\in\mathcal{G}$가 만족되면, 행동 실행 도중이더라도 목표가 달성된 것으로 간주한다. 다만 간단한 변경으로 모든 행동이 종료되어야 한다는 조건도 추가할 수 있다.
2. 실행 중인 행동은 중지할 수 없다.
3. 알고리즘은 탐색 중에 흐르는 시간을 고려하지 않는다. 즉, 탐색 단계에서는 시간이 멈춰 있다고 간주한다.
4. 고전적 TP처럼 행동들을 정확히 동시에 시작할 수 없으며, 시작 시점은 $\epsilon$만큼 분리되어야 한다.[^4]

실제로는 온라인 의사결정 시간이 최소 $\epsilon$의 역할을 하며, 가정 (3)에 따라 이 값은 행동의 지속시간에 비해 무시할 수 있다고 가정한다. 실제로 정확히 동시에 수행되어야 하는 행동은 명시적인 행동 조합을 정의하여 표현할 수 있다. 이러한 조합을 협업 행동(collaborative actions)이라고 부르기도 한다 [Shekhar and Brafman, 2020].

### 5.1. 오프라인 전처리

각 지속시간 행동 $a$를 두 개의 순간적 행동 $a_{start}$와 $a_{end}$로 분할하고, $a_{end}$가 $a_{start}$보다 $d$ 시간 단위 뒤에 배치되도록 하는 제약을 추가한다. 이 순간적 행동들을 **스냅 행동(snap actions)**이라고 한다 [Coles et al., 2010a; Benton et al., 2012; Jiménez et al., 2015]. $a_{start}$는 시작 조건과 시작 효과를 처리하고, $a_{end}$는 종료 조건과 종료 효과를 처리한다. $a$를 더 많은 순간적 행동으로 분할하면, 실행 도중의 특정 시점에 발생하는 추가적인 결정적 사건으로도 확장할 수 있다. 예를 들어 $a_{start},a'_{start}$를 수행한 뒤 $a'_{end},a_{end}$를 수행하는 방식으로 행동 $a,a'$의 동시 실행을 표현할 수 있다.

실행 전체 구간 조건이 만족되도록 각 행동 $a$에 대해 새로운 플루언트(fluent) $InExecution(a)$를 하나씩 추가한다. 이 플루언트는 $a$가 실행되는 동안 참이다. $a$와 mutex인 모든 행동의 시작 사전조건에는 이 플루언트의 부정을 추가하고, $a$와 soft mutex인 모든 행동의 종료 사전조건에도 그 부정을 추가한다. $a_{end}$가 $a_{start}$보다 $d$ 시간 단위 뒤에 발생하도록 STN으로 해당 제약을 추적한다.

형식적으로, CoMDP+ $\langle\mathcal{P},\mathcal{A},\mathcal{G},s_0,D\rangle$가 주어지면 fMDP $\langle\mathcal{P}',\mathcal{A}',\mathcal{G},s_0\rangle$와 몇 가지 보조 데이터를 생성한다. 여기서 다음과 같다.

$$
\mathcal{P}'=\mathcal{P}\cup\{InExecution(a)\mid a\in\mathcal{A}\}
$$

$$
\mathcal{A}'=
\{a_{start}=(P_{a_{start}},E_{a_{start}})\mid a\in\mathcal{A}\}
\cup
\{a_{end}=(P_{a_{end}},E_{a_{end}})\mid a\in\mathcal{A}\}
$$

$a=(P,E,d)$, $P=(P_S,P_O,P_E)$, $E=(E_S,E_E)$라고 하면 다음과 같다.

$$
P_{a_{start}}=P_S\cup(P_O\setminus E_S)\cup\neg InExecution(a)
$$

$$
E_{a_{start}}=\{(c,e\wedge InExecution(a),p)\mid(c,e,p)\in E_S\}
$$

$$
P_{a_{end}}=P_E\cup InExecution(a)
$$

$$
E_{a_{end}}=\{(c,e\wedge\neg InExecution(a),p)\mid(c,e,p)\in E_E\}
$$

추가적인 사전조건과 효과를 통해 mutex 및 soft mutex 행동이 잘못 적용되지 않게 한다.

- $a$가 $a'$와 mutex이면, $a'_{start}$의 사전조건에 $\neg InExecution(a)$를 추가한다.
- $a$가 $a'$와 soft mutex이면, $a'_{end}$의 사전조건에 $\neg InExecution(a)$를 추가한다.

동일한 그라운드 행동(ground action)의 두 실행은 서로 겹칠 수 없다고 가정한다.[^5] 원래 효과가 확률적이면 $a_{start}$와 $a_{end}$ 중 해당되는 행동의 효과도 확률적이며, 여기에 $InExecution$ 명제에 대한 효과가 추가된다. 따라서 각 시점의 상태는 현재 실행 중인 행동들의 집합을 반영한다. 이러한 조건으로 생성된 fMDP가 CoMDP+의 엄격한 mutex와 soft mutex 조건을 모두 준수하게 된다.

fMDP 외에도, 원래 행동 $a$에 대응하는 $a_{start},a_{end}$ 쌍의 대응 관계, $a$의 지속시간, 마감시한 $D$를 유지한다. 이를 통해 알고리즘이 관련 제약을 STN에 추가할 수 있다.

### 5.2. 온라인 해결

온라인 단계에서 TP-MCTS는 상태 $s_0$와 초기 STN인 $initSTN$을 포함하는 초기 루트 노드를 생성한다. 이 초기 STN에는 $startPlan$, $endPlan$ 사건과 다음 제약이 있다.

$$
endPlan-startPlan\leq D
$$

이후 목표를 달성하거나 마감시한이 지날 때까지 다음 과정을 반복한다. **Search:** $root$에서 다음에 수행할 행동을 찾는다. **Schedule:** 이 행동의 실행 시점을 배치한다. **Step:** 행동을 실행한다. **Update:** 현재 상태와 갱신된 STN을 포함하도록 $root$를 갱신한다.

#### 탐색(Search)

TP-MCTS는 현재 $root$에서 시작하여 온라인 의사결정마다 할당된 시간을 사용해 상태 노드와 행동 노드로 이루어진 탐색 트리를 구축한다. 상태 노드는 상태를 포함한다. 행동 노드는 행동과, 해당 행동으로 끝나는 분기에 관련된 시간 제약을 나타내는 STN을 포함한다. 두 종류의 노드 모두 가치 $n.V$와 방문 횟수 $n.N$을 유지한다. 가치의 형태는 뒤에서 설명할 두 TP-MCTS 버전에 따라 다르다.

탐색은 MCTS의 네 단계인 선택(Select), 확장(Expand), 평가(Evaluate), 역전파(Backpropagate)로 이루어진다. 독자가 MCTS에 익숙하다고 가정한다. 따라서 지면 제약으로 의사코드는 MCTS에서 변경된 부분에 집중한다. 행동 노드와 깊이 제한은 대부분 생략하며, 그에 따라 행동 노드의 STN은 자식 상태 노드에 연결한다. Select, Expand, Step, UpdateSTN 함수도 생략한다. 전체 의사코드는 GitHub 저장소에서 확인할 수 있다.

**선택(Select).** 의사코드에서는 생략하며 표준 MCTS를 따른다. 루트에서 트리를 순회하고, UCB 기준 [Auer et al., 2002]을 적용하여 행동을 선택한다. 행동의 효과 분포에 따라 다음 상태를 샘플링한다. 목표 상태, STN이 일관적이지 않은 상태(예를 들어 어떤 해도 마감시한을 맞출 수 없는 경우), 또는 새로운 자식 상태 $s$에 도달하면 종료한다.

**확장(Expand).** 의사코드에서는 생략한다. 새로운 상태 $s$를 트리에 추가한다. $s$에서 허용되는 각 행동 $a$에 대해 자식 행동 노드를 추가한다. 이 노드는 $a$와, 부모의 STN에 관련 사건 및 다음 제약 (c1)–(c4)를 추가하여 얻은 STN을 포함한다.

**c1**

$$
startPlan-a\leq 0
$$

**c2**

$$
a-endPlan\leq 0
$$

**c3**

$$
pa(a)-a<0
$$

여기서 $pa(a)$는 $a$의 부모 노드에 있는 행동이다.

**c4** $a$가 시작 행동이고 $end_a$가 그 종료 행동이면 다음과 같다.

1. $end_a-a=d$. 또한 $end_a$를 STN에 추가한다.
2. STN에 있으나 아직 선택되지 않은 모든 종료 행동 $end_{a'}$에 대해 $a-end_{a'}<0$을 추가한다.

(c3)과 (c4.2)는 $a$가 이전에 선택된 모든 행동 이후이면서 아직 선택되지 않은 모든 종료 행동 이전에 배치되도록 보장한다.

**평가(Evaluate).** MCTS의 평가 단계는 시뮬레이션, 즉 롤아웃으로 노드의 가치를 평가한다. 대신 TP-MCTS는 해당 노드에서 제시간에 목표에 도달할 확률을 추정하는 새로운 휴리스틱 PTRPG를 사용한다.

**역전파(Backpropagate).** 뒤에서 설명하는 두 방법을 사용하여 말단 노드의 정보를 트리 위쪽으로 역전파한다.

#### 스케줄링(Schedule)

표준 MDP에서 결정할 것은 다음에 **어떤** 행동을 실행할지뿐이다. 표준 MCTS처럼 가장 높은 가치를 가진 행동을 선택한다. 그러나 시간 도메인에서 행동의 가치는 그 행동을 **언제** 실행하는지에 달려 있다. 예를 들어 마감시한 이후에 배치하면 아무 가치가 없다. 따라서 실행 시점도 선택해야 한다.

이상적으로는 성공적으로 종료할 확률을 최대화하는 행동 $a$와 실행 시점 $t$를 선택하고자 한다. 그렇게 할 수 있다면 마감시한이 있는 문제에 대해 점근적으로 최적인 알고리즘을 얻을 수 있다. 마감시한 때문에 트리의 깊이가 제한되므로 궁극적으로 말단 노드는 목표를 달성하거나 막다른 상태가 된다. 또한 극한에서 MCTS가 각 확률적 효과를 샘플링하는 빈도는 그 효과의 실제 확률로 수렴한다.

그러나 확률적 행동이 주어졌을 때 항상 성공하는 정책을 찾는 현재 최선의 알고리즘도 트리 크기에 대해 다항 시간, 따라서 깊이에 대해 지수 시간이 걸린다 [Hunsberger and Posenato, 2016]. 우리의 설정은 훨씬 더 복잡하다. 공통 행동을 어떤 분기들에서 일관되게 배치할 수 있는지 확인하면서, 가능한 정책들에 대해 최대화하여 각 정책 부분 트리의 최대 성공 확률을 평가해야 한다. 원칙적으로 혼합 정수 계획법으로 이를 수행할 수 있지만, 아주 작은 트리를 넘어서는 경우 계산적으로 현실적이지 않다. 따라서 말단 노드 STN의 정보 중 일부만 트리 위쪽으로 전파하는 휴리스틱을 사용한다. 결과적으로 우리의 알고리즘은 점근적 최적성이 보장되지 않지만, 실험에서는 기존 방법보다 우수한 성능을 보인다.

우리는 Evaluate, Backpropagate, Schedule 단계를 조합하는 두 방식, **earliest**와 **root-interval**을 고려한다.

**Earliest.** UCT [Kocsis and Szepesvári, 2006]처럼 각 노드에 가치 $V$와 방문 횟수 $N$을 유지하며, 둘 다 0으로 초기화한다. 새 말단 노드에서 evaluate로 계산한 추정 성공 확률을 모든 조상 노드의 $V$에 더하고, 각 조상의 방문 횟수 $N$을 1 증가시킨다. 평균 가치가 가장 높은 루트 행동을 선택한다. 그 행동에 연결된 STN이 일관적이라고 판단하는 가장 이른 시점에 행동을 배치한다.

Earliest는 선택된 행동 노드의 STN에만 의존한다. 따라서 계획의 미래 행동들에서 비롯되는 루트 행동의 실행 시점 제약을 무시한다. 예를 들어, 루트 행동 $a_{start}$가 $q$를 추가하고 $a_{end}$는 이를 부정하며, 뒤에 실행되는 행동 $a'_{start}$의 사전조건이 $q$라고 하자. $a_{start}$를 너무 일찍 배치하면 $a'_{start}$가 $a_{end}$보다 먼저 일어나야 한다는 제약을 만족시킬 수 없다. Root-Interval은 말단 노드의 STN으로 이러한 정보를 추론하여 위쪽으로 전파한다.

**Root-Interval.** 이 버전에서 각 노드 $n$은 단일 값 대신 방문 횟수 $N$과, $t\in I_0=[0,D]$에서 $[0,1]$로의 함수 $V(t)$를 유지한다. $n.V(t)$는 $n$으로 이어지는 루트 행동을 시각 $t$에 배치할 때 목표를 달성할 확률의 추정치다.

Evaluate는 말단 노드의 STN과 PTRPG의 추정치를 사용하여 다음과 같이 함수를 초기화한다. $n$을 말단 노드라고 하자. PTRPG가 $n$에 대해 반환한 계획 성공 확률을 $p$라고 하자. $n$으로 이어지는 루트 행동을 $t\in I$에 배치하면 $n$까지의 경로에 있는 **모든** 행동에 대해 적법한 스케줄이 존재하도록 하는 시점들의 집합을 $I$라고 하자. 의사코드 33행에서는 이를 $STN.legalRoot$라고 표기한다. STN에서 $I$는 항상 구간이며, $n$의 STN으로부터 효율적으로 계산할 수 있다. 모든 $t\in I$에 대해 $n.V(t)=p$로 설정하고, 모든 $t\notin I$에 대해 $n.V(t)=0$으로 설정한다.

이 정보를 $n$의 조상들에게 다음과 같이 역전파한다. 각 조상의 방문 횟수를 증가시키고, 개념적으로 가치 함수를 시점별로 갱신한다. 즉, 모든 $t\in I_0$에 대해 각 조상의 $V(t)$에 $n.V(t)$를 더한다. Search가 종료되면 $\max_t V(t)/N$을 최대화하는 행동을 반환한다(17행). 이후 Schedule은 그 최대값을 달성하는 가장 이른 시점을 선택한다(28행). 말단 노드에서 $I$가 구간이므로, 말단이 아닌 노드에서는 $V$를 상수 값을 가진 구간들의 집합으로 표현할 수 있다. 각 갱신은 매우 효율적이다. 다만 루트에서 이 집합의 크기는 최악의 경우 말단 노드 수에 선형적이며, 따라서 깊이에 대해서는 최악의 경우 지수적이다.

#### 알고리즘 1. TP-MCTS(root-interval 버전)

| 행 | 의사코드 |
|---:|---|
| 1 | **procedure** TP-MCTS(CoMDP+ $\langle\mathcal{P},\mathcal{A},Tr,\mathcal{G},s_0\rangle$) |
| 2 | $\quad\langle\mathcal{P}',\mathcal{A}',\mathcal{G},s_0\rangle=\mathrm{TransformTofMDP}(\langle\mathcal{P},\mathcal{A},Tr,\mathcal{G},s_0\rangle)$ |
| 3 | $\quad root=(s_0,initSTN())$ // 노드의 상태 + STN 구성 요소 |
| 4 | $\quad$ **repeat** |
| 5 | $\qquad a,V_a()\leftarrow\mathrm{SEARCH}(root)$ |
| 6 | $\qquad t\leftarrow\mathrm{SCHEDULE}(a,V_a())$ |
| 7 | $\qquad root\leftarrow(\mathrm{Step}(a,t),\mathrm{UPDATESTN}(a,t,root.STN))$ |
| 8 | $\quad$ **until** $\mathrm{Terminal}(root.state)$ |
| 9 | **end procedure** |
| 10 | **procedure** SEARCH(Node $root$) |
| 11 | $\quad$ **while** 계산 예산이 남아 있는 동안 **do** |
| 12 | $\qquad n_{leaf}\leftarrow\mathrm{SELECT}(root)$ |
| 13 | $\qquad\mathrm{EXPAND}(n_{leaf})$ |
| 14 | $\qquad V()=\mathrm{EVALUATE}(n_{leaf},n_{leaf}.STN)$ |
| 15 | $\qquad\mathrm{BACKPROP}(root,n_{leaf},V())$ |
| 16 | $\quad$ **end while** |
| 17 | $\quad a_{best}\leftarrow\underset{\text{root actions }a}{\arg\max}\;\max_t(a.V(t)/a.N)$ |
| 18 | $\quad$ **return** $a_{best},a_{best}.V()$ |
| 19 | **end procedure** |
| 20 | **procedure** BACKPROP(Node $root$, Node $n_{leaf}$, func $V_{leaf}()$) |
| 21 | $\quad$ **for all** $n_{leaf}$의 부모에서 $root$까지의 분기에 있는 노드 $n$ **do** |
| 22 | $\qquad\forall t\in[0,deadline],\;n.V(t)\leftarrow n.V(t)+V_{leaf}(t)$ |
| 23 | $\qquad n.N\leftarrow n.N+1$ |
| 24 | $\quad$ **end for** |
| 25 | **end procedure** |
| 26 | **procedure** SCHEDULE(action $a$, func $V_a()$) |
| 27 | $\quad T_{max}\leftarrow\arg\max_t V_a(t)$ // 구간을 반환한다 |
| 28 | $\quad t\leftarrow\min_t T_{max}$ |
| 29 | $\quad$ **return** $t$ |
| 30 | **end procedure** |
| 31 | **procedure** EVALUATE(Node $n$, STN $stn$) |
| 32 | $\quad c\leftarrow PTRPG(n,stn,\mathcal{G})$ |
| 33 | $\quad I\leftarrow stn.legalRoot$ |
| 34 | $\quad\forall t\in I,\;V(t)\leftarrow c;\;\forall t\notin I,\;V(t)\leftarrow0$ |
| 35 | $\quad$ **return** $V()$ |
| 36 | **end procedure** |

#### 실행과 갱신(Step and Update)

선택한 행동 $a$를 선택한 시각 $t$에 적용하고(Step, 의사코드에서는 생략), 다음 의사결정을 위한 새로운 루트 노드를 생성한다(7행). 이 노드는 실제 세계에서 $a$를 적용한 결과 상태와 STN을 포함한다. 새 STN은 현재 루트 노드의 STN에 해당 행동, 위의 제약 (c2)–(c4), 다음 제약을 추가하여 얻는다.

$$
a-startPlan=t
$$

앞에서 설명했듯이 이 제약들은 $a$가 이전에 선택한 모든 행동 이후에 배치되도록 보장한다. 또한 탐색은 실행 단계 다음에 이루어지므로, $a$가 실행된 이후에만 다음 행동을 선택한다. 따라서 시각 $t$에서 $a$를 $t+\delta$에 실행하도록 배치하면, $t+\delta$ 이전에는 다른 어떤 행동도 실행되지 않는다. 구간 $[t,t+\delta]$ 동안 트리를 추가로 확장할 수 있다. 일부 MCTS 구현처럼, $a$의 실제 결과에 대응하는 부분 트리를 다음 의사결정에 재사용할 수 있다.

#### PTRPG

우리는 시간 완화 계획 그래프 휴리스틱 TRPG [Coles et al., 2008], 샘플링, 베이지안 기법의 아이디어를 결합하여 개발한 휴리스틱 함수로, 말단 노드 $n$에서 제시간에 목표를 달성할 확률을 추정한다. PTRPG는 확률적이며 각 말단 노드에 대해 한 번 실행한다. 리터럴 집합 $L$을 노드 $n$의 상태에 있는 모든 리터럴로 초기화하여 유지한다. 현재 시각 $t$는 $n$의 STN에서 $endPlan$이 가질 수 있는 가장 작은 일관적인 값으로 초기화한다. 또한 적용 불가 제약들의 집합 $C$를 유지한다. 이 제약들은 STN에 있으나 아직 선택되지 않은 종료 행동을 가장 이른 실행 가능 시점 이전에는 적용하지 못하게 한다.

각 반복에서 사전조건이 $L$에 포함되며, 시각 $t$에 $C$에 의해 적용 불가로 판정되지 않는 모든 행동을 ‘적용’한다. 즉, 맥락 조건들이 $L$에 포함되는 각 효과 맥락에 대해 효과 $e$를 하나 샘플링하여 $L$에 추가한다. $L$은 일반적으로 모순되는 리터럴들을 포함하므로, 서로 모순되는 맥락에 대응하는 여러 효과가 추가될 수 있다. 적용한 각 행동 $a_{start}$에 대해, $a_{start}$와 $a_{end}$가 $t+d$ 이전에는 적용될 수 없다는 제약을 $C$에 추가한다. 여기서 $d$는 $a_{start}$에 대응하는 지속시간이다. 적용된 행동은 동일한 시각에 다른 행동을 적용할 수 있게 만들 수 있다. 이 과정을 시각 $t$에 더 이상 새로운 행동을 적용할 수 없을 때까지 계속한다. 그 뒤 $t$를 $t+d'$로 증가시킨다. 여기서 $d'$는 시각 $t$에 적용한 행동 $a_{start}$들의 지속시간 중 최솟값이다. PTRPG는 $\mathcal{G}\subseteq L$이거나 $t>D$이면 종료한다.

시각 $t_g$에 리터럴 집합 $L$로 종료했고 $\mathcal{G}\subseteq L$이라고 하자. 베이지안 확률 모델링 기법 [Gelman et al., 2013]을 사용하여 $t_g$로부터 성공 확률 $p$의 휴리스틱 추정치를 구한다. 시간 범위에서 제약 없는 공간으로의 logit 변환, 그 공간에서의 아핀 변환, 변환된 제약 없는 공간에서 $[0,1]$로의 로지스틱 시그모이드(expit) 변환을 차례로 적용하여 시간 영역을 확률 영역으로 변환한다. 구체적으로 매개변수 $a,b,c$가 주어지고 $D$가 마감시한일 때 다음과 같이 정의한다.

$$
\begin{aligned}
(1)\quad&D'=D+c;\\
(2)\quad&z_1=\ln\left(\frac{t_g}{D'-t_g}\right);\\
(3)\quad&z_2=a*z_1+b;\\
(4)\quad&p=\frac{1}{1+\exp(-z_2)}.
\end{aligned}
$$

$t_g>D$이면 $p=0$으로 설정한다. 그렇지 않으면 $a=-0.5,b=c=1$로 $p$를 계산한다.

잡음이 있기는 하지만, $t_g$는 거의 항상 목표 도달에 필요한 시간을 과소 추정한다. 따라서 $t_g>D$이면 성공할 가능성이 매우 낮으므로 $p=0$으로 설정한다. $t_g=D$이면 목표 달성이 최소한의 가능성만 있다고 간주하며, 이때 다음과 같다.

$$
p=\frac{1}{1+\exp\left(-(a*\ln(D/c)+b)\right)}
$$

$t_g$가 작아질수록 휴리스틱의 완화 가정을 보완할 시간이 더 많아지므로 $p$가 증가한다. 아핀 변환의 매개변수를 조정하면 각 도메인의 특성을 반영하여 휴리스틱 결과와 마감시한 준수 확률 사이의 관계를 조절할 수 있다. 여기서는 이 값들을 최적화하거나 도메인별로 조정하려는 노력은 하지 않았다. 타당해 보이는 간단한 상수들을 선택했으며, 그럼에도 좋은 결과를 얻었다. 도메인별로 더 나은 매개변수를 학습하는 것은 흥미로운 후속 연구 방향이다.

## 6. 실험

두 TP-MCTS 변형인 earliest와 root-interval을 가장 밀접하게 관련된 알고리즘인 MW [Mausam and Weld, 2008]와 비교한다. **MW-RTDP**는 RTDP를 사용하는 원래 MW를 온라인 설정에 맞게 수정한 것이다. 더 공정하게 비교하기 위해 RTDP를 온라인 계획에 더 적합한 경우가 많은 MCTS로 대체한 **MW-MCTS**도 실험했다. TP-MCTS처럼 MW-MCTS도 롤아웃 대신 PTRPG를 사용하여 노드의 가치를 추정한다. 가정 (1)–(4)는 모든 버전에 적용한다.

기존 연구보다 더 많은 도메인을 비교한다. 현실 문제를 모델링하는 구조화된 도메인 다섯 가지를 고려한다. [Mausam and Weld, 2008]에서 사용한 NASA Rover와 Machine Shop, 더 흥미로운 확률적 효과를 갖는 새로운 도메인 Stuck-Car, 그리고 필수 동시 실행을 갖는 두 새로운 도메인 Hosting과 Probabilistic Match-Cellar다. 알고리즘의 기본 성질을 살펴보기 위해 세 가지 합성 도메인도 사용한다. 의사결정 시간 예산을 1초와 10초로 설정하고, 크기가 다른 도메인 인스턴스들을 대상으로 실험했다.

모든 알고리즘은 Python으로 구현했다. 실험에는 AMD EPYC 7702P 64-Core Processor를 사용했다. 각 실험은 100회 반복했다. TP-MCTS 구현은 Unified Planning Framework [Kapellos et al., 2023]로 작성한 도메인 표현을 지원한다.

### 도메인

사용한 도메인들의 주요 특성을 설명한다. 자세한 설명은 보충 자료에 있으며, 도메인 정의는 GitHub 저장소에 있다.

**Stuck Car($C$).** $C$명의 에이전트가 마감시한 전에 $C$대의 자동차를 진흙에서 꺼내야 한다. 에이전트는 자동차를 밀거나 가속 페달을 밟을 수 있으며, 두 행동을 동시에 할 수도 있다. 자동차를 미는 행동은 가속 페달을 밟는 행동보다 성공 확률이 높다. 두 행동을 동시에 실행하면 각각을 독립적으로 수행하는 것보다 성공 확률이 높아지지만 더 오래 걸리며, 에이전트가 지칠 수 있다. 에이전트는 돌을 찾아 자동차 밑에 놓아 탈출을 도울 수도 있다. 돌의 품질은 성공 확률에 영향을 주며, 품질이 낮은 돌은 버리는 편이 나을 수 있다.

**Hosting-$v$.** 손님이 도착하기 전에 집을 청소하고 음식을 준비해야 한다. 청소와 요리는 동시에 할 수 있다. 요리로 바닥이 더러워져 나중에 청소가 필요할 수 있다. 두 가지 버전이 있다. 더 복잡한 버전은 필수 동시 실행을 갖는다. 이 버전에서는 빗자루가 없어 에이전트가 이를 찾아야 한다. 빗자루를 찾을 확률이 주어지며, 찾는 동안에는 조명을 켜 두어야 한다.

**Prob Match Cellar($O$).** 필수 동시 실행을 갖는 Match Cellar 도메인 [Coles et al., 2009]의 확률적 변형으로, 퓨즈 수리 행동이 실패할 수 있다.

**Nasa Rover($R$)와 Machine Shop($O$).** MW가 행동 지속시간과 확률적 효과를 추가한 고전적 도메인들이다. 일부 행동은 실패할 수 있으며, 예를 들어 서로 다른 기계를 사용하는 행동들은 서로 다른 지속시간을 갖는다.

**Simple-$x$.** 서로 상호작용하지 않는 $x$개의 행동이 각각 지속시간 4를 가지며 고유한 목표 하나를 달성한다. 모든 행동을 동시에 실행하는 것이 가장 좋다. $x$가 증가하면 MW의 표현 크기는 지수적으로 증가하지만 해의 깊이는 1로 유지된다. 반면 우리의 행동 공간, 해의 깊이, 명제 수는 선형적으로 증가한다.

**Conc.** 마감시한을 맞추는 데 필요한 최대 수준의 동시 실행을 제공할 수 있는지 시험하도록 설계했다. 1초짜리 행동 네 개, 2초짜리 행동 두 개, 4초짜리 행동 하나, 9초짜리 행동 하나가 있다. 9초의 마감시한을 맞추려면 시각 4와 5 사이를 제외하고 각 종류에서 하나씩 총 네 행동을 동시에 실행해야 한다.

**Prob Conc+$G$.** Conc의 확률적 변형으로, 지속시간 8인 결정적 행동 하나와 지속시간이 각각 4, 2, 1인 확률적 행동 세 개로 구성된다. 목표를 달성하려면 이 행동들이 모두 성공해야 한다. 이 행동 집합에 목표와 무관하고 서로 상호작용하지 않는 행동 $G$개를 추가한다.

### 표 1. 탐색 단계당 1초를 사용했을 때의 성공률

모든 성공률의 단위는 %다. **굵은 글씨**는 원문에서 표시한 최상위 결과다. 성공률이 같으면 평균 메이크스팬으로 순위를 정한다. $\lvert\mathcal{A}\rvert$와 $\lvert\mathcal{P}\rvert$는 각각 행동 수와 명제 수다. ‘—’는 8시간 안에 컴파일하지 못했음을 뜻한다. ‘처리·해결 불가’는 원문의 “Cannot Process and Solve”다.

| 문제 | $(\lvert\mathcal{A}\rvert,\lvert\mathcal{P}\rvert)$ | TP-MCTS earliest | TP-MCTS root | MW-RTDP | MW-MCTS |
|---|---:|---:|---:|---:|---:|
| Stuck Car(1) | (7, 9) | 68 | **91** | 33 | 83 |
| Stuck Car(2) | (24, 18) | 60 | **81** | 14 | 24 |
| Hosting-1 | (2, 3) | 0 | **100** | 0 | 0 |
| Nasa Rover(1) | (33, 27) | 91 | 67 | 79 | **92** |
| Nasa Rover(2) | (66, 80) | **83** | 79 | 0 | 0 |
| Nasa Rover(3) | (99, 159) | **71** | 70 | — | — |
| Machine Shop(2) | (30, 26) | **96** | 75 | 21 | 52 |
| Machine Shop(3) | (75, 45) | **84** | 50 | 0 | 0 |
| Machine Shop(4) | (148, 68) | 40 | **48** | — | — |
| Simple-10 | (10, 10) | **100** | **100** | **100** | 31 |
| Simple-11 | (11, 11) | **100** | **100** | 59 | 16 |
| Simple-12 | (12, 12) | **100** | **100** | 0 | 29 |
| Simple-13 | (13, 13) | **100** | **100** | 0 | 30 |
| Simple-15 | (15, 15) | **100** | **100** | 0 | 23 |
| Conc | (9, 9) | **100** | 0 | 0 | 0 |
| Prob Conc+7 | (11, 5) | **94** | **94** | 72 | 64 |
| Prob Conc+8 | (12, 5) | 94 | **95** | 37 | 76 |
| Prob Conc+9 | (13, 5) | **96** | 86 | 24 | 88 |
| Prob Conc+10 | (14, 5) | **93** | 92 | 37 | 92 |
| Hosting-2 | (4, 4) | 0 | **87** | 처리·해결 불가 | 처리·해결 불가 |
| P. Match Cell.(1) | (2, 4) | **95** | 90 | 처리·해결 불가 | 처리·해결 불가 |
| P. Match Cell.(2) | (6, 8) | **85** | 85 | 처리·해결 불가 | 처리·해결 불가 |
| P. Match Cell.(3) | (12, 12) | **75** | 72 | 처리·해결 불가 | 처리·해결 불가 |
| P. Match Cell.(4) | (20, 16) | **70** | 56 | 처리·해결 불가 | 처리·해결 불가 |
| P. Match Cell.(5) | (30, 20) | **46** | **46** | 처리·해결 불가 | 처리·해결 불가 |

### 표 2. 탐색 단계당 10초를 사용했을 때의 성공률

| 문제 | TP earliest | TP root | MW-RTDP | MW-MCTS |
|---|---:|---:|---:|---:|
| S. Car(1) | 91 | **94** | 31 | 91 |
| S. Car(2) | **69** | 62 | 13 | 37 |
| Hosting-1 | 0 | **100** | 0 | 0 |
| Rover(1) | **91** | 90 | 65 | **91** |
| Rover(2) | **86** | 50 | 0 | 0 |
| Rover(3) | **78** | 65 | — | — |
| Shop(2) | **98** | 88 | 64 | 82 |
| Shop(3) | **74** | 42 | 0 | 0 |
| Shop(4) | **58** | 23 | — | — |
| Simple-10 | **100** | **100** | **100** | 22 |
| Simple-11 | **100** | **100** | **100** | 27 |
| Simple-12 | **100** | **100** | **100** | 7 |
| Simple-13 | **100** | **100** | **100** | 11 |
| Simple-15 | **100** | **100** | 0 | 18 |
| Conc | **100** | **100** | 87 | 12 |
| P.Conc+7 | 90 | **95** | 84 | 48 |
| P.Conc+8 | 91 | 91 | **94** | 53 |
| P.Conc+9 | 92 | **96** | 91 | 55 |
| P.Conc+10 | **97** | 91 | 68 | 62 |
| Hosting-2 | 0 | **93** | 처리·해결 불가 | 처리·해결 불가 |
| P.MatchC(1) | **93** | 89 | 처리·해결 불가 | 처리·해결 불가 |
| P.MatchC(2) | **83** | 81 | 처리·해결 불가 | 처리·해결 불가 |
| P.MatchC(3) | **80** | 56 | 처리·해결 불가 | 처리·해결 불가 |
| P.MatchC(4) | **79** | 47 | 처리·해결 불가 | 처리·해결 불가 |
| P.MatchC(5) | **69** | 61 | 처리·해결 불가 | 처리·해결 불가 |

### 결과

TP-MCTS의 오프라인 컴파일 시간은 대개 0.01초 미만이며, 가장 큰 Machine Shop 문제에서도 0.35초가 걸리므로 무시할 수 있는 수준이다. MW의 컴파일 시간은 Rovers(2)에서 74(원문에 단위 생략), Machine Shop(3)에서 28분에 이르며, 이 문제들의 더 큰 버전에서는 제한 시간을 초과한다.

표 1과 표 2는 의사결정당 각각 1초와 10초를 사용하여 100회 시도했을 때 각 플래너의 성공률을 보여준다. 충분히 어려운 문제가 되도록 마감시한은 최적 계획의 길이에 한 번의 행동 실패를 허용할 시간을 더한 값으로 설정했다. 추가 결과는 GitHub 저장소에 있다.

다음과 같은 전반적인 경향이 나타난다.

1. **MW-MCTS는 거의 항상 MW-RTDP보다 우수하다.** RTDP가 더 나은 경우는 작은 Simple 도메인뿐이다. 이 도메인에서는 행동 사이에 상호작용이 없으므로 가치 함수를 빠르게 갱신할 수 있다.
2. **TP-MCTS는 거의 모든 도메인에서 우수하다.** 예외는 두 가지다. Nasa Rover(1)에서는 1초가 주어졌을 때 MW가 더 짧은 해의 깊이로 이점을 얻는다. 이 이점은 더 큰 Nasa Rover(2)에서는 사라진다. 또한 10초가 주어진 Prob-Conc+8에서는 MW-RTDP의 성공률이 더 높다. 다른 Prob-Conc 변형에서의 성능을 고려하면 이는 성공률 추정의 분산 때문일 수 있다. 세 구조화된 도메인에서는 도메인 크기가 알고리즘에 미치는 영향을 명확히 볼 수 있다.
3. **탐색 시간이 추가되면 거의 항상 모든 알고리즘의 성공률이 높아진다.** 그러나 두 표 모두에서 경향 (1)과 (2)는 유지된다.
4. **Hosting-2와 Prob MC($i$)는 필수 동시 실행이 필요하므로 MW 방식으로는 해결할 수 없다.**

Simple-$x$는 mutex가 아닌 행동의 수가 늘어날 때 적법한 행동 조합의 수가 지수적으로 증가하므로 MW 알고리즘의 확장성이 저하된다는 점을 보여준다. 해의 깊이가 더 얕더라도 모든 행동을 탐색할 시간이 충분하지 않아 해를 발견할 가능성이 낮다. 시간을 더 주면 확장성이 조금 나아진다. TP-MCTS는 더 깊은 해를 필요로 하지만, PTRPG와 결합한 MCTS는 더 유망한 경로에 탐색을 집중할 수 있다. Nasa Rover(2), Machine Shop(2), Machine Shop(3)에서도 비슷한 양상이 관찰된다.

earliest와 root-interval을 비교하면, 시간 제약이 복잡하지 않고 시간이 적게 주어졌을 때는 더 많은 노드를 확장할 수 있는 earliest가 더 좋은 성능을 보인다. 따라서 행동을 가능한 한 일찍 시작하려는 전략은 흔히 좋은 휴리스틱이다. 그러나 시간이 충분하면 root-interval이 더 자주 성공하며, Hosting처럼 시간적 의존성이 더 복잡한 도메인에서는 root-interval만이 문제를 안정적으로 해결한다.

추가 실험 결과는 GitHub 저장소에서 확인할 수 있으며, 다음을 보여준다.

1. 마감시한을 완화하면 성공률은 증가하지만 메이크스팬에는 거의 영향을 주지 않는다.
2. PTRPG의 평가식은 성공률에 상당한 영향을 줄 수 있다. 그럼에도 모든 변형 사이의 상대적인 성능은 비슷하게 유지되며, TP-MCTS는 계속해서 MW 변형들보다 훨씬 강한 성능을 보인다.

## 7. 요약

우리는 지속시간을 가지며 동시에 실행되는 행동을 갖는 MDP에서 계획을 수행하는 최초의 온라인 알고리즘을 제시했다. TP-MCTS는 MCTS와 시작/종료 행동 및 STN을 비롯한 시간 계획 기법을 새로운 역전파 방식과 PTRPG 휴리스틱에 결합하여, 온라인으로 행동을 선택하고 그 실행 시점을 배치한다. TP-MCTS는 표현력이 풍부하면서도 간결한 표현을 사용하고, 기존 방법보다 확장성이 좋으며, 필수 동시 실행을 처리하는 이 유형의 최초 온라인/오프라인 알고리즘이다.

## 감사의 글

이 연구는 Ben-Gurion University of the Negev의 Lynn and William Frankel Center for Computer Science와, 같은 대학의 Agricultural, Biological and Cognitive Robotics Initiative를 통한 Helmsley Charitable Trust의 지원을 일부 받았다.

## 각주

[^1]: 표기를 다소 느슨하게 사용하여, $\mathcal{P}$로 모든 리터럴을 가리키는 경우도 있다.

[^2]: CoMDP+는 시간 지정 초기 리터럴(timed initial literals, TIL)도 지원한다. TIL $(l,t)$는 시각 $t$에 리터럴 $l$이 참이 됨을 뜻한다. TIL은 마감시한과 시간 창을 표현할 수 있다. 시각 0에 실행되는 CoMDP+ 행동으로 컴파일할 수 있다 [Cresswell and Coddington, 2003].

[^3]: 문맥상 명확할 때는 $E_x$를 가능한 효과들의 집합 $\{e\mid(c,e,p)\in E_x\}$을 나타내는 데에도 사용한다.

[^4]: 그렇지 않으면 한 행동이 동시에 실행되는 다른 행동의 같은 시점 효과를 자신의 사전조건으로 사용할 수 있으며, 이는 의미론적으로 바람직하지 않다.

[^5]: 그렇지 않으면 계획 문제는 결정 불가능하다 [Gigante et al., 2020].

## 참고문헌

서지 정보는 원문을 유지했다.

- [Altman, 1999] Eitan Altman. *Constrained Markov decision processes*, volume 7. CRC press, 1999.
- [Auer et al., 2002] Peter Auer, Nicolò Cesa-Bianchi, and Paul Fischer. Finite-time analysis of the multiarmed bandit problem. *Machine Learning*, 47(2-3):235–256, 2002.
- [Barto et al., 1995] A.G. Barto, S.J. Bradtke, and S.P. Singh. Learning to act using real-time dynamic programming. *Artificial Intelligence*, 672(1-2):81–138, 1995.
- [Beaudry et al., 2010] Eric Beaudry, Froduald Kabanza, and Francois Michaud. Planning for concurrent action executions under action duration uncertainty using dynamically generated Bayesian networks. In *ICAPS 2010*, volume 20, pages 10–17, 2010.
- [Benton et al., 2012] J. Benton, Amanda Jane Coles, and Andrew Coles. Temporal planning with preferences and time-dependent continuous costs. In Lee McCluskey, Brian Charles Williams, José Reinaldo Silva, and Blai Bonet, editors, *In ICAPS 2012*. AAAI, 2012.
- [Bernstein et al., 2002] Daniel S. Bernstein, Robert Givan, Neil Immerman, and Shlomo Zilberstein. The complexity of decentralized control of Markov decision processes. *Math. Oper. Res.*, 27(4):819–840, 2002.
- [Beutler and Ross, 1986] Frederick J. Beutler and Keith W. Ross. Time-average optimal constrained semi-Markov decision processes. *Advances in Applied Probability*, 18(2):341–359, 1986.
- [Bit-Monnot et al., 2020] Arthur Bit-Monnot, Malik Ghallab, Félix Ingrand, and David E. Smith. FAPE: a constraint-based planner for generative and hierarchical temporal planning. *CoRR*, abs/2010.13121, 2020.
- [Boutilier et al., 2000] Craig Boutilier, Richard Dearden, and Moises Goldszmidt. Stochastic dynamic programming with factored representations. *Artificial Intelligence*, 121:49–107, 2000.
- [Buffet and Aberdeen, 2009] Olivier Buffet and Douglas Aberdeen. The factored policy-gradient planner. *Artificial Intelligence*, 173(5-6):722–747, 2009.
- [Carreno et al., 2022] Yaniel Carreno, Yvan Petillot, and Ronald Petrick. Temporal planning with incomplete knowledge and perceptual information. *arXiv preprint arXiv:2207.09709*, 2022.
- [Coles et al., 2008] Andrew Coles, Maria Fox, Derek Long, and Amanda Smith. Planning with problems requiring temporal coordination. In *AAAI*, pages 892–897, 2008.
- [Coles et al., 2009] Andrew Coles, Maria Fox, Keith Halsey, Derek Long, and Amanda Smith. Managing concurrency in temporal planning using planner-scheduler interaction. *Artificial Intelligence*, 173(1):1–44, 2009.
- [Coles et al., 2010a] A. J. Coles, A. I. Coles, M. Fox, and D. Long. Forward-chaining partial-order planning. In *ICAPS 2010*. 2010.
- [Coles et al., 2010b] Amanda Jane Coles, Andrew Coles, Maria Fox, and Derek Long. Forward-chaining partial-order planning. In *ICAPS 2010*, pages 42–49. AAAI, 2010.
- [Coulom, 2006] Rémi Coulom. Efficient selectivity and backup operators in Monte-Carlo tree search. In *International conference on computers and games*, pages 72–83. Springer, 2006.
- [Cresswell and Coddington, 2003] Stephen Cresswell and Alexandra Coddington. Planning with timed literals and deadlines. In *Proceedings of 22nd Workshop of the UK Planning and Scheduling Special Interest Group*, pages 23–35, 2003.
- [Cushing et al., 2007] William Cushing, Subbarao Kambhampati, Mausam, and Daniel S. Weld. When is temporal planning really temporal? In Manuela M. Veloso, editor, *IJCAI 2007, Proceedings of the 20th International Joint Conference on Artificial Intelligence, Hyderabad, India, January 6-12, 2007*, pages 1852–1859, 2007.
- [Dechter et al., 1991] Rina Dechter, Itay Meiri, and Judea Pearl. Temporal constraint networks. *Artificial intelligence*, 49(1-3):61–95, 1991.
- [Foss and Onder, 2005] Janae N Foss and Nilufer Onder. Generating temporally contingent plans. *Planning and Learning in A Priori Unknown or Dynamic Domains*, page 62, 2005.
- [Fox and Long, 2003] Maria Fox and Derek Long. PDDL2.1: an extension to PDDL for expressing temporal planning domains. *J. Artif. Intell. Res.*, 20:61–124, 2003.
- [Gelman et al., 2013] A. Gelman, J.B. Carlin, H.S. Stern, D.B. Dunson, A. Vehtari, and D.B. Rubin. *Bayesian Data Analysis*. Chapman & Hall/CRC Texts in Statistical Science. CRC Press, 2013.
- [Gigante et al., 2020] Nicola Gigante, Andrea Micheli, Angelo Montanari, and Enrico Scala. Decidability and complexity of action-based temporal planning over dense time. In *AAAI’20*, pages 9859–9866, 2020.
- [Hunsberger and Posenato, 2016] Luke Hunsberger and Roberto Posenato. A new approach to checking the dynamic consistency of conditional simple temporal networks. In Michel Rueher, editor, *CP 2016*, volume 9892, pages 268–286. Springer, 2016.
- [Jiménez et al., 2015] Sergio Jiménez, Anders Jonsson, and Héctor Palacios. Temporal planning with required concurrency using classical planning. *ICAPS 2015*, 25(1):129–137, 2015.
- [Kapellos et al., 2023] K Kapellos, A Micheli, and A Valentini. AIPlan4EU: Planning and scheduling for space applications. In *17th Symposium on Advanced Space Technologies in Robotics and Automation (ASTRA)*, 2023.
- [Kocsis and Szepesvári, 2006] Levente Kocsis and Csaba Szepesvári. Bandit based Monte-Carlo planning. In *ECML*, pages 282–293, 2006.
- [Little et al., 2005] Iain Little, Douglas Aberdeen, Sylvie Thiébaux, et al. Prottle: A probabilistic temporal planner. In *AAAI’05*, 2005.
- [Long and Fox, 2003] Derek Long and Maria Fox. Exploiting a graphplan framework in temporal planning. In *(ICAPS 2003)*, pages 52–61. AAAI, 2003.
- [Mausam and Weld, 2008] Mausam and Daniel S. Weld. Planning with durative actions in stochastic domains. *Journal of Artificial Intelligence Research*, 31:33–82, 2008.
- [Panjkovic and Micheli, 2023] Stefan Panjkovic and Andrea Micheli. Expressive optimal temporal planning via optimization modulo theory. In *AAAI 2023*, pages 12095–12102. AAAI Press, 2023.
- [Puterman, 2005] Martin L. Puterman. *Markov Decision Processes: Discrete Stochastic Dynamic Programming*. Wiley, 2005.
- [Schoenauer et al., 2006] Marc Schoenauer, Pierre Savéant, and Vincent Vidal. Divide-and-evolve: A new memetic scheme for domain-independent temporal planning. In *EvoCOP 2006*, volume 3906 of *Lecture Notes in Computer Science*, pages 247–260. Springer, 2006.
- [Shekhar and Brafman, 2020] Shashank Shekhar and Ronen I. Brafman. Representing and planning with interacting actions and privacy. *Artif. Intell.*, 278, 2020.
- [Smith and Weld, 1999] David E. Smith and Daniel S. Weld. Temporal planning with mutual exclusion reasoning. *IJCAI’99*, page 326–333. Morgan Kaufmann Publishers Inc., 1999.
- [Vidal and Geffner, 2006] Vincent Vidal and Hector Geffner. Branching and pruning: An optimal temporal POCL planner based on constraint programming. *Artif. Intell.*, 170(3):298–335, 2006.
- [Younes and Littman, 2004] Håkan LS Younes and Michael L Littman. PPDDL1.0: The language for the probabilistic part of IPC-4. In *Proc. International Planning Competition*, 2004.
