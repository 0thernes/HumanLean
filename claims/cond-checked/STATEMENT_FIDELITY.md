# Statement fidelity: cond-checked

English: conditional on `hver`, the checker accepts 8. This does not say that every checker accepts 8.

Formal: `at_bound (ok : Nat → Bool) (hver : HumanLean.Checked 8 ok) : ok 8 = true`.

`Checked 8 ok` means `∀ n, n ≤ 8 → ok n = true`. Non-vacuity: the always-true checker satisfies it. Necessity: the always-false checker makes the bare conclusion false, so `hver` is not redundant.
