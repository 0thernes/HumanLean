module

public import Statement

/-!
# Erratum proof

Proves the claims in `Statement.lean`. `kind` in `entry.json` may be
`counterexample` or `disproof` only once this file builds and the axiom check
below passes.
-/

namespace Erratum

public theorem erratum : ErratumClaim := fun h => absurd (h 1) (by decide)

/-- info: 'Erratum.erratum' does not depend on any axioms -/
#guard_msgs in
#print axioms erratum

end Erratum
