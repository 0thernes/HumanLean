# Not eligible for open_review.json

Pinned against LTS main `50a77f850d5e25588c68a470ea0585ac77554e6d` unless noted. These are not per-problem verdicts, so no `open_review.json` entry was prepared.

## Already recorded, so not re-filed

| id | bucket on main | why it was skipped |
|---|---|---|
| mo-107437 | confirmed | Golf overwrite was the lead. The id is already confirmed. A second flagged key does not override `confirmed` (`lib/outcome.ts` deletes flagged and known for confirmed ids). |
| oeis-a357127 | confirmed | Same. |
| mo-217457 | confirmed | Same. |
| mo-298064 | confirmed | Same. |
| mo-331165 | confirmed | Same. |
| mo-237999 | confirmed | Same. |
| opg-alexas-conjecture-on-primality | confirmed | Same. |
| mo-172723 | flagged | Already flagged. |
| erdos-708 | flagged | Already flagged. The `sInf` bound is the audit finding `LTS-erdos-708`. |

## Do not file

- **mo-476567** (issue #221535). The statement and the half-line disproof were read. Two comments `/object`: mradon1337 says the source asks about subsets and proposes the n+1 bound, and jswiergo says the same pivot is injective on the open interval (1, 2). That is a live objection, not a clean mis-statement. No new entry.
- **arxiv-2610.17046** (issue #194711). The cited prior Lean proof is `0thernes/multinomial-tv-conjecture` (Alexander Stephen Donahue). A review of one's own proof is not counted. No entry.

## Systemic issues left open

These 0thernes issues are site or checker bugs, not one problem's statement:

- #224878 `tools/check.sh` `autoImplicit`
- #221755 `tools/proposal_vote.py` 60-day gate ordering
- #221680 wiki reuse truncation
- #221563 `tools/prooflen.py`
- #221551 post-review shortest-proof overwrite mechanism
- #221549 wiki flagged badges
- #221534 `tools/review_vote.py` single-objector veto
- #221450 `lib/ledgercore.ts` step-refutation accounting
- #221445 `lib/auditstatic.ts` static-audit bypasses

## Voting

`0thernes` was created 2025-09-18, so the account is older than 60 days on 2026-12-07. Confirming still requires pull requests merged on this repository on 2 different days, the first at least 3 days ago (`CONTRIBUTING.md`, `VERIFY.md` section 3). There are no merged 0thernes pull requests here, so `/confirm` and `/object` from this account would not count. None were posted.
