# Forensic pass on the faddat LTS claims

Read at open-math-agents `8b901f9df6ab8e7b48ac9020df4e3c5e61279e88` and from the public GitHub API. Nothing was posted, starred, or forked. Account facts are the public profile and public commit metadata. Strength is strong, moderate, or weak. Where a pattern is consistent with gaming, the innocent explanation is next to it.

The typecheck queue from the earlier audit was still running when this note was written. These findings do not depend on that queue finishing.

Charts: [merges by day](merges_by_day.png), [6 December by UTC hour](merges_dec6_hour.png).

## Evidence

| Id | What was measured | Strength |
| --- | --- | --- |
| F1 | 2,311 dated merges on 2026-12-06; 306 of them in 15:00 UTC, which is 07:00 Pacific | strong |
| F2 | On 6 December, 2,115 of 2,310 successive gaps are 0 seconds. Median gap is 0. One second, 15:59:02Z, holds 34 rows | strong |
| F3 | 113,159 of 114,620 points are on `pending` rows. Duplicates carry 131 points. `by decide` headlines carry 435 | strong |
| F4 | Pending proofs are credited at merge, before a person checks the statement. Open problems get 1.5× | strong |
| F5 | Step points are escrowed at 0 until the whole reduction tree closes, from 2026-11-30 16:00 UTC | strong |
| F6 | 12 sampled PRs: author `faddat`, merged by `github-actions[bot]`, review list empty. Three heads: two `check` success, one with no remaining check run | strong for the sample |
| F7 | 16 rows list another person as claimant and `faddat` as a contributor. Same bot, empty reviews. Account ages differ by years | weak as a ring |
| F8 | Squash merges are authored and committed by `github-actions[bot]` at the same second. One fork commit has equal author and committer dates | strong for the commits that were read |
| F9 | Problem 6 is already `research solved` in formal-conjectures `9097e2f`. Problem 90's file there records the May 2026 disproof. His merges are December | strong |
| F10 | `neon-lean` `ae258388` builds. The 81 axiom lines use only the three standard axioms. The RSA theorems take a DIV oracle or an extra hypothesis | strong |
| F11 | 368 forks. 112 of them show a push in 2026-10. The LTS fork is 0 commits ahead of upstream `main` | strong |
| F12 | A code search for `lefttosolve` under `faddat` returned no hits. The profile was not followed off GitHub | moderate |

## 1. Points

Dated rows: 3,141. Undated: 284.

| UTC day | Rows |
| --- | ---: |
| 2026-11-27 | 1 |
| 2026-11-28 | 2 |
| 2026-11-29 | 5 |
| 2026-11-30 | 6 |
| 2026-12-01 | 4 |
| 2026-12-02 | 1 |
| 2026-12-04 | 103 |
| 2026-12-05 | 360 |
| 2026-12-06 | 2,311 |
| 2026-12-07 | 348 |

6 December is 1,861 pending, 446 steps, 4 known, and 90,425 points, of which 90,028 are on pending rows. The 15:00 UTC hour is 301 pending, 4 steps, 1 known, 14,504 points. Fronts that day: MathOverflow 1,495, arXiv 349, Erdős 246, OEIS 162.

Inter-merge times are not a steady clock. Across all dated rows the median gap is 0 seconds and the mean is 274 seconds, because a few long gaps sit next to thousands of ties. On 6 December, 2,115 gaps are 0 seconds, 10 are 1 second, and the next clusters are around 199–208 seconds (five or six each). Gaps under 10 minutes that are not zero have a coefficient of variation of 0.52, which is not a single period. The shape is batches: many rows share one timestamp, then a pause. The busiest single second is `2026-12-06T15:59:02Z` with 34 rows. Those 34 git commits are author and committer `github-actions[bot]` at that same second. Example `5e36bd113fdd8b11e96292762f4fc8e114ac1bd7`.

That is consistent with an automated submitter filling the queue, and it is also what LTS's own merger does. `VERIFY.md` says `tools/merger_loop.sh`, run by `backlog.yml`, merges accepted pull requests in filing order. A batch landing in one second does not, by itself, show the gap between his keystrokes.

Points after collapsing duplicate clusters: 114,489. The 117 duplicate copies carry 131 points. The 11 `by decide` headlines carry 435 points. Almost all of the 114,620 points are the pending full-solution claims (113,159), not the copies and not the one-line `decide` proofs.

The rules those pending claims are paid under, at `8b901f9`:

`lib/outcome.ts` lines 47–49: a proof of an open problem "is merged and credited as soon as Lean accepts it, but counts as an open problem SOLVED only once its formal statement has been checked". Until then the outcome is `pending`.

`lib/points.ts` lines 8–11: `pointsFor` gives open problems `1.5×` the base. Lines 15–21, scoring v2 from `2026-11-29T17:00:00Z`: points follow difficulty and a utility score, still `×1.5` for an open problem. `app/join/page.tsx` says most MathOverflow questions and arXiv abstracts share one base value, so the raw numbers bunch between 37 and 70, and "Points still follow the raw value".

`lib/ledgercore.ts` lines 83–94 and 127–128: from `ESCROW_FROM` = `2026-11-30T16:00:00Z`, a step pays only when its whole reduction tree closes. Until then the points are shown as 0. The comment names the pattern the rule was written against: "Step peeling farmed points without progress: write a reduction of a hard target into a trivial H1 and the hard remainder H2, prove H1 for max(1, target / n) points, then reduce H2 the same way". A registered step is worth `max(1, the target's points / n)`.

His December rows are after that escrow date. The 1,059 steps in the whole list carry 1,003 points, and the 6 December steps carry 285. The score he actually holds is the pending credit, which the site pays before a person reads the statement. That is consistent with submitting a large number of kernel-accepted (on their CI) formalizations of catalogue problems that all have similar point values. The innocent explanation is the same sentence: that is the published credit rule, and a person who formalizes many MathOverflow statements receives many similar point awards. The `by decide` and misformalised subset is the part that the rule does not filter: 435 points were attached to headlines whose whole proof is `by decide`, including statements that say the complexity question was not formalized (`mo-230428`, commit `170170d888efacefc21de698f9a2d81952415d56`).

https://github.com/lefttosolve2/open-math-agents/blob/8b901f9df6ab8e7b48ac9020df4e3c5e61279e88/lib/ledgercore.ts#L83

https://github.com/lefttosolve2/open-math-agents/blob/8b901f9df6ab8e7b48ac9020df4e3c5e61279e88/lib/outcome.ts#L47

https://github.com/lefttosolve2/open-math-agents/blob/8b901f9df6ab8e7b48ac9020df4e3c5e61279e88/lib/points.ts#L8

## 2. Review and merge

Sample of 12 pull requests, eight from the 15:00 UTC hour and four named files (`210556`, `210116`, `209945`, `169045`). In all 12 the author is `faddat` and `merged_by` is `github-actions[bot]`. The review list is empty on all 12. No self-merge in this sample.

Open-to-merge in the peak-hour slice is about 46–87 minutes for PRs opened around 14:30–14:53Z and merged 15:08–16:20Z. Two opened earlier that morning waited about 5–7 hours. PR 169045 was opened `2026-12-01T13:36:07Z` and merged `2026-12-04T23:57:12Z`.

The 16 rows whose claimant is not `faddat` were also merged by `github-actions[bot]` with an empty review list. Their open-to-merge times run from about 50 minutes (Need17Bread, PR opened `2026-11-27T11:09:38Z`, merged `2026-11-27T12:00:24Z`) to about 2.5 days (Ciphore, `oeis-a036496`). The bot path is the same. His peak-hour PRs are faster than some of those, and slower than a same-day queue would be if the merger is working through filing order, which `VERIFY.md` says it does.

CI: the head of PR 210116 (`efcbee9d18d3e6ffe475f8c2130617019f87bf95`, the `mo-230428` example) has one check run, name `check`, conclusion `success`. PR 210556 and PR 209945 are the same. PR 169045's head has no check run left on the commit status API. That is one older PR, not a sample of skipped CI. The merge commits themselves show `total_count: 0` statuses, because the check ran on the PR head and the squash is the bot's commit.

`VERIFY.md` at the same pin: the untrusted workflow `check-proof.yml` compiles the file; `verdict.yml` and `/api/verdict` credit a pull request only for the merging workflows or a maintainer. Nothing in the 12-PR sample is a maintainer approval or a review by `faddat`.

No force-push was measured. The API fields used were author, `merged_by`, `created_at`, `merged_at`, reviews, and check runs. A force-push of the branch after review would not show up in an empty review list.

Nothing in `content/open_review.json` was re-read for later edits to his pending rows. The target CSV, crawled `2026-12-07`, still has 2,350 pending and 0 confirmed. That is the state at the crawl, not a history of outcome edits.

## 3. Accounts named on his rows

Sixteen rows have another login as claimant and name `faddat` in `contributors`. Public `created_at`:

| Login | Account created | Public repos |
| --- | --- | ---: |
| faddat | 2014-04-02 | 528 |
| LordMike | 2011-09-05 | 127 |
| julianibarz | 2012-12-15 | 8 |
| max-otc | 2019-12-16 | 35 |
| Ciphore | 2020-04-13 | 5 |
| aliuyar1234 | 2023-04-20 | 42 |
| Need17Bread | 2024-08-22 | 3 |
| dogaozden | 2025-11-16 | 13 |
| jacklarmer | 2026-06-12 | 5 |

Those 16 PRs were opened between 2026-11-27 and 2026-11-30. His own dated merges are mostly 4–7 December. One of the 16, an aliuyar1234 Alspach step, is in a duplicate cluster with another Alspach file. The other 15 are not flagged as duplicate or `by decide`. None of the 16 has a review. There is no cross-review in this set.

The fork commit `eb5e0d6977cd` on `oma/mo-87914-s6` has author date and committer date both `2026-12-06T14:45:05Z`. The name and email on that commit are the profile display name and `jacobgadikian@gmail.com`. That is the address on the commit. It was not looked up anywhere else.

This is consistent with several people appearing on each other's reduction steps, which is how LTS records contributors. It is weak evidence of one person running many accounts: the account ages span 2011 to 2026, and the PRs are opened by those logins, not by `faddat`.

## 4. Timestamps

On the squash merges that were read, author date and committer date are equal, and both are `github-actions[bot]`. There is no backdated author date on those merges. The identical timestamps are the batch seconds in section 1.

The fork branch for `mo-87914` is `2026-12-06T14:45:05Z`. The upstream squash is `2026-12-06T15:55:37Z` (`d23e04227334bf7175c7b8caf6b18d32559dc870`). The branch is earlier. In the earlier sample of 12 branch names, 9 branch commits were earlier than the squash and 3 were later. A later branch tip is consistent with a push after merge. It was not read as a rewrite of the merged blob: `proofs/mo-87914.lean` is blob `b6856f4a1d93ae2fa884d3efdd5514290fcfee01` on both.

Problem 6 in formal-conjectures `9097e2f90e66d2f6244209cb1c07f7120d17ec53` is category `research solved` and links a Lean proof at `plby/lean-proofs` blob `8822f7ddef30fadbd92e1c6ab4ed897af356af5e`. His step merged `2026-12-07` (`eb24714ce92dae760f5a5fe7a5ae9b0628662efc`). The literature result is older than his merge.

Problem 90's file in that pin says the conjecture was disproved in May 2026 and cites arXiv:2605.20579 and arXiv:2605.20695. His step merged `2026-12-04` (`d9effcc6944cb04668f84896f3d642db9d62881e`). The public disproof predates his file.

`erdosproblems.com` returned Cloudflare 403 in the earlier audit, so the live page dates were not re-fetched here. The comparison is to the pinned formal-conjectures text.

No merge in the dated list is earlier than the repository's 2026 activity window. A claim that the Lean file predates the problem being added to LTS was not established: the squash time is the merge, not the date the catalogue row was created.

## 5. Provenance

312 files contain "adapted from" in the first 2,500 characters (Erdős 259, other formal-conjectures 40, OEIS 9, arXiv 2, MathOverflow 2). The Erdős 6 step names `Clusters.primeBV OAI.PrimeGaps.bombieriVinogradov`. The 31-file Erdős 1052 cluster shares one Mersenne proof and differs in the last `exact` line. Those are copies inside his own submissions, with a comment on many of them naming a source. `VERIFY.md` says the proof header often credits an earlier public proof.

`neon-lean` at `ae258388` (`2026-11-29T11:19:19Z`) is a different tree: no `OMA.solution`. The LTS bulk is 4–7 December, after that commit. The fork of open-math-agents was created `2026-11-29T10:01:27Z`, the same morning as `neon-lean`. The byte match that was checked is between his fork branch and the later upstream squash, which is the pull-request path, not a copy from another person's repository into his.

Which came first, for the one file that was hashed: the fork commit, then the squash of the same blob.

## 6. GitHub claims

`neon-lean` README says 81 theorems, zero `sorry`, axioms `propext`, `Classical.choice`, `Quot.sound`. `lake build` on `ae258388` exited 0. The 81 `#print axioms` lines are subsets of those three. There is no `sorry` outside a comment that says there is no `sorry`.

The theorem names say `breaks_rsa`. The types do not. `rsaRecoverKey_breaks_rsa` takes a DIV oracle. `DIV_k2_inP` is the case `HasBoundedDivisor n 2`, which the development rewrites as divisibility by 2. `relativization_collapse_DIV` is `InP_Oracle_self DIV`, and that lemma is commented as true for any oracle language. `ShubSmaleSmoothHard` is a `Prop`. The README's body states the oracle and the bounds. The short names are stronger than the types. That is consistent with advertising, and it is also consistent with naming a conditional break after the theorem that states the condition. The kernel checked the conditional statements. It did not check an unconditional collapse of RSA or of P versus NP.

A code search for `lefttosolve` in `faddat`'s repositories returned no file. The profile links were not opened. Nothing on the GitHub account, in that search, cites an LTS point total.

## 7. The 368 forks

368 of 528 public repos are forks. Creation dates are spread from 2014 through 2026. The busiest creation months in the API list are 2020-08 (16), 2021-09 (11), 2021-07 (10). Pushes dated 2026-10: 112 forks and 4 non-forks. That October cluster is consistent with a mass update of forks, and it is also consistent with GitHub moving `pushed_at` when upstream moves. The field used was `pushed_at`, which does not say he authored a commit that day.

Names touching math, Lean, or proof: `open-math-agents` (fork of `lefttosolve2/open-math-agents`, created `2026-11-29`, `main` 0 ahead and 519 behind) and `proofline-cli` (a fork of a review CLI, not LTS). No second copy of a competitor proof repo showed up in the name list. The LTS fork's `oma/` branches are the submission branches already compared to the upstream merges. They were not found to contain a different file that was later merged as if it were new: the one blob comparison matched.

## What does not show up

- No sampled pull request was merged by `faddat`.
- The two recent heads that still have check runs succeeded the `check` run before the bot merge.
- Duplicate files and `by decide` headlines are real, and they are not where the 114,620 points sit.
- `neon-lean` does build, and its axiom list matches the README's axiom sentence.
- Author and committer dates on the squash sample and on the one fork commit that was read do not diverge.
- The co-contributor accounts are not the same age and did not review his sampled PRs.

## Limits

Twelve of his pull requests and all 16 co-claimant pull requests were read. That is not all 3,425. Check runs were read for four heads. Force-pushes and review-thread edits were not reconstructed. `erdosproblems.com` was not fetched again after the Cloudflare 403. The October fork `pushed_at` values were not matched to commit authors. The typecheck queue was still running.
