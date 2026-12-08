#!/usr/bin/env bash
# HumanLean local gate. Mirrors the CI steps in .github/workflows/ and adds the
# kim-em integrations. Run from anywhere:  tools/check.sh
#
#   HUMANLEAN_SKIP_VENDOR=1   skip the vendored Collatz atlas build
#   HUMANLEAN_SKIP_OVERFULL=1 skip the seventh kernel even if tex is present
#   HUMANLEAN_EXPERIMENTS=1   also build experiments/certified-bounds
#   HUMANLEAN_STRICT_MANIFEST=1  also require the committed MANIFEST.sha256 to match
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PATH="$HOME/.elan/bin:$PATH"
step() { printf '\n== %s\n' "$*"; }

step "1. lake build (root, bounty)"
lake build
( cd bounty && lake build )
if [ "${HUMANLEAN_SKIP_VENDOR:-0}" != 1 ]; then
  step "1b. lake build (vendored atlas)"
  ( cd vendor/collatz-contfrac/atlas-lean && lake build FormalAtlas Solution NonVacuity Adversarial FormalAtlas.CollatzContFracTests )
fi

step "2. banned tokens, unit tests"
python3 -m humanlean check-banned
python3 -m unittest discover -s tests -q

step "3. independent kernel replay (leanchecker)"
python3 -m humanlean kernel-replay >/dev/null

step "4. manifest hashes in Lean (lean-crypto-hash)"
( cd tools/leanhash && lake build manifest-check >/dev/null )
TMP="$(mktemp)"; trap 'rm -f "$TMP"' EXIT
python3 -c 'from humanlean.provenance import render_manifest; import sys; sys.stdout.write(render_manifest())' > "$TMP"
tools/leanhash/.lake/build/bin/manifest-check "$ROOT" "$TMP"
if [ "${HUMANLEAN_STRICT_MANIFEST:-0}" = 1 ]; then
  tools/leanhash/.lake/build/bin/manifest-check "$ROOT" MANIFEST.sha256
fi

step "5. seventh kernel: Overfull (TeX), optional"
if [ "${HUMANLEAN_SKIP_OVERFULL:-0}" = 1 ]; then
  echo "skipped by HUMANLEAN_SKIP_OVERFULL"
elif ! command -v tex >/dev/null; then
  echo "skipped: tex not on PATH"
else
  python3 -m humanlean kernel-overfull >/dev/null
  python3 -c 'import json,os; r=json.load(open("provenance/overfull.json")) if os.path.exists("provenance/overfull.json") else {"status":"skipped"}; print(r["status"], [(t["declaration"], t["verdict"], t.get("seconds")) for t in r.get("targets", [])], "control:", r.get("tampered_control", {}).get("verdict"))'
fi

if [ "${HUMANLEAN_EXPERIMENTS:-0}" = 1 ]; then
  step "6. experiments/certified-bounds (lp tactic)"
  ( cd experiments/certified-bounds && lake build )
fi

step "tools/check.sh passed"
