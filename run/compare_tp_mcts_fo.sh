#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON=python3
DOMAINS=(01_tomato_fo 02_butler_fo)
INSTANCES=(p1 p2 p3 p4 p5)
SEARCH_TIME=1
DEPTH=40
DECISION_LIMIT=5
EPISODE_LIMIT=300
PREPARATION_LIMIT=300
SEED=0
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
exec "$PYTHON" -B "$project_root/code/tools/compare_tp_mcts_fo.py" \
  --domains "${DOMAINS[@]}" --instances "${INSTANCES[@]}" \
  --search-time "$SEARCH_TIME" --depth "$DEPTH" --decision-limit "$DECISION_LIMIT" \
  --episode-limit "$EPISODE_LIMIT" --preparation-limit "$PREPARATION_LIMIT" --seed "$SEED" "$@"
