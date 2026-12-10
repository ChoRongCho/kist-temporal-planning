#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
export PYTHONHASHSEED=0
exec "${PYTHON:-python3}" -B code/01_tp_mcts/tools/debug_decisions.py "$@"
