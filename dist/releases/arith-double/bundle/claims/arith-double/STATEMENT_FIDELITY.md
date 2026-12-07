# Statement fidelity: arith-double

English: for every natural number n, n + n = 2 * n. In particular, 2 + 2 = 4.

Formal: `HumanLean.Challenge.double_add (n : Nat) : n + n = 2 * n`, and `two_plus_two : 2 + 2 = 4`.

No hypotheses. The finite corollary is proved by `decide +kernel`, not assumed. This is not a conjecture and it cites no external theorem.
