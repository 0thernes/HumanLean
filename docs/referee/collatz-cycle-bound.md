# Hostile reading of the Collatz cycle bound

Steelman: the bound is a finite-check story wearing a theorem's clothes. The 2^18 descent was not reimplemented here, `hver` may not mean what Barina's paper means, one kernel has already been wrong this year, and a lower bound on cycles says nothing about divergence. If any of those land, the honest move is to narrow or withdraw the affected half, not to add an adjective.

What was checked: `lake build` of the supplied Lean development on v4.35.0, without editing its proofs; a reprint of the headline axioms; a structural match of the two theorem types; a Python recomputation of the four Farey anchors; the trivial-cycle, tamper, swap, and base-5 tests; the toolchain pin against lean4#14576.

What was not checked: a second kernel; the compiler binary's hash; a full-text reading of Barina 2025 against `hver`; a second implementation of the 2^18 search; a fuzzer; a SAT proof; a proof that `hver` is satisfiable; a barrier theorem about the method.

Author response: the unconditional theorem stays kernel-checked on this pin, with the open classes left open in `claims/collatz-cycle-bound/taxonomy.json`. The conditional half stays conditional. The conjecture stays a conjecture. No sentence in the claim text was strengthened to answer this note.

Change log: `claims/collatz-cycle-bound/history.jsonl` record 1 is the statement. This note does not add a mathematical change.
