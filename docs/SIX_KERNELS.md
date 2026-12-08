# Six checks, and a seventh kernel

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

## 7. Overfull (optional, independent kernel in TeX)

Kim Morrison's [Overfull](https://github.com/kim-em/overfull) is a Lean kernel
checker written in plain TeX, roughly lean4lean re-expressed as TeX macros. It
shares no code with the C++ kernel, `leanchecker` or nanoda. `python3 -m humanlean kernel-overfull`
(`humanlean/overfull.py`) clones it at `b275736e035f6128f2237b22aab21e411f55be97`
into a cache (the repository publishes no licence, so nothing is copied here),
exports each target with the toolchain's `leanexport` (lean4export format 3.1.0),
runs `check.py`, and writes `provenance/overfull.json`. It is skipped, not
failed, when `tex` is not on PATH.

Which exported declarations it checks. `leanexport PalomarSolution -- <decl>`
emits the declaration and its entire dependency closure, and Overfull
re-typechecks all of it. Measured on the box on 2026-12-08 (UTC+8):

| Declaration | Export lines | Result | Time |
| --- | --- | --- | --- |
| `HumanLean.Challenge.at_bound` | 368 | ACCEPT | 18 s |
| `HumanLean.Challenge.two_plus_two` | 2,248 | ACCEPT | 180 s |
| `HumanLean.Challenge.pigeon` | 8,004 | ACCEPT (`--extended`) | 898 s |
| `HumanLean.Challenge.pigeon_fun` | 11,403 | extended target (`--extended`) | see `provenance/overfull.json` |
| `HumanLean.Challenge.double_add` | 73,466 | not a target: no verdict in 900 s | |
| Collatz atlas headlines | | not a target: closures far beyond what TeX finishes | |

Control: the `at_bound` export with its theorem's value pointed at the previous
expression is REJECTed (`REJECT open-value`). The gate requires every target
ACCEPTed and the control REJECTed.

Limits. Overfull, like any kernel, admits declared axioms; the axiom whitelist
(check 3) is still required. Upstream reports 165/198 Lean Kernel Arena tests
passed within 60 s. A pass here is evidence from an independent implementation
for the listed declarations only.
