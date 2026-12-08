# faddat deep dive, 2026-12-07

Evidence-only. Every Left to Solve (LTS) file below is read at `lefttosolve2/open-math-agents` commit `40fbd6ad3ef9900e387cde017af9d17c7429d658` (3:35 PM PST, Dec 7), and every proof link in `review_ready` points at the commit where faddat's version landed. This document critiques files, not people. It makes no claim about motive or identity, and nothing in it was posted anywhere.

A finding here is an erratum about a formal statement: the file does not certify the problem the source poses. None of these findings is a disproof of faddat's mathematics. Nothing here says the negation of any of his stated claims was kernel-checked by HumanLean.

## Headline

- Claims in the target list: 3,425, worth 114,620 points.
- Filing-ready findings (`review_ready.csv`, `review_ready.json`): 102 claims, 4,651 points (4.06% of his total).
  - High confidence: 86 claims, 3,909 points.
  - Medium confidence: 16 claims, 742 points.
- Points on claims LTS still marks pending (unreviewed): 113,159 (98.7%).
- Conditional results presented as unconditional: 0 found. The four conditional statements (`oeis-a005846`, `oeis-a352337`, `mo-106989`, `oeis-a131396`) state their hypothesis plainly in the formal statement. The first three are filed as "known result labeled open". `oeis-a131396` is excluded because 0thernes already has review PR #225171 open on it.
- `faddat/neon-lean` at `ae25838876d9e4f375d681b38ba388160f08f214` builds with 0 warnings, and its 81 `#print axioms` lines stay within `propext`, `Classical.choice`, and `Quot.sound`. Its conditional theorems carry their hypotheses in their types, and the README describes them as reductions. No README-versus-kernel mismatch of the kinds listed was found.
- No preprint by the account is linked from his LTS files or from `neon-lean`. Section (d) has the details.

## Labels

Each `review_ready` row carries exactly one of the following labels:
- "vacuous formalization": the statement is trivially true or carries no content.
- "statement mismatch": the formal statement differs from the source's wording.
- "degenerate witness": an empty or trivial model settles it.
- "conditional result presented as unconditional".
- "known result labeled open".

| Label | Claims | Points | Share of 114,620 |
| --- | ---: | ---: | ---: |
| statement mismatch | 66 | 3,123 | 2.72% |
| degenerate witness | 12 | 666 | 0.58% |
| known result labeled open | 11 | 474 | 0.41% |
| vacuous formalization | 13 | 388 | 0.34% |

## (c) Points exposure

How points are counted comes from `lib/outcome.ts` at the pin. A proof of an open problem is credited when it merges, but it counts as solved only once a review in `content/open_review.json` confirms it. A `flagged` entry turns the outcome into `misstated`, and `tools/flagged_hold.sh` holds the proof. A `known` entry turns it into `known`. Reduction steps are `step` and carry their own small point values.

### By LTS outcome at crawl time

| LTS outcome | Claims | Points | Share of 114,620 |
| --- | ---: | ---: | ---: |
| pending | 2,350 | 113,159 | 98.73% |
| step | 1,059 | 1,003 | 0.88% |
| known | 16 | 458 | 0.40% |

### By front and kind

| Front / kind | Claims | Points | Share of 114,620 |
| --- | ---: | ---: | ---: |
| MathOverflow / top-level | 1,876 | 87,060 | 75.96% |
| arXiv / top-level | 430 | 24,894 | 21.72% |
| OEIS / top-level | 57 | 1,482 | 1.29% |
| OEIS / reduction step | 366 | 661 | 0.58% |
| Erdős / reduction step | 517 | 169 | 0.15% |
| formal-conjectures (other) / top-level | 1 | 144 | 0.13% |
| arXiv / reduction step | 10 | 56 | 0.05% |
| Math.SE / reduction step | 5 | 52 | 0.05% |
| MathOverflow / reduction step | 24 | 44 | 0.04% |
| Math.SE / top-level | 1 | 35 | 0.03% |
| formal-conjectures (other) / reduction step | 126 | 21 | 0.02% |
| Erdős / top-level | 1 | 2 | 0.00% |
| Open Problem Garden / reduction step | 8 | 0 | 0.00% |
| Wikipedia / reduction step | 3 | 0 | 0.00% |

The top-level MathOverflow, arXiv and OEIS rows are scored as open problems. Many are research questions or reference requests whose formal statement is a numeric instance or a finite table. Those are the bulk of the statement-mismatch findings. The 1,059 reduction steps are LTS-generated hypothesis steps worth 1,003 points in total. None of them is in `review_ready`. A "duplicate" or "special case" fidelity label on a step is not a defect under the filing rules.

### By HumanLean evidence state

| State | Claims | Points | Share of 114,620 |
| --- | ---: | ---: | ---: |
| inconclusive | 3,019 | 108,334 | 94.52% |
| review_ready: statement mismatch | 66 | 3,123 | 2.72% |
| template-flagged, needs a human read | 15 | 712 | 0.62% |
| review_ready: degenerate witness | 12 | 666 | 0.58% |
| review_ready: known result labeled open | 11 | 474 | 0.41% |
| re-read, no defect (prior critique withdrawn or legitimate counterexample) | 9 | 419 | 0.37% |
| review_ready: vacuous formalization | 13 | 388 | 0.34% |
| survives every applied check | 6 | 274 | 0.24% |
| prior fail, excluded (our open PR or already known) | 4 | 156 | 0.14% |
| prior fail on a reduction step (dup / special-case label, not filing-ready) | 270 | 74 | 0.06% |

### Template exposure (b)

The tags come from `tools/patterns.py` run over every file at the pin. A row can carry several tags. A tag alone puts a claim in the candidate pool, not in `review_ready`. Every `review_ready` row was re-read against its source.

| Template | Claims | Points | In review_ready | Points in review_ready |
| --- | ---: | ---: | ---: | ---: |
| ground_numeric_main | 68 | 2,967 | 48 | 2,080 |
| junk_value_lemma | 66 | 2,524 | 2 | 105 |
| empty_or_trivial_model_in_disproof | 31 | 1,560 | 14 | 769 |
| one_tactic_closed_form | 28 | 1,194 | 28 | 1,194 |
| prop_field_interface | 8 | 500 | 5 | 340 |
| true_standin | 3 | 190 | 1 | 144 |
| table_defined_sequence | 6 | 176 | 6 | 176 |

A wider literal-list scan found 21 statements (811 points) that define their sequence by a hard-coded table. A Barker-recurrence search matched `oeis-a101348` and `oeis-a335411`. A conditional-hypothesis search matched the four plainly conditional files listed in the headline.

## (a) Public GitHub, read-only

`gh repo list faddat` returns 400 repositories, 105 of them non-forks. Two contain Lean: `neon-lean` and a fork of `open-math-agents`. A code search for `lefttosolve` under the account returned nothing.

`neon-lean` at `ae25838876d9e4f375d681b38ba388160f08f214` (9 commits, Nov 29 2026):
- `lake build` exits 0 with 28 jobs and 0 warnings; the log is `neon_build.log` in the working folder.
- The only `sorry`, `admit`, `native_decide`, or `axiom` tokens are in comments.
- `NeonLean/AxiomCheck.lean` has 81 `#print axioms` lines. 80 depend on a subset of the three standard axioms, and 1 (`hasBoundedDivisor_mono`) depends on none.
- `rsaRecoverKey_breaks_rsa` (`NeonLean/Crypto.lean:584`) takes `oracle : Nat → Bool` with `hOracle : ∀ k, oracle k = true ↔ HasBoundedDivisor N k`. It is a reduction to a DIV oracle, and the README lists it under reductions.
- `DIV_k2_inP` (`NeonLean/Div.lean:796`) is `InP DIV_k2`, and `DIV_k2` is divisibility by 2 (`hasBoundedDivisor_two_iff`). The README calls it DIV_k2 ∈ P, which is accurate.
- `ShubSmaleSmoothHard` (`NeonLean/ShubSmaleBarrier.lean:384`) is a defined `Prop`, not an axiom, and the RSA consequence is stated as an implication from its negation.
- The Wiener, Pollard, and Fermat attacks carry their key-weakness hypotheses in their types.

Verdict: none of these is a conditional result presented as unconditional at the kernel level. The repository has no `OMA.solution` and no link to LTS claims.

## (d) Papers and preprints

No preprint, Zenodo record, or DOI authored by the account is linked from his LTS proof files or from `neon-lean`. The URLs in his LTS files point at:
- other LTS proof files (48 links, attribution of adapted proofs);
- the Apache license (20);
- source problems: arXiv 6, MathOverflow 5, OEIS 5, Wikipedia 3, erdosproblems.com 2;
- three third-party papers cited as sources (alexhealy.net queens, randomwalk.de, kostochk.web.illinois.edu).

There is no paper of his to compare against the formalizations. This section is therefore empty by evidence, not by omission.

## Excluded after re-reading

- `mo-322058` (48 pts): The critique that the witness is "a proposition" was wrong: the Sierpiński space is a valid topological space.
- `mo-324135` (47 pts): The linear counterexample is legitimate for the question as asked.
- `mo-290324` (47 pts): The earlier contradictory-bounds tag was wrong: the bounds in the statement are consistent.
- `mo-322350` (47 pts): The trivial line-bundle counterexample is literally valid for the question as asked.
- `mo-373265` (45 pts): The question as written says g∘T = id_X (left inverse); the statement follows that wording, so the T = 0 counterexample matches the text. The wording looks like a typo for T∘g = id_Y, which is a matter for the asker, not a formalization defect.
- `mo-495297` (47 pts): p = X² gives monodromy Z/2 and trivial Gal(X²/ℚ); that is a legitimate counterexample to the literal comparison the question draws.
- `mo-168909` (45 pts): ℓ^∞ = (ℕ →ᵇ ℂ) as the C*-algebra makes the algebraic tensor product fail; that is a real counterexample to the literal question.
- `mo-197787` (48 pts): On ℙ¹, S³Ω ⊗ O(4) = O(−2) has H¹ = ℂ; the negation is correct mathematics for that special case.
- `mo-498994` (45 pts): The negation builds a connected planar group from a Jones-type additive function; it is substantive, not a degenerate witness.
- `mo-187176` and `oeis-a131396`: open 0thernes review PRs #225190 and #225171.
- `mo-506109`: LTS already marks it `known`.

These template-flagged rows still need a human read; their statements are substantive enough that a quick read could not settle them: `mo-455380`, `mo-149874`, `mo-225648`, `mo-429722`, `mo-340111`, `mo-506793`, `mo-462304`, `mo-279072`, `arxiv-1906.09006`, `mo-314269`, `mo-474637`, `mo-366453`, `mo-137614`, `mo-302132`, `arxiv-2312.16766`. The 49 `junk_value_lemma` rows outside `review_ready` were not individually triaged.

## Method

- Pin: `40fbd6ad3ef9900e387cde017af9d17c7429d658`.
- For each candidate, the statement at the pin was read next to the source text: MathOverflow bodies from the StackExchange API, OEIS and arXiv problem text from LTS `data/extra2.json`.
- Faddat's proof file at its merge or landed commit was compared byte-for-byte with the pin. 101 of 102 match. For `arxiv-2002.03957`, the later file is a re-golfed proof of the same statement. The landed author is `faddat` per the `lefttosolve.com/r/<n>` receipts for the rows without a GitHub PR.
- Exclusions were checked against `open_review.json` at the pin and on main as of 4:40 PM PST, and against the four open 0thernes review PRs.
