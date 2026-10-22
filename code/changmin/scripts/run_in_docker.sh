#!/usr/bin/env bash
set -euo pipefail

task_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
if [[ "$#" -eq 0 ]]; then
  set -- python3 /work/scripts/test_problem_io.py
fi
exec docker run --rm --network none --read-only \
  --mount "type=bind,source=$task_root/code/TP_MCTS,target=/app,readonly" \
  --mount "type=bind,source=$task_root/code/changmin,target=/work,readonly" \
  tp-mcts:local "$@"
