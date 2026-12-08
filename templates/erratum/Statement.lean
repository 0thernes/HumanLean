module

/-!
# Erratum statement

Definitions and claims only, after `SawinProp3/Statement.lean`. Quote the
target's definitions verbatim and record the target commit:

  target: <owner/repo>@<40-hex commit>, <path>

Each claim of the erratum is a `def ... : Prop`. Proofs go in
`Counterexample.lean`.
-/

namespace Erratum

/-- The target's statement, quoted. (Example placeholder.) -/
@[expose] public def TargetClaim : Prop := ∀ n : Nat, n * 0 = n

/-- The erratum: the target's statement fails at `n = 1`. -/
@[expose] public def ErratumClaim : Prop := ¬ TargetClaim

end Erratum
