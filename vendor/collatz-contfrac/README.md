# Collatz pass 2: the continued-fraction route to cycle bounds (Lean 4, zero-Mathlib)

Built 2026-12-05 (America/Los_Angeles) for Alex Donahue (0thernes). Toolchain: **Lean v4.35.0**, the same as
the atlas `0thernes/unsolved-mathematics` at commit `8380c1d`. **No Mathlib. No `sorry`. No `native_decide`.**
Axioms are only `propext, Classical.choice, Quot.sound`; see `AXIOMS_OUTPUT.txt`. Finite facts use
`decide +kernel` on small literal certificates (128-bit numbers), and the whole file checks in about 1.5 s.

> **This does not prove the Collatz conjecture.** It proves lower bounds on the size of any nontrivial cycle.

## What changed relative to the atlas
The atlas (`CollatzCycleBounds.lean`) got "≥ 971 odd steps" by checking each o < 971 one at a time.
That approach cannot reach 10^11. This file replaces the search with a theorem about best rational approximations
of log₂3, plus a small certificate for each verification bound B.

## Theorem map (plain English)

| Lean name | Statement in words |
|---|---|
| `cf_best_upper_approx` | **Best-approximation theorem (integer form).** If p/q > log₂3 > p'/q' are Farey neighbours (p·q' = p'·q + 1, 3^q < 2^p, 2^{p'} < 3^{q'}), then for every o < q+q' and every d with 3^o < 2^d: d/o ≥ p/q. So no fraction with a small denominator lies between log₂3 and p/q, and 2^d/3^o ≥ 2^{o(p/q − log₂3)}. This is the "c(o)" lower bound, uniform over the whole window. |
| `cf_cycle_exclusion` | If 3^o < 2^d, d ≥ 1, the Eliahou sandwich 2^d L^o ≤ (3L+1)^o holds, and (3L+1)^q < 2^p L^q, then o ≥ q+q'. One inequality at o = q excludes the whole window. |
| `cf_bernoulli` | (N+1)^n (N+1−n) ≤ N^n (N+1), i.e. (1+1/N)^n ≤ (N+1)/(N+1−n). |
| `cfUpOK` / `cf_pow3_up_sound` | Interval exponentiation: a chain of about 37 squaring steps with rounded-up 128-bit mantissas certifies 3^n ≤ m·2^e, even for n ≈ 6.6·10^9. |
| `cfLoOK` / `cf_pow3_lo_sound` | The same with rounding down: m·2^e ≤ 3^n. |
| `cfCycleCert`, `cfCycleCert_sound` | One Boolean checker. If it passes, it gives unimodularity, 3^q < 2^p, 2^{p'} < 3^{q'}, and (3L+1)^q < 2^p L^q. The last uses Bernoulli plus the 3^q upper chain. |
| `cfPeriodCert_sound` | Certifies 2^{D−1} ≤ 3^K, which turns an odd-step bound K into a period bound D. |
| `cf_cycle_bound_of_cert` | **Generic cycle bound.** If every odd element of a positive cycle is ≥ L and the certificates pass, then odd steps ≥ q+q' and period ≥ D. |
| `collatz_nontrivial_cycle_odd_steps_ge_971_cf` | **Unconditional cross-check (B = 2^18, atlas's own kernel check).** Any nontrivial positive cycle has ≥ **971** odd steps and period ≥ **1539**. Pair 485/306, 1054/665. This matches the atlas. |
| `collatz_nontrivial_cycle_bound_of_verified_2pow40` | *Conditional:* if all 1 ≤ n ≤ 2^40 reach 1, then odd steps ≥ 10,781,274 and period ≥ **17,087,915**. This is exactly Eliahou 1993's number. |
| `collatz_nontrivial_cycle_bound_of_verified_2pow60` | *Conditional:* if all n ≤ 2^60 reach 1, then odd steps ≥ 397,573,379 and period ≥ 630,138,897. |
| `collatz_nontrivial_cycle_odd_steps_ge_of_barina` | **Conditional on Barina's 2^71 (stated hypothesis `hver`):** odd steps ≥ **72,057,431,991** and period ≥ **114,208,327,604**. This is exactly the literature number. Pair 10439860591/6586818670 > log₂3 > 103768467013/65470613321. |
| `cf_window_71` | For every o < 72,057,431,991 and every d with 3^o < 2^d: 10439860591·o ≤ 6586818670·d. |

Tests (`CollatzContFracTests.lean`):
- `adv_cf_971_sharp_at_2pow18` proves that (d,o) = (1539,971) satisfies both sandwich inequalities at L = 2^18+1. 971 is therefore the true limit of the method at B = 2^18.
- `adv_cf_trivial_cycle_L1` and `adv_cf_trivial_cycle_sandwich` check that the real cycle 1→2→1 satisfies the sandwich and defeats the first certificate, so the argument does not wrongly exclude it.
- `adv_cf_tampered_mantissa` checks that changing one certified mantissa makes the checker reject.
- `adv_cf_swapped_pair` checks that swapping the upper and lower fractions makes the checker reject.
- `nv_cf_best_upper_tight` and `nv_cf_window_665` are non-vacuity instances. Equality holds at (485,306).

## Where the bound stops (computed, `scripts/thresholds.py`, `scripts/thresholds.txt`)
The bound is a staircase in log₂B. B between about 2^67.56 and 2^71.88 all give 72,057,431,991 odd steps.
Reaching about 2^71.884 (about 4.36·10^21) would give 137,528,045,312. Stronger published bounds (Hercher 2023,
Simons–de Weger m-cycles) use more cycle structure than the minimum element, and this file does not attempt them.

## Files
- `lean/CollatzContFrac.lean`: the main file. It is an atlas module: `module`, `public import FormalAtlas.CollatzCycleBounds`, namespace `FormalAtlas`.
- `lean/CollatzContFracTests.lean`: adversarial and non-vacuity tests.
- `atlas-lean/`: a scratch copy of the atlas `lean/` directory with both files in `FormalAtlas/` and an import added to `FormalAtlas.lean`. `lake build` is green there (20 jobs). It is **not** a git checkout and must not be pushed from.
- `scripts/gen.py`: generates the certificate chains (run from this folder; it writes `certs.lean.txt` and `certs.json`, and the copies used are in `scripts/`). `scripts/cf.py` holds the continued fraction and Farey pairs, and `scripts/thresholds.py` holds the staircase.
- `AXIOMS_OUTPUT.txt`: `#print axioms` for the headline theorems.

## Port notes for the atlas git owner
1. Copy both `.lean` files into `lean/FormalAtlas/` and add `public import FormalAtlas.CollatzContFrac` to `lean/FormalAtlas.lean`. Tests can stay a separate module or move into `Adversarial.lean`/`NonVacuity.lean`.
2. The file uses core `grind` in four places (Nat polynomial identities in `cf_best_upper_approx` and `cf_bernoulli`). It is core Lean 4.35, not Mathlib, but if atlas policy bans `grind` those are easy hand rewrites.
3. It depends on public atlas names `collatz_cycle_ratio_sandwich`, `collatz_nontrivial_cycle_elements_gt_2pow18`, and `collatz_nontrivial_cycle_elements_gt_of_verified`. `cb_nat_transfer` is private, so it is inlined via `exact_mod_cast`.
4. Still to add: `Challenge.lean` `thm_` wrappers, `STATEMENT_FIDELITY.md` rows, `VerifyAxioms.lean` lines, a README theorem count, and a CHANGELOG entry.
