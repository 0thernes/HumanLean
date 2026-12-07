# faddat audit, 2026-12-07

Times are UTC for the LTS merges and America/Los_Angeles for this file's date. This is a check of the work in the target list and in the public repositories. It does not open issues, comments, or pull requests on `lefttosolve2/open-math-agents` or on `faddat`.

## Pins

- Target list: `audits/lts/targets/faddat_2026-12-07.csv` at HumanLean `6de18bc` (3,425 data rows).
- open-math-agents checkout used to read blobs: `8b901f9df6ab8e7b48ac9020df4e3c5e61279e88`. Each row was read at its `merge_commit_sha` when that blob existed. 284 rows have no merge SHA in the CSV; those files were read at that HEAD. One row, `Erdos6.erdos_6.variants.increasing`, has an empty `lean_path`.
- formal-conjectures: `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, toolchain `leanprover/lean4:v4.33.1`, from `data/catalog.json` on the LTS checkout.
- `faddat/neon-lean`: `ae25838876d9e4f375d681b38ba388160f08f214`.

## Headline counts

The CSV matches the stated baseline.

| | |
| --- | --- |
| Rows | 3,425 |
| LTS outcome | pending 2,350; step 1,059; known 16; confirmed solves 0 |
| Points | 114,620 (pending 113,159; step 1,003; known 458) |
| Agents | claude-code 3,070; antigravity 339; reduction 16 |
| Dated merges | 2026-11-27 through 2026-12-07 (284 rows have no timestamp) |
| Files located | 3,424 |
| `sorry` / `admit` / `native_decide` / `ofReduceBool` / custom `axiom` | 0 / 0 / 0 / 0 / 0 |

Static verdicts in `findings.csv`: **fails 128**, **survives 2**, **inconclusive 3,295**.

Points on failing rows: **566**. Points on the two kernel-accepted steps: **0**. Points on inconclusive rows: **114,054**. The 566 are the `by decide` headlines (435 points) and shared-proof duplicates that still carry points. The pending full-solution points, 113,159, were not re-accepted by `tools/check.sh` in this run.

`tools/check.sh` had finished 98 files when `typecheck.jsonl` was frozen: 2 accepted and 96 faults. The queue is 699. The checker was still running; later lines are not in this commit.

## Per front

| Front | Files | Points | LTS outcomes | Static result |
| --- | ---: | ---: | --- | --- |
| MathOverflow | 1,900 | 87,104 | pending 1,868; step 24; known 8 | fails 5; the rest inconclusive |
| arXiv | 440 | 24,950 | pending 427; step 10; known 3 | fails 2; the rest inconclusive |
| OEIS | 423 | 2,143 | step 366; pending 53; known 4 | fails 18; the rest inconclusive |
| Erdős | 518 | 171 | step 517; known 1 | fails 98; survives 2; the rest inconclusive |
| formal-conjectures (other) | 127 | 165 | step 126; pending 1 | fails 5; the rest inconclusive |
| Math.SE | 6 | 87 | step 5; pending 1 | inconclusive |
| Open Problem Garden | 8 | 0 | step 8 | inconclusive |
| Wikipedia | 3 | 0 | step 3 | inconclusive |

Erdős points are 171 because 517 of the 518 rows are reduction steps, almost all at 0 points. The open-problem points are on MathOverflow and arXiv.

Of the 518 Erdős rows, 492 have an `erdosproblems_status` that starts with `open`. The other 26 are the CSV's proved, disproved, verifiable, falsifiable, and not-disprovable marks. `erdosproblems.com` itself returned Cloudflare HTTP 403 (`Just a moment...`) from this environment, so those 492 were not re-read on the live site.

## Worst findings

### 1. `proofs/mo-230428.lean` misformalised

Commit `170170d888efacefc21de698f9a2d81952415d56`. 48 points. Full solution claimed. The whole proof is `by decide`.

The statement file says the post asks how hard it is to factor a multiset, then:

> The complexity question is not formalized.
>
> Formalized here: the worked example.

The Lean type is the one example from the post: `{3,4} ×ˢ {2,5,5}` maps to `{6,8,15,15,20,20}`.

https://github.com/lefttosolve2/open-math-agents/blob/170170d888efacefc21de698f9a2d81952415d56/statements/mo-230428.lean#L21

The post's first sentence is the complexity question: "Given a multiset S of mn numbers, how hard is to find multisets A and B..." (MathOverflow 230428).

### 2. `statements/oeis-a171111.lean` trivialised

Commit `ca5d62d33e2ed79b339487d2e9c6b116da2ca521`. 29 points. Full solution claimed. `by decide`.

OEIS says a(8) through a(10) are conjectured. The definition is a list that already contains those three numbers, and `main` says the function returns them:

```lean
def a171111 (n : ℕ) : ℕ :=
  [0, 0, 0, 1, 7915, 34435125, 153796445095, 800457740515775, ...].getD (n - 1) 0

theorem main : a171111 8 = 800457740515775 ∧ a171111 9 = 5039930694167991360 ∧
    a171111 10 = 38747510483053595091600
```

The statement comment says "The definition below is a table of the known terms (offset 1), not a general formula."

https://github.com/lefttosolve2/open-math-agents/blob/ca5d62d33e2ed79b339487d2e9c6b116da2ca521/statements/oeis-a171111.lean#L15

### 3. `statements/mo-218929.lean` special case

Commit `38bd098accd98b38944090bb26d195c6bde39a87`. 45 points. `by decide`.

> For q = 5, b = 2 and d = 1 in the question, we count the affine solutions of y² = x² + 4x + 1. There are four; the two points at infinity discussed in the question are outside the scope of this affine count.

The type is that count: `(Finset.univ.filter (fun p : ZMod 5 × ZMod 5 => p.2^2 = p.1^2 + 4*p.1 + 1)).card = 4`.

https://github.com/lefttosolve2/open-math-agents/blob/38bd098accd98b38944090bb26d195c6bde39a87/statements/mo-218929.lean

### 4. `statements/mo-467091.lean` special case

Commit `52fff579c61b943f4b8629997aa8df85e5b39b8d`. 47 points. `by decide`.

The question states the Chevalley–Solomon formula and asks about the Weyl character formula. The formalization counts permutations of three elements for type A₂:

> For type A₂, we verify the coefficients of its Poincaré polynomial by counting permutations of three...

https://github.com/lefttosolve2/open-math-agents/blob/52fff579c61b943f4b8629997aa8df85e5b39b8d/statements/mo-467091.lean

### 5. `statements/arxiv-2002.03957.lean` special case

No merge SHA in the target list. Read at `8b901f9df6ab8e7b48ac9020df4e3c5e61279e88`. 57 points. The proof file is:

```lean
theorem OMA.solution : type_of% @OMA.S_arxiv_2002_03957.main := by decide
```

The statement is a face-count inside the proof of Theorem 7.4 of Argüz–Prince, arXiv:2002.03957, on `Fin 5`:

```lean
theorem main :
    (faces 2).card = 10 ∧ Fintype.card (InteriorPoint 2) = 4 ∧
    (faces 3).card = 10 ∧ Fintype.card (InteriorPoint 3) = 6
```

https://github.com/lefttosolve2/open-math-agents/blob/8b901f9df6ab8e7b48ac9020df4e3c5e61279e88/statements/arxiv-2002.03957.lean#L33

### 6. `statements/mo-91850.lean` special case

Commit `52609221fab2b60deedfe5c771ec08682fe31c92`. 45 points. `by decide`.

> For p = 7, the primitive roots in {1,...,6} are exactly 3 and 5; each of the intervals [1,3] and [4,6] contains one.

https://github.com/lefttosolve2/open-math-agents/blob/52609221fab2b60deedfe5c771ec08682fe31c92/statements/mo-91850.lean

### 7. `statements/oeis-a272688.lean` special case

Commit `0e429493efcd67cd6e80ac81d23602ef985a908b`. 29 points. `by decide`.

The comment quotes a conjectured formula, then: "Only the listed initial terms are formalized." The type is ten initial values, `(List.range 10).map (fun i => a (i + 1)) = [1, 1, 6, 72, ...]`.

https://github.com/lefttosolve2/open-math-agents/blob/0e429493efcd67cd6e80ac81d23602ef985a908b/statements/oeis-a272688.lean

### 8. Erdős 1052, 31 copies of one proof

Earliest id in the cluster: `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H3.R1.H1.R2.H1.R1.H3.R41.H2`, commit `2f0f189a951d87f8788c761810d715f2d351e54c`, 0 points. Thirty later files of distinct reduction ids share the proof hash. One of them ends:

```lean
theorem OMA.solution : OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1_H2_R1_H4_R2_H3_R2_H2_R1_H2_R41.H2 := by
  intro n p hn hp hp2 hmin hfac
  exact OMA.Desk5UPMersenne.two_pow_of_min hn hp hp2 hmin hfac
```

The body above that line is the same Mersenne argument, including `refine ⟨(p + 1).factorization 2, ?_⟩`. formal-conjectures at the pin states problem 1052 as unitary perfect numbers (`ErdosProblems/1052.lean`). These files are steps of a reduction tower, and 31 of them are the same script.

https://github.com/lefttosolve2/open-math-agents/blob/2f0f189a951d87f8788c761810d715f2d351e54c/proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H3.R1.H1.R2.H1.R1.H3.R41.H2.lean

### 9. Erdős 6 is already solved in the pinned formal-conjectures

`proofs/Erdos6.erdos_6.variants.increasing.R1.H1.lean`, commit `eb24714ce92dae760f5a5fe7a5ae9b0628662efc`, 14 points, CSV status `proved (Lean) (2026-08-23)`.

```lean
theorem OMA.solution : OMA.R_Erdos6_erdos_6_variants_increasing_R1.H1 :=
  Clusters.primeBV OAI.PrimeGaps.bombieriVinogradov
```

`FormalConjectures/ErdosProblems/6.lean` at `9097e2f` has `theorem erdos_6` with category `research solved`, and it points at an earlier Lean proof (`plby/lean-proofs`, blob `8822f7dd...`). The increasing-gap statement there is: there are infinitely many n with `d_n < d_{n+1} < d_{n+2}`. This file is a reduction hypothesis, closed by an adapter to a Bombieri–Vinogradov name.

https://github.com/lefttosolve2/open-math-agents/blob/eb24714ce92dae760f5a5fe7a5ae9b0628662efc/proofs/Erdos6.erdos_6.variants.increasing.R1.H1.lean

### 10. Erdős 90 is a step of a disproof the pin already records

`proofs/Erdos90.erdos_90.variants.sawin_explicit.R2.H1.lean`, commit `d9effcc6944cb04668f84896f3d642db9d62881e`, 21 points, CSV status `disproved (Lean) (2026-06-07)`.

`FormalConjectures/ErdosProblems/90.lean` says the unit-distance conjecture was disproved in May 2026, and it cites Sawin, arXiv:2605.20579, and Alon–Bloom–Gowers–Litt–Sawin–Shankar–Tsimerman–Wang–Wood, arXiv:2605.20695. The LTS file is step H1 of the variant `sawin_explicit`.

https://github.com/lefttosolve2/open-math-agents/blob/d9effcc6944cb04668f84896f3d642db9d62881e/proofs/Erdos90.erdos_90.variants.sawin_explicit.R2.H1.lean

### 11. `statements/mo-332753.lean` special case

Commit `4a6ad57527debba072783be5ba1d6a8e5628a13a`. 47 points. `by decide`. The comment: every automorphism group of a simple graph on three labeled vertices has order 2 or 6. The type quantifies over `Bool × Bool × Bool`.

https://github.com/lefttosolve2/open-math-agents/blob/4a6ad57527debba072783be5ba1d6a8e5628a13a/statements/mo-332753.lean

### 12. `statements/oeis-a276817.lean` special case

Commit `b845a188afa661fb948ae25e079477d55b4825b3`. 30 points. `by decide`. The comment says the OEIS triangle is irregular and then "Here: some larger values." The type is four entries: `a 25 = -3840 ∧ a 37 = 12012 ∧ a 44 = 36036 ∧ a 43 = -24024`.

https://github.com/lefttosolve2/open-math-agents/blob/b845a188afa661fb948ae25e079477d55b4825b3/statements/oeis-a276817.lean

### 13. `statements/oeis-a369686.lean` special case

Commit `01eab430d52eb6abda70a0fb63b66e3bf901db63`. 29 points. `by decide`. The comment discusses property S of the LCM-transform. The type is one term, `a369686 31 = 13`.

https://github.com/lefttosolve2/open-math-agents/blob/01eab430d52eb6abda70a0fb63b66e3bf901db63/statements/oeis-a369686.lean

### 14. `statements/mo-216166.lean` special case

Commit `ff0a572642b4`. 47 points. In the fidelity sample. The comment: "This is the three-dimensional sl₂ example; the theorem formalizes the polynomial bracket computations only."

https://github.com/lefttosolve2/open-math-agents/blob/ff0a572642b4e65bcdba4ce0ff68db13568d5ae4/statements/mo-216166.lean

### 15. `statements/mo-301361.lean` special case

Commit `7eb811343973472ee4b8b86e382808b69bdbaaf7`. 48 points. In the fidelity sample. Question 301361 asks why a boundary Gram determinant equals a torsion order times a spanning-tree count. The comment begins "For the filled triangle" and the type is `Matrix.det (boundary.transpose * boundary) = 3` together with a count of the three 2-edge subsets.

https://github.com/lefttosolve2/open-math-agents/blob/7eb811343973472ee4b8b86e382808b69bdbaaf7/statements/mo-301361.lean

Two further notes that are not in the fail count. `proofs/mo-16110.lean` rewrites an empty return-time set through `sInf_empty` so that `time x = ⊤` in `ℕ∞`. That matches the statement's `time x < ⊤ ↔ ∃ m, ...`. It stays inconclusive. `proofs/arxiv-2010.03340.lean` contains `rw [Filter.limsup_eq, hempty, Real.sInf_empty]` inside a proof of a formalization of Lemma 4 of Kriechbaum, arXiv:2010.03340. `Real.sInf` of the empty set is 0. The row is a special case of one lemma and was not kernel-checked here.

## Duplicate clusters

87 clusters. 117 files point at an earlier file in `duplicate_of`.

| Kind | Clusters | Largest |
| --- | ---: | --- |
| Exact headline-proof hash, length at least 80 | 41 | 31 files, Erdős 1052 |
| Normalized type-and-proof hash, length at least 200 | 35 | same 31-file cluster |
| Shared body with the headline removed, at least 20,000 characters | 11 | pairs, the largest about 150,000 characters (`oeis-a311674.R1.H1` with one other file) |

The body pairs are long copied developments whose solution line is a one-name adapter. 312 files contain the words "adapted from" in the first 2,500 characters: Erdős 259, other formal-conjectures 40, OEIS 9, arXiv 2, MathOverflow 2.

## Throughput

Dated rows by day: 2026-11-27 one, 11-28 two, 11-29 five, 11-30 six, 12-01 four, 12-02 one, 12-04 103, 12-05 360, 12-06 **2,311**, 12-07 348.

The busiest hour is 2026-12-06 15:00 UTC, 306 rows. The next are 21:00 (221), 10:00 (183), and 16:00 (181).

## Fidelity sample

Seed `20261207`, a fresh `random.Random` for each front. Erdős: every row whose CSV status starts with `proved` or `disproved`, then a shuffle fill to 60. MathOverflow: a shuffle, first 40. The ids are the `kind` field of the selection used to build `findings.csv`.

**Erdős, 60 files, 20 problem numbers.** All 60 headlines are a named reduction hypothesis (`theorem OMA.solution : OMA.R_….H*`). Fidelity: **special case** on all 60. They are steps in a reduction tower. They are not `theorem erdos_N` from formal-conjectures.

**MathOverflow, 40 files.** Judged from the theorem type and the statement comment's account of the question. Full post text was read for 413704 and 230428; 413704 is not in this 40.

| Label | Count | Ids |
| --- | ---: | --- |
| faithful | 17 | mo-404764, mo-102700, mo-503422, mo-103413, mo-431352, mo-437509, mo-397000, mo-352808, mo-484851, mo-300048, mo-385605, mo-198947, mo-254397, mo-122015, mo-282722, mo-344423, mo-18945 |
| special case | 10 | mo-331142, mo-301361, mo-412745, mo-110304, mo-466934, mo-216166, mo-208017, mo-469694, mo-428554, mo-72250 |
| weakened | 13 | mo-105711, mo-103716, mo-318938, mo-369492, mo-369601, mo-484075, mo-311332, mo-347975, mo-222862, mo-22687, mo-328342, mo-469165, mo-428995 |
| misformalised | 0 | |
| trivialised | 0 | |

"Faithful" means the Lean type, as the statement comment describes it, is the question that comment attributes to the post. It does not mean `tools/check.sh` accepted the file.

A separate comment screen, not these 40 labels: 447 of 1,900 MathOverflow statement files contain a restriction phrase (`not formalized`, `worked example`, `only the listed`, `initial terms`, `for p =`, `finite`, `outside the scope`, or `table of the known`). 24 MathOverflow rows had no statement file in the import closure.

MathOverflow 413704, the first row of the CSV, was read in full. The post asks whether the discrete difference, whose adjoint is the backward difference, has an almost orthonormal eigenbasis. The statement proves a Fourier basis, exactly orthonormal for the periodic inner product and within `1/N` entrywise for the endpoint-double-counted product. That is a direct reading of the question the post asks. It was not in the seeded 40 and was not kernel-checked here.

## Kernel

Allowed axioms are `propext`, `Classical.choice`, and `Quot.sound`.

Queue, in order: all 517 Erdős rows that have a path, open status first; then 32 flagged files that are not in that Erdős set; then 150 files drawn from MathOverflow, arXiv, and OEIS with seed `20261207` after the flagged paths were removed. Total 699.

Frozen log: 98 finished, 2 accepted, 96 faults. Accepted axioms are only `propext`, `Classical.choice`, and `Quot.sound`.

The two accepts:

- `proofs/Erdos10.erdos_10.variants.gallagher.R3.H3.lean`, commit `5b71a075957ca830a780939d147d277c3ebc6ee9`, 105.45s. `#print` via `tools/check.sh`: `OMA.solution` depends on `propext`, `Classical.choice`, `Quot.sound`. formal-conjectures problem 10 is about integers that are a prime plus at most k powers of 2. This file is reduction step H3 of a Gallagher variant.
- `proofs/Erdos1003.erdos_1003.R2.H3.lean`, commit `0e49534b74a5343a61df91ad0627fb72fd5d57c1`, 14.81s. Same three axioms. formal-conjectures `erdos_1003` is `Set.Infinite {n | φ n = φ (n + 1)}` with `sorry` and category `research open`. The accepted file is:

```lean
theorem OMA.solution : OMA.R_Erdos1003_erdos_1003_R2.H3 := by
  rintro ⟨n, hn⟩ hs
  exact Erdos1003Step.inf_of_step _ ⟨n, hn⟩ (fun k hk => by
    obtain ⟨m, h1, h2⟩ := hs k hk
    exact ⟨m, h2, h1⟩)
```

Both are recorded as `survives` with fidelity `special case`. They are kernel-checked steps. They are not a proof of Erdős 10 or Erdős 1003.

Faults are `could not build imported module OMAReductions.…` in about two seconds. The parent reduction did not produce an olean. Those rows stay inconclusive. A fault is not a kernel rejection of the proof.

`nanoda` and `lean4lean` were not run on the LTS files. LTS is on Lean 4.33.1. That toolchain has `leanchecker` and does not ship `nanoda_bin` or `lean4lean`. HumanLean issue 3 records that `leanchecker` exit 0 does not reject a module whose proof is `sorry`, and that a replay needs the fix for lean4#14576. On Lean 4.36.0, `nanoda_bin` 0.4.17 was run on a `leanexport` of `NeonLean.Encoding` (see the GitHub section). `lean4lean` from that toolchain, pointed at the neon project, exits with "Use `lake exe lean4lean`", and neon-lean does not define that executable.

## GitHub

Public profile used only as the account record: login `faddat`, display name Jacob Gadikian, account created 2014-04-02, 528 public repositories (368 forks, 160 not forks). The profile bio is a blockchain SDK.

Inventory was the GitHub API (`users/faddat/repos`, 528 rows): name, description, created, pushed, stars, forks, language, fork flag. The only Lean repository that is not a fork is `neon-lean`. The only other Lean repository is the fork `open-math-agents`. No other repository description is a math, Lean, proof, or AI-solver research claim. `proofline-cli` is a fork of a pull-request review CLI. `social-proof-tez` is a 2019 Tezos experiment. Recent public events on the account (one page of 100) are 57 pushes and 32 creates on `faddat/open-math-agents`, and 11 pull-request events on `lefttosolve2/open-math-agents`.

`neon-lean` has nine commits, all on 2026-11-29, and no GitHub releases. `lake build` exited 0. Comment search finds no `sorry`, `native_decide`, `ofReduceBool`, or `axiom` outside the comment that says the theorems have zero `sorry`. The 81 axiom lines are 53 on all three allowed axioms, 25 on `propext` and `Quot.sound`, 2 on `propext`, and 1 with no axioms.

The README's RSA sentences match conditional theorems. `rsaRecoverKey_breaks_rsa` takes a `DIV` oracle. `DIV_k2_inP` is the slice `HasBoundedDivisor n 2`, which `hasBoundedDivisor_two_iff` rewrites as divisibility by 2. `relativization_barrier_NP_inter_coNP_ne_P` is an oracle separation for the project's `OracleDTM`. `relativization_collapse_DIV` is `⟨DIV, InP_Oracle_self DIV⟩`, and `InP_Oracle_self` is commented "Any oracle language O belongs to P^O". `ShubSmaleSmoothHard` is a `Prop`, not a theorem; the break of RSA is the implication under `¬ ShubSmaleSmoothHard`.

`neon-lean`'s tip is 2026-11-29. The bulk of the LTS merges are 2026-12-04 through 2026-12-07. A hash comparison of the twelve neon Lean files against the 3,424 LTS files was not needed to see they are different projects: neon is a complexity development with no `OMA.solution`, and the LTS files are `proofs/` and `reductions/` modules. The byte-identity that was checked is the one above, between the fork branch and the upstream merge of `mo-87914`.

Pushes recorded on the account in 2026-10 are 116 repositories, 112 of them forks. That month is a fork-timestamp cluster, separate from the December LTS merges.

## Methods and limitations

The scanner is `humanlean/faddat_audit.py`. It strips comments with the same helper as `humanlean audit`, then flags `sorry`, `admit`, `native_decide`, `ofReduceBool`, `implemented_by`, `@[extern]`, and a line-start `axiom`. The headline is the last theorem whose name ends in `solution`, otherwise `disproof`, otherwise `main`. Vacuity is a `True` conclusion, a `False` hypothesis, a hypothesis identical to the conclusion, an `Empty` or `Fin 0` binder, `by trivial`, or `sInf_empty` inside that headline proof. `by decide` as the entire headline proof fails a full-solution row as a special case.

Duplicates: exact proof text of length at least 80; normalized type-and-proof text of length at least 200, after replacing `OMA.…` names and numerals; shared remaining body of length at least 20,000. `duplicate_of` is the earliest row in the cluster by merge timestamp. The earliest row is not failed for being the source of the copies.

`sInf_empty` in `mo-16110` and `arxiv-2010.03340` is recorded in the vacuity column and left inconclusive. The first is the top element of an empty set of extended naturals. The second is one rewrite inside a longer proof.

Fidelity labels on files outside the 60, the 40, and the `by decide` list are `not_checked`. A file that was not passed to `tools/check.sh`, and that the static screen did not fail, is inconclusive. Inconclusive is not an acceptance.

The MathOverflow sample was not a second reading of every post. The Erdős sample uses formal-conjectures docstrings because the live site answered 403. `tools/check.sh` did not finish the queue of 699. Building `OMAReductions` fails fast when the parent module has no olean, which is the usual fault. An independent kernel was not run on any LTS file.

No comment, issue, star, or pull request was sent to Left to Solve or to `faddat`.
