#!/usr/bin/env bash

# ===== 여기만 수정 =====
PYTHON="python3"
INSTANCE="p1"
SEARCH_TIME=0.5             # C++ 탐색 soft budget; 전체 응답은 아래 제한으로 검사
SEARCH_ITERATIONS=16        # 결정당 최대 반복 수; soft/hard 시간 제한도 함께 적용
SEARCH_DEPTH=40
DECISION_LIMIT=5            # 상태 전달·탐색·IPC·dispatch 전체 응답 제한
CPU_CORES=2
MEMORY_GB=12
TIME_LIMIT=60               # 전체 에피소드 계산시간 상한; 환경 시간은 PDDL을 따름
MAX_STEPS=200
SEED=0
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
mkdir -p code/results/tp_mcts_cpp_online
output="$(mktemp -d "code/results/tp_mcts_cpp_online/tomato_${INSTANCE}_seed${SEED}_XXXXXXXX")"
exec "$PYTHON" -B code/01_TP_MCTS_CPP/main.py --online \
  --domain code/data/benchmarks/01_tomato_fo/domain.pddl \
  --problem "code/data/benchmarks/01_tomato_fo/instance/${INSTANCE}.pddl" \
  --search-time "$SEARCH_TIME" --search-depth "$SEARCH_DEPTH" \
  --search-iterations "$SEARCH_ITERATIONS" \
  --decision-limit "$DECISION_LIMIT" --cpu-cores "$CPU_CORES" --memory-gb "$MEMORY_GB" \
  --time-limit "$TIME_LIMIT" --max-steps "$MAX_STEPS" --seed "$SEED" --output "$output" "$@"
