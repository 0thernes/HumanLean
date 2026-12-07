#!/bin/sh
# One command for Alex, after he enables this repository in Zenodo.
# This script does not run unless HUMANLEAN_PUBLISH=1.
# The agent that prepared the bundle does not set that variable.
set -eu
if [ "${HUMANLEAN_PUBLISH:-}" != "1" ]; then
  echo "Refusing to create a GitHub Release."
  echo "Zenodo mints a DOI only after you enable the repo in Zenodo and then run:"
  echo "  HUMANLEAN_PUBLISH=1 sh scripts/github_release.sh v0.2.0"
  exit 2
fi
tag="${1:-v0.2.0}"
gh release create "$tag" dist/releases/*/bundle.tar.gz \
  --title "HumanLean $tag" \
  --notes-file docs/HOW_TO_CITE.md
echo "After Zenodo shows a DOI, run: python3 -m humanlean release collatz-cycle-bound --doi 10.5281/zenodo.NNNN"
