# Statement fidelity: collatz-cycle-bound

This does not prove the Collatz conjecture. It does not prove that every positive integer reaches 1, and it does not rule out divergent trajectories.

Unconditional English: any nontrivial positive cycle has at least 971 odd steps and length at least 1539.

Unconditional formal: `collatz_nontrivial_cycle_odd_steps_ge_971_cf` with hypotheses `1 ≤ d`, `0 < x`, `iter T d x = x`, `x ≠ 1`, `x ≠ 2`, and conclusion `971 ≤ oddCount T d x ∧ 1539 ≤ d`. There is no `hver` on this theorem. The 2^18 element lower bound is a proved lemma, `collatz_nontrivial_cycle_elements_gt_2pow18`, not an extra hypothesis.

Conditional English: if `hver` holds, every integer from 1 through 2^71 reaches 1, then any nontrivial positive cycle has at least 72057431991 odd steps and length at least 114208327604.

Conditional formal: the same cycle hypotheses plus

`hver : ∀ n : Int, 1 ≤ n → n ≤ 2 ^ 71 → ∃ k : Nat, iter T k n = 1`.

`hver` is not proved. Crossref's abstract of DOI `10.1007/s11227-025-07337-0` (Barina, 2025) says the verification limit is `2^71`. The paper's exact checked set was not read out of the full text, so the identification of that sentence with `hver` stays open. Eliahou, Discrete Mathematics 118 (1993), DOI `10.1016/0012-365X(93)90052-U`, is the literature for the cycle method. No theorem number was extracted from that PDF, and none is cited.

The numbers 971, 1539, 72057431991, and 114208327604 are the Lean conclusions and the Python replay. They are not attributed to a numbered theorem in either paper.
