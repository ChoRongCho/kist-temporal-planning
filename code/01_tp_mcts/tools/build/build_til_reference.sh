#!/usr/bin/env bash
# Build the original and modified COLIN-TRH replay backends and their COLIN subplanner.
set -euo pipefail

planner_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
destination="$planner_dir/build/til-reference"
revision=812636d0054b121d96325a8cecc20ae5690774f5
if [[ $# -gt 2 ]]; then
  echo "Usage: $0 [local-Colin2-TRH-checkout [colin2.tar.bz2]]" >&2
  exit 2
fi
mkdir -p "$destination"
scratch="$(mktemp -d "$destination/build.XXXXXXXX")"
trap 'rm -rf -- "$scratch"' EXIT
if [[ $# -ge 1 ]]; then
  git -C "$1" archive "$revision" | tar -x -C "$scratch"
else
  git -C "$scratch" init -q
  git -C "$scratch" fetch -q --depth 1 https://github.com/tonyallard/Colin2-TRH.git "$revision"
  git -C "$scratch" checkout -q --detach FETCH_HEAD
fi
patch --directory "$scratch" -p1 --input "$planner_dir/tools/build/patches/colin-trh-replay-prefix.patch"
cp "$planner_dir/tools/build/patches/ordered_replay.h" "$scratch/src/colin/"
# The upstream Flex probe preprocesses an empty translation unit.
touch "$scratch/src/VALfiles/parsing/fixyywrap.cpp"
cmake -S "$scratch/src" -B "$scratch/build" -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS=-std=c++11
cmake --build "$scratch/build" --target colin-clp --parallel "${CMAKE_BUILD_PARALLEL_LEVEL:-2}"
install -m 755 "$scratch/build/colin/colin-clp" "$scratch/colin-trh"
patch --directory "$scratch" -p1 --input "$planner_dir/tools/build/patches/colin-trh-evaluate-leaf.patch"
cmake --build "$scratch/build" --target colin-clp --parallel "${CMAKE_BUILD_PARALLEL_LEVEL:-2}"
install -m 755 "$scratch/build/colin/colin-clp" "$scratch/colin-trh-mod"
if [[ $# -eq 2 ]]; then
  archive="$2"
else
  archive="$scratch/colin2.tar.bz2"
  curl --fail --location --output "$archive" https://sourceforge.net/projects/tsgp/files/COLIN/colin2.tar.bz2/download
fi
python3 - "$archive" "$scratch" <<'PY'
import hashlib
from pathlib import Path
import sys
import tarfile

archive = Path(sys.argv[1])
expected = "dab90f976166f7d04793460db1727fc2185e921b775133ab0240841dc1dd0fa2"
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
    raise SystemExit("The standard COLIN source archive has an unexpected SHA-256")
with tarfile.open(archive, "r:bz2") as source:
    source.extractall(sys.argv[2])
PY
patch --directory "$scratch/colin2" -p1 --input "$planner_dir/tools/build/patches/colin2-compiler.patch"
cmake -S "$scratch/colin2/src" -B "$scratch/colin-build" -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_CXX_FLAGS="-std=c++11 -include unistd.h"
cmake --build "$scratch/colin-build" --target colin-clp --parallel "${CMAKE_BUILD_PARALLEL_LEVEL:-2}"
install -m 755 "$scratch/colin-build/colin/colin-clp" "$scratch/colin-clp"
mv -f -- "$scratch/colin-trh" "$destination/colin-trh"
mv -f -- "$scratch/colin-trh-mod" "$destination/colin-trh-mod"
mv -f -- "$scratch/colin-clp" "$destination/colin-clp"
printf '%s\n' "$destination/colin-trh" "$destination/colin-trh-mod" "$destination/colin-clp"
