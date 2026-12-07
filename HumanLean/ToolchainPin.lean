module

namespace HumanLean.ToolchainPin

/-- Lexicographic `≤` on `(major, minor, patch)`. -/
public def versionLE (a b : Nat × Nat × Nat) : Bool :=
  if a.1 != b.1 then a.1 < b.1
  else if a.2.1 != b.2.1 then a.2.1 < b.2.1
  else a.2.2 ≤ b.2.2

/-- Stable Lean v4.35.0 is at least the v4.32.2 release that shipped the fix for lean4#14576.
This compares version tuples only. It does not inspect nightlies: a nightly can carry a
higher version number and still predate the fix. That case is refused by the Python pin check. -/
public theorem pin_after_14576 : versionLE (4, 32, 2) (4, 35, 0) = true := by
  decide +kernel

public theorem refuse_4_32_1 : versionLE (4, 32, 2) (4, 32, 1) = false := by
  decide +kernel

public theorem refuse_4_32_0 : versionLE (4, 32, 2) (4, 32, 0) = false := by
  decide +kernel

public theorem refuse_4_31_0 : versionLE (4, 32, 2) (4, 31, 0) = false := by
  decide +kernel

end HumanLean.ToolchainPin
