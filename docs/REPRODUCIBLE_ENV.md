# Reproducible environment

## Toolchain

`lean-toolchain` pins `leanprover/lean4:v4.35.0` (commit
`eb6cafb7290e8bd5f2937522d8d804f58f02bafc`). `lake-manifest.json` is committed.
The root has no dependencies; the sub-projects pin theirs by full commit:

| Sub-project | Toolchain | Dependencies |
| --- | --- | --- |
| root, `bounty/`, `vendor/collatz-contfrac/atlas-lean` | v4.35.0 | none |
| `tools/leanhash` | v4.33.1 | `kim-em/lean-crypto-hash` (its toolchain; it fails on v4.35.0 because it builds with `warningAsError` and v4.35.0 deprecates `if_neg`) |
| `experiments/certified-bounds` | v4.35.0 | `leanprover/lp-tactic`, `lp-backend-pure` |

## Containers with bubble

Kim Morrison's [bubble](https://github.com/kim-em/bubble) (Apache-2.0, read
at `f3ca00c2c1f95be7775925bfd63c0517db33503a`) opens a repository in an Incus
container with elan, the pinned toolchain, and a network allowlist. It is the
recommended way to run an agent on HumanLean, or to open someone else's Lean
code (opening a Lean file can run code).

    uv tool install git+https://github.com/kim-em/bubble.git@f3ca00c2c1f95be7775925bfd63c0517db33503a
    bubble 0thernes/HumanLean --shell        # or: bubble . from a checkout
    # inside the container
    tools/check.sh

Requires Incus (Linux) or colima + Incus (macOS). Not tested on the box,
which has no Incus.

## Without Incus

`Dockerfile` builds the three Lean projects on the pinned toolchain and runs
`python3 -m humanlean verify --skip-lake`. `scripts/rebuild.sh` does the same
on a host with elan.

## Minimizing a failure

`tools/minimize.sh <file.lean>` runs Kim Morrison's
[lean-minimizer](https://github.com/kim-em/lean-minimizer) at a pinned commit
on a file that has a `#guard_msgs` invariant, inside this project's Lake
environment. See the script header.
