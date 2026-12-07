module

public import HumanLean.Arithmetic
public import HumanLean.Combinatorial
public import HumanLean.Conditional

/-!
Solution: the same statements as `PalomarChallenge.lean`, with proofs.
-/

namespace HumanLean.Challenge

public theorem double_add (n : Nat) : n + n = 2 * n :=
  HumanLean.Arithmetic.double_add n

public theorem two_plus_two : 2 + 2 = 4 :=
  HumanLean.Arithmetic.two_plus_two

public theorem pigeon : ∀ a b c : Fin 2, a = b ∨ a = c ∨ b = c :=
  HumanLean.Combinatorial.pigeon

public theorem pigeon_fun (f : Fin 3 → Fin 2) : ∃ i j : Fin 3, i ≠ j ∧ f i = f j :=
  HumanLean.Combinatorial.pigeon_fun f

public theorem at_bound (ok : Nat → Bool) (hver : HumanLean.Checked 8 ok) : ok 8 = true :=
  HumanLean.Conditional.at_bound ok hver

end HumanLean.Challenge
