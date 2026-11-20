# MRTA 원본 입력

[repair_delay.json](repair_delay.json)은 `mrta-native-1` 형식의 고정 예제다. 서로 다른 유형의 로봇 2대, 개별 작업 2개, 로봇 2대가 동시에 수행할 협력 작업 1개와 충전 작업을 포함한다. 논문의 원래 benchmark 결과를 복제한 데이터는 아니다.

`agents`는 원본 `Agent`, `tasks`는 원본 `Task` 구조로 변환한다. `tasks`의 첫 항목은 반드시 충전 작업 `t_R`이다.

| 구조 | 필드 | 의미 |
|---|---|---|
| agent | `name`, `type` | 로봇 이름과 능력 유형 |
| agent | `Ft`, `Ft_0` | 배터리로 가능한 총 비행시간과 초기 소비시간 |
| agent | `ts`, `P0` | 이동 속도와 초기 위치 `{x,y,z}` |
| task | `name`, `Hr`, `wp` | 작업 이름, 호환 로봇 유형 목록, 위치 |
| task | `Te`, `tmax` | 작업 시간과 완료 마감. 충전 작업의 마감은 0 |
| task | `N`, `N_hardness` | 요구 로봇 수와 그 수가 고정인지 여부 |
| task | `Relayability`, `Fragmentability`, `Fl` | 인계·분할 허용과 분할 손실률(%) |

로봇의 안전 복귀 시간 `Ft_saf`는 원본 알고리즘이 위치와 속도에서 계산한다. `N_hardness=0`은 고정 인원 제약이 아니므로 원본이 다른 인원 수를 선택할 수 있다. `Relayability`와 `Fragmentability`를 동시에 1로 설정하지 않는다.

```bash
python3 code/reference/05_MRTA/main.py --native --check-input
python3 code/reference/05_MRTA/main.py --native --output code/results/mrta_nominal.json
python3 code/reference/05_MRTA/main.py --native --repair-delay 2 1 1 --output code/results/mrta_delay.json
```

`--repair-delay`는 `[지연 초, 로봇 인덱스, 배정 slot 인덱스]`이며 인덱스는 1부터 시작한다. 실제 배정 결과에 존재하는 slot을 지정해야 한다. 현재 실행기는 원본 실험 절차에 맞춰 한 실행당 지연 한 번을 받는다.

기존 `code/data/paper` PDDL이나 `temporal-baseline-1` 사건 시나리오와 입력·실행 의미가 다르다. 이 형식에는 symbolic precondition·확률적 action 효과·새 요청 이벤트·cleanup·처음부터 재시작을 넣지 않는다. 지원하지 않는 이벤트를 넣으면 오류로 처리한다.


## Python 실행（2026-10-28）

05의 기본 backend는 저자 MATLAB 소스를 해석한 Python 포팅이다. `--native`도 이 JSON 형식을 Python으로 계산하며 MATLAB·Octave·Docker가 필요하지 않다.

| 추가 예제 | 내용 | Python 결과 |
|---|---|---|
| [fragmentation.json](fragmentation.json) | 40초 작업, 배터리 20초, fragment overhead 10%, 충전 2초 | 3개 fragment와 충전으로 56초에 완료 |
| [relay.json](relay.json) | 로봇 3대, 동시 작업 2대, 배터리 20초 | relay로 40초 연속 수행 |
| [reallocation.json](reallocation.json) | 로봇 1에 30초 지연 | `--repair-delay 30 1 1 --replan-on-failure`로 남은 작업 재할당 |

[Python 포팅 안내](../../../reference/05_MRTA/PYTHON_PORT.md).
