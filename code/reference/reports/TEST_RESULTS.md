# 폴더 재구성과 baseline 검증

2026-10-28의 공통 입력 통합과 PDTS 변환 검증은 [COMMON_INPUT_STATUS.md](COMMON_INPUT_STATUS.md)에 별도로 기록했다. 아래는 이전 검증 기록이다.

검증일: 2026-10-26. 폴더 재구성 후 기존 코드와 새 baseline을 아래 범위에서 확인했다. 이 문서는 논문 실험의 재현이나 알고리즘 우월성 검증 결과가 아니다.

## 자동 테스트

| 대상 | 실행 | 결과 |
|---|---|---|
| 기존 모듈 TP-MCTS | `python3 -m unittest discover -s tests -v`, `00_changmin`만 기존 Docker image에 마운트 | 21개 통과 |
| 원본 TP-MCTS 추적·STN·구간 자료구조 | `python3 /work/code/reference/review/trace_tp_mcts.py --tests`, 새 `01_TP_MCTS` 경로 사용 | 19개 통과 |
| 새 공통 환경·세 planner·입력/CLI | `python3 -m unittest discover -s code/tests -v`, host Python 3.9.6 | 16개 통과 |

새 테스트는 cleanup 전제조건·시간·자원 유지, 정상 종료 취소, 시작 효과 보존, 전체 duration 재실행, 숨겨진 event의 실제 도착, 새 goal, 이른 deadline을 건너뛸 수 없음, 동일 시각 종료 batch, invariant 위반, planning RNG와 실행 RNG 분리, HOPS MAP 학습과 plan 무효화, UCT chance children·budget, RAE nested methods, 세 planner의 durative overlap을 검사한다.

기존 논문 PDDL 입력 25개를 모두 새 adapter로 읽었다. 이는 **25개 전체 문제를 세 baseline으로 해결했다는 뜻은 아니다.** 세 CLI를 다른 working directory에서 실행하는 테스트도 포함한다. 기존 `two_jobs` PDDL 세 파일도 각 CLI로 직접 실행하여 HOPS·OnPlan은 makespan 4, RAE의 자동 직렬 method는 makespan 8로 성공했다. 명시적 병렬 method를 제공했을 때 세 방식 모두 makespan 4로 끝나는 것은 별도 자동 테스트로 확인했다.

## 같은 환경에서의 실행 사례

아래는 `seed=0`, `iterations=1000`, `depth=60`, 결정당 soft budget 1초를 준 1회씩의 결과다. Search 시간이 simulated clock에 합산되지 않는 동일한 전제를 사용한다.

| Scenario | HOPS 변형 | OnPlan 변형 | RAE+UPOM 변형 |
|---|---|---|---|
| `interrupt_restart` | 성공, 중단 1회 | 성공, 중단 1회 | 성공, 중단 1회 |
| `continue_better` | 성공, 중단 0회 | 성공, 중단 0회 | 성공, 중단 0회 |

재실행:

```bash
python3 code/tools/compare_baselines.py \
  --baselines hops onplan rae_upom \
  --scenario code/data/baselines/interrupt_restart.json \
  --iterations 1000 --depth 60 --search-time 1 --seeds 0

python3 code/tools/compare_baselines.py \
  --baselines hops onplan rae_upom \
  --scenario code/data/baselines/continue_better.json \
  --iterations 1000 --depth 60 --search-time 1 --seeds 0
```

각 planner는 다른 folder의 `main.py`를 별도 프로세스로 실행한다. `code/results/`에 각 실행의 전체 trace와 `summary.json`을 쓴다. 기준 입력 해시와 이번 실행의 compact 결과는 [verification.json](verification.json)에 보관했다.

## 구현 범위

HOPS는 original FF·Normal prior 대신 temporal best-first/relaxed-plan과 Dirichlet MAP을 사용한다. OnPlan은 original framework의 이산 MCTS 부분을 goal-oriented temporal command 탐색으로 구현했다. RAE+UPOM은 finite operational method DSL과 depth-bounded UCT를 사용한다. 세 구현은 각 논문에서 착안한 **공통 실행 모델의 baseline 변형**이다.

Search wall-clock은 측정하지만 환경 시간에 합산하지 않는다. 동일 시각 이벤트 순서와 시간 선택은 공통 simulator의 명시 규칙이며 원 TP-MCTS와 같은 STN·ε-separated scheduling의 동등성을 주장하지 않는다. Numeric dynamics·belief·원 논문의 전체 언어와 learning·원본 benchmark 재현은 수행하지 않았다. 대규모 반복 실험으로 각 방법의 성능 차이를 평가하는 작업은 별도다.

## 공통 데이터 승격 검증 — 2026-10-26

`code/reference/00_changmin/data`를 `code/data`로 이동했다. Git에 있던 원래 PDDL·JSON 81개 파일은 이동 전과 바이트 단위로 동일하다. 다섯 CLI는 같은 경로 선택기를 사용하고 기본 입력을 `paper/03_hosting_1`로 통일했다. `01_TP_MCTS/main.py`는 입력과 측정 코드만 공유하고 원본 TP-MCTS backend를 사용한다.

이동 후 기존 모듈 테스트 21개와 baseline 테스트 18개가 통과했다. 새 검사는 공통 기본 경로, 잘못된 입력 조합·경로 이탈 거부, 다른 working directory에서 세 새 CLI의 기본 입력 해시 일치를 확인한다. 기존 Docker 도우미는 이제 `00_changmin`과 공통 `data`를 각각 마운트한다.

Hosting-1에 seed 0, 결정당 search-time 0.05초, depth 30, 새 변형 iteration cap 200을 적용한 기능 검증 결과는 다음과 같다.

| 구현 | 결과 | 완료/종료 시각 |
|---|---|---:|
| 00_changmin | 성공 | 10 |
| 01_TP_MCTS 원본 backend | 성공 | 10 |
| HOPS 변형 | 성공 | 10 |
| OnPlan 변형 | 성공 | 10 |
| RAE-UPOM 변형 | 실패: `goal_deadline:houseclean` | 10 |

다섯 실행의 domain·problem·config SHA-256이 모두 일치함을 batch runner가 검사했다. RAE-UPOM의 기본 자동 method는 각 목표 작업을 직렬 수행하므로, 요리 10초와 청소 5초를 10초 마감 안에 끝내지 못한다. 이 결과는 method 표현과 자동 생성 방식의 제한을 보여주는 것이며, 입력 연결 실패나 원 논문 RAE-UPOM의 성능 평가가 아니다.

전체 trace는 `code/results/shared_data_validation/`, 입력 해시와 요약은 [verification.json](verification.json)의 `shared_data_migration`에 저장했다. 결과 폴더는 생성물로 Git에서 제외한다. 재실행 명령:

```bash
python3 code/tools/compare_baselines.py --docker \
  --instance paper/03_hosting_1 --seeds 0 \
  --search-time 0.05 --iterations 200 --depth 30 \
  --output-dir code/results/shared_data_validation
```

이 공통 PDDL에는 긴급 요청을 자동으로 추가하지 않는다. JSON runtime event·cleanup은 세 새 변형에서 지원하며, TP-MCTS 두 backend에는 아직 구현되지 않았다. 같은 입력 파일을 사용해도 TP-MCTS의 native STN과 새 변형의 explicit-event 실행 의미가 완전히 같아지는 것은 아니다.
