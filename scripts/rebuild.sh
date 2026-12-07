#!/bin/sh
# Clean-machine shape: toolchain from lean-toolchain, then the three builds and the verifier.
# Requires elan or a Lean v4.35.0 already on PATH. Does not fetch Mathlib.
set -eu
cd "$(dirname "$0")/.."
lake build
( cd bounty && lake build )
( cd vendor/collatz-contfrac/atlas-lean && lake build FormalAtlas Solution NonVacuity Adversarial FormalAtlas.CollatzContFracTests )
python3 -m humanlean verify
