module

-- SPDX-License-Identifier: MIT
public import FormalAtlas.CollatzContFrac

/-!
# Adversarial and non-vacuity tests for `FormalAtlas.CollatzContFrac`
-/

namespace FormalAtlas.ContFracTests
open FormalAtlas

/-- Sharpness at `B = 2^18`: `(d, o) = (1539, 971)` satisfies BOTH sandwich inequalities with
    `L = 2^18 + 1`, so no argument using only the sandwich can exclude `o = 971`. -/
public theorem adv_cf_971_sharp_at_2pow18 :
    3 ^ 971 < 2 ^ 1539 ∧ 2 ^ 1539 * 262145 ^ 971 ≤ (3 * 262145 + 1) ^ 971 := by
  decide +kernel

/-- The trivial cycle `1 → 2 → 1` (`L = 1`) defeats the certificate for the first Farey pair
    `2/1 > log₂3 > 3/2`: the core inequality `(3L+1)^q < 2^p L^q` is false. -/
public theorem adv_cf_trivial_cycle_L1 : ¬ ((3 * 1 + 1) ^ 1 < 2 ^ 2 * 1 ^ 1) := by decide

/-- The trivial cycle really satisfies the sandwich with `L = 1`, `d = 2`, `o = 1`. -/
public theorem adv_cf_trivial_cycle_sandwich : 3 ^ 1 < 2 ^ 2 ∧ 2 ^ 2 * 1 ^ 1 ≤ (3 * 1 + 1) ^ 1 := by
  decide

/-- Tampering with one certified mantissa makes the checker reject. -/
public theorem adv_cf_tampered_mantissa :
    cfCycleCert 262145 485 306 1054 665 339934694701922439619874702371784251127 357 170148610984627500158205977416279639408 927
      c18_up c18_lo = false := by decide +kernel

/-- Swapping the roles of the upper and lower fractions breaks unimodularity / orientation. -/
public theorem adv_cf_swapped_pair :
    cfCycleCert 262145 1054 665 485 306 339934694701922439619874702371784251128 357 170148610984627500158205977416279639408 927
      c18_up c18_lo = false := by decide +kernel

/-- Non-vacuity: the best-approximation inequality is attained with equality at `(d,o)=(485,306)`. -/
public theorem nv_cf_best_upper_tight : 485 * 306 ≤ 485 * 306 :=
  cf_best_upper_approx 485 306 1054 665 485 306 (by decide)
    (by decide +kernel) (by decide +kernel) (by decide) (by decide +kernel)

/-- Non-vacuity: the window lemma is applicable at `o = 665` (`d = 1055`). -/
public theorem nv_cf_window_665 : 485 * 665 ≤ 1055 * 306 :=
  cf_best_upper_approx 485 306 1054 665 1055 665 (by decide)
    (by decide +kernel) (by decide +kernel) (by decide) (by decide +kernel)

end FormalAtlas.ContFracTests
