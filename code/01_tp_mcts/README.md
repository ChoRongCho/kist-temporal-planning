# TP-MCTS C++

완전관측 MDP의 시간 계획을 실행한다. Python이 벤치마크 입력을 C++ 모델로 바꾸고 C++가 시간 제약, 상태 전이, 탐색을 처리한다.

```bash
./run/build_tp_mcts_cpp.sh
./run/run_mdp.sh --benchmarks 4 --instances p1
./run/run_mdp.sh --check-input --instances all
```

`4`는 Cafe다. 실제 실험 입력은 `benchmark/02_mdp`에서 읽으며 출력은 `results/tp_mcts_mdp`에 저장한다. [MDP 입력과 도메인 번호](../../benchmark/02_mdp/README.md)

| 위치 | 역할 |
| --- | --- |
| `main.py`, `tp_mcts_cpp/` | CLI, PDDL·YAML 컴파일, 실행과 검증 |
| `src/core/` | 탐색, STN, 상태 전이와 가치 집계 |
| `src/heuristic/` | PTRPG 등 temporal heuristic |
| `src/online/` | `--experimental-online` 구현 |
| `include/`, `third_party/` | C++ 헤더와 로컬 빌드 의존성 |
| `tests/`, `tools/` | 회귀 테스트와 검증 도구 |

[구현·실험 이력](docs/HISTORY.md) · [이식 기록](docs/MIGRATION.md) · [원본 대조](docs/UPSTREAM_ALIGNMENT.md)
