#!/usr/bin/env bash
set -euo pipefail

task_project="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$task_project/logs"
if [[ "$#" -eq 0 ]]; then
  set -- python3 -m unittest discover -s tests -v
fi
exec docker run --rm --network none --read-only --tmpfs /tmp --workdir /work \
  --mount "type=bind,source=$task_project,target=/work,readonly" \
  --mount "type=bind,source=$task_project/logs,target=/work/logs" \
  --mount "type=bind,source=$task_project/../data,target=/data,readonly" \
  tp-mcts:local "$@"
