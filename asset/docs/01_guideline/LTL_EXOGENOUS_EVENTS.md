# 외생 이벤트를 LTL 제약으로 표현하기

작성: 2026-11-04. 토마토·집사 도메인을 이용한 입문 학습자료다. **이 문서는 명세를 설계하는 가이드이며, 현재 benchmark에 외생 이벤트나 LTL 기능을 구현한 기록은 아니다.** 내일의 PO·online·no-event·고정 duration 단계는 그대로 유지한다.

읽고 나면 다음을 구분할 수 있어야 한다.

1. 환경이 발생시키는 사건과 로봇이 달성할 목표.
2. 행동의 실행 조건과 전체 실행열이 만족할 제약.
3. “언젠가”, “다음 단계”, “10분 이내”.
4. 실제로 만족한 물리 조건, 관측으로 아는 조건, monitor가 추적하는 의무.

아래 공식·예제·구현 구조는 이 프로젝트를 위한 작성 예다. 원 논문의 문장이나 기존 solver가 그대로 지원하는 입력 문법으로 읽지 않는다. 절별 참고 출처와 권장 학습 순서는 마지막에 모았다.

## 1. 먼저 답: 이벤트와 LTL은 서로 다른 역할이다

“토마토가 떨어지면 10분 안에 버린다”를 세 부분으로 나눈다.

| 부분 | 예 | 담당 |
|---|---|---|
| 사건 발생 | 7200초에 t07이 떨어짐 | 주어진 환경 timeline 또는 event transition |
| 즉시 상태 변화 | on-vine 해제, fallen 설정, 이전 처리 완료 표시 무효화 | 환경 전이 모델 |
| 이후 의무 | 새 낙과 처리 요청 r17을 600초 안에 완료 | task specification/monitor |

정성적인 LTL 응답 제약은 다음과 같이 쓸 수 있다.

\[
  G(arrive\_r17 \rightarrow F\,done\_r17).
\]

**이 식은 r17이 실제로 발생하도록 만들지 않는다.** 환경이 r17을 발생시킨 실행에서 무엇을 만족해야 하는지를 규정한다. 이동·줍기·버리기의 실행 가능성, 손 점유, 고정 duration도 이 식만으로 생기지 않는다.

따라서 기본 구조는 다음과 같다.

```text
환경의 사건/상태 전이 모델 + LTL 계열의 의무 명세 + planner + 실행기/검증기
```

주어진 이벤트라면 planner가 이벤트 발생 여부·시각을 선택하거나, 부담스럽다는 이유로 삭제할 수 없어야 한다.

## 2. “주어진 외생 이벤트”의 세 가지 의미

| 경우 | 알고 있는 것 | 적합한 시작점 |
|---|---|---|
| 발생 목록·시각이 모두 given | r17은 7200초에 발생 | 고정 timeline + ground된 요청별 제약 |
| 이벤트 종류·대응 규칙만 given | 언제 떨어질지는 모르지만 낙과 시 처리 | 환경 입력으로 trigger를 받아 monitor 생성 |
| 조건이 만족되면 물리적으로 발생 | 특정 상태에서 자동으로 사건 발화 | event transition 모델 + 해당 사건의 의무 |

처음에는 **첫 번째 경우의 유한 목록**으로 연습하는 것이 명확하다. 예를 들어 `[(r17, 7200, t07, 600)]`을 planner와 무관하게 환경에 고정한다. 이후 사건 시각이 알려지지 않은 경우로 넓힐 수 있다.

목록을 사전에 알고 있는지와 실제 상태를 완전관측하는지는 별개다. 발생 시각이 알려져도 사건의 대상 상태는 숨겨져 있을 수 있고, 시각을 몰라도 공개 메시지로 도착을 즉시 알 수 있다.

## 3. 논리식을 쓰기 전에 실행 로그의 뜻부터 고정한다

### 3.1. 상태 명제와 사건 명제

| 명제 | 종류 | 의미 |
|---|---|---|
| `fallen_t07` | 상태 | t07이 현재 바닥에 있음 |
| `fall_r17` | 사건 pulse | 이번 시각에 낙과 사건 r17이 발생함 |
| `holding_trash_t07` | 상태 | 현재 t07을 쓰레기로 들고 있음 |
| `discard_end_r17` | 사건 pulse | r17에 대응하는 버리기가 이번 시각에 끝남 |
| `done_r17` | 누적 완료 fact | r17의 완료 조건을 달성한 이력 |
| `known_fallen_t07` | 지식 | 로봇이 t07의 낙과를 알고 있음 |

pulse는 다음 로그 위치에서는 꺼진다. 상태 명제는 다른 전이가 바꾸기 전까지 유지될 수 있다. 같은 `fall` 이름을 둘 다에 쓰면 반복 발생과 관측 시점을 혼동하기 쉽다.

### 3.2. 이 자료의 trace 규약

유한 실행열을 다음처럼 표기한다.

\[
 \pi=\sigma_0\sigma_1\cdots\sigma_N,\qquad \sigma_i\subseteq AP.
\]

시간이 있으면 `((τ0, σ0), …, (τN, σN))`로 기록한다. `AP`는 미리 정한 atomic proposition 집합이다.

- `σ_i`는 **해당 happening의 효과를 적용한 뒤의 상태**와 그 시각의 사건 pulse를 포함한다.
- 실제 상태가 바뀌는 모든 시각을 기록한다. 알려진 시간창 경계·deadline도 monitor queue에 넣는다.
- 같은 시각의 동시 사건은 하나의 happening으로 합쳐 처리한다. 충돌하는 효과의 의미는 물리 모델에서 먼저 정한다.
- 행동 시작 전 상태를 검사하려면 `robot_idle_before`처럼 별도의 pre-state label을 사용한다.

마지막 규칙이 중요하다. 행동 시작과 동시에 `robot_busy=true`로 바뀌는 post-state 로그에서 `G(start_robot_action -> !robot_busy)`라고 쓰면 **정상적인 모든 시작을 금지할 수 있다.** 이 경우 검사할 식은 `G(start_robot_action -> robot_idle_before)`다.

시간창·숨어 있던 상태 변화가 로그에서 누락되면 monitor가 검사하는 것은 실제 실행이 아니라 불완전한 기록이다.

## 4. 필요한 LTL 연산자

| 기호 | 이름 | 위치 i에서의 뜻 |
|---|---|---|
| `!p` 또는 `¬p` | not | p가 거짓 |
| `p & q` | and | 둘 다 참 |
| `p -> q` | implication | p이면 q |
| `X p` | next | 바로 다음 로그 위치에서 p |
| `F p` | eventually | 현재 또는 이후 어떤 위치에서 p |
| `G p` | always | 현재부터 모든 위치에서 p |
| `p U q` | strong until | 언젠가 q가 나오고, 그 전까지 p |
| `p W q` | weak until | q 전까지 p; q가 끝내 없어도 p가 계속 참이면 허용 |

핵심 의미 두 개는 다음과 같다.

\[
 \pi,i\models Fp\iff\exists j\ge i:\pi,j\models p,
\]
\[
 \pi,i\models p\ U\ q
 \iff \exists j\ge i:\pi,j\models q
 \ \land\ \forall k\in[i,j):\pi,k\models p.
\]

`F`와 `U`는 현재 위치도 포함한다. “반드시 **다음 위치 이후**에 새 응답이 있어야 함”과는 다르다. 예를 들어 `G(request -> X F response)`는 현재 위치의 response를 응답으로 세지 않는다. 다만 X는 여전히 **로그의 한 단계**이며 1초를 뜻하지 않는다.

기본 이론의 입문용 교재는 [Baier·Katoen의 Principles of Model Checking](https://mitpress.mit.edu/9780262026499/principles-of-model-checking/)이다. 이 자료에서는 전체 교재를 먼저 읽기보다 LTL·실행열·automata-based checking 부분을 필요한 순서로 읽는 것을 권한다.

## 5. 근무가 끝나는 문제에는 LTLf를 먼저 이해한다

고전적인 LTL은 보통 무한 실행열을 대상으로 설명한다. 우리 근무는 끝나므로 **finite trace에 해석하는 LTLf**가 자연스러운 출발점이다. LTLf의 근거는 [De Giacomo·Vardi, IJCAI 2013](https://ijcai.org/proceedings/2013/132)에서 확인할 수 있다.

### 5.1. 마지막 위치에서의 차이

이 자료는 strong next를 쓴다.

- 마지막 위치에서 `X p`는 거짓이다. 다음 위치가 없기 때문이다.
- 마지막 위치에서 `F p`는 현재 p가 참이어야 한다.
- `p U q`에서 q가 끝까지 안 나오면 실패한다.
- `p W q`는 q가 없어도 p가 끝까지 유지되면 성공할 수 있다.

따라서 마지막에 새 요청만 발생하고 완료하지 않은 finite trace는 `G(arrive_r -> F done_r)`를 만족하지 못한다.

### 5.2. 최종 목표와 항상 유지 목표는 다르다

집사의 요구는 **마지막에 모든 방이 clean**이지, 요리 중에도 언제나 clean을 유지하라는 뜻이 아니다.

```text
G(clean_kitchen)               항상 깨끗해야 함
F(clean_kitchen)               한 번이라도 깨끗하면 됨
G(last -> clean_kitchen)       마지막에는 깨끗해야 함
```

LTLf에서 `last := !X true`로 마지막 위치를 정의할 수 있다. 이 식은 strong-next의 finite semantics를 전제로 한다. 일반 무한-trace LTL 도구에 그대로 주면 같은 뜻이 되지 않는다.

`F clean_kitchen`만 쓰면 아침 전에 청소하고 저녁에 다시 더러워진 채 끝나도 허용된다. 반대로 `G clean_kitchen`은 현재 도메인에서 의도한 요리의 재오염까지 금지한다.

### 5.3. 일찍 종료해서 미래 이벤트를 피하면 안 된다

환경이 근무 후반에 발생시키기로 한 사건이 있는데, planner가 그 전에 trace를 끝내면 조건부 응답 식이 공허하게 참이 될 수 있다.

주어진 이벤트 전체를 다루려면 다음 중 **어느 종료 계약인지** 정한다.

1. 환경이 고정 근무 종료 H까지 실행을 계속하고 H에서 평가한다.
2. 조기 종료를 허용하되, 미래에 예정된 의무가 더 없음을 별도로 검사한다.

“현재 monitor가 accepting”이라는 사실만으로 미래 입력까지 처리했다고 주장하지 않는다. 이번 가이드의 시간 예제와 작은 검증 코드는 고정 평가 구간 `[0,H]`를 사용한다.

## 6. 자주 쓰는 명세 패턴

### 6.1. 사건에 대한 응답

\[
 G(arrive\_r17\rightarrow F\,done\_r17).
\]

“r17이 도착했다면 근무 종료까지 언젠가 r17을 완료한다.” request–response 패턴의 일반적인 용도와, **원인 한 번당 결과 한 번을 보장하는 패턴은 아니라는 점**은 [Dwyer 등의 공식 패턴 설명](https://matthewbdwyer.github.io/psp/patterns/response.html)에서 확인할 수 있다.

이벤트가 한 번도 발생하지 않으면 위 식은 참일 수 있다. 실제로 반드시 발생하는 given 이벤트는 별도의 환경 timeline이 보장해야 한다.

### 6.2. 안전 조건

\[
 G(holding\_basket\rightarrow\neg navigate\_start).
\]

바구니를 손에 든 상태로 이동하지 못한다는 토마토 규칙의 작성 예다. 로봇에 **적재된** 바구니와 손에 **들고 있는** 바구니를 같은 명제로 만들지 않는다.

또 다른 예는 다음과 같다.

\[
 G(pack\_start\_t07\rightarrow known\_fresh\_t07).
\]

이는 포장 시작의 지식 조건이다. 이 식만으로 포장 duration·용량·토마토 이동 효과가 정의되는 것은 아니다.

### 6.3. 사건의 도착 전부터 있던 의무도 유지

\[
 \Phi=\Phi_{base}\land
 \bigwedge_{r\in R}G(arrive_r\rightarrow F\,done_r).
\]

`R`은 이번에 주어진 유한한 요청 ID 집합이다. 이 big-and 표기는 요청별 식을 나열한다는 메타 표기이며, 일반 propositional LTL parser가 임의의 객체·요청을 자동으로 양화한다는 뜻은 아니다.

새 요청을 받았다고 기존 식을 지우거나 `Φ_base`를 처음부터 다시 시작하지 않는다. 이미 발생한 과거 위반도 재계획으로 없어지지 않는다.

### 6.4. 상태 복구와 새 업무 완료를 구분

- “바닥이 더러워지면 다시 clean”: 상태 복구 목표다. 사건 효과가 clean을 거짓으로 바꿔야 한다.
- “요청 r17을 처리했다는 새 응답”: 요청별 완료 fact나 완료 사건이 필요하다.

어떤 목표는 도착 시 이미 참이면 추가 행동 없이 만족해도 된다. 그 경우 현재 상태를 인정하는 F가 적합할 수 있다. **항상 새 행동이 필요한 것으로 가정하지 말고**, 업무 의미를 먼저 정한다.

## 7. 요청 ID가 필요한 이유

다음 식만으로는 여러 요청의 개별 처리를 보장하지 못한다.

\[
 G(request\rightarrow F\,done).
\]

`done`이 과거부터 계속 참이면 새 요청이 도착한 그 위치에서 이미 만족할 수 있다. 여러 request 뒤 한 번의 done이 모든 request에 대한 응답으로 인정될 수도 있다.

```text
r17: 도착 7200, 대상 t07, 기한 7800
r18: 도착 7500, 대상 t12, 기한 8100
```

개별 완료가 필요한 경우 다음처럼 분리한다.

```text
G(arrive_r17 -> F done_r17)
G(arrive_r18 -> F done_r18)
```

여기서 ID는 과실/방 같은 **대상 객체 ID와 다르다.** 같은 대상에 새로운 의무가 생겨도 r17의 오래된 완료를 r18의 완료로 복사하면 안 된다. 환경·행동 전이가 올바른 ID의 완료 조건만 설정해야 한다.

다만 두 바닥 오염 요청을 한 번의 청소로 함께 해결해도 되는 정책이라면 두 요청이 같은 물리 복구를 공유할 수 있다. ID를 붙이는 것만으로 서로 다른 물리 행동 두 번이 자동으로 강제되지는 않는다. 합쳐 처리해도 되는지까지 작업 규칙으로 정한다.

## 8. “10분 안에”에는 실제 시간을 추가한다

### 8.1. 일반 LTL의 F에는 초 단위가 없다

다음 두 trace는 명제의 순서가 같아 일반 LTL로는 구별되지 않을 수 있다.

| trace | 요청 | 완료 |
|---|---:|---:|
| A | 100초 | 110초 |
| B | 100초 | 10000초 |

`G(arrive_r -> F done_r)`는 둘 다 만족할 수 있다. `X`를 많이 적는 것도 실제 600초 보장이 아니다. 현재 프로젝트는 한 단계의 행동시간이 10초·25초·1800초 등으로 다르다.

### 8.2. 시간 논리 또는 clock monitor

목표를 다음처럼 쓰고 싶을 수 있다.

\[
 G(arrive\_r17\rightarrow F_{[0,600]}\,done\_r17).
\]

여기서 `F_[0,600]`은 **실제 경과시간** 0–600초 안의 완료를 뜻하는 timed-extension 표기다. 일반 LTL/LTLf 문법에 기본 포함된 연산자가 아니다.

이 자료의 사건 응답 예제는 finite timed word에 대해, `F_[a,b] p`를 “현재 위치 i에서 시간 차이가 a–b인 기록 위치 j에 p가 있음”으로 읽는다. 동시 사건을 하나로 합치고 모든 실제 상태 변화·시간창 경계를 기록해야 한다. 상태가 구간 전체에서 유지되는지는 기록 사이의 piecewise-constant 상태까지 함께 검사한다. dense-time signal semantics와 sampled word semantics를 섞어 쓰지 않는다.

실구현의 작은 시작점은 다음과 같다.

```text
r17 도착: release = 7200
상대 기한: delta = 600
절대 기한: deadline = min(release + delta, shift_end)

현재 시각까지 done_r17이면 의무 완료
미완료이고 deadline을 지나면 실패
조용한 구간에도 deadline tick을 queue에 넣어 만료를 검사
```

MTL/MITL은 시간 간격을 논리에 연결하는 정식 배경이다. 특히 MITL의 구간 제약과 punctuality 문제는 [Alur·Feder·Henzinger, 1996](https://www.cis.upenn.edu/~alur/JACM96.pdf)을 참고한다. 이 자료의 모든 수식을 특정 MITL solver의 입력으로 검증한 것은 아니다. 먼저 사용하는 trace semantics·시간 영역·경계 포함 규칙을 고정해야 한다.

### 8.3. 프로젝트의 급수 쿨다운

현재 규칙은 버튼 **종료 후** 1800초가 지나야 다음 버튼을 누를 수 있다는 것이다.

\[
 G(button\_end_s\rightarrow G_{[0,1800)}\neg button\_start_s).
\]

이것은 “30분마다 꼭 물을 줘라”가 아니라 “30분 이내에는 다시 누르지 마라”다. 급수 목표량 달성은 별도로 요구해야 한다.

구현에서는 이전 버튼 종료 시 clock을 0으로 reset하고, 다음 버튼 시작 조건에 `clock >= 1800`을 검사할 수 있다. 정확히 1800초는 허용하므로 금지 구간의 오른쪽은 열려 있다. 실제 PDDL의 epsilon 분리는 별도 실행 경계로 기록한다.

### 8.4. 벌통과 가게의 시간창

벌통 닫기 완료가 근무 시작 후 12600–13200초 구간에 있어야 한다면, 현재 TIL window의 반열린 경계에 맞춘 작성 예는 다음과 같다.

\[
 F_{[12600,13200)}close\_end.
\]

이 식은 그 구간의 완료가 **하나 이상 있음**을 말한다. 구간 밖의 추가 닫기를 금지하려면 `G(close_start -> close_window)`와 `G(close_end -> close_window)` 같은 허용 조건도 필요하다. `close_window`는 timestamp/달력으로 계산하는 AP다.

가게 수집·결제에는 해당 작업의 start·active·end 동안 `shop_open`을 검사한다. 시작만 검사하면 문 닫은 뒤에도 계속 작업하는 trace를 허용할 수 있다. 현재 PDDL과 같은 경계 의미를 쓰는지도 확인한다.

## 9. 토마토 낙과 한 건을 끝까지 모델링하기

다음은 **외생 이벤트를 넣는 다음 단계의 가상 사례**다. 현재 no-event benchmark를 변경한 것이 아니다.

```text
사건 r17
  발생 시각: 7200초
  대상: t07
  위치: row2
  목표: 이번 사건에 대한 낙과 폐기 완료
  기한: 발생 후 600초, 즉 7800초까지
```

### 9.1. 환경 모델

사건이 발생할 수 있는 실제 상태인지 먼저 확인한다. t07을 이미 포장·폐기한 뒤인데도 무조건 “나무에서 떨어졌다”고 쓰면 물리적으로 모순이다. 다음 중 어느 경우인지 선택한다.

- t07이 그 시점에도 나무에 있는 것이 주어진 trace의 유효 조건이다.
- 나무에 있을 때만 발생하는 **조건부** event 모델이다.
- 로봇의 수확으로 예방 가능한 사건이며, 예방을 성공으로 인정하는 별도 명세다.

조건부/예방 가능한 사건을 발생이 무조건 given인 사건과 혼동하지 않는다.

발생이 유효한 경우 전이의 예는 다음과 같다.

```text
on_vine(t07)   := false
fallen(t07)    := true
resolved(t07)  := false       # 이전 미성숙-on-vine 완료를 재사용하지 않음
discarded(t07) := false       # 모델상 과거 표시가 있을 수 있다면 무효화
active(r17)    := true
arrive_r17 pulse := true
```

### 9.2. 물리 행동과 완료 표시

현재 토마토 행동시간을 쓰면, row2에서 빈손·대기 중이라는 가정 아래 다음 처리가 가능하다.

| 시각 | 실행/상태 |
|---|---|
| 7200.000 | 환경이 r17 발생, monitor에 deadline 7800 등록 |
| 7200.001–7220.001 | `pick_fallen_tomato`, 20초 |
| 7220.002–7228.002 | `discard_fallen_tomato`, 8초 |
| 7228.002 | 실제 discarded와 r17 완료 조건을 확인하여 `done_r17` 설정 |

다른 위치에 있거나 손에 물건을 들었다면 이동·손 비우기 시간이 추가된다. LTL을 만족시키기 위해 `done_r17`만 독립 행동으로 켜는 것은 올바른 물리 구현이 아니다.

### 9.3. 명세

```text
원래 의무: Φ_base
추가 의무: G(arrive_r17 -> F done_r17)
추가 기한: completion_time(r17) <= 7800
전체 요구: Φ_base AND 추가 의무 AND 추가 기한
```

시간 논리로 합쳐 쓰면 `G(arrive_r17 -> F_[0,600] done_r17)`이다. 최종 원래 목표와 r17을 모두 만족해야 하며, r17을 처리하느라 기존 벌통/급수/포장 기한을 어겨도 성공으로 세지 않는다.

## 10. 집사 재오염: 식만으로 구현 오류를 고치지는 못한다

현재 집사에서 요리 완료는 알려진 행동 효과이며 돌발 외생 이벤트가 아니다. 향후 외부 오염 요청을 추가할 때도 같은 구분이 필요하다.

```text
cook_end 또는 유효한 spill 사건
  -> 실제 kitchen clean을 false로 변경
  -> 이미 진행 중이던 청소의 유효 표시를 무효화
  -> 마지막에는 kitchen clean 필요
```

`F clean_kitchen`은 오래전 청소로 만족될 수 있다. `G(dirt_event -> F clean_kitchen)`도 새 오염 직후 오래된 청소 완료 효과가 clean을 잘못 켜면 만족해 버릴 수 있다.

프로젝트에서 찾은 “요리 종료 0.001초 뒤 이전 청소기 작업이 vacuumed를 복구”하는 문제는 **물리 전이/condition의 문제**였다. 현재는 `vacuum-pass-valid`를 오염으로 무효화하여 막는다. 올바른 temporal formula를 적어도, 라벨이 틀린 simulator 위에서는 잘못된 실행이 통과할 수 있다.

따라서 specification 검사와 domain transition/condition 검사를 함께 한다. 현재 최종 clean 목표를 누락한 채 더 약한 PDDL만 검사하면 의도를 검증하지 못한다는 점도 같다.

## 11. PDDL과 연결할 때의 역할 분담

### 11.1. 알려진 발생 시각: timed initial literal

PDDL 2.2의 TIL은 planner가 선택하지 않는, 알려진 시각의 결정적·무조건적 외생 변화를 나타낸다. [Edelkamp·Hoffmann의 원 명세](https://ipc08.icaps-conference.org/deterministic/data/edelkamp-hoffmann-ipcbooklet-2004.pdf)를 참고한다.

```lisp
; 문법 설명용 조각. 현재 benchmark에 그대로 추가한 파일이 아니다.
(:init
  (at 7200 (fallen t07))
  (at 7200 (request-active r17))
)
```

객체와 predicates를 선언하고, 필요한 다른 상태 효과도 모델링해야 한다. TIL 두 줄만으로 goal+constraint pair 전체가 생기지 않는다. 조건부로 발생해야 하는 사건을 TIL로 무조건 강제하면 다른 모델이 된다.

### 11.2. 상태 trajectory 제약: PDDL3

개념적으로 다음 대응을 생각할 수 있다.

| 의도 | PDDL3 작성 예 |
|---|---|
| 언젠가 목표 | `(sometime (done r17))` |
| 항상 안전 | `(always (safe))` |
| 요청이면 나중에 완료 | `(sometime-after (request-active r17) (done r17))` |
| 요청 상태에서 600초 안에 완료 | `(always-within 600 (request-active r17) (done r17))` |
| 근무 시작 기준 7800초까지 완료 | `(within 7800 (done r17))` |

`within 7800`은 **근무 시작 기준**이다. 요청마다 상대 기한이 다르면 그대로 재사용할 수 없다. 위 temporal planning 문맥은 초 단위 elapsed time이며, classical STRIPS의 happening 횟수와 혼동하지 않는다.

PDDL3는 LTL 임의 식을 모두 넣는 통일 입력 언어가 아니다. 원 명세의 제한된 trajectory operators와 해당 solver의 지원 범위를 확인해야 한다. [Gerevini·Long의 PDDL3 명세](https://www.cs.yale.edu/homes/dvm/papers/pddl-ipc5.pdf)가 기준 자료다.

**현재 OPTIC 바이너리에 이 예제를 넣어 실행 검증한 것은 아니다.** 현재 FO 파일은 TIL·durative 조건·완료 fact를 사용한다. arbitrary LTL/PDDL3 constraint를 그대로 지원한다고 가정하지 않는다. hard 의무를 `preference`로 감싸서 soft 목표로 바꾸지도 않는다.

### 11.3. 조건 발화 event: PDDL+ 등

물리 조건이 충족되면 자동으로 사건이 발생하는 모델은 일반 로봇 행동과 구분해야 한다. PDDL+의 action/event/process 구분은 [Fox·Long, JAIR 2006](https://ipc08.icaps-conference.org/deterministic/data/fox-long-jair-2006.pdf)에서 배울 수 있다.

`handle_fall`이라는 로봇 행동을 만들었다고 실제 낙과의 발생 모델이 생기는 것은 아니다. planner가 필수 환경 event를 선택하지 않아도 되는 것처럼 구현하면 사건을 회피해 명세를 공허하게 만족시킬 수 있다.

## 12. 온라인 monitor와 planner에 붙이기

LTLf 식은 DFA로 변환하여 유한 trace의 수용 여부를 추적하는 데 사용할 수 있다. finite-trace synthesis 배경은 [De Giacomo·Vardi, IJCAI 2015](https://ijcai.org/proceedings/2015/223)를 참고한다.

낙과 한 건에 대한 이해용 상태 기계는 다음과 같다. 실제 업무 단계는 물리 모델이 담당하며, 그림은 완료 의무만 감시한다.

```mermaid
stateDiagram-v2
    [*] --> NotArrived
    NotArrived --> Pending: arrive_r17 / deadline 등록
    Pending --> Done: 유효한 done_r17, 시각 <= deadline
    Pending --> Failed: deadline 만료 또는 미완료 근무 종료
    Done --> Done: 다른 사건
    Failed --> Failed: 이후 재계획으로 과거 위반을 지우지 않음
```

### 12.1. 두 가지 구성 중 하나를 고른다

**정적 식:** 유한한 요청 목록을 미리 알면 요청별 조건을 모두 넣고 초기 automaton을 만든다.

**도착 시 monitor 생성:** 종류만 주어지거나 요청이 실행 중 도착하면, 도착한 요청에 대해 template monitor와 deadline을 생성한다. 기존 monitor의 진행 상태는 유지한다.

같은 요청을 정적 식에도 넣고 동적 생성으로도 또 넣어 중복 의무를 만들지 않는다. 개수가 무한히 늘 수 있는 요청은 고정된 몇 개 AP만으로 모두 구별된다고 가정하지 않는다. ground ID의 상한 또는 runtime monitor collection 정책이 필요하다.

### 12.2. 결합 상태

```text
FO: (물리 state, 현재 시각, 실행 중 과정 queue, monitor states)
PO: (물리 state와 monitor state의 결합에 대한 belief, 공개 시각, 알려진 queue)
```

monitor 상태를 planner에 넣지 않으면 이미 발생한 의무를 상태에서 잃어 Markov 표현이 불충분해질 수 있다. 단, state와 monitor의 모든 조합을 미리 펼쳐야 한다는 뜻은 아니다. 활성 요청별 상태를 따로 저장할 수도 있다.

### 12.3. 처리 순서

1. 현재 시각까지 실제 환경 사건·행동 종료·달력 변화를 처리한다.
2. 같은 시각의 효과 충돌을 물리 모델의 규약대로 정리한다.
3. 해당 happening의 post-state와 pulse labels를 만든다.
4. 기존 monitor를 한 번 갱신하고, 선택한 방식에 따라 새 의무를 등록한다.
5. 같은 시각의 완료를 먼저 인정한 뒤 deadline 만료를 판정한다. `<= deadline`을 허용할 때 경계에서 중요하다.
6. 남은 물리 조건·의무·기한으로 다음 로봇 행동 또는 wait를 계산한다.
7. 계산 중 실제 시간이 흘렀다면 queue와 조건을 갱신하고 dispatch한다.

현재 연구의 **결정당 5초**는 행동 실행열의 `F_[0,5]`로 대체하지 않는다. planner 호출의 wall-clock 응답시간을 외부에서 측정해야 한다. 원하는 제약이 어느 시계에 속하는지 먼저 정한다.

### 12.4. monitor는 planner가 아니다

monitor는 위반·미완료를 판정할 수 있어도 다음 로봇 행동을 찾아 주지는 않는다. automaton을 만들거나 reward를 붙였다는 이유로 기한이 hard하게 보장되는 것도 아니다. 실제 applicability·자원·clock·종료 조건과 계획 알고리즘을 함께 연결해야 한다.

## 13. PO에서 특별히 조심할 것

실제 event와 관측한 event는 다를 수 있다.

```text
실제 낙과: 7200초
처음 관측: 7400초
실제 발생 후 600초 기한: 7800초
```

기한이 물리적 발생 기준이라면 관측 시점부터 600초를 다시 주어 8000초로 늘리면 안 된다. 반대로 사용자 요청의 기한을 메시지 도착 기준으로 정의했다면 그 계약을 사용한다. 둘 중 어느 의미인지를 정해야 한다.

발생 시각이 `[a,b]`로만 알려졌고 모든 가능한 세계에서 보장하려면, 남은 최악 기한은 `a + 600`을 기준으로 계산해야 한다. 관측 지연 때문에 이미 지나갔을 수도 있다. 관측 불가능한 사건에 즉시 대응을 보장하려면 감지 가능성·최대 지연 같은 환경 가정도 필요하다.

planner에 private truth를 그대로 넣어 monitor를 갱신하면 PO를 푼 것이 아니다. 실제 성공을 채점하는 evaluator의 monitor와, 관측/belief에서 다음 행동을 선택하는 planner의 정보를 분리한다. 숨은 라벨 때문에 automaton 상태도 불확실하면 `(state, monitor_state)`의 **상관관계**를 belief에 유지한다.

PO finite-trace synthesis의 이론적 연결은 [De Giacomo·Vardi, IJCAI 2016](https://ijcai.org/proceedings/2016/152)을 참고한다. 이 논문을 인용했다고 현재 프로젝트의 POMDP 실행기나 일반 timed solver가 구현된 것은 아니다.

## 14. 주어진 사건과 환경 가정

가끔 다음 구조를 사용한다.

\[
 A_{env}\rightarrow\Phi_{robot}.
\]

`A_env`는 허용되는 환경 입력의 가정, `Φ_robot`는 로봇의 보장이다. 예를 들어 사건이 근무 종료 뒤에는 들어오지 않는다는 가정, 주어진 이벤트 목록의 발생 규칙 등이 있다.

주의할 점은 다음과 같다.

- 로봇이 해야 할 완료 행동을 환경 가정에 넣어서는 안 된다.
- planner가 실패할 때만 사건이 발생하지 않도록 환경을 바꾸면 비교 조건이 달라진다.
- 가정 위반 trace에서 implication이 참이라고 해서 작업 성공으로 채점하면 안 된다. 입력 가정 위반으로 따로 분류한다.
- “개별 사건은 처리 가능”과 “원래 일과 모든 사건을 공동으로 기한 내 처리 가능”은 다르다.

목록이 완전히 주어진 한 에피소드의 planning과, 가능한 모든 환경 입력에 대응하는 reactive synthesis도 구분한다. 후자는 정책의 보장 범위가 더 강하다.

## 15. 작은 실행 예제: 상대 deadline 검사

다음 Python은 **given 요청 목록에 대한 fresh 완료 기록**을 검사한다. 일반 LTL/LTLf compiler나 PO planner가 아니다. 각 요청 ID에 새 완료가 필요하며, fixed shift end까지 평가한다는 계약이다.

```python
# ltlg_exogenous_given_response_example

def check_given_responses(requests, completions, horizon):
    # requests: id -> (실제 도착 시각, 허용 응답시간)
    # completions: id -> 실제 새 완료 시각
    # 같은 id의 과거 완료를 재사용하지 않는다.
    if horizon < 0:
        raise ValueError("negative horizon")
    unknown = set(completions) - set(requests)
    if unknown:
        raise ValueError("completion without request")
    failures = {}
    for rid, (arrival, allowance) in requests.items():
        if not 0 <= arrival <= horizon or allowance < 0:
            raise ValueError("invalid event contract")
        deadline = min(arrival + allowance, horizon)
        done = completions.get(rid)
        if done is None:
            failures[rid] = "missing"
        elif done < arrival:
            failures[rid] = "before arrival"
        elif done > deadline:
            failures[rid] = "late"
    return not failures, failures

requests = {"r17": (7200, 600), "r18": (7500, 600)}
assert check_given_responses(
    requests, {"r17": 7228.002, "r18": 8100}, 14400
)[0]  # 정확한 deadline 포함
assert not check_given_responses(
    requests, {"r17": 7228.002}, 14400
)[0]  # r17만 끝내고 r18을 빠뜨리면 실패
```

이 코드는 실행 중 pending·deadline tick을 관리하는 runtime monitor를 구현한 것은 아니다. 실제 시스템은 completion이 물리 행동과 올바르게 연결됐는지, 이벤트가 주어진 timeline과 같은지, 원래 목표도 만족했는지를 별도로 검사해야 한다. 동시 사건의 처리 순서와 부동소수점 epsilon 정책도 실행기에서 정한다.

## 16. 도구를 고를 때

| 도구/계층 | 확인할 용도 | 주의할 경계 |
|---|---|---|
| [LTLf2DFA 공식 저장소](https://github.com/whitemech/LTLf2DFA) | LTLf/PPLTL 식을 DFA로 변환 | 초 단위 시간 조건이 자동 추가되지 않음. MONA 등 의존성 확인 |
| [RTAMT 공식 저장소](https://github.com/nickovic/rtamt) | STL 계열의 실시간 명세 monitoring | LTLf planning/synthesis 도구와 동일하지 않음. 사용하는 시간 의미 확인 |
| 현재 OPTIC | 기존 durative/TIL FO 계획 | 임의 LTL monitor·PO 정책·PDDL+ event를 자동 지원한다고 가정하지 않음 |
| 프로젝트 실행기 | 실제 state·clock·환경 사건·응답시간 기록 | 이 계층이 잘못되면 논리식 검사도 실제 의도와 어긋남 |

공식 도구 설명에서 기능을 확인했지만 이번 작업에서 도구를 설치하거나 해당 도구로 식을 compile한 것은 아니다. 현재 Docker 패키지를 변경하지 않았다.

## 17. 스스로 풀어보기

1. `G(request -> F done)`은 요청이 아예 없는 trace에서 어떤 값을 갖는가? 주어진 사건의 누락을 어떻게 잡을 것인가?
2. 아침 청소 뒤 저녁 요리로 더러워진 채 끝난 trace는 `F clean`, `G clean`, `G(last -> clean)`을 각각 만족하는가?
3. `request, unrelated_event, done`의 세 위치에서 `X done`과 `F done`은 어떻게 다른가? 각 위치가 몇 초 간격인지는 일반 LTL이 아는가?
4. t07이 두 번 처리 요청의 대상이 되었는데 첫 요청의 `done`이 계속 참이다. 두 번째 요청을 어떻게 구분할 것인가?
5. 실제 사건이 7200초, 관측이 7400초이고 600초 응답 기한이면 deadline은 언제인가?
6. 현재 급수 최소 간격을 `F_[1800,1800] press`로 쓰면 원래 의도와 어떻게 달라지는가?

<details>
<summary>답과 확인할 점</summary>

1. 참일 수 있다. given timeline의 발생 기록과 의무 목록을 별도로 검증한다. 로봇의 성공으로 사건 누락을 덮지 않는다.
2. 중간에 clean이었다면 F는 참, 처음부터 끝까지 clean이 아니면 G는 거짓, 마지막이 dirty이면 최종 조건도 거짓이다.
3. request 위치에서 X done은 거짓이고 F done은 참이다. 시간 차이는 별도 timestamp/clock이 필요하다.
4. 새 요청 ID와 fresh 완료를 연결하거나, 상태 복구형 업무라면 새로운 오염이 실제 상태/완료 증거를 무효화하도록 정의한다. 두 요청을 한 행동으로 함께 해결해도 되는지는 별도 정책이다.
5. 물리 발생 기준이면 7800초다. 메시지 수신 기준의 다른 계약이면 그 기준을 명시해야 한다.
6. 정확히 1800초 뒤 재급수하라는 의무가 되어 늦은 급수를 금지하고 재급수까지 강제할 수 있다. 원래 조건은 최소 간격과 총 급수량을 별도로 둔다.

</details>

## 18. 권장 학습 순서와 출처

| 순서 | 자료 | 읽을 목적 |
|---|---|---|
| 1 | 이 문서 §1–7 | trace·상태/사건·F/G/X·요청 ID |
| 2 | [Baier·Katoen, Principles of Model Checking, 2008](https://mitpress.mit.edu/9780262026499/principles-of-model-checking/) | LTL·automata·model checking의 교과서적 기초. 목차에서 관련 부분을 골라 읽기 |
| 3 | [De Giacomo·Vardi, LTL/LDL on Finite Traces, 2013](https://ijcai.org/proceedings/2013/132) | 유한 근무의 LTLf 의미 |
| 4 | [Dwyer 등의 Response Pattern](https://matthewbdwyer.github.io/psp/patterns/response.html) | 반복 요청, 응답·선후행의 차이, one-to-one 아님 |
| 5 | [Alur·Feder·Henzinger, The Benefits of Relaxing Punctuality, 1996](https://www.cis.upenn.edu/~alur/JACM96.pdf) | 실제 시간·구간·punctuality의 이론 |
| 6 | [Edelkamp·Hoffmann, PDDL2.2, 2004](https://ipc08.icaps-conference.org/deterministic/data/edelkamp-hoffmann-ipcbooklet-2004.pdf), [Gerevini·Long, PDDL3 technical report, 2005](https://www.cs.yale.edu/homes/dvm/papers/pddl-ipc5.pdf) | 알려진 환경 변화와 trajectory constraints의 구분 |
| 7 | [Fox·Long, PDDL+, 2006](https://ipc08.icaps-conference.org/deterministic/data/fox-long-jair-2006.pdf) | action/event/process와 실제 전이 모델 |
| 8 | [De Giacomo·Vardi, Finite-Trace Synthesis, 2015](https://ijcai.org/proceedings/2015/223), [Partial-Observability Synthesis, 2016](https://ijcai.org/proceedings/2016/152) | 명세 검사에서 정책 합성·PO로 확장 |

처음에는 §1–10과 연습문제를 읽고, given 낙과 한 건을 타임라인에 손으로 그려 보는 것으로 충분하다. 이후 “유효한 완료 표시”, “deadline 경계”, “기존 목표 보존”을 만족하는 monitor를 작성하고 planner와 연결한다. 현재 no-event PO 실행기가 안정화되기 전에 외생 이벤트를 실제 benchmark에 추가하지 않는다.
