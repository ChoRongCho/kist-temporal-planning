현재 PO 도메인·문제는 루트 [benchmark/](../../benchmark/README.md)로 이동했다. 이 폴더는 논문 원본 입력과 이전 baseline 공통 입력을 보존한다.

# 다섯 planning 구현의 공통 입력 데이터

`00_changmin`·`01_TP_MCTS`·`02_HOPS`·`03_OnPlan`·`04_RAE_UPOM`이 이 폴더를 공통 입력 루트로 사용한다. 기본 인스턴스는 `paper/03_hosting_1`이다. 전체 실행법과 이벤트 형식의 지원 범위는 [code 안내](../README.md)를 따른다. 외생 이벤트·중단 예제는 [baselines/](baselines/)에 있다.

**논문 표 1의 전체 25개 인스턴스는 [paper/README.md](paper/README.md)에 정리했다.** 각 인스턴스 폴더에 PDDL 두 파일과 JSON 하나가 있다.

아래 설명과 이 폴더 바로 아래의 세 파일은 입력 형식을 익히기 위한 작은 `Prob_Conc+2` 예제다. 이 예제는 논문 표의 `Prob Conc+7~10`과 구분한다.

**[domain.pddl](domain.pddl), [problem.pddl](problem.pddl), [config.json](config.json)을 함께 읽어 TP-MCTS가 풀 문제를 만든다.** 세 파일의 역할은 다음과 같다.

| 파일 | 담는 내용 | 이 예제에서의 내용 |
|---|---|---|
| `domain.pddl` | 타입·상태 변수·행동·조건·지속시간·기본 효과 | `got` 상태 변수와 6개 행동 |
| `problem.pddl` | 인스턴스별 객체·초기 상태·목표 | 처음에는 아무것도 얻지 않았고, a·b·c·d를 모두 얻는 것이 목표 |
| `config.json` | 추가 확률 모델·마감시한 | 일부 행동의 성공/실패 확률과 12초 마감 |

## 1. 현재 문제는 무엇인가?

저자의 `Prob_Conc` 문제에 목표와 무관한 행동 2개를 넣은 예제다. `got(a)`는 a를 얻었다는 뜻이다. **계획 시간 12초 안에 `got(a)`, `got(b)`, `got(c)`, `got(d)`를 모두 참으로 만들어야 한다.**

| 행동 | 지속시간 | 종료 결과 |
|---|---:|---|
| `eight` | 8초 | 항상 `got(a)=True` |
| `four` | 4초 | 확률 0.7로 `got(b)=True`, 확률 0.3으로 변화 없음 |
| `two` | 2초 | 확률 0.49로 `got(c)=True`, 확률 0.51로 변화 없음 |
| `one` | 1초 | 확률 0.3으로 `got(d)=True`, 확률 0.7로 변화 없음 |
| `garbage0`, `garbage1` | 각각 1초 | 항상 `got(e)=True`; e는 목표에 포함되지 않음 |

모든 지속시간은 고정되어 있고, 일부 행동의 **종료 효과**가 확률적이다. 이 예제에는 별도 자원 충돌 조건이 없어서 행동들을 겹쳐 실행할 수 있다.

### domain.pddl

행동의 종류와 지속시간·조건·기본 효과를 정의한다. 예를 들어 `four`는 기본적으로 4초 뒤 `(got b)`를 만드는 행동으로 작성되어 있다.

원본 `Prob_Conc`에서 a~e는 항상 사용하는 고정 객체이므로 이 예제에서는 `:constants`에 정의했다. 그래서 현재 `problem.pddl`의 `:objects`는 비어 있다. 다른 문제에서 인스턴스마다 바뀌는 객체는 `problem.pddl`의 `:objects`에 정의하면 된다.

### problem.pddl

초기 상태와 목표를 정의한다.

```lisp
(:init)
(:goal (and (got a) (got b) (got c) (got d)))
```

현재 `:init`은 비어 있다. 이 로더는 Boolean 명제의 기본 초기값을 False로 두므로 `got(a)`부터 `got(e)`까지 모두 False로 시작한다. a를 이미 얻은 상태로 바꾸려면 `(:init (got a))`로 작성한다.

### config.json

마감시한과 확률적 종료 효과를 정의한다.

```json
{
  "format": "tp-mcts-extensions-1",
  "deadline": 12,
  "actions": {
    "four": {
      "end_outcomes": [
        {"probability": 0.7, "effects": [{"atom": ["got", "b"], "value": true}]},
        {"probability": 0.3, "effects": []}
      ]
    }
  }
}
```

위 코드는 `four` 부분만 보여주는 설명용 예시다. 실제 파일에는 `two`와 `one`의 확률표도 있다.

**`end_outcomes`를 지정하면 그 행동의 PDDL 기본 종료 효과 전체를 확률표로 대체한다.** 따라서 `four`가 실패했을 때 PDDL에 적힌 `(got b)`가 별도로 적용되지 않는다. 빈 `effects` 목록은 상태를 바꾸지 않는다는 뜻이다. 조건·지속시간·시작 효과는 PDDL 정의를 사용하고, 확률표가 없는 행동은 기본 종료 효과도 그대로 사용한다.

## 2. 이 입력으로 온라인 계획을 하는가?

**그렇다. 세 파일은 문제 정의이고, TP-MCTS는 그 문제에서 다음 행동과 실행 시각을 온라인으로 선택한다.** 파일을 매번 다시 읽는 것이 온라인 계획이라는 뜻은 아니다.

```text
세 파일 읽기
  ↓
Problem 객체 구성 → 행동을 start/end로 분할 → MDP 구성
  ↓
초기 State와 초기 STN 생성
  ↓
현재 상태에서 제한된 계산 시간 동안 MCTS 탐색
  ↓
다음 이벤트와 실행 시각 선택
  ↓
이벤트의 실제 실행 결과에 해당하는 상태 갱신, STN 갱신
  ↓
갱신된 상태에서 다시 탐색
  ↓
목표 달성 또는 계획 실패까지 반복
```

여기서 탐색이 선택하는 이벤트는 `start_four`, `end_four` 같은 시작·종료 단위다. `start_eight` 다음에 `start_four`를 선택하면 `eight`가 실행되는 동안 `four`도 실행할 수 있다.

예를 들어 `two`가 종료되어도 `got(c)`가 여전히 False일 수 있다. 다음 탐색은 그 결과를 반영한 현재 상태에서 다시 시작하며, 남은 시간 안에 `two`를 재시도할지 등을 고른다. 처음에 완성된 행동 순서 하나를 고정해 두고 그대로 끝까지 실행하는 방식과 차이가 나는 부분이다.

현재 [실행 코드](../reference/00_changmin/main.py)는 이식한 [execution/planner.py](../reference/00_changmin/scripts/execution/planner.py)의 `plan()`을 호출한다. [environment.py](../reference/00_changmin/scripts/execution/environment.py)가 실제 실행 상태와 STN을 관리하고, [search/mcts.py](../reference/00_changmin/scripts/search/mcts.py)가 다음 이벤트를 탐색한다. 이 루프에서 실행 결과는 `mdp.step()`이 확률 모델로 샘플링한다. 즉, **현재 연결된 것은 모델 안에서 실행 결과를 생성하는 시뮬레이션 환경**이다. 실제 로봇이나 외부 시스템의 결과를 받는 실행 인터페이스는 아직 연결하지 않았다. 상태는 완전 관측으로 취급한다.

## 3. 생성만 할 때와 온라인 계획까지 실행할 때

프로젝트 루트에서 실행한다. 기존 `tp-mcts:local` 이미지를 사용한다.

```bash
bash code/reference/00_changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /data/domain.pddl \
  --problem /data/problem.pddl \
  --config /data/config.json
```

위 명령은 문제를 읽고 변환한 뒤 초기 상태·목표·이벤트 수·초기 STN을 출력한다. **끝에 `--solve`를 붙이면 이미 연결된 TP-MCTS 온라인 계획 루프까지 실행한다.**

```bash
bash code/reference/00_changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /data/domain.pddl \
  --problem /data/problem.pddl \
  --config /data/config.json \
  --solve --search-time 1
```

`--search-time 1`은 의사결정 한 번에 사용하는 실제 계산 시간 1초다. `config.json`의 `deadline: 12`는 모델 속 계획 시간의 마감 12초다. 두 시간은 별개다.

현재 입력의 초기 State에는 참인 명제가 없고, 변환 후 이벤트는 12개다. 초기 STN에는 계획 시작·끝 노드와 `0 ≤ t_end − t_start ≤ 12`가 들어간다. 행동별 지속시간 제약은 탐색에서 해당 행동을 추가할 때 들어간다.

입력 형식의 지원 범위와 테스트 실행 방법은 [상위 README](../reference/00_changmin/README.md)에 있다.

실행 결과는 `code/reference/00_changmin/logs` 아래에 실행별 폴더로 자동 저장한다. 메타데이터·탐색 통계·상태 변화와 결과 파일의 설명은 [로그 README](../reference/00_changmin/logs/README.md)에 있다.


## 공통 baseline 입력（2026-10-28）

[Tomato harvesting 관측 benchmark](../../benchmark/fixtures/01_tomato_harvesting/README.md): BRL의 pick·place·discard·detect·scan·navigate 의미를 사용한다. Fresh 토마토는 로봇에 적재하고 rotten 토마토는 내부 쓰레기통에 버린 뒤 빈손으로 이동한다. Detect는 줄기 전체의 ripe/unripe를 한 번에 관측하고, scan은 pick 완료 후 손에 든 하나의 fresh/rotten만 관측한다. 외생 이벤트 없음, 고정 duration·선후관계·로봇의 단일 동작 실행·28초 마감. 장비별 camera·scanner 자원은 구분하지 않는다. `--instance benchmark/fixtures/01_tomato_harvesting`으로 선택하고 20초 reference 일정으로 입력과 시간 제약을 확인할 수 있다.

01–07의 공통 입력·지원 범위는 [code README](../README.md)와 [검증 보고서](../reference/reports/COMMON_INPUT_STATUS.md)에 정리했다. [독립 작업 2개](baselines/common_independent/README.md)는 05의 제한된 입력 변환도 검사할 수 있는 추가 예제다. 기존 25개 논문 입력은 변경하지 않았다.
