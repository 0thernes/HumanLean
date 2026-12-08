# Changelog

Dates are America/Los_Angeles.

## 2026-12-07 (LTS pre-PR checker)

`python3 -m humanlean lts-precheck <file.lean> <problem-id> [--lts-repo PATH] [--json]` is the gate to run before an LTS pull request. It checks statement fidelity against LTS main (unified diff on mismatch; vacuous hypotheses fail), banned tokens with comments and strings ignored, `#print axioms` of the solution theorem (only `propext`, `Classical.choice`, `Quot.sound`), LTS `tools/check.sh` when a clone and formal-conjectures `9097e2f9` are available (otherwise it says the check was not run), and open PRs or Review issues that mention the problem id. Documentation: `docs/LTS_PRECHECK.md`. Tests: `tests/test_lts_precheck.py`.

## 2026-12-07 (Kim Morrison's Lean tools, HUM-6)

Adopted tools and write-ups by Kim Morrison (github.com/kim-em) and the Lean FRO. Each upstream's licence was read first; nothing is vendored. Licensed repositories are pinned by commit; overfull and lean-minimizer publish no licence, so they are fetched into a local cache at run time and never redistributed. Credits are in `CITATION.cff` (`references:`), `README.md`, and `NOTICE`.

- Seventh kernel: Overfull (Lean kernel in plain TeX) at `b275736e`. `python3 -m humanlean kernel-overfull` exports declarations with the toolchain's `leanexport` and requires ACCEPT on `HumanLean.Challenge.at_bound` (368 export lines, 18 s) and `two_plus_two` (2,248 lines, 180 s), and REJECT on a tampered control. Skipped when `tex` is absent. The extended target `pigeon` (8,004 lines) is ACCEPT in 898 s. `double_add` (73,466 lines) gave no verdict in 900 s and is not a target. `docs/SIX_KERNELS.md` section 7.
- Independent replay standard after `erdos-unit-distance-comparator`: `docs/REPLAY_STANDARD.md`, `templates/replay/` (builds).
- Errata format after `sheaf-of-rings` and `sawin-prop3`: `docs/ERRATA_FORMAT.md`, `templates/erratum/` (builds; axioms locked by `#guard_msgs`). "Disproof" only when the negation is kernel-checked.
- Manifest SHA-256 in Lean with `lean-crypto-hash` at `4fa361c6`: `tools/leanhash/`. On the updated main, Python and Lean agree on all 451 manifest lines. Computed by compiled Lean, not a kernel proof. Pins v4.33.1, because the dependency fails on v4.35.0 under its own `warningAsError`.
- `docs/ROADMAP_PATTERN.md` from Arcturus and ArcturusRoadmap (docs only).
- `experiments/certified-bounds/`: the verified `lp` tactic (`leanprover/lp-tactic` `86634295` with `lp-backend-pure` `f63491f0`) builds on v4.35.0 without Mathlib; two example bounds, axioms `propext`, `Classical.choice`, `Quot.sound`. hex-dev and `leanprover/sos` need Mathlib and are not adopted; `docs/CERTIFIED_BOUNDS.md`.
- `tools/minimize.sh` (lean-minimizer `93bad500`, built on v4.35.0) and `docs/REPRODUCIBLE_ENV.md` (bubble `f3ca00c2`, Dockerfile fallback).
- Palomar Registry: `formalization.yaml` (v0.4 schema, 0 errors), `registry/palomar/palomar-preflight.yml` (inactive), `docs/PALOMAR_SUBMISSION.md`. Not submitted. Blockers: the compared claims are demonstrations, the Challenge imports `HumanLean.Checked`, and four `.lean` files lack `module`.
- `tools/check.sh`: one local gate for all of the above. Run on 2026-12-08 (UTC+8): exit 0, with Overfull skipped by `HUMANLEAN_SKIP_OVERFULL` to keep memory low; the Overfull verdicts above were recorded earlier the same day. `.github/workflows/integrations.yml`: CI for the Lean manifest check, Overfull, and the lp experiment (non-blocking).

## 2026-12-07 (faddat review_ready status)

Added status columns to `audits/lts/2026-12-07/faddat/review_ready.csv`, and a `review_ready_status` field in `review_ready.json`. The statuses come from a live per-id GitHub search for open "Review: <id>" issues and PRs:
- 95 duplicate-existing-issue (with issue numbers).
- 3 filed (#225650, #225677, #225685).
- 3 rejected-not-a-flaw.
- 1 unverifiable.

The `report.md` note records the status table, the arxiv-1908.10910 re-check against the paper, and a Lessons item: dedupe against existing Review issues.

## 2026-12-07 (LTS second pass)

Second-pass audit of Left to Solve at `a88cb2ed`: `audits/lts/2026-12-08/second_pass.md`. Ledger 49,791 rows / 1,395,704 points; unreviewed share 54.57% (+0.04 pp since the first pass, +5.67 pp since the Formal Errata Sentinel snapshot); no new confirmations. Top-25: 684 of 1,155 rows checked (corrected 670 survive, 14 inconclusive, 0 fail; 471 jleguina rows unrun because of box load). 533 statements match a vacuity template, 336 with merged proofs (16,703 points), none kernel-confirmed in this pass. Eleven infra findings are pinned by file and line and mapped to the paper's three surfaces. Of 118 review candidates, 114 already had a "Review:" issue on LTS; 4 are new (184 points). Nothing was posted.

## 2026-12-07 (faddat review_ready and deep dive)

Re-read the faddat candidates at LTS `40fbd6ad`. `audits/lts/2026-12-07/faddat/review_ready.csv` and `review_ready.json` hold 102 filing-ready errata (4,651 points; high 86/3,909, medium 16/742), each carrying one of the five labels, with `open_review.json` entry form and pinned evidence. `deep_dive.md` and `deep_dive.csv` cover the template clusters, the points exposure under `lib/outcome.ts`, a read-only pass over `neon-lean` `ae258388`, and linked papers (none). Four earlier critiques were withdrawn as false positives. Nothing was posted.

## 2026-12-07 (LTS submissions)

Twenty review branches are on `0thernes/open-math-agents`, each adding one `content/open_review.json` entry on top of LTS main `50a77f85`. Pull requests were not opened: `createPullRequest` returns 403 for the tokens in this environment. The AME(10, 6) step `OpenQuantumProblem35.ame_10_6_open.R1.H2` was not submitted. Open pull requests #224760 and #207154 already add that file, and `tools/check.sh` was not run. The ledger is `submissions/lts/2026-12-07/LEDGER.csv`.

## 2026-12-07 (top 25)

Typechecked 359 of the 1,155 LTS-confirmed rows in `audits/lts/targets/top25_clean_solvers_2026-12-07.csv`: every non-OEIS or non-routine row, then a per-claimant sample to 20 with seed `20261207`. Results are `audits/lts/2026-12-07/top25_results.csv` and `top25_scorecard.md`. A row survives only when `tools/check.sh` accepted it. That is not a claim the problem is proved.

## 2026-12-07 (faddat kernel)

The check that was frozen at 98 files in `typecheck.jsonl` was run to the end of its queue. `tools/check.sh` on Lean v4.33.1 accepted 737 of 739 files, with axioms `propext`, `Classical.choice`, and `Quot.sound`. One run was killed (exit 137) and one faulted. The per-file table and writeup are `audits/lts/2026-12-07/faddat/findings.csv` and `report.md`. Six files survive every check that was applied (274 points). 324 fail (2,606 points). The rest are inconclusive. A seeded comparison of 60 Erdős files to Wayback snapshots of erdosproblems.com found none faithful. Of 40 MathOverflow files, 6 were faithful, and the kernel then accepted those six. `lake env leanchecker` exited 0 on `OMAStatements.S_mo_218929`, whose `theorem main` is `sorry` (issue #3). `nanoda` and `lean4lean` are not in the v4.33.1 toolchain.

## 2026-12-07 (faddat forensics)

Public-record pass in `audits/lts/2026-12-07/faddat/forensics.md`. The 6 December spike is 2,311 merges, 306 of them in the 15:00 UTC hour, and 2,115 successive gaps that day are 0 seconds. 113,159 of the 114,620 points are pending claims. Duplicate copies are 131 points and `by decide` headlines are 435. Sampled pull requests were merged by `github-actions[bot]` with an empty review list. `erdosproblems.com` was not fetched again.

## 2026-12-07 (faddat)

Audit of `audits/lts/targets/faddat_2026-12-07.csv` (3,425 rows, commit `6de18bc`) and of the public GitHub account `faddat`. The writeup is `audits/lts/2026-12-07/faddat/`. Comment-stripped scan of the 3,424 located Lean files: no `sorry`, `admit`, `native_decide`, `ofReduceBool`, or custom `axiom`. `tools/check.sh` accepted two reduction steps, both with axioms `propext`, `Classical.choice`, and `Quot.sound`. `erdosproblems.com` returned Cloudflare 403 from this environment. `faddat/neon-lean` at `ae258388` built on Lean 4.36.0; its 81 `#print axioms` lines stay inside those three axioms. `nanoda_bin` 0.4.17 exited 0 on an export of `NeonLean.Encoding`. Recorded as GitHub issue 11.

## 2026-12-07 (audit v2)

`humanlean claim-map` builds `audits/lts/<date>/claim_map.csv` from squash-merge subjects that end in `(#PR)`. `humanlean typecheck-lts` runs `tools/check.sh` on those files at the named commit, Erdős outcome open first, then the vacuity-pattern files, then misstated files, then a seeded sample. `findings.csv` keeps its columns and adds `claim_id`, `lean_path`, `merge_commit_sha`, `typechecked`, and `axioms`.

## 2026-12-07

`python3 -m humanlean audit` scans a pinned checkout of lefttosolve2/open-math-agents and, first, 0thernes/HumanLean and multinomial-tv-conjecture. Reports land in `audits/lts/<date>/`. The push workflow replays `lake env leanchecker` on `PalomarSolution` and `FormalAtlas.CollatzContFrac`, and a weekly job refreshes the audit. Software Heritage save 2736709 returned snapshot `swh:1:snp:9250bf154b9bdc0608bff87a8c2d591b83fbf492` for revision `4941ec1c4503bfddfd996fb45a61999b1ac677f9`.

## 2026-12-06 (automation)

The push-to-main workflow builds, tests, releases every claim, stamps, requests a Software Heritage save, signs with Sigstore, and opens the GitHub Release. Personal signing keys, did:web, DNSSEC, Keybase, Arweave, Perma.cc, ROR, Wikidata, and Code Ocean are optional. A DOI is minted only when Zenodo's GitHub switch is on or `ZENODO_TOKEN` is set, and it is written back only when the API returns one.

## 2026-12-06 (later)

v0.2.0. `python3 -m humanlean release <claim>` builds the local release bundle, the PDF, the HTML mirror, FreeTSA and OpenTimestamps requests, a Software Heritage save request, a Wayback save request, and read-only index checks. It does not submit a paper, send email, or mint a DOI.

Alex's publishing note is `docs/source/ALEX_PROVENANCE_PUBLISHING.txt`, sha256 `91ec83c2e2717354292502fd2f47dad56b865542d0cdb2519e77e05d873aaa2e`. CCNY 4.0 is not used. Palomar is not PhilPapers. The text license is CC BY 4.0.

## 2026-12-06

v0.1.0. HumanLean: Lean 4.35.0 certificates for three small claims and the Collatz cycle bound from the supplied zero-Mathlib development, which `lake build` accepted without edits to its proofs.

The unconditional bound is 971 odd steps and length 1539. The bound at 2^71 is conditional on `hver` and is not a proof of Collatz. Python recomputes the same four anchors.

The attack taxonomy is authenticated to Alex's original file `docs/source/ALEX_DISPROOF_LEXICON.txt`, sha256 `2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8`, which is the manifest line for that path. The source's `2^5 + 1 = 33` sentence is annotated beside the file, not inside it.

Refutation bounties typecheck and are unproved. The independent kernel, Software Heritage, Zenodo, DRAT proofs, Nix, zbMATH, and a real barrier theorem are not done. `docs/ROADMAP_ISSUES.md` lists them. This environment could not open the GitHub issues.

Open on every claim: consistency of the axiom system, a second kernel, fuzzing, the compiler binary hash, and timestamps until a stamp verifies.
