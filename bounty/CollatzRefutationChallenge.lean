module

public import FormalAtlas.CollatzContFrac

/-!
Refutation bounties for the Collatz cycle bounds.

A kernel-checked proof of either theorem, with no axioms beyond
`propext`, `Classical.choice`, and `Quot.sound`, is a disproof of the
corresponding lower bound. HumanLean does not have such a proof.
`sorry` is the open challenge, not a result.

Neither bounty asks anyone to prove the Collatz conjecture, and a proof of
either bounty would not by itself prove the conjecture false in the sense of
divergence: it would be a finite cycle.
-/

namespace HumanLean.CollatzBounty

public theorem short_positive_cycle :
    ∃ d : Nat, ∃ x : Int,
      1 ≤ d ∧ 0 < x ∧ x ≠ 1 ∧ x ≠ 2 ∧
      FormalAtlas.iter FormalAtlas.T d x = x ∧
      (FormalAtlas.oddCount FormalAtlas.T d x < 971 ∨ d < 1539) := sorry

public theorem shorter_than_barina_bound :
    ∃ d : Nat, ∃ x : Int,
      1 ≤ d ∧ 0 < x ∧ x ≠ 1 ∧ x ≠ 2 ∧
      FormalAtlas.iter FormalAtlas.T d x = x ∧
      (FormalAtlas.oddCount FormalAtlas.T d x < 72057431991 ∨ d < 114208327604) := sorry

end HumanLean.CollatzBounty
