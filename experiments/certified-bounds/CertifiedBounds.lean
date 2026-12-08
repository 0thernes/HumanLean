module

public import LPTactic
public meta import LPBackendPure

/-!
# Certified linear bounds (experimental)

The `lp` tactic from the Lean FRO's verified linear-programming packages
(`leanprover/lp-tactic`, `leanprover/lp-backend-pure`; Kim Morrison's post
"Verified linear programming", 2026-06-14). An untrusted simplex finds a dual
certificate; a pure-Lean checker validates it and the kernel checks the proof.
No Mathlib.

These two theorems are examples, not HumanLean claims.
-/

/-- The textbook LP: maximise `3 x₀ + 5 x₁` subject to the constraints; the optimum is 36. -/
public theorem textbook_bound (x₀ x₁ : Rat) (_ : x₀ ≤ 4) (_ : 2 * x₁ ≤ 12)
    (_ : 3 * x₀ + 2 * x₁ ≤ 18) (_ : 0 ≤ x₀) (_ : 0 ≤ x₁) :
    3 * x₀ + 5 * x₁ ≤ 36 := by lp

/-- Argument-graph shape: a conclusion `x ≤ 3` that holds for every value of a
constant `c` in `[0, 1]`, given `x ≤ 2 c + 1`. The constant is a variable of the
LP, so the bound is certified uniformly over the whole range, not at sample points. -/
public theorem bound_uniform_in_constant (c x : Rat) (_ : 0 ≤ c) (_ : c ≤ 1)
    (_ : x ≤ 2 * c + 1) : x ≤ 3 := by lp

/-- info: 'textbook_bound' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms textbook_bound

/-- info: 'bound_uniform_in_constant' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms bound_uniform_in_constant
