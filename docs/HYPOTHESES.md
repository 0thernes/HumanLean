# Hypothesis audit

Reverse mathematics would calibrate each hypothesis to a subsystem. This table does not. It only says whether the hypothesis is named, whether dropping it is possible, and whether a Lean term shows it is needed.

| Claim | Hypothesis | In the type | Needed | Evidence |
| --- | --- | --- | --- | --- |
| arith-double | none | — | — | Closed theorem. |
| comb-pigeon | none | — | — | Closed theorem. |
| cond-checked | `hver : Checked 8 ok` | yes | yes | `HumanLean.Adversarial.adv_drop_hver` is `¬ ∀ ok, ok 8 = true`. `nv_checked` shows `hver` is satisfiable. |
| collatz-cycle-bound, unconditional | none named `hver` | no | — | `collatz_nontrivial_cycle_odd_steps_ge_971_cf` has cycle hypotheses only: `d ≥ 1`, `x > 0`, `x` is a cycle point, `x ≠ 1`, `x ≠ 2`. |
| collatz-cycle-bound, those cycle hypotheses | `hd`, `hx`, `hcyc`, `h1`, `h2` | yes | not each discharged | They are the statement of "nontrivial positive cycle". Dropping positivity would include the negative cycles. That full mutation is not a separate Lean file in HumanLean; the type states positivity. |
| collatz-cycle-bound, conditional | `hver` up to `2^71` | yes | not proved redundant | The conditional theorem does not typecheck as the unconditional one. No Lean term shows the 2^71 bound is false without `hver`, so redundancy is not proved and the hypothesis is not dropped. Satisfiability of `hver` is open. |
