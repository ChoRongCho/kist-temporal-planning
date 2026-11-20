#!/usr/bin/env bash
# ===== 여기만 수정 =====
PYTHON="python3"
BENCHMARK="07_barman_mdp" # 07_barman_mdp / 08_cafe_mdp
INSTANCE="p1"
SEED=0                   # 정수 / random
REPLAY=""                # 비우면 입력 검사. 지정하면 행동 문자열 JSON 목록 재생
CPU_CORES=2
MEMORY_GIB=12
TIME_LIMIT=300
# ======================
set -euo pipefail
if (( $# > 0 )) && [[ "$1" != --* ]]; then
  BENCHMARK="$1"
  shift
fi
if (( $# > 0 )) && [[ "$1" != --* ]]; then
  INSTANCE="$1"
  shift
fi
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
replay_args=()
if [[ -n "$REPLAY" ]]; then
  replay_args=(--replay "$REPLAY")
fi
cd "$project_root"
exec "$PYTHON" -B code/tools/run_mdp_env.py \
  --domain "code/data/benchmarks/$BENCHMARK/domain.yaml" \
  --problem "code/data/benchmarks/$BENCHMARK/instance/$INSTANCE.yaml" \
  --seed "$SEED" --cpus "$CPU_CORES" --memory-gib "$MEMORY_GIB" \
  --time-limit "$TIME_LIMIT" "${replay_args[@]}" "$@"
