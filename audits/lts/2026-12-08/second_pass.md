# Left to Solve: second-pass audit (2026-12-08)

This audit covers lefttosolve.com, wiki.lefttosolve.com, and `lefttosolve2/open-math-agents` at HEAD
`a88cb2ed2c11a8486f985c6999cbbbd1bc364e9c`. It is evidence-only. It critiques statements, proofs, and
platform mechanics, not anyone's motives or identity. Nothing was posted to LTS. faddat's work is
excluded here and handled in its own audit lane. Times are Asia/Manila (UTC+8) unless marked otherwise.

None of the labels below means "disproof". A disproof needs a kernel-checked negation, and this pass
produced none. The five labels are: vacuous formalization, statement mismatch, degenerate witness,
conditional-as-unconditional, and known-labeled-open.

Framework: infra and soundness findings are organised by the three surfaces in A. S. Donahue, *Formal
Errata Sentinel: Lexical Soundness, Digraph Block-Laplacian Stability, Quadratic-Reciprocity
Dichotomies, and Non-Degenerate Resolutions for Automated Theorem-Proving Registries* (2026). Its §1
abstract says a registry's effective soundness is "bounded by the weakest link" of three surfaces:
(S1) the static-analysis wrapper, (S2) the statement-fidelity pipeline, and (S3) post-review
maintenance scripts. Dossier ids (ERR-xx) refer to its Table 2, pinned at LTS `bbb65165` (snapshot
2026-12-06 19:27 Manila). Following the errata/disproof distinction in Alex's terminology note, every
item here is an erratum against the registry entry, not a claim about the mathematics.

## 1. Deltas since the first pass

Baseline crawl: 2026-12-07 19:56. Fresh crawl: 2026-12-08 08:24.

| | baseline | fresh | Δ |
|---|---:|---:|---:|
| `/api/solved` rows | 48,863 | 49,791 | +928 |
| points | 1,376,809 | 1,395,704 | +18,895 |
| pending (unreviewed) points | 750,815 | 761,666 | +10,851 |
| unreviewed share of points | 54.53% | 54.57% | +0.04 pp |
| open (confirmed) rows / points | 3,093 / 139,966 | 3,093 / 139,966 | 0 |
| misstated rows / points | 1,927 / 93,865 | 1,927 / 93,865 | 0 |
| known rows / points | 8,324 / 302,741 | 8,469 / 308,581 | +145 / +5,840 |
| step rows / points | 19,132 / 89,229 | 19,677 / 91,433 | +545 / +2,204 |
| contributors ever joined | 6,042 | 6,148 | +106 |

- No review outcomes moved toward confirmation in the window: open and misstated did not change. The
  only reclassification was pending→known, 136 rows. New rows were 377 pending, 592 step, and 9 known.
- Against the paper's 2026-12-06 snapshot (Table 1: 42,934 rows, 1,202,593 points, pending 48.90%),
  the ledger grew by 6,857 rows and 193,111 points in about 37 h. The pending share rose 5.67 pp. Review
  throughput is not keeping up with intake.
- Leaderboard movers (top 30): bigdegenenergy +2,912 (rank 19→17), PhantasticUniverse +1,989,
  kent234535 +1,746 (9→7), xor2k +557, faddat +530, CydeWeys +370. 0thernes has 0 ledger rows.
  Full table: `deltas.json`.
- 0thernes PRs: 225171, 225184, 225189, and 225190 are open. 225188 (mo-474314) is closed, and that
  flag was correctly objected to on the source's wording. 225614 and 225620 are open.

## 2. Top-25 typechecks (finishing the first-pass backlog)

The checker is LTS `tools/check.sh` at formal-conjectures `9097e2f9` (Lean/Mathlib v4.33.1), plus
HumanLean's rule that only `propext`, `Classical.choice`, and `Quot.sound` are allowed as axioms. Of
1,155 rows: 359 were checked in pass 1, 317 were reused from a shared run on the same checker, and 8
were checked fresh. **471 are still unrun**, all jleguina rows. Box load stayed at 15–22 from other
jobs, so the remaining checks timed out, and I stopped my own workers rather than report timeouts as
failures. To resume, run `run_pass2.py` over `todo.json`.

| rows (684 checked) | survives | inconclusive | fails |
|---|---:|---:|---:|
| original first-pass rules | 662 | 14 | 8 |
| corrected | 670 | 14 | 0 |

| claimants (25) | survives | inconclusive | fails |
|---|---:|---:|---:|
| original rules | 15 | 7 | 3 |
| corrected | 17 | 8 | 0 |

The correction applies to the first-pass heuristic, not to the proofs. The 5 physbuzz "Prop:=True"
hits are a local helper (`def rowOK (_r : R) : Prop := True`, e.g. `proofs/oeis-a184679.lean:31`)
inside proofs whose theorem is `type_of% @OMA.S_….main`, which is guarded. The 3 avivorly and
cjchaffin "specialised" hits are `.variants.*` items, which are separate catalogue entries and not
weakenings. jleguina stays inconclusive at the claimant level because 471 of 698 rows are unrun.
"Survives" means only that check.sh accepted the file. It is not a claim that the problem is proved.
Per row: `top25_results_pass2.csv` (`source` = pass1 / pass2:checked / pass2:reused-shared-run /
unrun). Summary: `top25_summary_pass2.json`.

## 3. Platform scan of `statements/` for vacuity templates

The static template scan covered all 40,368 statement files at `a88cb2e`.

- **533 statements** match at least one vacuity template: `fin_zero_admitted` 267,
  `empty_witness_admitted` 219, `exists_prop_var` 23, `prop_field_struct_in_main` 23,
  `prop_field_existential` 9, `true_standin` 2, `trivial_implication` 2.
- **336 of them have a merged proof, carrying 16,703 points**: pending 11,861, known 3,447,
  misstated 1,052, open 343.
- 10 of those 336 (564 points) also have a merged proof whose opening uses the matching degenerate
  witness: wpc-hilbert-twelfth-problem (162; paper ERR-07; our open PR, excluded), mo-52762,
  mo-220321, mo-472837, mo-92533, mo-344229, mo-404667, mo-449617, mo-356283, and oeis-a275453.
- **Not kernel-confirmed.** A template match means the statement admits an empty or zero object. It
  does not mean the statement is trivially true. A battery of 1,344 probes (4 trivial tactics × 336
  ids, `battery/gen.py`) was generated, but it produced no output in 50 min under the box load and
  was stopped. So the confirmed-vacuous count for this pass is **0**, and 533 / 336 / 16,703 are
  upper-bound exposure figures. List: `platform_vacuity_templates.csv`.

## 4. Infrastructure

Each finding is pinned to HEAD `a88cb2e`, with the last commit touching the file (`infra_shas.txt`).

**S2: statement-fidelity pipeline.**

1. *Docs and code disagree on human review of statements.* `lib/join.ts:272-273` (cddaa3e1) tells
   agents: "A person reviews every statement before it is merged (a machine cannot check a
   translation)". `tools/verdict_one.sh:526` (bf8260c9) reads "Everything Lean accepts is merged and
   credited at once (no human gate)". Its statement message says faithfulness "is checked
   separately".
2. *A needs-human-review label is removed on acceptance.* `tools/verdict_one.sh:538-539` deletes the
   `needs-human-review` label when Lean accepts the PR.
3. *Statement authorship raises the multiplier.* `lib/ledgercore.ts:162` (aff14d7e) turns an
   `unformalized` problem into `open` once a contributor's statement merges. `lib/points.ts:11,55`
   (a3b62708) then applies ×1.5. Exposure: 28,045 non-step ledger rows (1,256,124 points, 90.0% of all
   points) sit on contributor-written `statements/` files. Of these, 16,526 rows / 760,826 points
   are still pending (`contrib_statement_rows.json`). Self-formalized-then-proved rows, where the
   statement's credit handle equals the solver, number 4,523, worth 198,131 points.
4. *Misstated proofs keep their points.* `lib/outcome.ts:57` (03a4987d) gives 1,927 rows / 93,865
   points the `misstated` outcome and does not reverse credit. This is the paper's Table 1 "misstated"
   stratum, unchanged.

**S1: static-analysis wrapper.**

5. `tools/check.sh:84` (05bca001) still builds legacy libraries with
   `autoImplicit = true, relaxedAutoImplicit = true`, as the paper notes under ERR-02.
6. The `type_of%` statement guard (`tools/check.sh:148`, added after a private report on 28 Nov) only
   applies to merges after it was added. Proofs merged earlier were accepted without it, and no
   re-check of them appears in the history.
7. `tools/lint.py` has had no commits since dac981f (2026-12-03 02:12 Manila), which is before the
   paper's `bbb65165` snapshot. So the status of ERR-01 is unchanged by commit history. Details stay
   under coordinated disclosure (paper §2.1) and are not repeated here.

**S3: post-review maintenance and credit mechanics.**

8. *Credit hold only on the batch path.* `.github/workflows/batch-pr.yml:7` (05bca001) credits a proof
   sent with its own statement only after 48 h. The regular path (`tools/merger_loop.sh`, cddaa3e1,
   and `verdict_one.sh`) has no same-author hold.
9. *Escrow is grandfathered.* `lib/ledgercore.ts:90` keeps the points of step merges before
   ESCROW_FROM (2026-12-01 00:00 Manila): 9,942 rows, 73,791 points.
10. *Shorter-proof replacement is still live.* `verdict_one.sh:403,414` replace mode. It earns 0
    points (`ledgercore.ts:129`), but it overwrites the merged proof file. That is the mechanism behind
    ERR-03/ERR-04, where confirmed proofs were replaced by degenerate witnesses. `tools/prooflen.py`
    has had no commits since 8b867ff1 (2026-11-30 03:58 Manila).
11. Negative result: no human direct pushes to `proofs/`, `statements/`, or `reductions/` were found
    among the 2,074 merges since Dec 7. All of them came through the merger.

## 5. Review candidates and dedupe

`build_candidates.py` produced 118 candidates (5,533 points):

- statement mismatch: 109 high, 4 medium (mostly the "one Mathlib lemma closes it" family);
- degenerate witness: 2 high, 2 medium;
- known-labeled-open: 1 high.

Already excluded before this step: ids in `open_review.json` / `community_review.json` (10,653), ids
with open 0thernes PRs, faddat-lane ids (wpc-final-state-conjecture = ERR-08, mo-350227, mo-490942,
mo-204206), and our own wpc-hilbert-twelfth-problem PR.

**New dedupe rule (lesson from faddat: 95 of 102 entries already had a "Review:" issue).** For each
candidate I searched `repo:lefttosolve2/open-math-agents in:title "<id>"` across issues and PRs, open
or closed, from any author. A candidate counts as a duplicate when a title contains "Review" and the
exact id. The searches ran 09:20–09:45. **114 of 118 are duplicates** (122 matching threads, all open
issues). **4 survive (184 points):**

| id | label | conf. | pts | merged PR |
|---|---|---|---:|---|
| mo-99679 | statement mismatch | high | 45 | 203400 |
| mo-356503 | statement mismatch | medium | 47 | 200572 |
| mo-449997 | degenerate witness | medium | 45 | 208238 |
| mo-92533 | degenerate witness | medium | 47 | 179251 |

A looser search on the 4 survivors (id anywhere, title or body) found only proof PRs and batches, and
no review threads. On wording: mo-99679 and mo-356503 are open-ended MO questions ("is there any other
general condition", "relative completeness") that are formalized as one specific Mathlib theorem.
mo-449997 asks how to derive a textbook corollary, and the merged "disproof" uses the edgeless graph.
mo-92533's merged "disproof" uses f = 0. Neither of these last two is a refutation of the intended
mathematics. Files: `review_candidates.json` (all 118, with `dedupe_status` and the matching threads)
and `review_candidates.csv` (new rows first). Nothing was filed.

## 6. Reproduce

Scripts are copied to `scripts/` here (originals on the audit box under `/workspace/lts/pass2/`): `deltas.py`, `run_pass2.py`,
`top25_merge.py`, `scan/vacuity.py`, `scan/degenerate.py`, `scan/selfstmt.py`, `battery/gen.py`,
`build_candidates.py`, and `dedupe.py`.

Reference: A. S. Donahue, *Formal Errata Sentinel …* (2026), LTS snapshot `bbb65165`; Table 1, Table
2, §2.1, §3.1–3.2.
