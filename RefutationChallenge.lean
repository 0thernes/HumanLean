module

public import HumanLean.Checked

/-!
Refutation bounties for the three small claims.

Each statement is the negation of a certified claim. A kernel-checked proof
with the permitted axioms is a disproof and should be submitted as a Solution
against `refutation-comparator.json`. HumanLean has not proved any of them.
-/

namespace HumanLean.Refutation

public theorem not_double_add : ∃ n : Nat, n + n ≠ 2 * n := sorry

public theorem not_pigeon : ∃ a b c : Fin 2, a ≠ b ∧ a ≠ c ∧ b ≠ c := sorry

public theorem not_at_bound :
    ∃ ok : Nat → Bool, HumanLean.Checked 8 ok ∧ ok 8 = false := sorry

end HumanLean.Refutation
