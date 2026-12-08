# Independent replay standard

A HumanLean claim is *independently replayed* when a separate repository, which
does not contain the proof, re-checks it with `leanprover/comparator` and the
Lean kernel. The layout copies Kim Morrison's
[`erdos-unit-distance-comparator`](https://github.com/kim-em/erdos-unit-distance-comparator)
(Apache-2.0, read at commit `ea90703b93418edea2cdc7a631b0b4287e47bac4`). No code
from that repository is copied here; the template in `templates/replay/` is
written for HumanLean and follows its structure.

## Why a separate repository

The proof repository can be wrong in ways its own CI will not see: a lemma
renamed under the headline, a statement drifted from the source, an axiom
slipped into a dependency. A thin wrapper fixes the claim at one immutable
proof commit and asks a reader to audit only one short file.

What the reader trusts: the Lean kernel, `Challenge.lean`, the comparator
binary and `lean4export`. What the reader does not have to trust: any proof
code in the substantive repository.

## Layout

| File | Role |
| --- | --- |
| `Challenge.lean` | The statement. Imports only Lean core (or Mathlib, when the claim needs it). Every compared theorem has `sorry` as its body and a docstring that says in words what it states. This is the only file a reader must audit. |
| `Solution.lean` | Restates each compared theorem with the same name and type and proves it by pointing at the substantive library, ideally by definitional equality (`:= Library.theorem`). |
| `comparator.json` | `challenge_module`, `solution_module`, `theorem_names`, `definition_names`, `permitted_axioms` (exactly `propext`, `Quot.sound`, `Classical.choice`). `enable_nanoda` may be set when nanoda is available. |
| `lakefile.toml` | Requires the substantive repository **by full 40-character commit**, never a branch. |
| `lake-manifest.json`, `lean-toolchain` | Committed. The toolchain matches the substantive repository's. |
| `verify.sh` | Fetches comparator and lean4export at the tag matching the toolchain, builds them, and runs `lake env comparator comparator.json`. Expected last line: `Your solution is okay!` |
| `formalization.yaml` | Mathlib Initiative v0.4 metadata with `repository.role: thin-wrapper` and `repository.substantive_formalization.revision` set to the pinned commit. |
| `README.md` | What to audit, how to run it, and what is and is not claimed. |

## Rules

1. Every `.lean` file starts with `module`, and no file exceeds 10,000 lines
   (the Challenge: 1,000 lines and 100 KiB). These are Palomar's mechanical rules.
2. The Challenge states hypotheses as hypotheses. A conditional result names
   them in the signature (`(hver : ...) → ...`). It never declares an `axiom`.
3. A wrapper is "replayed" only after `verify.sh` has printed
   `Your solution is okay!` at the pinned commits. Record the run in
   `claims/<id>/history.jsonl` with the wrapper commit, the substantive commit,
   the toolchain, and the comparator and lean4export revisions.
4. If comparator is unavailable (no `landrun`, unsupported OS), the replay is
   `pending`. HumanLean's structural comparator in `humanlean/comparator.py` is
   not a substitute and is never reported as a replay.
5. Changing the substantive commit means a new replay. Old replays stay in the
   history file.

## Status in this repository

`templates/replay/` is the template. No wrapper repository has been created
yet. The nearest candidate is `collatz-cycle-bound` (`vendor/collatz-contfrac`),
whose Challenge currently imports `FormalAtlas.Defs`; a wrapper needs a
core-only Challenge that defines `T`, `iter` and `oddCount` itself and a
Solution that bridges them by definitional equality.
