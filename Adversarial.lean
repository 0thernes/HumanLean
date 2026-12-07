module

namespace HumanLean.Adversarial

public theorem not_two_plus_two_eq_five : 2 + 2 ≠ 5 := by
  decide +kernel

/-- Doubling is not tripling. The perturbed universal claim is false. -/
public theorem not_double_eq_triple : ¬ ∀ n : Nat, n + n = 3 * n := by
  intro h
  have : 1 + 1 = 3 * 1 := h 1
  omega

/-- Replacing the pigeon disjunction by a conjunction makes a false statement. -/
public theorem not_pigeon_conjunction : ¬ ∀ a b c : Fin 2, a = b ∧ a = c ∧ b = c := by
  decide +kernel

/-- Two values in a three-element type need not collide. Swapped bounds fail. -/
public theorem not_swapped_pigeon : ¬ ∀ a b : Fin 2, a = b := by
  decide +kernel

/-- Dropping `hver`, the conclusion is not true of every checker. The hypothesis is used. -/
public theorem adv_drop_hver : ¬ ∀ ok : Nat → Bool, ok 8 = true := by
  intro h
  have hf : false = true := h (fun _ => false)
  cases hf

/-- A tampered arithmetic certificate is rejected by evaluation. -/
public theorem tampered_sum_rejected : (2 + 2 == 5) = false := by
  decide +kernel

/-- The shape `a^306 < 2^485` holds for `a = 3` in the Collatz certificate and fails for `a = 5`.
This is a finite check that the numeric obstruction is not blind to the multiplier. -/
public theorem cert_shape_fails_for_five : ¬ (5 ^ 306 < 2 ^ 485) := by
  decide +kernel

/-- The verification cutoff used as `L = 2^18 + 1` is exactly `262145`, not `2^18`. -/
public theorem successor_2pow18 : 2 ^ 18 + 1 = 262145 := by
  decide +kernel

end HumanLean.Adversarial
