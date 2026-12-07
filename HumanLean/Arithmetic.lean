module

namespace HumanLean.Arithmetic

/-- For every natural number, adding it to itself is doubling it. -/
public theorem double_add (n : Nat) : n + n = 2 * n := by
  omega

/-- Finite corollary, checked by the kernel decision procedure. -/
public theorem two_plus_two : 2 + 2 = 4 := by
  decide +kernel

end HumanLean.Arithmetic
