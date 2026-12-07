module

public import HumanLean.Arithmetic
public import HumanLean.Combinatorial
public import HumanLean.Checked

namespace HumanLean.NonVacuity

/-- No hypotheses to satisfy. A concrete witness that `double_add` says something. -/
public theorem nv_double : ∃ n : Nat, n + n = 2 * n :=
  ⟨2, HumanLean.Arithmetic.double_add 2⟩

public theorem nv_two_plus_two : 2 + 2 = 4 :=
  HumanLean.Arithmetic.two_plus_two

/-- The constant function is a real collision, so `pigeon_fun` is not vacuous. -/
public def constZero : Fin 3 → Fin 2 := fun _ => 0

public theorem nv_pigeon : ∃ i j : Fin 3, i ≠ j ∧ constZero i = constZero j :=
  HumanLean.Combinatorial.pigeon_fun constZero

/-- `Checked 8` is satisfiable: the checker that accepts everything. -/
public theorem nv_checked : ∃ ok : Nat → Bool, HumanLean.Checked 8 ok ∧ ok 8 = true :=
  ⟨fun _ => true, fun _ _ => rfl, rfl⟩

end HumanLean.NonVacuity
