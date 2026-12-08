# 원본 동작 대조

기준은 [h2r/pomdp-py](https://github.com/h2r/pomdp-py)의 커밋 `bd0e4392247aebfe9a95b449275237dcc25e7737`이다. 소스는 `../09_POMCP/upstream/`에 유지한다. 참조 실행은 고정한 `pomdp-py==1.3.5.1`의 CPython 3.12 Linux wheel을 사용했다. 해당 버전의 PyPI sdist를 내려받아 핵심 `.pyx`·`.pxd` 7개가 GitHub 스냅샷과 바이트 단위로 일치함을 확인했다. 출처와 SHA-256은 [upstream_source.json](../upstream_source.json)에 있다.

## 유지한 검색 규칙

1. 매 시뮬레이션마다 현재 agent belief에서 상태 하나를 균등 추출한다.
2. 새 VNode는 가능한 행동을 확장하고 rollout 값을 반환한다. 이 첫 호출에서 방문 수와 Q값을 갱신하지 않는다.
3. UCB는 미방문 행동을 먼저 고르며, 나머지는 `Q + c * sqrt(log(N+1)/N_a)`로 비교한다. 동률 처리와 float 저장 정밀도를 유지한다.
4. 검색 재귀의 중단은 `depth > max_depth`, rollout 중단은 `depth < max_depth`의 반대 조건이다. 둘을 임의로 같은 경계로 바꾸지 않았다.
5. 즉시 보상과 `gamma ** nsteps`로 할인한 다음 값을 합산한 뒤 방문 수를 올리고 평균 Q값을 갱신한다. `nsteps == 0`인 트리 전이는 보상만 반환한다.
6. POMCP particle은 **진입 시 이미 존재한** `depth == 1` 노드에만 저장한다. 새 노드 생성 시의 첫 입자를 보충해서 넣지 않는다.
7. 최종 행동은 최대 Q값이다. 최대 방문 수 선택으로 바꾸지 않았다.
8. 실제 관측 후 대응 관측 노드를 root로 올리고 원래 트리의 children을 유지한다. 관측을 찾지 못하면 `Particle deprivation.` 오류다.
9. 입자 보충은 원래 초기 particle 수를 최소값으로 쓴다. 기존 집합이 더 크면 자르지 않는다. 보충할 때는 증가 중인 결과 집합이 아니라 보충 전 입자 집합에서 추출한다.
10. 양수 `num_sims`가 있으면 고정 반복 수가 시간 예산보다 우선한다. 두 예산이 모두 음수면 1초 검색을 사용한다.

Rollout에서 `nsteps == 0`이 계속 반환되면 원본도 깊이가 진행하지 않을 수 있다. 임의 반복 상한이나 대체 행동을 추가하지 않았다. 비교에서는 깊이 0으로 이 경로의 트리 처리만 검사했으며, 무한 rollout을 실행했다고 표시하지 않는다.

## 차등 검사

원본 `pomdp_py.POMCP.plan/update`를 직접 호출한다. 원본 검색을 Python으로 새로 흉내 낸 oracle이 아니다. 두 언어에 같은 seed·입자 순서·행동 열거 순서·고정 반복 수를 제공하고 매 결정 및 관측 갱신 후 다음을 비교한다.

- 최종 행동과 시뮬레이션 수
- 전체 VNode/QNode 트리 구조와 삽입 순서
- 노드 방문 수와 Q값, 허용 오차 없는 수치 비교
- 각 노드의 순서 있는 입자 목록과 agent belief
- 실제 history와 update 후 유지된 subtree
- 관측 미발견 또는 빈 입자로 인한 동일 실패

Tiger의 Python set 순서는 프로세스별로 다르므로 두 언어 모두 `open-left, open-right, listen` 및 `tiger-left, tiger-right` 순서를 명시했다. 확률이나 보상·검색 규칙은 바꾸지 않았다. 유한 모델 테스트의 관측은 기존 관측 가지에서 골라 update를 검사한다. 이를 실제 환경에서 얻은 성공률로 해석하지 않는다.

| 조건 | 포함한 경로 |
|---|---|
| Tiger | 확률 관측·전이, 행동 선택, 반복 계획과 belief 갱신 |
| 최초 확장 1회 | 초기 rollout만 수행, 방문 수 미갱신 |
| 최초 확장 2회 | 첫 관측 노드의 입자가 비어 있는 원본 동작 |
| 확률 유한 모델 | 비정수 보상, 여러 전이·관측 분기 |
| prior + 고정 rollout | 초기 방문 수·가치와 preferred action 덮어쓰기 |
| 깊이 0 | 재귀와 rollout의 서로 다른 경계 |
| 복수 step | `gamma ** nsteps`, 입자 깊이 제한의 실패 |
| 0 step 트리 전이 | 역전파 생략과 관측 자식 미생성 |
| 할인율 1·탐색 상수 0 | 동률 선택과 action 순서 |

9조건 × 6개 seed가 모두 통과했다. 정확한 호출 수와 오류 일치는 [verification.json](verification/verification.json)을 따른다. 시스템·컴파일러·시간 예산이 달라져도 모든 실행이 동일하다는 주장은 하지 않는다. 이후 Tomato 어댑터를 추가한 바이너리에서도 54건이 통과했다. 원본 코어와 별도 모델 어댑터의 검증은 [adapter_verification.json](verification/adapter_verification.json)으로 구분한다. Butler 연결, 대규모 모델 성능, 별도 Option 실행기와 RockSample 전체 실행은 아직 검증하지 않았다.

## Tomato 지식 정책과 코어의 구분

2026-11-18 추가한 `--rollout tomato`는 어댑터 정책이다. 공개 관측에 따른 작업 순서, 행동 열거 순서, 기존 `ActionPrior`와 particle 보충의 `StateTransform` 인터페이스를 사용한다. `search.cc`·`tree.cc`·`model.cc`·`random.cc`의 코어는 변경하지 않았다. 위 54건 대조는 원본 코어의 동작을 검사하며, 새 Tomato 정책이 원본 균등 rollout과 같은 행동을 낸다는 뜻은 아니다. 원본 설정의 재현에는 `--rollout random`과 당시 실행 설정을 함께 지정한다.

## 별도 factorized belief 모드

2026-11-19 `--belief-update factorized`를 추가했다. 이 모드는 초기 factor prior와 실제 공개 관측으로 posterior를 생성하며, 원본 `POMCP.update()`를 호출하지 않는다. 따라서 이 모드까지 원본과 동일하다고 보고하지 않는다. 원본 트리 갱신과 particle 부족 실패는 `--belief-update tree`로 재현한다. rollout과 갱신 모드는 독립 설정이다. 일반 POMCP 코어와 차등 비교용 프로토콜은 유지한다.

## 현재 기준선 복원

2026-11-19 기본을 random rollout + prior 0 + 원본 tree 갱신으로 복원했다. 규칙 rollout 실험에서도 모델의 행동 순서를 유지하고, StateTransform을 주지 않으며, 빈 관측 가지를 피하려고 plan을 추가 호출하지 않는다. `factorized` 갱신과 양수 guide prior는 명시적 별도 확장이다. 이전 확장 성공을 기준선의 결과로 보고하지 않는다.

2026-11-19 행동별 categorical transition을 모델 어댑터에 추가했다. POMCP는 기존 `Model::sample(state, action, random)` 계약으로 상태·관측·보상을 받으며 코어의 UCT·rollout·belief 갱신은 바꾸지 않았다. stochastic 모델에서 이전 factorized 확장은 거부하며, 원본 tree 갱신을 사용한다.
