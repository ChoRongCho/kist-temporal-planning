# Temporal PDDL 예제: 차와 간식 준비

로봇 한 대가 차와 간식을 준비해 대접한다. 시간 단위는 분이다.
`domain.pddl`에 행동과 자원 제약을, `problem.pddl`에 초기 상태와 목표를 정의한다.

| 행동 | 지속 시간 | 사용하는 자원 / 선행 조건 |
|---|---:|---|
| `boil-water` | 5 | 물이 든 주전자. 자동 가열 중 로봇은 다른 일을 할 수 있음 |
| `prepare-snack` | 4 | 로봇, 간식 재료 |
| `brew-tea` | 3 | 로봇, 뜨거운 물, 티백 |
| `serve` | 1 | 로봇, 준비된 차와 간식 |

`robot-free`를 행동 시작 시 제거하고 종료 시 복원하므로 로봇의 수작업은 겹칠 수 없다.
`serve`의 `over all` 조건은 대접하는 동안 차와 간식이 준비된 상태를 유지하게 한다.
단순화를 위해 차를 우리는 3분 동안은 로봇이 계속 관여한다고 가정한다.
문제의 `(:metric minimize (total-time))`은 전체 완료 시간(makespan)을 최소화하는 목표다.

## 실행

`02_TEMPORAL/`에서 실행한다. 출력 마지막의 `;;;; Solution Found` 아래가 최종 계획이다.

```bash
./planners/popf -c examples/tea/domain.pddl examples/tea/problem.pddl
./planners/optic-cplex examples/tea/domain.pddl examples/tea/problem.pddl
```

확인된 계획은 다음과 같다. 독립적인 첫 두 행동의 출력 순서는 달라질 수 있다.

```text
0.000: (boil-water) [5.000]
0.000: (prepare-snack) [4.000]
5.001: (brew-tea) [3.000]
8.002: (serve) [1.000]
```

순차 실행은 13분이지만 물 끓이기와 간식 준비를 겹치면 약 9분에 끝난다.
`0.001` 간격은 선행 행동의 종료 효과를 후속 행동이 읽기 위한 시간 간격이다.
POPF의 `-c`는 더 이른 부분 순서 배치를 선호하는 동률 처리 옵션이다.
이 바이너리의 기본 실행은 13.003분짜리 첫 계획을 반환했고, `-c` 실행은 9.002분이었다.
OPTIC-CPLEX도 9.002분짜리 계획을 반환했다.
OPTIC 출력 중간에 `Problem Unsolvable`이 보일 수 있는데, 이 실행에서는 이미 찾은 계획보다
좋은 해를 찾는 후속 탐색의 메시지였다. 마지막 `Solution Found`와 계획을 확인한다.

## 로컬 바이너리

`03_NUMERIC/planners/local/`의 실행 파일을 복사했다. 심볼릭 링크가 아닌 실제 파일이며 실행 권한을 보존했다.

| 실행 파일 | 형식 | 크기(bytes) |
|---|---|---:|
| `planners/popf` | Linux Intel 80386, 32-bit static, POPF Release 2 | 7,147,860 |
| `planners/optic-cplex` | Linux x86-64, 64-bit static | 30,912,896 |

SHA-256은 원본과 동일하다.

```text
b38de24bf3450c91d1e797d7bd5b2f1f633e73fcb7a8e9b563729d2534a02cb3  planners/popf
596716381fd9f54da99733a869c9fa42ab67bbbcdc50012eab42800c99960ddd  planners/optic-cplex
```

바이너리는 `.gitignore`로 로컬에 보관한다. 다른 체크아웃에서는 다음과 같이 다시 복사할 수 있다.

```bash
mkdir -p planners
cp -p ../03_NUMERIC/planners/local/{popf,optic-cplex} planners/
```

POPF는 Linux의 32비트 실행 지원이 필요하다. 현재 Codex 샌드박스에서는 시작 시 SIGSYS로
차단되어 샌드박스 밖에서 실행을 확인했다. OPTIC-CPLEX는 샌드박스 안에서 실행됐다.

## 계획 검증

`03_NUMERIC`에 있는 VAL을 사용해 두 플래너의 실제 출력에서 추출한 계획을 검증했다.
검증에 사용한 출력과 `.plan` 파일은 Git에서 제외되는 `results/raw/temporal-tea/`에 보관한다.
VAL의 시간 허용 오차는 플래너의 `0.001` 간격보다 작은 `0.0001`로 지정한다.
기본 허용 오차에서는 이웃한 행동의 종료와 시작이 같은 시점으로 합쳐져 검증에 실패할 수 있다.

```bash
../03_NUMERIC/planners/external/optic-maintained/build/src/VALfiles/validate \
  -t 0.0001 -v examples/tea/domain.pddl examples/tea/problem.pddl \
  results/raw/temporal-tea/popf.plan

../03_NUMERIC/planners/external/optic-maintained/build/src/VALfiles/validate \
  -t 0.0001 -v examples/tea/domain.pddl examples/tea/problem.pddl \
  results/raw/temporal-tea/optic-cplex.plan
```
