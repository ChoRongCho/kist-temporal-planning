#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
BENCHMARK="03_pomdp/01_tomato" # 첫 어댑터: Tomato PO, 선택 행동의 동시실행 없음
INSTANCES=("p1")
SIMULATIONS=0             # 0: 시간 기반 / 양수: 고정 simulation 수
SEARCH_TIME=1             # 탐색 soft 예산. 실제 응답 한도는 아래 5초
MAX_DEPTH=40
MAX_STEPS=300
PARTICLES=1024
SEED=0
BELIEF_UPDATE="reachable" # 이전 belief 전체 전파 + 관측 조건화. tree: 원본 비교용
DISCOUNT=1
EXPLORATION=10
DECISION_LIMIT=5
EPISODE_LIMIT=300
CPU_COUNT=2
MEMORY_GIB=12
# ======================
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
exec "$PYTHON" -B code/tools/run_po.py \
  --benchmarks "$BENCHMARK" --instances "${INSTANCES[@]}" \
  --ptrpg-stn --rollout random --belief-update "$BELIEF_UPDATE" \
  --sims "$SIMULATIONS" --depth "$MAX_DEPTH" --steps "$MAX_STEPS" \
  --planning-time "$SEARCH_TIME" \
  --particles "$PARTICLES" --seed "$SEED" --discount "$DISCOUNT" \
  --exploration "$EXPLORATION" --decision-limit "$DECISION_LIMIT" \
  --episode-limit "$EPISODE_LIMIT" --cpus "$CPU_COUNT" --memory-gib "$MEMORY_GIB" "$@"
