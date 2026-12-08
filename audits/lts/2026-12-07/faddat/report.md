# faddat merged claims, audited 2026-12-07

This is an evidence audit of the 3,425 rows in `audits/lts/targets/faddat_2026-12-07.csv` (commit `6de18bc`). It does not open issues or comments on Left to Solve, and it does not say a mathematical statement is proved or disproved unless `tools/check.sh` accepted the file.

## Re-verification for filing (added 4:45 PM PST, Dec 7)

All re-reading was done at LTS commit `40fbd6ad3ef9900e387cde017af9d17c7429d658` (3:35 PM PST). The files are `review_ready.csv`, `review_ready.json`, `deep_dive.md`, and `deep_dive.csv`. Every row was re-read against its source, and each carries exactly one label: vacuous formalization, statement mismatch, degenerate witness, conditional result presented as unconditional, or known result labeled open. A finding is an erratum about a formal statement. It is not a disproof of the claimant's mathematics.

- Filing-ready: 102 claims, 4,651 points.
  - High confidence: 86 claims, 3,909 points.
  - Medium confidence: 16 claims, 742 points.
- By label:
  - statement mismatch: 66 claims, 3,123 points.
  - degenerate witness: 12 claims, 666 points.
  - vacuous formalization: 13 claims, 388 points.
  - known result labeled open: 11 claims, 474 points.
  - conditional result presented as unconditional: 0.
- The 324 fails in the headline below break down as follows:
  - 54 are top-level. 42 of them hold up on re-reading. The other 12 are excluded: false positives withdrawn, our open review PRs, or already `known` (see `deep_dive.md`).
  - 270 are LTS reduction steps whose fail came from a duplicate or special-case label. Those are not filing-ready defects, so they are not in `review_ready`.
- 60 of the filing-ready rows were inconclusive in the headline. They came from the template scan (`deep_dive.md` section b) and were then re-read one by one.
- Corrections to the Worst 15 list below:
  - `mo-290324`: the contradictory-bounds tag was wrong, and the row is withdrawn.
  - `arxiv-1908.10910`: same wrong tag, but the row is kept as a statement mismatch for a different reason.
- Updated evidence counts: 102 fail (filing-ready), 5 survive, and 3,318 inconclusive or not filing-ready. The inconclusive rows include 16 template-flagged rows that need a human read and 270 step fails with labels only.
- Kernel coverage is unchanged at 739 files (737 accepted). A rerun of 63 never-run `review_ready` files was in progress at commit time and has no results yet. The box is shared, and four other Lean jobs hold most of its 16 GB. The findings rest on reading each statement against its source, not on a proof failing; LTS CI already kernel-checked every merged file.
- Not already filed: no row is in `open_review.json` at the pin or on main as of 4:40 PM PST, and none has an open 0thernes review PR.

## Status after dedupe, and Lessons (added 5:30 PM PST, Dec 7)

The 102 `review_ready` entries were checked against open "Review:" issues and PRs on lefttosolve2/open-math-agents, with one GitHub search per id (query `in:title "<id>" Review`). The search covered issues and PRs. Titles that name a different id beginning with the same characters were dropped.

| Status | Entries | Points |
| --- | ---: | ---: |
| duplicate-existing-issue | 95 | 4,315 |
| filed (by Faddat War Room / MOGGGING: #225650, #225677, #225685) | 3 | 141 |
| rejected-not-a-flaw (mo-487358, mo-413049, mo-406790) | 3 | 139 |
| unverifiable (arxiv-1810.02015) | 1 | 56 |
| pending | 0 | 0 |

Genuinely new (filed or pending): 3 entries, 141 points. No new pending candidate remains, so `candidates_from_humanlean.csv` in the war-room folder holds only its header.

**arxiv-1908.10910, re-check against the paper.** The statement-mismatch finding stands.
- The LTS problem text and the paper's abstract both pose the long-standing open question: is there a regular Landsberg metric that is not Berwaldian?
- The formal statement is two scalar spray identities for the explicit Q(s) = p·√(1 − s²) + q·s on −1 < s < 1. The file's own header says they come from the proof of Theorem 4.11.
- Theorem 4.11 gives the Finsler metric metrizing a spray. It is a result in the paper's non-regular (singular) setting and does not settle the regular-unicorn question.
- CydeWeys's open review issue #197160 says the same thing: "Formalizes proved Theorem 4.11 spray derivative identities".
- The objection HumanLean knows about is to the earlier static `contradictory_bounds` tag, which was already withdrawn. The row's reason does not rely on that tag.
- The entry's status is `duplicate-existing-issue (#197160)`.

### Lessons

- Always dedupe against existing open "Review: <id>" issues and review PRs, not only against `content/open_review.json`. At the time of writing, the entries sat in review issues but had not yet landed in `open_review.json`. 95 of the 102 entries already had an open Review issue.
- Record the existing issue or PR number in a status column before handing anything to a filing bot.
- `gh search` shares the account's search rate limit with other agents on the box. A cached per-id review index, such as `/workspace/r2s/audit/work/review_issues.json`, is a good cross-check, but confirm its results with a live search.

## Headline

- Files in the target list: 3425.
- Fails: 324 claims, 2606 points.
- Survives every check that was applied (kernel accepted, no vacuity or copied proof, source comparison faithful): 6 claims, 274 points. Five of those are proofs. `mo-402224` is a disproof: the kernel accepted `OMA.disproof`.
- Inconclusive: 3095 claims, 111740 points.
- `tools/check.sh` accepted 737 of the 739 files it was run on. 1 run was killed (exit 137) and was not retried. 1 run faulted in the checker.
- Points on the failing rows, the points-at-risk total: 2606.

A fail means the file does not certify the named problem. It does not mean the negation of that problem was checked by the kernel, except where the builds column is `yes` and the file is a disproof of its own formal statement.

Every Erdős file with a path was kernel-accepted under the three allowed axioms. The fails in that front are copied proofs, contradictory bounds, or sampled statements that are not the problem on erdosproblems.com. A kernel-accepted file that was not compared with its source stays inconclusive.

## Per front

| Front | Claims | Points | Fails | Survives | Inconclusive | Kernel accepted | Kernel rejected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MathOverflow | 1900 | 87104 | 45 | 6 | 1849 | 100 | 0 |
| Erdős | 518 | 171 | 250 | 0 | 268 | 517 | 0 |
| arXiv | 440 | 24950 | 3 | 0 | 437 | 48 | 0 |
| OEIS | 423 | 2143 | 15 | 0 | 408 | 58 | 1 |
| formal-conjectures (other) | 127 | 165 | 10 | 0 | 117 | 13 | 0 |
| Open Problem Garden | 8 | 0 | 1 | 0 | 7 | 1 | 0 |
| Math.SE | 6 | 87 | 0 | 0 | 6 | 0 | 0 |
| Wikipedia | 3 | 0 | 0 | 0 | 3 | 0 | 0 |

## Worst 15

Each item is a file this audit failed, with the commit named in the target list (or the pinned HEAD when that list has no merge commit) and a line from the file.

### 1. `wpc-final-state-conjecture`

- Path: `proofs/wpc-final-state-conjecture.lean`
- Commit: `bede7d579c09bd39deb84eb4bae58fa4d5fa2011`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/bede7d579c09bd39deb84eb4bae58fa4d5fa2011/proofs/wpc-final-state-conjecture.lean
- Verdict: fails. Fidelity: misformalised. Vacuity: degenerate_countermodel.
- Builds: yes. Axioms: OMA.disproof: propext, Classical.choice, Quot.sound.
- Quote: `by intro h obtain ⟨s, hs, _⟩ := h ⟨Unit, fun _ => True, fun _ => True, fun _ => True, fun _ _ => False⟩ () ⟨trivial, trivial, trivial⟩ exact hs`

### 2. `arxiv-2010.03340`

- Path: `proofs/arxiv-2010.03340.lean`
- Commit: `f83409965c8c117509755e6485a57b100fbf9bd9`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/f83409965c8c117509755e6485a57b100fbf9bd9/proofs/arxiv-2010.03340.lean
- Verdict: fails. Fidelity: unchecked. Vacuity: sinf_empty;real_sinf_empty.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `arith rw [Filter.limsup_eq, hempty, Real.sInf_empty] positivity · intro j simp only rw [hstep] refine ⟨?_, hkG j⟩ have : timeGrid L η (k j) ≤ timeGrid L η (k j + 1) := by`

### 3. `mo-202553`

- Path: `proofs/mo-202553.lean`
- Commit: `53cee6bdcc2c31f12d3ab8ce105a5a607851ef97`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/53cee6bdcc2c31f12d3ab8ce105a5a607851ef97/proofs/mo-202553.lean
- Verdict: fails. Fidelity: misformalised. Vacuity: degenerate_countermodel.
- Builds: yes. Axioms: OMA.disproof: propext, Classical.choice, Quot.sound.
- Quote: `by intro h have h1 := h ℚ ℚ Empty ⊥ (fun i => i.elim) (fun i => i.elim) have h2 : (1 : ℚ) ∈ OMA.S_mo_202553.closureIdeal (⊥ : Ideal ℚ) (⨆ j : Empty, (fun i => i.elim) j) := by intro s hs rw [Ideal.mem_bot] at hs exact ⟨1`

### 4. `mo-248720`

- Path: `proofs/mo-248720.lean`
- Commit: `6610855331f365cbeb0a72509183322e040b6804`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/6610855331f365cbeb0a72509183322e040b6804/proofs/mo-248720.lean
- Verdict: fails. Fidelity: misformalised. Vacuity: degenerate_countermodel.
- Builds: yes. Axioms: OMA.disproof: propext, Classical.choice, Quot.sound.
- Quote: `by intro h let _ : MulAction Circle Empty := { smul := fun _ x => x, one_smul := fun _ => rfl, mul_smul := fun _ _ _ => rfl } let _ : ChartedSpace (EuclideanSpace ℝ (Fin 0)) Empty := ChartedSpace.empty _ _ have : IsManif`

### 5. `mo-102700`

- Path: `proofs/mo-102700.lean`
- Commit: `b06bffd41dd2774340c7e5eb05d62e73f03f46cc`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/b06bffd41dd2774340c7e5eb05d62e73f03f46cc/proofs/mo-102700.lean
- Verdict: fails. Fidelity: misformalised. Vacuity: degenerate_countermodel.
- Builds: yes. Axioms: OMA.disproof: propext, Classical.choice, Quot.sound.
- Quote: `by intro h have hl : OMA.S_mo_102700.LocallyStrictlyContractible (ULift Empty) := by intro p exact (ULift.down p).elim obtain ⟨U, -, -, r, -, -⟩ := h (ULift Empty) hl PUnit (fun x => (ULift.down x).elim) (Topology.IsEmbe`

### 6. `mo-187176`

- Path: `proofs/mo-187176.lean`
- Commit: `738292ddcd836e8467721a1ea93e4ad3e7976a05`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/738292ddcd836e8467721a1ea93e4ad3e7976a05/proofs/mo-187176.lean
- Verdict: fails. Fidelity: misformalised. Vacuity: degenerate_countermodel.
- Builds: yes. Axioms: OMA.disproof: propext, Classical.choice, Quot.sound.
- Quote: `by intro h obtain ⟨A, tA, ⟨J, ⟨e⟩⟩, hA⟩ := h Empty ⟨Bool, inferInstance, ⟨Homeomorph.empty⟩⟩ haveI : IsEmpty A := ⟨fun a => (e.symm (fun _ => a)).elim⟩ exact hA ⟨Empty, inferInstance, Bool, inferInstance, ⟨Homeomorph.emp`

### 7. `arxiv-1908.10910`

- Path: `proofs/arxiv-1908.10910.lean`
- Commit: `c375019384c7927301a086a5de8b1dacdb2e6e71`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/c375019384c7927301a086a5de8b1dacdb2e6e71/proofs/arxiv-1908.10910.lean
- Verdict: fails. Fidelity: unchecked. Vacuity: contradictory_bounds.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `s needs > 1 and < 1 s needs > 1 and < 1`

### 8. `mo-290324`

- Path: `proofs/mo-290324.lean`
- Commit: `8b901f9df6ab8e7b48ac9020df4e3c5e61279e88`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/8b901f9df6ab8e7b48ac9020df4e3c5e61279e88/proofs/mo-290324.lean
- Verdict: fails. Fidelity: unchecked. Vacuity: contradictory_bounds.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `b needs > 1 and < 0 b needs > 1 and < 0`

### 9. `arxiv-2002.03957`

- Path: `proofs/arxiv-2002.03957.lean`
- Commit: `8b901f9df6ab8e7b48ac9020df4e3c5e61279e88`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/8b901f9df6ab8e7b48ac9020df4e3c5e61279e88/proofs/arxiv-2002.03957.lean
- Verdict: fails. Fidelity: special case. Vacuity: numeric_as_solution.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `theorem OMA.solution := by decide`

### 10. `oeis-a131396`

- Path: `proofs/oeis-a131396.lean`
- Commit: `8d9ef763d4ada65196ce279905561f7fbf54f641`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/8d9ef763d4ada65196ce279905561f7fbf54f641/proofs/oeis-a131396.lean
- Verdict: fails. Fidelity: trivialised. Vacuity: trivial_main.
- Builds: yes. Axioms: OMA.solution: [].
- Quote: `by intro _ exact trivial`

### 11. `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R3.H2.R1.H2.R41.H2`

- Path: `proofs/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R3.H2.R1.H2.R41.H2.lean`
- Commit: `e7cbe9b7c237dd9f5beb9358520616e21f288854`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/e7cbe9b7c237dd9f5beb9358520616e21f288854/proofs/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R3.H2.R1.H2.R41.H2.lean
- Verdict: fails. Fidelity: unchecked. Vacuity: contradictory_bounds.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `H4 q needs ≥ 3604481 and < 1899 H4 q needs ≥ 3604481 and < 1899 same normalized proof body as Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H1.R2.H1.R1.H1.R1.H1.R41.H2`

### 12. `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4.R1.H4.R1.H2.R1.H3.R1.H1.R1.H1.R1.H1.R1.H1.R1.H1`

- Path: `proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4.R1.H4.R1.H2.R1.H3.R1.H1.R1.H1.R1.H1.R1.H1.R1.H1.lean`
- Commit: `35335283a1e5fc5ed44d12e1fc9d52ed86233d35`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/35335283a1e5fc5ed44d12e1fc9d52ed86233d35/proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4.R1.H4.R1.H2.R1.H3.R1.H1.R1.H1.R1.H1.R1.H1.R1.H1.lean
- Verdict: fails. Fidelity: special case. Vacuity: contradictory_bounds.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `H2 q needs > 1000000 and ≤ 1000000 H2 q needs > 1000000 and ≤ 1000000 same normalized proof body as Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H1.R1.H2.R1.H2.R2.H2.R1.H1`

### 13. `mo-487358`

- Path: `proofs/mo-487358.lean`
- Commit: `47ae55e5fdd6f09586a795bdc808fb98d89ed5df`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/47ae55e5fdd6f09586a795bdc808fb98d89ed5df/proofs/mo-487358.lean
- Verdict: fails. Fidelity: unchecked. Vacuity: empty_domain.
- Builds: yes. Axioms: OMA.solution: [].
- Quote: `by refine ⟨⟨Sum.inl ()⟩, ⟨fun x => x.elim, rfl⟩, ?_⟩ rintro ⟨s, hs⟩ rcases s with u | e · cases u; exact absurd hs (by decide) · exact e.elim`

### 14. `mo-382088`

- Path: `proofs/mo-382088.lean`
- Commit: `3c53b2bfd04b3cab5043bb573187707763b366b1`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/3c53b2bfd04b3cab5043bb573187707763b366b1/proofs/mo-382088.lean
- Verdict: fails. Fidelity: special case. Vacuity: numeric_as_solution.
- Builds: yes. Axioms: OMA.solution: propext, Quot.sound.
- Quote: `theorem OMA.solution := by norm_num`

### 15. `mo-230428`

- Path: `proofs/mo-230428.lean`
- Commit: `170170d888efacefc21de698f9a2d81952415d56`
- Link: https://github.com/lefttosolve2/open-math-agents/blob/170170d888efacefc21de698f9a2d81952415d56/proofs/mo-230428.lean
- Verdict: fails. Fidelity: special case. Vacuity: numeric_as_solution.
- Builds: yes. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.
- Quote: `theorem OMA.solution := by decide`

## Duplicate clusters

219 files repeat another file's normalized proof body. 57 clusters. The id in the first column is the copy the others point at.

| Copies besides the first | First problem id | Other ids |
| ---: | --- | --- |
| 51 | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H1.R2.H1.R1.H1.R1.H1.R41.H3` | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H3.R1.H3.R2.H2.R41.H3`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H2.R1.H2.R1.H1.R1.H1.R41.H3`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H2.R1.H2.R1.H1.R1.H2.R41.H3`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R3.H3.R1.H2.R41.H3`, +47 |
| 32 | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H3.R1.H3.R2.H1.R41.H1` | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H3.R1.H3.R2.H3.R41.H1`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H1.R1.H2.R1.H3.R41.H1`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H2.R1.H2.R1.H1.R1.H1.R41.H1`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R3.H3.R1.H2.R41.H1`, +28 |
| 30 | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H1.R2.H1.R1.H1.R1.H1.R41.H2` | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H1.R2.H1.R1.H1.R1.H4.R41.H2`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R3.H3.R1.H2.R41.H2`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R3.H3.R1.H2.R41.H2`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H3.R1.H1.R2.H1.R1.H3.R41.H2`, +26 |
| 10 | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H1.R1.H2.R1.H2.R2.H2.R1.H1` | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H1.R2.H1.R2.H1.R2.H2.R1.H1`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R3.H2.R2.H4.R1.H1`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H3.R1.H2.R1.H3.R1.H2.R1.H1.R1.H1`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4.R1.H4.R1.H2.R1.H3.R1.H1.R1.H1.R1.H1.R1.H1.R1.H1`, +6 |
| 6 | `Erdos1052.erdos_1052.R2.H2.R1.H3.R3.H1.R3.H1.R2.H2` | `Erdos1052.erdos_1052.R2.H2.R1.H3.R3.H1.R3.H2.R2.H2`, `Erdos1052.erdos_1052.R2.H2.R1.H3.R3.H1.R3.H3.R2.H2`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R1.H1.R2.H1.R2.H2`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R2.H1.R1.H1.R2.H2`, +2 |
| 6 | `Erdos1052.erdos_1052.R2.H1.R1.H1.R2.H1.R1.H1.R3.H3` | `Erdos1052.erdos_1052.R2.H1.R1.H1.R3.H1.R2.H3.R3.H3`, `Erdos1052.erdos_1052.R2.H1.R1.H1.R3.H1.R3.H3.R3.H3`, `Erdos1052.erdos_1052.R2.H1.R1.H1.R3.H2.R1.H3.R3.H3`, `Erdos1052.erdos_1052.R2.H1.R1.H1.R3.H2.R2.H3.R3.H3`, +2 |
| 4 | `Erdos1052.erdos_1052.R2.H2.R1.H3.R3.H1.R3.H1.R2.H1` | `Erdos1052.erdos_1052.R2.H2.R2.H2.R1.H1.R1.H1.R1.H1.R2.H1`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R1.H1.R2.H1.R2.H1`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R3.H1.R1.H1.R2.H1`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R3.H1.R3.H2.R2.H2.R2.H1` |
| 4 | `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R4.H1.R2.H1.R2.H2.R1.H1` | `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R1.H1.R1.H2.R1.H2.R1.H1`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H1.R2.H2.R1.H1.R2.H1`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H2.R1.H2.R2.H2.R1.H2.R1.H1`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R3.H1.R2.H2.R1.H1.R3.H1` |
| 4 | `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R1.H1.R2.H1.R3.H3` | `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R4.H1.R1.H1.R2.H2.R1.H3`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H1.R3.H1.R1.H1.R1.H3`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H2.R2.H1.R2.H3`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R3.H1.R2.H2.R1.H1.R2.H2.R1.H2.R2.H3` |
| 4 | `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R1.H1.R2.H1.R3.H2` | `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R4.H1.R1.H1.R2.H2.R1.H2`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H1.R2.H2.R1.H1.R2.H2`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H2.R1.H2.R3.H1.R2.H2`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H2.R3.H1.R1.H1.R1.H2.R2.H2` |
| 3 | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4.R3.H2.R3.H3.R1.H3.R3.H2` | `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H4.R3.H2.R3.H3.R1.H4.R3.H2`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H4.R1.H2.R2.H1.R3.H2`, `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H4.R1.H2.R2.H3.R3.H2` |
| 3 | `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R1.H3.R2.H2.R3.H3` | `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R2.H2.R1.H2.R1.H1.R3.H3`, `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R2.H2.R1.H2.R1.H2.R3.H3`, `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R3.H2.R2.H2.R3.H3` |
| 3 | `Erdos101.erdos_101.R3.H2.R1.H2.R2.H1.R1.H3.R2.H2` | `Erdos101.erdos_101.R3.H2.R2.H2.R2.H2.R2.H3.R2.H2`, `Erdos101.erdos_101.R3.H2.R3.H2.R2.H2.R2.H3.R2.H2`, `Erdos101.erdos_101.R3.H2.R3.H2.R3.H3.R2.H2.R2.H2` |
| 3 | `Erdos1052.erdos_1052.R2.H2.R2.H2.R1.H1.R1.H1.R1.H1.R2.H3` | `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R2.H1.R1.H1.R2.H3`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R2.H1.R1.H2.R2.H3`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R3.H1.R1.H1.R2.H3` |
| 3 | `mo-72699.R1.H2` | `oeis-a047239.R1.H2`, `oeis-a059100.R1.H2`, `oeis-a076874.R1.H2` |
| 2 | `WeierstrassCurve.Affine.Rat.weakBSD.R1.H2.R2.H1.R1.H1.R1.H2` | `WeierstrassCurve.Affine.Rat.weakBSD.R1.H3.R4.H2.R1.H1.R1.H2`, `WeierstrassCurve.Affine.Rat.weakBSD.R3.H1.R1.H2` |
| 2 | `Erdos1052.erdos_1052.R2.H2.R2.H1.R2.H1.R1.H1.R2.H2.R1.H1` | `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R2.H1.R1.H2.R4.H1`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R1.H1.R2.H2.R3.H2.R1.H1` |
| 2 | `Erdos1052.erdos_1052.R2.H1.R1.H1.R2.H2.R1.H1.R2.H1.R1.H1.R2.H3` | `Erdos1052.erdos_1052.R2.H1.R1.H2.R2.H1.R1.H2.R1.H2.R1.H1.R2.H3`, `Erdos1052.erdos_1052.R2.H1.R1.H2.R2.H1.R1.H2.R1.H2.R1.H2.R2.H3` |
| 2 | `Erdos101.erdos_101.R1.H1.R2.H2.R3.H4.R3.H4.R1.H1` | `Erdos101.erdos_101.R3.H2.R1.H2.R1.H2.R1.H3.R2.H2.R1.H1`, `Erdos101.erdos_101.R3.H2.R1.H2.R3.H2.R3.H3.R1.H2.R1.H1` |
| 2 | `Erdos101.erdos_101.R1.H1.R2.H2.R1.H2.R1.H3.R2.H2.R2.H1` | `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R1.H3.R2.H2.R3.H1`, `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R2.H2.R1.H2.R1.H2.R3.H1` |
| 2 | `Erdos101.erdos_101.R1.H2.R2.H2.R3.H2.R2.H3.R3.H4` | `Erdos101.erdos_101.R1.H2.R3.H2.R1.H2.R3.H3.R2.H2`, `Erdos101.erdos_101.R1.H2.R3.H2.R1.H2.R3.H3.R3.H4` |
| 2 | `Erdos1052.erdos_1052.R2.H1.R1.H1.R3.H2.R1.H3.R3.H2` | `Erdos1052.erdos_1052.R2.H2.R1.H2.R2.H1.R3.H2.R2.H3`, `Erdos1052.erdos_1052.R2.H2.R1.H2.R2.H2.R3.H2.R3.H2` |
| 2 | `Erdos1052.erdos_1052.R2.H2.R3.H1.R3.H1.R3.H1.R2.H2.R3.H1` | `Erdos1052.erdos_1052.R2.H2.R3.H1.R3.H1.R3.H1.R3.H2.R3.H1`, `Erdos1052.erdos_1052.R2.H2.R3.H1.R3.H1.R3.H2.R3.H2.R3.H1` |
| 2 | `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H1.R3.H1.R1.H1.R1.H1` | `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H2.R1.H2.R3.H1.R2.H1`, `Erdos142.erdos_142.variants.lower.R2.H1.R1.H2.R2.H1.R2.H2.R2.H1.R2.H1` |
| 2 | `mo-34669.R1.H1` | `oeis-a036262.R1.H1`, `oeis-a089582.R1.H1` |

## Points at risk

2606 points sit on rows whose verdict is fails. 111740 points sit on inconclusive rows and are not counted in that total. 274 points sit on rows that survived.

## Source comparison

Sixty Erdős files and forty MathOverflow files were compared with the problem text. The Erdős draw is `random.Random(20261207)` after the rows whose target-list status starts with proved or disproved. It is a draw of files, so problems with many reduction steps, especially 1052, appear more than once. The MathOverflow draw uses the same seed and keeps mo-218929, mo-202553, and mo-230428 in the forty. erdosproblems.com returned HTTP 403 from this host. The problem text and the `problem-text` id were read from Wayback Machine snapshots dated between 2026-07-09 and 2026-11-29. MathOverflow text was read from the Stack Exchange API.

Seeded comparison: 100 files.
- faithful: 6.
- weakened: 12.
- special case: 70.
- misformalised: 11.
- trivialised: 1.
Erdős sample: 60, of which 0 faithful. MathOverflow sample: 40, of which 6 faithful.
Other files carry a fidelity label only because a static pattern already quoted the mismatch: a decide-only proof, a trivial proof, or a degenerate countermodel.

A file whose statement was compared and was not faithful fails, whether or not the kernel accepted the formal statement.

## Problems the target list marks proved or disproved

- Problem 6. The target list says `proved (Lean) (2026-08-23)`. The Wayback snapshot of https://www.erdosproblems.com/6 has `problem-text` id `neutral`, not `solved`. The page asks whether infinitely many prime gaps satisfy `d_n < d_{n+1} < d_{n+2}`. The files here are reduction steps. One comment begins `Reuses the Bombieri-Vinogradov`. Another is a Siegel–Walfisz port. The merge dates in the target list are in December 2026, after that August string. These steps do not restate the three-gap claim, and the archived page does not mark the problem solved.
- Problem 90, `Erdos90.erdos_90.variants.sawin_explicit.R2.H1`. The target list says `disproved (Lean) (2026-06-07)`. The Wayback snapshot of https://www.erdosproblems.com/90 has `problem-text` id `neutral`. The page asks whether n points determine at most `n^{1+O(1/log log n)}` unit distances. `proofs/Erdos90.erdos_90.variants.sawin_explicit.R2.H1.lean` proves hypothesis H1 by `intro h; refine h.mono`. That is a monotonicity step. It is not a kernel-checked disproof of the unit-distance bound.

## Pace

Dated merges: 3141. Undated rows (no merge timestamp in the target list): 284.
First dated merge: 2026-11-27T07:00:24-05:00. Last: 2026-12-07T11:22:45+00:00.
Merges per UTC day:

- 2026-11-27: 1
- 2026-11-28: 2
- 2026-11-29: 5
- 2026-11-30: 6
- 2026-12-01: 4
- 2026-12-02: 1
- 2026-12-04: 103
- 2026-12-05: 360
- 2026-12-06: 2311
- 2026-12-07: 348

Busiest hours (UTC):

- 2026-12-06 15:00: 306
- 2026-12-06 21:00: 221
- 2026-12-06 10:00: 183
- 2026-12-06 16:00: 181
- 2026-12-06 07:00: 169

## Methods and limitations

- Checkout read: `8b901f9df6ab8e7b48ac9020df4e3c5e61279e88` of `lefttosolve2/open-math-agents`, catalog upstream `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, toolchain `leanprover/lean4:v4.33.1`.
- A seeded sample of 17 merge-commit blobs matched the blob at that HEAD. Three further lookups were refused with HTTP 429. Files without a merge sha were read at HEAD. The target list is commit `6de18bc`.
- Static scan covered every `lean_path` that exists: comment-stripped `sorry` and `admit`; `axiom`, `native_decide`, `Lean.ofReduceBool`, `implemented_by`, `extern`; `trivial` as the whole `OMA.solution` proof; `True` conclusions; `False` hypotheses; a hypothesis identical to the conclusion; contradictory numeric bounds on one variable; quantification over `Empty`, `PEmpty`, or `Fin 0`; `Real.sInf_empty` and `Nat.sInf_empty`; a pending full-solution proof that is only `by decide` or `by norm_num`; a short disproof whose countermodel is `Empty` or a constantly-false field; normalized proof-body hashes.
- Typecheck queue (733 files): every Erdős row, open `erdosproblems_status` first, then every file with a static flag, then 150 files drawn from MathOverflow (70), arXiv (40) and OEIS (40) with `random.Random(20261207)`. The draw is recorded as seed 20261207.
- `tools/check.sh` compiles the file and runs `#print axioms`. Allowed axioms are `propext`, `Classical.choice`, and `Quot.sound`. Anything else is a rejection by that script.
- `leanchecker` in Lean v4.33.1 replays a compiled `.olean`. Issue #3 records that the same exit 0 does not reject `sorry`, so a leanchecker exit code is not an independent proof. `nanoda_bin` and `lean4lean` are not in the v4.33.1 toolchain this checkout uses. The attempt is in the notes below.
- Fidelity labels other than `unchecked` come from a comparison of the Lean statement with the source page, or from a static pattern that already quotes the mismatch (a decide-only proof, a degenerate countermodel). `unchecked` means this audit did not compare that file to the source text.
- Inconclusive is the label when the kernel was not run, the checker faulted, or the statement was not compared to the source. It is not a pass.
- Comments in the Lean file are not evidence that the kernel accepted the file. LTS's own `lean4_status` string is not re-used as a kernel result.
- This audit criticizes files. It does not infer a motive.

- lake env leanchecker OMAStatements.S_mo_218929 exited 0 under Lean v4.33.1. That module is copied from statements/mo-218929.lean, whose theorem main is by sorry. The same exit 0 is the limitation recorded in HumanLean issue #3: leanchecker replays an olean and does not reject sorry. nanoda_bin and lean4lean are not in the v4.33.1 toolchain, and the pinned formal-conjectures commit does not depend on them. No second kernel is claimed.
- A sample of 17 merge-commit blobs, drawn with random.Random(20261207), matched the blob at HEAD 8b901f9df6ab8e7b48ac9020df4e3c5e61279e88. Three further GitHub content lookups returned HTTP 429.
- After the seeded queue finished, the six MathOverflow files whose statements had been called faithful were passed to tools/check.sh as well. They were not part of the original 733.

