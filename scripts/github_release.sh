#!/bin/sh
# The push workflow already creates the GitHub Release.
# This script is only a manual fallback. It does not run unless HUMANLEAN_PUBLISH=1.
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
