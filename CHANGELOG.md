# Changelog

Dates are America/Los_Angeles.

## 2026-12-06

v0.1.0. HumanLean: Lean 4.35.0 certificates for three small claims and the Collatz cycle bound from the supplied zero-Mathlib development, which `lake build` accepted without edits to its proofs.

The unconditional bound is 971 odd steps and length 1539. The bound at 2^71 is conditional on `hver` and is not a proof of Collatz. Python recomputes the same four anchors.

The attack taxonomy is authenticated to Alex's original file `docs/source/ALEX_DISPROOF_LEXICON.txt`, sha256 `2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8`, which is the manifest line for that path. The source's `2^5 + 1 = 33` sentence is annotated beside the file, not inside it.

Refutation bounties typecheck and are unproved. The independent kernel, Software Heritage, Zenodo, DRAT proofs, Nix, zbMATH, and a real barrier theorem are not done. `docs/ROADMAP_ISSUES.md` lists them. This environment could not open the GitHub issues.

Open on every claim: consistency of the axiom system, a second kernel, fuzzing, the compiler binary hash, and timestamps until a stamp verifies.
