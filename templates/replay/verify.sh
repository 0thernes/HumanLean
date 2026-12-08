#!/usr/bin/env bash
# Independent replay with leanprover/comparator. Structure after
# kim-em/erdos-unit-distance-comparator's verify.sh (Apache-2.0); written for HumanLean.
# Trusted: the Lean kernel, Challenge.lean, comparator, lean4export.
# Not trusted: any proof code in the pinned library.
set -euo pipefail
cd "$(dirname "$0")"

TOOLCHAIN_TAG=$(sed -e 's/^leanprover\/lean4://' lean-toolchain | tr -d '[:space:]')
WORK="${COMPARATOR_WORK:-$HOME/.cache/humanlean-comparator}"
mkdir -p "$WORK"

# Tools are tagged per minor release; fall back from vX.Y.Z to vX.Y.0.
resolve_tag() {
  local repo="$1" tag="$2"
  if git ls-remote --exit-code --tags "https://github.com/$repo" "refs/tags/$tag" >/dev/null 2>&1; then
    printf '%s' "$tag"
  else
    printf '%s' "$tag" | sed -E 's/^(v[0-9]+\.[0-9]+)\.[0-9]+$/\1.0/'
  fi
}

for tool in comparator lean4export; do
  if [ ! -d "$WORK/$tool" ]; then
    git clone --branch "$(resolve_tag "leanprover/$tool" "$TOOLCHAIN_TAG")" --depth 1 \
      "https://github.com/leanprover/$tool" "$WORK/$tool"
  fi
  (cd "$WORK/$tool" && lake build)
done

# comparator sandboxes the build with landrun (Linux only).
if [ ! -x "$WORK/landrun-bin" ]; then
  curl -sL -o "$WORK/landrun-bin" \
    https://github.com/Zouuup/landrun/releases/download/v0.1.14/landrun-linux-amd64
  chmod +x "$WORK/landrun-bin"
fi
EXTRA=""
for d in /lib64 /lib /usr/lib /nix/store; do
  [ -e "$d" ] && EXTRA="$EXTRA --rox $d"
done
printf '#!/usr/bin/env bash\nexec "%s/landrun-bin"%s "$@"\n' "$WORK" "$EXTRA" > "$WORK/landrun"
chmod +x "$WORK/landrun"
export COMPARATOR_LANDRUN="$WORK/landrun"
export PATH="$WORK:$WORK/lean4export/.lake/build/bin:$PATH"

lake build
lake env "$WORK/comparator/.lake/build/bin/comparator" comparator.json
