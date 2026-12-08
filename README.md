# HumanLean

HumanLean certifies a claim only when three things are attached to it: a Lean 4 check, a source record, and a way the claim could be false. Version 0.1.0 is the machinery plus four claims. It is not a proof of the Collatz conjecture.

The author of record is Alexander Stephen Donahue, ORCID [`0009-0006-8168-9648`](https://orcid.org/0009-0006-8168-9648).

## Claims

| Id | What is said | Label |
| --- | --- | --- |
| `arith-double` | For every natural `n`, `n + n = 2 * n`. | proved, on this kernel |
| `comb-pigeon` | Any map `Fin 3 → Fin 2` collides. The decided core is three values in `Fin 2`. | proved, on this kernel |
| `cond-checked` | If `hver` says a checker accepts every `n ≤ 8`, then it accepts 8. | conditional on `hver` |
| `collatz-cycle-bound` | A nontrivial positive cycle has at least 971 odd steps and length at least 1539. If `hver` (every integer from 1 to `2^71` reaches 1) holds, the figures are 72057431991 and 114208327604. | the first is proved on this kernel; the second is conditional; the conjecture is not a claim |

The Collatz proofs are the supplied development in `vendor/collatz-contfrac`. They were not edited. `lake build` there, and `lake build` at the root, were run on Lean 4.35.0.

## Six checks

`docs/SIX_KERNELS.md` names them. `lake build`, the axiom whitelist, the structural comparator, non-vacuity, and the adversarial theorems ran. An independent kernel (`lean4checker`, `nanoda`, Lean4Lean) did not: those binaries are not installed. The comparator here compares theorem types in Python. It is not the `leanprover/comparator` binary.

A seventh, optional kernel is Kim Morrison's Overfull, a Lean kernel checker written in plain TeX. `python3 -m humanlean kernel-overfull` runs it on the declarations listed in `docs/SIX_KERNELS.md` when `tex` is installed and skips otherwise. `tools/check.sh` runs every gate in one go.

## Disprove this

The negations are Lean challenges with `sorry` bodies. A kernel-checked proof of one of them, using only `propext`, `Classical.choice`, and `Quot.sound`, is a disproof.

- `RefutationChallenge.lean` and `refutation-comparator.json` for the three small claims. `lake build` typechecks the statements.
- `bounty/CollatzRefutationChallenge.lean` and `bounty/comparator.json` for a positive nontrivial cycle shorter than 971, and for one shorter than the conditional bound. `cd bounty && lake build` typechecks them against the atlas.

No solution is shipped. Proving either Collatz bounty would be a finite cycle. It would still not, by itself, be a proof about divergent trajectories.

## Certify a new claim

1. Write the English sentence and the Lean type in `claims/<id>/STATEMENT_FIDELITY.md`. Name every hypothesis.
2. Put the type, with `sorry`, in a file named `*Challenge.lean`. Put the proof in a different file. `sorry` anywhere else fails `python3 -m humanlean check-banned`.
3. Add the theorem name to `comparator.json`. The type text in the challenge and the solution has to match.
4. Add a non-vacuity witness or leave the class open on purpose. Add an adversarial theorem that kills the nearby false statement.
5. Add a falsifier in `humanlean/falsify.py`.
6. Give the claim a row in `humanlean/taxonomy_data.py` for every id in `attacks/taxonomy.json`, then run `python3 -m humanlean taxonomy`.
7. Append one line to `claims/<id>/history.jsonl`. Do not edit older lines.
8. `lake build` and `python3 -m humanlean verify`.

## Attack taxonomy

`docs/source/ALEX_DISPROOF_LEXICON.txt` is Alex's original file, byte for byte. Its SHA-256 is the taxonomy's authenticated source and is the manifest line for that path. `docs/ATTACK_TAXONOMY.md` has one entry for each term in it, plus the checker-trust attacks this system has to face. Statuses live in `claims/<id>/taxonomy.json`: `survived`, `not_applicable` with a reason, or `open`. None of the four claims is unrefuted. Consistency of the axioms, a second kernel, fuzzing, the compiler binary, and timestamps are open on all of them. The Collatz claim is also open on `hver`, the 2^18 search not being reimplemented, and the absence of a barrier theorem.

The lexicon says `2^5 + 1 = 33` disproves Fermat's claim about `2^(2^n) + 1`. That is wrong. The note is `docs/source/ALEX_DISPROOF_LEXICON_ERRATUM.md`. His file was not changed. `python3 -m humanlean fermat-note` checks `33 = 3 × 11` and `2^32 + 1 = 641 × 6700417`.

## Other records

- `STANDARD.md` is the acceptance bar.
- `docs/HYPOTHESES.md` is the hypothesis table. It is not a reverse-mathematics calibration.
- `docs/BARRIERS.md` says which famous barriers do not apply, and which limitation does.
- `docs/referee/` is a hostile reading and the response. The response does not strengthen the claims.
- `docs/JOURNAL_POLICY.md` is the correction policy, the CRediT line, and the AI disclosure.
- `docs/blueprint.tex` is a LaTeX dump of the argument graph. It is not leanblueprint.
- `Dockerfile` and `scripts/rebuild.sh` rebuild the three Lean projects. Nix, a confirmed Software Heritage id, and a minted DOI are not in this revision. `provenance/swhid.json` is pending. `.zenodo.json` is ready and unused.
- `docs/ROADMAP_ISSUES.md` is the list that should be GitHub issues. This environment could not open them.

## Kim Morrison's Lean tools in HumanLean

HumanLean builds on tools and write-ups by Kim Morrison (Lean FRO; Mathlib maintainer; founder of the Palomar Registry and Tau Ceti). Each is pinned by commit or used as a model; none is vendored. Credits are also in `CITATION.cff`.

| Upstream | Licence | Used for | Where |
| --- | --- | --- | --- |
| [overfull](https://github.com/kim-em/overfull) `b275736e` | none published; fetched at check time, not redistributed | seventh independent kernel | `humanlean/overfull.py`, `docs/SIX_KERNELS.md` |
| [erdos-unit-distance-comparator](https://github.com/kim-em/erdos-unit-distance-comparator) `ea90703b` | Apache-2.0 | independent-replay standard | `docs/REPLAY_STANDARD.md`, `templates/replay/` |
| [sheaf-of-rings](https://github.com/kim-em/sheaf-of-rings) `7eb40322`, [sawin-prop3](https://github.com/kim-em/sawin-prop3) `56bc26e1` | Apache-2.0 | errata and challenge-ledger format | `docs/ERRATA_FORMAT.md`, `templates/erratum/` |
| [lean-crypto-hash](https://github.com/kim-em/lean-crypto-hash) `4fa361c6` | Apache-2.0 | manifest SHA-256 computed in Lean | `tools/leanhash/` |
| [Arcturus](https://github.com/kim-em/Arcturus) `5f0dbe9b`, [ArcturusRoadmap](https://github.com/kim-em/ArcturusRoadmap) `53c190be` | Apache-2.0 | human-owned roadmap pattern (docs only) | `docs/ROADMAP_PATTERN.md` |
| [leanprover/lp-tactic](https://github.com/leanprover/lp-tactic) `86634295`, [lp-backend-pure](https://github.com/leanprover/lp-backend-pure) `f63491f0` (from her "Verified linear programming" work; hex-dev and sos need Mathlib) | Apache-2.0 | experimental certified bounds | `experiments/certified-bounds/`, `docs/CERTIFIED_BOUNDS.md` |
| [lean-minimizer](https://github.com/kim-em/lean-minimizer) `93bad500` | none published; fetched at run time | minimizing failing cases | `tools/minimize.sh` |
| [bubble](https://github.com/kim-em/bubble) `f3ca00c2` | Apache-2.0 | reproducible containers | `docs/REPRODUCIBLE_ENV.md` |
| [Palomar Registry](https://palomar-registry.org) | registry data CC0 | registration metadata (not submitted) | `formalization.yaml`, `docs/PALOMAR_SUBMISSION.md` |

## Commands

`tools/check.sh` runs the whole gate: builds, banned tokens, tests, kernel replay, the Lean manifest check, and Overfull when TeX is present.

`python3 -m humanlean lts-precheck <file.lean> <problem-id> [--lts-repo PATH] [--json]` is the pre-PR gate for Left to Solve submissions. It is documented in `docs/LTS_PRECHECK.md`. A PASS is not a claim the problem is proved.

Text in `docs/` is CC BY 4.0. Code is Apache-2.0. `NOTICE` carries the legal name, ORCID, title, and the pending DOI.

`python3 -m humanlean release <claim>` builds the release bundle, the PDF, stamps it can get without an account, and the read-only index checks. It does not submit a paper, send mail, or mint a DOI. `docs/PUBLISHING_PIPELINE.md` is the status of every layer in the publishing note.

```sh
python3 -m humanlean release collatz-cycle-bound
lake build
( cd bounty && lake build )
( cd vendor/collatz-contfrac/atlas-lean && lake build )
python3 -m humanlean verify
python3 -m humanlean falsify
python3 -m humanlean replay
python3 -m humanlean watch
python3 -m humanlean blast source:barina-2025
```

`watch` needs the network and no API key. It exits 1 when Crossref grows a retraction-style relation, an arXiv id we track changes version, or Lean publishes a release newer than `watch/baseline.json`. Exit 2 means a fetch failed. A fetch failure is not a clean watch.

`blast source:barina-2025` flags the conditional cycle claim and not the 971 claim. `blast lemma:elements-gt-2pow18` flags the 971 claim and not the conditional one.
