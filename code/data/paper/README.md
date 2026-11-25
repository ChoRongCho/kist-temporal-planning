# TP-MCTS 논문 표 1의 25개 인스턴스

각 폴더의 **`domain.pddl` + `problem.pddl` + `config.json`이 문제 하나**다. 세 파일을 함께 입력한다.

| 파일 | 역할 |
|---|---|
| `domain.pddl` | 원본 행동 템플릿, 타입·명제, 시작/유지/종료 조건, 지속시간, 결정적 효과 |
| `problem.pddl` | 인스턴스별 객체, 전체 기본값을 반영한 초기 상태, 목표 |
| `config.json` | 마감시한, 허용된 객체 대입 목록, 상태별 확률 효과, 원본 이름 대응표, 실험 설정 |

[논문 표 1](https://www.ijcai.org/proceedings/2025/0941.pdf)의 모든 25개 행에 대응한다. 논문 표의 행동 수는 **start/end 분할 전 grounding 후 행동 수**이고, 명제 수는 **inExecution을 추가하기 전 명제 수**다. 파일을 읽은 뒤 분할한 이벤트 수와 혼동하지 않는다.

## 인스턴스 목록

| 인스턴스 | 행동 수 | 명제 수 | 마감(초) | 객체 수 인자 | garbage 인자 |
|---|---:|---:|---:|---:|---:|
| [Stuck Car(1)](01_stuck_car_1/problem.pddl) | 7 | 9 | 15 | 1 | 0 |
| [Stuck Car(2)](02_stuck_car_2/problem.pddl) | 24 | 18 | 20 | 2 | 0 |
| [Hosting-1](03_hosting_1/problem.pddl) | 2 | 3 | 10 | 1 | 1 |
| [Nasa Rover(1)](04_nasa_rover_1/problem.pddl) | 33 | 27 | 35 | 1 | 0 |
| [Nasa Rover(2)](05_nasa_rover_2/problem.pddl) | 66 | 80 | 35 | 2 | 0 |
| [Nasa Rover(3)](06_nasa_rover_3/problem.pddl) | 99 | 159 | 35 | 3 | 0 |
| [Machine Shop(2)](07_machine_shop_2/problem.pddl) | 30 | 26 | 27 | 2 | 0 |
| [Machine Shop(3)](08_machine_shop_3/problem.pddl) | 75 | 45 | 27 | 3 | 0 |
| [Machine Shop(4)](09_machine_shop_4/problem.pddl) | 148 | 68 | 27 | 4 | 0 |
| [Simple-10](10_simple_10/problem.pddl) | 10 | 10 | 15 | 1 | 10 |
| [Simple-11](11_simple_11/problem.pddl) | 11 | 11 | 15 | 1 | 11 |
| [Simple-12](12_simple_12/problem.pddl) | 12 | 12 | 15 | 1 | 12 |
| [Simple-13](13_simple_13/problem.pddl) | 13 | 13 | 15 | 1 | 13 |
| [Simple-15](14_simple_15/problem.pddl) | 15 | 15 | 15 | 1 | 15 |
| [Conc](15_conc/problem.pddl) | 9 | 9 | 15 | 1 | 0 |
| [Prob Conc+7](16_prob_conc_7/problem.pddl) | 11 | 5 | 15 | 1 | 7 |
| [Prob Conc+8](17_prob_conc_8/problem.pddl) | 12 | 5 | 15 | 1 | 8 |
| [Prob Conc+9](18_prob_conc_9/problem.pddl) | 13 | 5 | 15 | 1 | 9 |
| [Prob Conc+10](19_prob_conc_10/problem.pddl) | 14 | 5 | 15 | 1 | 10 |
| [Hosting-2](20_hosting_2/problem.pddl) | 4 | 4 | 10 | 1 | 2 |
| [P. Match Cell.(1)](21_prob_match_cellar_1/problem.pddl) | 2 | 4 | 10 | 1 | 0 |
| [P. Match Cell.(2)](22_prob_match_cellar_2/problem.pddl) | 6 | 8 | 10 | 2 | 0 |
| [P. Match Cell.(3)](23_prob_match_cellar_3/problem.pddl) | 12 | 12 | 10 | 3 | 0 |
| [P. Match Cell.(4)](24_prob_match_cellar_4/problem.pddl) | 20 | 16 | 10 | 4 | 0 |
| [P. Match Cell.(5)](25_prob_match_cellar_5/problem.pddl) | 30 | 20 | 10 | 5 | 0 |

`object_amount`와 `garbage_amount`는 원본 생성자에 넘긴 인자다. Hosting의 garbage 인자는 도메인 버전, Simple의 garbage 인자는 작업 수를 정한다. 원본 생성자가 사용하지 않는 인자도 출처 기록을 위해 남겼다.

## 제약값의 출처와 확인할 차이

마감시한은 공개 코드의 [runexpMain](../../reference/00_changmin/vendor/runexpMain) 상수값을 사용했다. 모든 생성 인자와 소스 파일 SHA-256은 [manifest.json](manifest.json)에 기록했다.

- Stuck Car(1): 15초, Stuck Car(2): 20초.
- NASA Rover: 35초, Machine Shop: 27초.
- Simple·Conc·Prob Conc: 15초.
- Hosting·Prob Match Cellar: 10초.

**공개 코드와 논문 본문에는 차이가 있다.** 논문 §6은 Conc를 마감 9초로 설명하지만 공개 스크립트는 `C_DEADLINE=15`를 사용한다. 이 묶음에는 공개 스크립트의 15초를 보존했다. 또한 Machine Shop(3)은 표에 있지만 현재 스크립트의 해당 반복 항목이 주석 처리되어 있어, 표의 객체 수 3과 공통 `MS_DEADLINE=27`로 생성했다.

따라서 이 묶음은 **공개 코드에 대한 동등성을 검증한 변환본**이다. 당시 표 1 실험에 사용한 비공개/과거 설정까지 완전히 복원했다고 단정하지 않는다. 논문 본문과의 차이를 임의로 수정하거나 숨기지 않았다.

## 확률 규칙을 보존한 방법

현재 묶음은 `format: tp-mcts-extensions-2`를 사용한다. **PDDL에 적힌 결정적 효과를 유지하면서**, JSON의 `probabilistic_effects`를 추가한다. 한 행동에 여러 확률 효과가 있으면 원본과 같은 순서로 독립적인 그룹들을 적용한다. 이전 작은 예제의 `extensions-1`은 종료 효과 전체를 대체하는 방식이므로 버전별 의미가 다르다.

각 확률 효과의 구조는 다음과 같다.

```json
{
  "fluents": [["car_out"]],
  "cases": [
    {
      "when": [{"atom": ["car_out"], "value": true}],
      "outcomes": [
        {"probability": 1.0, "effects": [{"atom": ["car_out"], "value": true}]},
        {"probability": 0.0, "effects": []}
      ]
    }
  ]
}
```

위 조각은 한 분기만 보여준다. 실제 파일은 모든 가능한 조건 분기를 담고, 로더는 서로 겹치거나 빠진 분기가 있는지 검사한다. `when`은 종료 효과를 적용하기 직전 상태에 대한 조건이며, 행동의 실행 조건과는 별도다. 빈 `when`은 상태에 무관한 확률표를 뜻한다. 원본에 있는 확률 0인 결과도 그대로 보존한다.

Stuck Car는 자동차와 돌 상태에 따라 확률이 달라지고, Machine Shop의 `move`는 현재 `on` 상태에 따라 바꿀 명제가 달라진다. 원본 콜백의 명제 포함 여부 분기를 모두 열거하여 파일로 만들었으며, 실행 중 Python 도메인 함수를 다시 호출하지 않는다.

`groundings`는 사용할 행동 템플릿·객체 조합·행동 이름을 지정한다. 특히 NASA Rover가 제공한 제한된 객체 조합을 보존한다. 이를 무시하고 모든 객체의 곱집합을 사용하면 다른 문제가 된다. `symbols`는 대소문자 및 숫자로 시작하는 이름을 유효한 PDDL 이름으로 바꾼 대응표다. 타입에는 `type-` 접두사를 붙여 `Car` 타입과 `car` 객체 등의 충돌을 피했다.

도메인 코드에서 직접 참조한 고정 객체만 PDDL의 `:constants`에 두고, 나머지 객체는 `problem.pddl`의 `:objects`에 두었다. 원본의 True 기본값은 해당 인스턴스의 `:init`에 구체적인 참 명제들로 풀어서 보존했다. NASA Rover의 순간 행동도 순간 행동으로 유지했다.

## 실행

C++ 실행기로도 세 파일을 함께 읽을 수 있다. `config.json`은 `problem.pddl` 옆에서 자동으로 찾는다.

```bash
TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh python3 -B code/01_TP_MCTS_CPP/main.py \
  --problem code/data/paper/16_prob_conc_7/problem.pddl \
  --search-iterations 8 --seed 0

TEMPORAL_DOCKER_IMAGE=tp-mcts:local ./run_docker.sh python3 -B code/tools/verify_tp_mcts_pddl.py
```

[원본 모델과 파일 입력의 C++ 비교](../../../results/tp_mcts_pddl_native_roundtrip_20261111/REPORT.md)는 25개 × 세 선택 방식의 행동·실행 시각이 종료까지 모두 일치했다. [원본 Python 대조](../../../results/tp_mcts_pddl_roundtrip_20261111/REPORT.md)는 71개가 종료까지 일치했고 4개는 외부 시간 한도에 걸렸다. 같은 seed·고정 반복 수의 비교이며 목표 도달 성공률과 구분한다. 아래는 기존 Python 실행기 명령이다.

프로젝트 루트에서 Stuck Car(1)을 실행하는 예다.

```bash
bash code/reference/00_changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /data/paper/01_stuck_car_1/domain.pddl \
  --problem /data/paper/01_stuck_car_1/problem.pddl \
  --config /data/paper/01_stuck_car_1/config.json \
  --solve --search-time 1
```

다른 인스턴스는 세 경로의 폴더 이름을 같이 바꾼다. `--solve`를 빼면 초기화만 검사한다. 원본 TP-MCTS의 root-interval을 기본으로 사용하며, earliest 설정은 `--selection-type max`다. 현재는 `scripts/execution/planner.py`와 `scripts/search/mcts.py`의 이식한 구현을 사용하며, 모델에서 결과를 샘플링하는 완전 관측 온라인 계획이다.

파일의 실험 메타데이터는 탐색 깊이 30, 탐색 시간 1초/10초, 반복 횟수 100회, 탐색 상수 10(Machine Shop은 30)을 기록한다. 실행기는 깊이와 탐색 상수를 파일에서 읽고, `--search-depth`, `--exploration-constant`로 바꿀 수 있다. **위 명령은 한 번 실행한다.** 100회는 원본 실험의 메타데이터이며 자동으로 100회 실행하지 않는다.

## 생성·검증

- [생성 스크립트](../../reference/00_changmin/scripts/tools/export_instances.py): 원본 생성자와 Grounder로 만든 문제를 세 파일로 내보낸다.
- [인스턴스 정의](../../reference/00_changmin/scripts/tools/paper_instances.py): 표의 25개 행, 원본 생성 인자와 마감시한.
- [검증 스크립트](../../reference/00_changmin/scripts/tools/verify_instances.py): 파일을 다시 읽어 원본과 비교한다.
- [입력 변환 검증 결과](verification.json) · [모듈화 후 원본 비교 결과](modular_verification.json): 인스턴스별 검사 수와 결과.

기존 Docker 이미지에서 읽기 전용으로 검증을 다시 실행할 수 있다.

```bash
bash code/reference/00_changmin/scripts/run_in_docker.sh \
  python3 -m scripts.tools.verify_instances
```

생성 스크립트는 `--output` 경로에 쓴다. 기본 실행 스크립트는 읽기 전용 마운트이므로 재생성할 때는 별도의 쓰기 가능한 출력 경로를 마운트하거나, 의존성이 준비된 Python 환경에서 `cd code/reference/00_changmin
python3 -m scripts.tools.export_instances`를 실행한다.

실제 검증 결과: **25/25 통과**. 행동·명제 수가 모두 표와 같았고, 초기값·목표·행동 종류·지속시간·조건·결정적 효과·확률 효과의 선언·컴파일 후 이벤트를 비교했다. 확률 조건의 전체 참·거짓 조합에 배경 상태 4종을 적용한 비교 **2,560건**, STN 후보 구간 비교 **2,322건**, 같은 난수로 진행한 쌍별 실행 단계 **266건**도 통과했다.

확률 검사는 각 콜백이 읽는 지역 조건을 열거한 것이며 모든 전역 상태를 열거한 검사는 아니다. 실행 검사는 인스턴스당 최대 12단계의 동일 선택·동일 난수 비교다. 논문의 100회 성공률 실험을 다시 수행한 결과로 해석하지 않는다.

추가로 실제 CLI에서 Hosting-1을 원본 TP-MCTS로 풀어 성공을 확인했다. `cook`을 시각 0, `clean`을 시각 5에 시작하고 두 행동을 시각 10에 종료하여 두 목표를 달성했다. Machine Shop(4)도 CLI 초기화를 통과했고, 원본의 행동 148개가 시작·종료 이벤트 296개로 변환되었다.
