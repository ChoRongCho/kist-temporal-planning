#!/usr/bin/env bash
# ===== 여기만 수정 =====
# 1 Tomato / 2 Butler / 3 Barman / 4 Cafe / 5 Machine Shop / 6 Prob Match Cellar
BENCHMARKS=(1 3 4 5 6)
INSTANCE=p1
SEEDS=({1..10})
HEURISTICS=(ptrpg) # Historical comparisons use explicit legacy:<name> selectors.
SEARCH_TIME=5
MAX_DECISIONS=200
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
planner="$project_root/code/02_pomcp"
export PYTHONPATH="$planner${PYTHONPATH:+:$PYTHONPATH}"
exec "${PYTHON:-python3}" -B -m pomcp_cpp.temporal_batch \
  --domains "${BENCHMARKS[@]}" --instance "$INSTANCE" --seeds "${SEEDS[@]}" \
  --heuristics "${HEURISTICS[@]}" --search-time "$SEARCH_TIME" --max-decisions "$MAX_DECISIONS" "$@"
