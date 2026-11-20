#!/usr/bin/env bash

# ===== 비교 설정 =====
SEARCH_TIME=1              # 원본 runexpMain의 1초 설정
SEARCH_DEPTH=30
SEED=0                    # 단일 seed 실행 감사; 논문의 100회 성공률 재현 아님
FIXED_ITERATIONS=16        # 결정적 입력의 별도 동작 일치 검사
WALL_LIMIT=180             # 각 worker 안전 한도, 초
# =====================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
exec python3 -B "$project_root/code/tools/compare_tp_mcts_upstream.py" \
  --search-time "$SEARCH_TIME" --depth "$SEARCH_DEPTH" --seed "$SEED" \
  --iterations "$FIXED_ITERATIONS" --wall-limit "$WALL_LIMIT" "$@"
