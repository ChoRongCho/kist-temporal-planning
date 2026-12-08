# 이식 범위

대상은 `pomdp-py`의 일반 POMCP다. 다른 baseline인 `01_TP_MCTS_CPP`의 탐색·PTRPG·STN은 가져오지 않는다. 기존 C++ 코드에서는 검증된 CPython MT19937 구현 방식만 재사용했다.

| 원본 | C++ | 동작 |
|---|---|---|
| `algorithms/po_uct.pyx` | `src/core/search.cc`, `src/core/tree.cc` | UCB1, 확장, rollout, 평균 가치 갱신, 최종 argmax |
| `algorithms/pomcp.pyx` | `src/core/search.cc` | Particle 누적, 실제 관측 후 subtree 재사용 |
| `representations/belief/particles.pyx::particle_reinvigoration` | `src/core/model.cc` | 기존 입자 복사, 부족분만 원래 집합에서 재표본, 선택적 상태 변환 |
| `representations/distribution/particles.pyx::Particles.random` | `src/core/search.cc`, `src/core/random.cc` | Particle 균등 표본 추출 |
| `framework/basics.pyx::sample_generative_model` | `Model::sample` | `(next_state, observation, reward, nsteps)` 생성 모델 계약 |
| `problems/tiger/tiger_problem.py` | `src/core/models.cc::TigerModel` | 상태·관측 확률, 보상, 균등 rollout |

POMCP에 필요한 POUCT 동작은 `POMCP` 안의 `simulate_base`에 대응시켰다. POUCT를 임의 belief로 실행하는 별도 공개 클래스는 제공하지 않는다. Value Iteration·BLQR 등 다른 solver, 임의의 Python 모델 실행, 모든 upstream benchmark와 GUI는 이식 대상이 아니다.

## 표현의 대응

- State: Python 객체 대신 `State::clone()`과 `State::key()`를 구현하는 C++ 불변 상태 객체. 모델은 상태의 내부 구조를 자유롭게 정한다.
- Action·Observation: Python 객체의 동등성·해시 대신 문자열 ID. 모델 내부 의미는 ID에 대응시킨다.
- Particle: 순서와 중복을 유지하는 상태 포인터 벡터. 원본의 deepcopy 지점에서는 `clone()`한다.
- 트리: Python 삽입 순서 dict 대신 삽입 순서를 보존하는 벡터. 같은 값일 때 먼저 나온 행동을 선택한다.
- Q값·config: 원본 `.pxd`의 `float` 저장 정밀도를 유지한다. 생성 모델이 반환하는 reward는 double이며 rollout 진입에서는 원본처럼 float로 변환한다. 명시적 T/O/R 모델의 reward 정밀도는 모델 어댑터가 정한다.
- 난수: CPython의 정수 seed·`random()`·`_randbelow`에 대응한다. 지원 seed 범위는 부호 없는 64비트다. Python의 무제한 정수·문자열 seed 전체를 구현한 것은 아니다.
- 출력: upstream의 tqdm 진행 바와 입자 보충 안내는 구현하지 않았다. 오류 예외는 native 프로세스에서 종료 코드 또는 검사 프로토콜의 `error`로 전달한다.

## 모델 공급

`Model::actions(state, history)`는 원본의 `agent.valid_actions`에, `Model::sample`은 생성 모델 호출에 해당한다. `RolloutPolicy`와 `ActionPrior`를 별도 함수로 공급할 수 있다. 기본 rollout은 `Model::actions`에 대한 균등 선택이다. Tomato 어댑터는 별도 `--rollout tomato` 모드에서 공개 지식 기반 rollout과 같은 API를 사용하는 행동 prior를 공급한다. 이 설정은 원본 균등 rollout baseline과 구분한다.

원본의 `Option` 실행기를 그대로 포팅한 것은 아니다. 생성 모델이 반환하는 `nsteps`를 원본 검색과 동일하게 사용한다. 복수 primitive를 수행하는 Option 자체의 전이·보상 집계는 모델 쪽에서 구현해야 한다. 이식된 원본 POMCP는 `depth == 1`에서만 입자를 저장하므로, `nsteps > 1`이 첫 깊이를 건너뛰면 belief 갱신이 실패할 수 있다. 이를 우회하는 처리는 추가하지 않았다.

Tomato 실행기의 `--belief-update factorized`는 2026-11-19 추가한 모델 기반 posterior 갱신이다. 원본 이식 검증과 별도이며, 원본 갱신 경로는 `--belief-update tree`로 유지한다.
