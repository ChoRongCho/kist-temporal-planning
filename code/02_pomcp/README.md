# POMCP C++

부분관측 시간 계획을 실행한다. Python이 benchmark YAML을 읽고 C++가 POMCP 탐색, belief 갱신, 환경의 전이와 관측을 처리한다.

```bash
cmake -S code/02_pomcp -B code/02_pomcp/build/portable
cmake --build code/02_pomcp/build/portable --parallel 2
ctest --test-dir code/02_pomcp/build/portable --output-on-failure

./run/run_pomdp.sh 4 p1 --heuristic ptrpg
./run/run_pomdp.sh --check-input --instances all
./run/run_pomdp.sh batch
./run/run_pomdp.sh ptrpg-stn
```

`4`는 Cafe다. 기본 실행에서 `--heuristic`을 생략하면 random rollout을 사용한다. `batch`의 도메인, seed, heuristic, decision time limit은 `run_pomdp.sh` 상단의 `BATCH_*` 변수로 설정한다. 기존 배치는 `batch --output <결과 폴더> --resume`으로 재개한다. `ptrpg-stn`은 Tomato의 순차 PTRPG/STN 모드다. 직접 빌드한 실행 파일은 `POMCP_CPP_BINARY`로 지정할 수 있다. 시스템 C++ 컴파일러가 없는 경우 [Zig toolchain](cmake/zig-toolchain.cmake)과 [빌드 의존성](requirements-build.txt)을 사용한다. [POMDP 입력과 실행](../../benchmark/03_pomdp/README.md)

`sapa_maxspan`은 결정론적 positive propositional 입력을 지원한다. 과거 실험의 평가기는 `legacy:<이름>`으로 선택한다. [원논문 대조와 지원 범위](../../asset/docs/04_연구노트/20261208.md)

## 구조

| 위치 | 역할 |
| --- | --- |
| `main.py`, `pomcp_cpp/` | CLI, YAML 입력, 실행과 배치 |
| `src/core/` | POMCP 트리, 탐색, 난수와 프로토콜 |
| `src/temporal/`, `src/envs/` | 시간 전이, belief와 도메인 환경 |
| `src/temporal_components/` | POMCP 폴더에서 독립 빌드하는 temporal heuristic과 STN |
| `include/`, `third_party/` | C++ 헤더와 로컬 빌드 의존성 |
| `tests/` | 환경과 탐색 회귀 테스트 |

[구현·실험 이력](docs/HISTORY.md) · [이식 기록](docs/MIGRATION.md) · [원본 대조](docs/UPSTREAM_ALIGNMENT.md) · [검증 자료](docs/verification/)
