# 현재 벤치마크

2026-11-09 정리. **현재 실험 대상은 번호가 붙은 FO 도메인 두 개다.** OPTIC과 C++ 온라인 실행기는 같은 PDDL을 읽는다. 실행 방식 때문에 도메인 복사본을 만들지 않는다.

```text
benchmarks/
├── 01_tomato_fo/
│   ├── domain.pddl
│   ├── instance/p1.pddl … p5.pddl
│   └── temp_time.md
├── 02_butler_fo/
│   ├── domain.pddl
│   ├── instance/p1.pddl … p5.pddl
│   ├── temp_time.md
│   └── validation.json
├── drafts/
│   ├── 01_tomato_po/
│   └── 02_butler_po/
└── fixtures/
    └── 01_tomato_harvesting/
```

| 번호 | 도메인 | 현재 조건 | 인스턴스 |
|---|---|---|---|
| 01 | [tomato_fo](01_tomato_fo/temp_time.md) | 완전관측, 고정 duration, 돌발 이벤트 없음 | p1–p5, 수확·폐기·포장·급수·벌통 |
| 02 | [butler_fo](02_butler_fo/temp_time.md) | 완전관측, 고정 duration, 돌발 이벤트 없음 | p1–p5, 식사·장보기·설거지·빨래·청소 |

`temp_time.md`는 규칙 및 변경 기록이고 실행 입력은 PDDL이다. 집사 p3의 현재 의류는 2벌이다. 기존 `validation.json`은 OPTIC 및 참조 일정의 과거 기록이며 C++ 온라인 성공 기록으로 재사용하지 않는다.

## 실행

```bash
# Offline: 상단 BENCHMARK="01_tomato_fo" 또는 "02_butler_fo", INSTANCES 수정
./run/run_optic_fo.sh

# Online: 상단 BENCHMARKS·INSTANCES·탐색/자원 제한 수정
./run/run_tp_mcts_fo.sh

# 집사 p1만 실행
./run/run_tp_mcts_fo.sh --benchmarks 02_butler_fo --instances p1

# 토마토 한 인스턴스만 사용하는 기존 편의 실행기
./run/run_tomato_online.sh

# 같은 FO PDDL에서 원본 Python C_MCTS와 C++ 비교
./run/compare_tp_mcts_fo.sh
```

C++ 바이너리는 먼저 빌드해야 한다. [빌드·원본 비교·실행 계약](../../01_TP_MCTS_CPP/README.md)을 따른다. 2026-11-10부터 `--online`은 원본 TP-MCTS의 start/end·STN·PTRPG·root-interval을 사용한다. 숫자는 유한 Boolean 상태로, 공개 TIL은 고정 시각 dummy action으로 변환한다. 원본 가정대로 탐색 중 모델 시간은 정지하며 실제 결정 응답 5초 제한은 유지한다. 기존 PDDL의 목표·시간창·행동시간을 완화하지 않는다. 이전 UCT·도메인 휴리스틱은 명시적 `--experimental-online`이며 과거 결과와 구분한다. 아직 PO 실행기는 아니다.

온라인 배치는 인스턴스를 순서대로 실행하고 `code/results/tp_mcts_fo/<실행폴더>/`에 입력 해시·설정·상태 표, 개별 로그·계획·전체 결정 기록을 남긴다. 성공 시 두 실행 기록 재생 검사를 수행한다. 시간/단계 한도 내 실패는 해 없음의 증명이 아니다. 검사는 프로젝트 PDDL 부분집합에 대한 자체 검사이며 VAL 인증은 아니다.

원본/C++ FO 비교는 `code/results/tp_mcts_fo_comparison/<실행폴더>/`에 따로 저장한다. 원본은 현재 수량·TIL PDDL을 직접 읽지 못하므로 공통 Boolean 입력과 초 단위 PTRPG·달력/STN 실행 어댑터를 사용한다. 원본의 MCTS·MDP·PTRPG 소스는 수정하지 않는다. 입력 준비 한도와 에피소드 검색 한도는 별도이며, 준비 한도 초과는 `preprocessing_timeout`으로 기록한다. [비교 스크립트](../../../run/compare_tp_mcts_fo.sh) 상단의 도메인·인스턴스·예산을 수정할 수 있다. `--resume --output <기존폴더>`는 입력·설정이 같고, C++의 경우 바이너리 SHA-256까지 같은 완료 결과만 보존한다. 바이너리 해시가 없는 예전 C++ 결과는 다시 실행한다.

[2026-11-11 두 FO 도메인 비교 기록](../../results/tp_mcts_fo_comparison/compare_a9ue430p/REPORT.md)은 양쪽의 동일 입력 해시, 준비/검색 시간, 결정 횟수와 중단 이유를 기록한다. PO 실행 실험이나 논문의 반복 성공률 재현과 구분한다.

이 비교에서 발견한 집사 p1의 STN 정지에 대해 직후 적용했던 밀리초 격자·범위 제한 수정은 철회했다. 현재는 [원본 Fraction 수 연산을 이식한 구현](../../results/tp_mcts_fraction_port_20261111/REPORT.md)을 사용한다. 임의 시간 정밀도 제한이나 조건 완화는 없다. 기존 표는 당시 바이너리의 결과로 유지하며 전체 FO 목표 완주 검증과 구분한다.

```bash
# 원본 PDDL과 계획을 직접 대조
python3 run/validate_fo_plan.py \
  code/data/benchmarks/02_butler_fo/domain.pddl \
  code/data/benchmarks/02_butler_fo/instance/p1.pddl \
  <실행폴더>/plan.txt

# 부분관측 초안의 관측 계약 검사: 실제 PO 정책 실행은 아님
python3 run/check_po_drafts.py
```

## 초안·테스트 입력

`drafts/01_tomato_po`는 FO p2에서 익음·상품성을 숨기는 설계이고, `drafts/02_butler_po`는 FO p1에서 일부 방의 초기 청결을 숨기는 설계다. 각 폴더의 `domain.pddl`, `problem.pddl`, `scenario.robot.json`, `scenarion.private.json` 네 파일 구성을 유지했다. 실행 가능한 FO와 섞지 않는다.

`fixtures/01_tomato_harvesting`는 `code/tests/test_sensing.py`가 사용하는 소형 관측·실행 계약 테스트 입력이다. 현재 두 FO 실험의 세 번째 도메인으로 세지 않는다.

## 제거·이동 내역

| 이전 항목 | 처리 |
|---|---|
| `tomato_fo`, `butler_fo` | `01_tomato_fo`, `02_butler_fo`로 변경. PDDL 내용·해시 보존 |
| `tomato_online` | FO p1과 의미가 같은 중복 입력을 통합. 복사본은 결과 아카이브로 이동 |
| `tomato_shift_draft` | 이전 설계는 결과 아카이브로 이동 |
| `tomato_po`, `burtler_po` | `drafts/`로 이동하고 butler 철자 통일 |
| `tomato_harvesting` | 삭제하지 않고 테스트용 `fixtures/`로 이동 |
| `tp_hosting_1`, `tp_conc`, `tp_stuck_car_1`, `tp_nasa_rover_1`, `tp_machine_shop_2` | 원본과 바이트 동일함을 확인한 중복 사본 삭제. `code/data/paper` 원본 유지 |

다섯 논문 입력의 원본은 각각 `paper/03_hosting_1`, `paper/15_conc`, `paper/01_stuck_car_1`, `paper/04_nasa_rover_1`, `paper/07_machine_shop_2`다. 확률 효과·grounding·deadline이 `config.json`에도 있는 native bundle이므로 새 FO 실행기에 PDDL만 넣어 같은 문제라고 간주하지 않는다.

이동 전 입력과 경로·해시 기록: [정리 기록](../../results/benchmark_cleanup_20261109_x9j6e7uj/migration.json). 과거 `code/results` 로그와 연구주제 문서는 수정하지 않았다. 옛 경로는 이 표를 통해 해석한다.
