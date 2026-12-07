module

public import HumanLean.Checked

namespace HumanLean.Conditional

/-- If the named hypothesis `hver` says `ok` accepts every `n ≤ 8`, then `ok` accepts `8`.
`hver` is not discharged. -/
public theorem at_bound (ok : Nat → Bool) (hver : HumanLean.Checked 8 ok) : ok 8 = true :=
  hver 8 (Nat.le_refl _)

end HumanLean.Conditional
