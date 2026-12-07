module

namespace HumanLean

/-- An external checker `ok` has accepted every natural number up to `B`.
This is a named hypothesis shape. HumanLean does not discharge it. -/
public abbrev Checked (B : Nat) (ok : Nat → Bool) : Prop :=
  ∀ n, n ≤ B → ok n = true

end HumanLean
