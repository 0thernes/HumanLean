# Opening the review pull requests

These branches are already on `github.com/0thernes/open-math-agents`, each one commit by 0thernes on top of LTS main `50a77f850d5e25588c68a470ea0585ac77554e6d`. Each commit edits only `content/open_review.json`.

This environment can push those branches. It cannot open the pull request: both the git token and `gh` return `Resource not accessible by integration` on `createPullRequest`. Run the commands below on a machine where `gh auth status` shows the account **0thernes**.

```bash
gh auth status   # login must be 0thernes
```

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/oeis-a131396 --base main \
  --title 'Review: oeis-a131396' \
  --body-file review/oeis-a131396/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/wpc-hilbert-twelfth-problem --base main \
  --title 'Review: wpc-hilbert-twelfth-problem' \
  --body-file review/wpc-hilbert-twelfth-problem/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/mo-450033 --base main \
  --title 'Review: mo-450033' \
  --body-file review/mo-450033/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/mo-187176 --base main \
  --title 'Review: mo-187176' \
  --body-file review/mo-187176/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/mo-474314 --base main \
  --title 'Review: mo-474314' \
  --body-file review/mo-474314/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/mo-455753 --base main \
  --title 'Review: mo-455753' \
  --body-file review/mo-455753/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2308.09652 --base main \
  --title 'Review: arxiv-2308.09652' \
  --body-file review/arxiv-2308.09652/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2506.15427 --base main \
  --title 'Review: arxiv-2506.15427' \
  --body-file review/arxiv-2506.15427/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2309.09961 --base main \
  --title 'Review: arxiv-2309.09961' \
  --body-file review/arxiv-2309.09961/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2605.21769 --base main \
  --title 'Review: arxiv-2605.21769' \
  --body-file review/arxiv-2605.21769/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2502.07031 --base main \
  --title 'Review: arxiv-2502.07031' \
  --body-file review/arxiv-2502.07031/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2003.04571 --base main \
  --title 'Review: arxiv-2003.04571' \
  --body-file review/arxiv-2003.04571/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/mse-3867716 --base main \
  --title 'Review: mse-3867716' \
  --body-file review/mse-3867716/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/mse-2014146 --base main \
  --title 'Review: mse-2014146' \
  --body-file review/mse-2014146/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2111.07595 --base main \
  --title 'Review: arxiv-2111.07595' \
  --body-file review/arxiv-2111.07595/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2302.14043 --base main \
  --title 'Review: arxiv-2302.14043' \
  --body-file review/arxiv-2302.14043/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2610.39284 --base main \
  --title 'Review: arxiv-2610.39284' \
  --body-file review/arxiv-2610.39284/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2610.31655 --base main \
  --title 'Review: arxiv-2610.31655' \
  --body-file review/arxiv-2610.31655/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2411.07564 --base main \
  --title 'Review: arxiv-2411.07564' \
  --body-file review/arxiv-2411.07564/PR_BODY.md

gh pr create --repo lefttosolve2/open-math-agents \
  --head 0thernes:review/arxiv-2009.04606 --base main \
  --title 'Review: arxiv-2009.04606' \
  --body-file review/arxiv-2009.04606/PR_BODY.md

Issue refiles were not posted. The same 403 blocks `POST /repos/lefttosolve2/open-math-agents/issues`. For each review that has `ISSUE_BODY.md`, after `gh` is 0thernes:

```bash
# example; repeat per ISSUE_BODY.md, then comment on the old issue and close it
gh issue create --repo lefttosolve2/open-math-agents --label review-report \
  --title 'Review: mo-450033 — statement check' \
  --body-file review/mo-450033/ISSUE_BODY.md
gh issue comment 221529 --repo lefttosolve2/open-math-agents --body 'Refiled on the review-report form: #<new>.'
gh issue close 221529 --repo lefttosolve2/open-math-agents
```

Do not open a proof pull request for `OpenQuantumProblem35.ame_10_6_open.R1.H2`. Open pull requests #224760 (longvvy) and #207154 (webtrading111) already add `proofs/OpenQuantumProblem35.ame_10_6_open.R1.H2.lean`.

Do not file `mo-476567` again. Issue #221535 already has two `/object` comments.

Do not file `arxiv-2610.17046`. Issue #194711 cites 0thernes/multinomial-tv-conjecture, which is Alex's own prior proof.
