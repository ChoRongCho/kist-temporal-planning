#!/usr/bin/env bash

# ===== 여기만 수정 =====
PYTHON="python3"
BENCHMARKS=("01_tomato_fo" "02_butler_fo")
INSTANCES=("p1" "p2" "p3" "p4" "p5")
SEARCH_TIME=0.5             # 결정당 탐색 soft budget, 초
SEARCH_ITERATIONS=16
SEARCH_DEPTH=40
DECISION_LIMIT=5            # 상태 전달·탐색·dispatch 전체 응답 제한, 초
CPU_CORES=2
MEMORY_GB=12                # native planner RLIMIT_AS, GiB
TIME_LIMIT=60               # 인스턴스별 온라인 실행 벽시계 상한, 초
MAX_STEPS=300
SEED=0
RESULTS_DIR="code/results/tp_mcts_fo"
# ======================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
exec "$PYTHON" -B "$project_root/run/run_tp_mcts_fo.py" \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" \
  --search-time "$SEARCH_TIME" --search-iterations "$SEARCH_ITERATIONS" \
  --search-depth "$SEARCH_DEPTH" --decision-limit "$DECISION_LIMIT" \
  --cpu-cores "$CPU_CORES" --memory-gb "$MEMORY_GB" \
  --time-limit "$TIME_LIMIT" --max-steps "$MAX_STEPS" \
  --seed "$SEED" --results-dir "$RESULTS_DIR" "$@"
