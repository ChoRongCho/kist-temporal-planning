#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="${PYTHON:-python3}"
BENCHMARK="03_tomato_po" # 09_barman_po / 10_cafe_po: ROLLOUT=random, BELIEF_UPDATE=tree
INSTANCE="p1"
SIMULATIONS=512
MAX_DEPTH=40
STEPS=300
PARTICLES=1024
SEED=0 # 고정 정수 / "random" (매 실행 새 seed)
ROLLOUT="tomato" # tomato: 공개 지식 기반 규칙 rollout / random: 원본 균등 rollout
GUIDE_PRIOR_VISITS=0 # 기본 실험에서는 prior 없음. 양수 지정은 별도 확장 실험
BELIEF_UPDATE="reachable" # Tomato 초기-factor 확장 / tree: 원본 갱신. Barman/Cafe PO는 tree 사용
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
exec "$PYTHON" -B code/09_POMCP_cpp/main.py \
  --domain "code/data/benchmarks/$BENCHMARK/domain.yaml" \
  --problem "code/data/benchmarks/$BENCHMARK/instance/$INSTANCE.yaml" \
  --sims "$SIMULATIONS" --depth "$MAX_DEPTH" --steps "$STEPS" \
  --particles "$PARTICLES" --seed "$SEED" --discount "$DISCOUNT" \
  --rollout "$ROLLOUT" \
  --guide-prior-visits "$GUIDE_PRIOR_VISITS" \
  --belief-update "$BELIEF_UPDATE" \
  --exploration "$EXPLORATION" --decision-limit "$DECISION_LIMIT" \
  --episode-limit "$EPISODE_LIMIT" --cpus "$CPU_COUNT" --memory-gib "$MEMORY_GIB" "$@"
