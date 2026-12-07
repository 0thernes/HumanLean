# Six checks

These are the six checks the certificate records. Names match `humanlean/kernels.py`.

| # | Check | This revision |
| --- | --- | --- |
| 1 | `lake build` | Real. Root project, vendored atlas (`FormalAtlas`, `Solution`, `NonVacuity`, `Adversarial`, `FormalAtlas.CollatzContFracTests`), and `bounty/`. Lean v4.35.0, commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc` as reported by `lean --version`. |
| 2 | Independent kernel | `lake env leanchecker` on `PalomarSolution` and `FormalAtlas.CollatzContFrac`, toolchain Lean v4.35.0 commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`. The binary is the one in that toolchain. Exit 0 is an olean replay. The same command also exits 0 on `PalomarChallenge`, which contains `sorry`, so the banned-token scan is still required. `nanoda_bin` is in the toolchain and was not given an export. `lean4lean` did not replay the module. Versions and hashes are in `provenance/kernel-replay.json` after `python3 -m humanlean kernel-replay`. |
| 3 | Axiom audit | Real. `VerifyAxioms.lean` locks `#print axioms` with `#guard_msgs`. Collatz headlines were re-printed into `claims/collatz-cycle-bound/logs/axioms.txt`. Permitted: `propext`, `Classical.choice`, `Quot.sound`. |
| 4 | Comparator | Real as a structural comparison of theorem types, implemented in `humanlean/comparator.py`. The `leanprover/comparator` binary is not installed. Pending as that binary. |
| 5 | Non-vacuity | Real. Named witness theorems are present and are not `sorry`, and they are in the lake build. `hver` itself is not witnessed. That gap is the taxonomy class `vacuous_truth`, which stays open. |
| 6 | Adversarial | Real. Tampered mantissa, swapped Farey pair, trivial cycle, base 5, dropped `hver`, and `2 + 2 ≠ 5` are theorems in the build. |

`sorry` is allowed only in files whose names end with `Challenge.lean`. `native_decide`, `implemented_by`, and `extern` are rejected by `python3 -m humanlean check-banned`.
