#!/usr/bin/env bash
# Minimize a failing Lean file with kim-em/lean-minimizer (delta debugging).
#
#   tools/minimize.sh path/to/Bad.lean [lean-minimizer options]
#
# The file needs an invariant, by default a `#guard_msgs` block, that captures
# the behaviour to keep (an error, an axiom report, a kernel rejection).
# Output: path/to/Bad.out.lean, a self-contained file with imports inlined.
#
# lean-minimizer publishes no licence, so it is not copied into this repository.
# The script clones it at a pinned commit into a cache directory and builds it
# with this repository's toolchain (upstream pins v4.33.1; v4.35.0 builds it).
set -euo pipefail

LM_COMMIT=93bad50053c63d92f2faca8bec7b6aaf73236f33
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CACHE="${HUMANLEAN_CACHE:-$HOME/.cache/humanlean}/lean-minimizer-${LM_COMMIT:0:12}"
export PATH="$HOME/.elan/bin:$PATH"

if [ $# -lt 1 ]; then
  sed -n 2,13p "$0"; exit 2
fi
INPUT="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; shift

if [ ! -x "$CACHE/.lake/build/bin/minimize" ]; then
  rm -rf "$CACHE"; mkdir -p "$CACHE"
  git -C "$CACHE" init -q
  git -C "$CACHE" remote add origin https://github.com/kim-em/lean-minimizer.git
  git -C "$CACHE" fetch -q --depth 1 origin "$LM_COMMIT"
  git -C "$CACHE" checkout -q FETCH_HEAD
  cp "$ROOT/lean-toolchain" "$CACHE/lean-toolchain"
  (cd "$CACHE" && lake build minimize)   # first build takes about 15 minutes
fi

# The minimizer re-invokes itself as `minimize`, so its bin dir goes on PATH.
export PATH="$CACHE/.lake/build/bin:$PATH"
cd "$ROOT"
lake build >/dev/null
exec lake env minimize "$INPUT" "$@"
