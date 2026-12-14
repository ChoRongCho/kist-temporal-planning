#!/usr/bin/env bash
# Build the OPTIC reference evaluator for the deterministic PDDL runner.
# An optional local Git checkout supplies the pinned upstream sources.
set -euo pipefail

planner_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
destination="$planner_dir/build/optic-reference"
revision=b8f8d9e48620d2b27311e3fbaafdbcb5defe9b15
mkdir -p "$destination"
scratch="$(mktemp -d "$destination/build.XXXXXXXX")"
trap 'rm -rf -- "$scratch"' EXIT
if [[ $# -gt 1 ]]; then
  echo "Usage: $0 [local-optic-checkout]" >&2
  exit 2
fi
if [[ $# -eq 1 ]]; then
  git -C "$1" archive "$revision" | tar -x -C "$scratch"
else
  git -C "$scratch" init -q
  git -C "$scratch" fetch -q --depth 1 https://github.com/KavrakiLab/optic.git "$revision"
  git -C "$scratch" checkout -q --detach FETCH_HEAD
fi
patch --directory "$scratch" -p1 --input "$planner_dir/tools/build/patches/optic-replay-prefix.patch"
cp "$planner_dir/tools/build/patches/ordered_replay.h" "$scratch/src/optic/"
cmake -S "$scratch" -B "$scratch/build" -DCMAKE_BUILD_TYPE=Debug -DFORCE_COLORED_OUTPUT=OFF
cmake --build "$scratch/build" --target optic-clp --parallel "${CMAKE_BUILD_PARALLEL_LEVEL:-2}"
install -m 755 "$scratch/build/src/optic/optic-clp" "$scratch/optic-clp"
mv -f -- "$scratch/optic-clp" "$destination/optic-clp"
printf '%s\n' "$destination/optic-clp"
