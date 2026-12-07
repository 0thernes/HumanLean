module

public import HumanLean.Checked

/-!
Challenge: the statements HumanLean certifies.
Bodies are `sorry` on purpose. Palomar's comparator contract is that the
Challenge states and the Solution proves. `sorry` is forbidden everywhere else.
-/

namespace HumanLean.Challenge

public theorem double_add (n : Nat) : n + n = 2 * n := sorry

public theorem two_plus_two : 2 + 2 = 4 := sorry

public theorem pigeon : ∀ a b c : Fin 2, a = b ∨ a = c ∨ b = c := sorry

public theorem pigeon_fun (f : Fin 3 → Fin 2) : ∃ i j : Fin 3, i ≠ j ∧ f i = f j := sorry

public theorem at_bound (ok : Nat → Bool) (hver : HumanLean.Checked 8 ok) : ok 8 = true := sorry

end HumanLean.Challenge
