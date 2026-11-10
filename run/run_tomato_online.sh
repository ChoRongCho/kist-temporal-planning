#!/usr/bin/env bash

# ===== 여기만 수정 =====
PYTHON="python3"
INSTANCE="p1"
SEARCH_TIME=1               # 원본 TP-MCTS의 시간 예산 기반 탐색
SEARCH_ITERATIONS=0         # 0: 시간 기반. 양수: 고정 반복 비교용
SEARCH_DEPTH=40
DECISION_LIMIT=5            # 상태 전달·탐색·IPC·dispatch 전체 응답 제한
CPU_CORES=2
MEMORY_GB=12
TIME_LIMIT=300
MAX_STEPS=1000              # start/end snap action 수
SEED=0
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
mkdir -p code/results/tp_mcts_cpp_online
output="$(mktemp -d "code/results/tp_mcts_cpp_online/tomato_${INSTANCE}_seed${SEED}_XXXXXXXX")"
iteration_args=()
if (( SEARCH_ITERATIONS > 0 )); then
  iteration_args=(--search-iterations "$SEARCH_ITERATIONS")
fi
exec "$PYTHON" -B code/01_TP_MCTS_CPP/main.py --online \
  --domain code/data/benchmarks/01_tomato_fo/domain.pddl \
  --problem "code/data/benchmarks/01_tomato_fo/instance/${INSTANCE}.pddl" \
  --search-time "$SEARCH_TIME" --search-depth "$SEARCH_DEPTH" \
  "${iteration_args[@]}" \
  --decision-limit "$DECISION_LIMIT" --cpu-cores "$CPU_CORES" --memory-gb "$MEMORY_GB" \
  --time-limit "$TIME_LIMIT" --max-steps "$MAX_STEPS" --seed "$SEED" --output "$output" "$@"
