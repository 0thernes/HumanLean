# Certified numerical bounds (experimental)

`experiments/certified-bounds/` is a separate Lake project. It is not in the
root build and it does not change any claim.

## What builds

The verified `lp` tactic, with the pure-Lean backend, on HumanLean's
toolchain **Lean v4.35.0**, without Mathlib:

| Package | Licence | Pinned commit | Upstream toolchain |
| --- | --- | --- | --- |
| `leanprover/lp-tactic` | Apache-2.0 | `86634295a1fa2b45110a680215e208b16f40cd33` | v4.33.1 |
| `leanprover/lp-core` (transitive) | Apache-2.0 | `8b6d241bc84e54357aa6628f1b18ff795d53de7e` | v4.33.1 |
| `leanprover/lp-verify` (transitive) | Apache-2.0 | `1131b0a11c683d4833cd735c83157a32952ad3aa` | v4.33.1 |
| `leanprover/lp-backend-pure` | Apache-2.0 | `f63491f067dc8cf090bc73d64dbca4ddf13363e6` | v4.33.1 |

These are the packages behind Kim Morrison's post "Verified linear
programming" (2026-06-14). Upstream pins v4.33.1; they compiled on v4.35.0
with deprecation warnings only. `CertifiedBounds.lean` proves two example
bounds by `lp`, and `#guard_msgs` locks their axioms to `propext`,
`Classical.choice`, `Quot.sound`. The second example is the argument-graph
shape: a conclusion certified uniformly for a constant across an interval.

Run it:

    cd experiments/certified-bounds && lake build

The first build compiles the LP packages (a few minutes); after that the file
elaborates in seconds. The pure backend runs exact-rational simplex and is meant
for small problems. Under Lean's module system the backend must be imported with
`meta import`, because it registers itself with an `initialize` block.

## What does not build, and why

| Repository | Licence | Gap |
| --- | --- | --- |
| `kim-em/hex-dev` (`ef203c60248b506cbb1e31c2754ab6ee6fda64c7`) | Apache-2.0 | Requires Mathlib and Tau Ceti; toolchain v4.35.0-rc3. Not zero-Mathlib, and a full clone with build artefacts was several GB. The `lp` tactic is not in hex-dev; it lives in the `leanprover/lp*` packages above. |
| `leanprover/sos` (`fb7ae417609093f04cf0608dc92e9343550c2ae4`) | Apache-2.0 | Requires Mathlib `v4.33.1`, `hex-mv-poly`, and the CSDP solver via FFI (`csdp-ffi`). Not zero-Mathlib and needs a native solver, so it is not adopted. |
| `kim-em/hex-lp` | none published | A sketch (`SKETCH.md` only). Not used. |

To revisit: a Mathlib-allowed sub-project could pin `sos` once it publishes a
v4.35.0-compatible commit; HumanLean's root would stay zero-Mathlib.
