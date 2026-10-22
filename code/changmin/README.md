# 문제 하나를 세 파일로 입력하기

**`domain.pddl` + `problem.pddl` + `config.json`을 함께 읽어서 문제 하나를 만든다.**

현재 문제의 내용과 온라인 계획 실행 흐름은 [data/readme.md](data/readme.md)에 설명했다.

| 입력 파일 | 작성할 내용 |
|---|---|
| [data/domain.pddl](data/domain.pddl) | 타입·상태 변수·행동의 조건·지속시간·기본 효과 |
| [data/problem.pddl](data/problem.pddl) | 문제 객체·초기 상태·목표 |
| [data/config.json](data/config.json) | 마감시한과 행동의 확률적 종료 효과 |

```text
domain.pddl ──┐
problem.pddl ─┼─→ Problem 객체 → 변환 → 원본 TP-MCTS
config.json ──┘
```

`data/`에는 저자의 `Prob_Conc(garbage_amount=2, deadline=12)`를 옮긴 **한 문제의 세 파일만** 둔다. 이 도메인의 a~e는 원본에서 고정된 객체이므로 `domain.pddl`의 `:constants`에 두었다. 인스턴스별 객체는 `problem.pddl`의 `:objects`에 추가한다.

## 논문 전체 인스턴스

표 1의 25개 인스턴스를 [data/paper/readme.md](data/paper/readme.md)에 정리했다. 각 폴더의 PDDL 두 파일과 JSON 하나를 함께 입력한다. 원본 실험 스크립트의 마감과 상태별 확률·grounding 제약을 보존했고, 공개 코드와 논문 본문의 차이도 기록했다. 전체 검증은 `bash code/changmin/scripts/run_in_docker.sh python3 /work/scripts/verify_paper_instances.py`로 실행한다.

## 작은 예제 실행

프로젝트 루트에서 기존 `tp-mcts:local` 이미지를 사용한다.

```bash
bash code/changmin/scripts/run_in_docker.sh \
  python3 /work/main.py \
  --domain /work/data/domain.pddl \
  --problem /work/data/problem.pddl \
  --config /work/data/config.json --solve
```

초기 입력만 확인하려면 `--solve`를 뺀다. `--search-time`은 의사결정당 계산 시간이며 기본값은 1초다. 문제의 마감시한은 `config.json`의 `deadline`에 쓴다.

Python 의존성이 준비된 환경에서는 다음 명령도 가능하다.

```bash
python3 code/changmin/main.py \
  --domain code/changmin/data/domain.pddl \
  --problem code/changmin/data/problem.pddl \
  --config code/changmin/data/config.json --solve
```

## 작은 예제 JSON은 PDDL을 어떻게 보완하는가?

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

PDDL이 정의한 `four`의 지속시간·조건·시작 효과는 유지한다. **`end_outcomes`를 지정한 행동의 종료 효과는 그 확률표로 대체한다.** 따라서 성공 확률은 0.7이고, 실패 확률 0.3에서는 값을 바꾸지 않는다. PDDL의 기본 종료 효과를 별도로 적용하지 않는다.

확률표를 지정하지 않은 행동은 PDDL의 기본 효과를 그대로 사용한다. JSON의 행동 이름은 객체가 대입된 이름을 참조한다. 매개변수가 없는 `four`는 `four`, `work(?p)`에 객체 a를 대입한 경우는 `work_a`다.

위 설명은 작은 예제의 `extensions-1` 형식이다. 논문 인스턴스의 `extensions-2`는 PDDL의 결정적 효과를 유지하고 상태별 확률 효과를 추가한다. [상세 형식](data/paper/readme.md)을 참조한다.

## 검증과 구현 위치

```bash
bash code/changmin/scripts/run_in_docker.sh
```

원본 문제와 초기값·목표·조건·효과·지속시간·STN을 비교한다. 기본 명제의 32가지 상태 조합 × 행동 6개에서 확률적 종료 결과 192건을 비교하며, 결정적 병렬 작업의 실제 계획 실행도 검사한다. 결과는 [TEST_RESULTS.md](TEST_RESULTS.md)에 기록한다.

- [main.py](main.py): 세 입력 파일을 받는 실행 진입점.
- [pddl_subset.py](pddl_subset.py): PDDL 해석과 JSON 확률표 결합.
- [problem_io.py](problem_io.py): 결합된 정의로 원본 UP 객체 구성.
- [scripts/test_problem_io.py](scripts/test_problem_io.py): 원본과의 비교 및 실제 탐색 검사.

이전 비교 예제는 `scripts/fixtures/`에 테스트 자료로 옮겼다. 실행 입력은 `data/`의 세 파일이다.

PDDL reader는 Boolean 명제·평평한 타입·고정 정수 지속시간·시작/유지/종료 조건·시작/종료 효과를 지원하는 작은 구현이다. 수치 fluent·TIL·양화사·조건부 효과 등 일반 IPC PDDL 전체를 지원하지는 않는다. 작은 예제의 JSON 확률표는 상태에 무관한 종료 확률을 다루며, 논문 인스턴스 형식은 상태별 조건과 여러 독립 확률 효과·순간 행동도 지원한다. 원본 확률 API가 확률을 사전의 키로 사용하므로 같은 확률을 가진 서로 다른 결과는 오류로 처리한다.
