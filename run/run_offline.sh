#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
# 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
BENCHMARKS=(3) # 하나만 (1), 여러 개 (1 3), 전체 (all)
INSTANCES=("p2") # ("p1" "p2") / ("all")
PLANNER="planners/optic-cplex"
PLANNER_OPTIONS=(-N) # 예: (-N -h)
TIME_LIMIT_SECONDS=300 # 문제당 OPTIC 탐색 시간(초)
CPU_CORES=2
MEMORY_GIB=12
RESULTS_DIR="results/optic_fo"
# ======================
set -euo pipefail
if (( $# > 0 )) && [[ "$1" != --* ]]; then
  BENCHMARKS=("$1")
  shift
  if (( $# > 0 )) && [[ "$1" != --* ]]; then
    INSTANCES=()
    while (( $# > 0 )) && [[ "$1" != --* ]]; do
      INSTANCES+=("$1")
      shift
    done
  fi
fi
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
planner_args=()
for option in "${PLANNER_OPTIONS[@]}"; do
  planner_args+=("--planner-option=$option")
done
exec "$PYTHON" -B code/tools/run_optic_fo.py --root "$project_root" \
  --benchmarks "${BENCHMARKS[@]}" --instances "${INSTANCES[@]}" \
  --planner "$PLANNER" "${planner_args[@]}" --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB" \
  --time-limit "$TIME_LIMIT_SECONDS" --results-dir "$RESULTS_DIR" "$@"
