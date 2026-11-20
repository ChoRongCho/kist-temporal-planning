#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
SEEDS=(0 1 2 3 7 42)
STEPS=4
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
exec "$PYTHON" -B code/tools/compare_pomcp_cpp.py --seeds "${SEEDS[@]}" --steps "$STEPS" "$@"
