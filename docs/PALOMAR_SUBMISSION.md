# Palomar Registry: prepared, not submitted

The [Palomar Registry](https://palomar-registry.org) (Lean FRO and ICARM;
announced by Kim Morrison on 2026-08-19) indexes Lean repositories that have a
working Comparator setup and a `formalization.yaml`. Submission is **not a pull
request**. It is an HTTPS intake at `submit.palomar-registry.org` plus a proof
of write access, then a private review, then an explicit registration step.
Nothing has been sent.

Prepared in this repository:

- `formalization.yaml`: v0.4 metadata, validated against the Mathlib
  Initiative v0.4 JSON schema (0 errors). Classification `cs.LO`;
  MSC2020 `03B35`, `68V15`, both present in Palomar's taxonomy snapshot.
- `comparator.json`, `PalomarChallenge.lean`, `PalomarSolution.lean`: already
  present.
- `registry/palomar/palomar-preflight.yml`: Palomar's required preflight,
  pinned to `PalomarRegistry/PalomarSubmission@e54accd4d2753bddebc7a485cad6f6ca73ec6df5`,
  manual trigger only, not yet in `.github/workflows/`.

## Blockers (as of 2026-12-08)

1. **Suitability.** Palomar's policy (§1 of
   [CONTRIBUTING.md](https://github.com/PalomarRegistry/PalomarPolicy/blob/main/CONTRIBUTING.md))
   does not index "trivial results presented as research contributions". The
   root comparator compares `n + n = 2 * n`, `2 + 2 = 4`, a pigeonhole fact,
   and a conditional demo. Submitted as is, review would reject it. The metadata
   says plainly that they are demonstrations, but that does not make them
   eligible.
2. **Challenge imports.** The Challenge's transitive imports must be Lean core,
   Mathlib or Tau Ceti only. `PalomarChallenge.lean` imports
   `HumanLean.Checked`. The definition has to move into the Challenge.
3. **`module` in every `.lean` file.** Four committed files lack it:
   `claims/collatz-cycle-bound/Challenge.lean`,
   `vendor/collatz-contfrac/atlas-lean/scratch/{Ax,T1,T2}.lean`. The rule covers
   unused files too.
4. **Preflight not run.** Palomar requires its reusable workflow at
   `mode: full` to report `status: pass` before intake.

## Recommended route

Register the Collatz cycle bound instead of the demo claims: a thin wrapper
repository per `docs/REPLAY_STANDARD.md`, with a core-only Challenge that
defines `T`, `iter` and `oddCount` and states
`collatz_nontrivial_cycle_odd_steps_ge_971_cf` (unconditional) and the
`2^71`-conditional bound with `hver` as a named hypothesis. These bounds are
known results (Eliahou 1993; the conditional one uses Barina's 2^71
verification), so `sources` must cite them with `relationship: formalizes` or
`independently-proves`.

## Submission steps, once the blockers are fixed

From https://submit.palomar-registry.org/llms.txt (read 2026-12-08):

1. Commit and push; record the full 40-character SHA.
2. Copy `registry/palomar/palomar-preflight.yml` into `.github/workflows/`,
   run it on that commit, and require `status: pass`.
3. **Alex confirms** the repository, commit, comparator path, and his
   relationship answer ("I am a responsible author or maintainer"). This is a
   permanent statement about him.
4. `POST https://submit.palomar-registry.org/api/submit` with
   `{"repository": "0thernes/HumanLean", "commit": "<sha>",
   "comparator_config_path": "comparator.json",
   "authorization_relationship": "maintainer"}`. The response has
   `pending_secret` and `challenge`. Steps 4 to 7 must finish within 15 minutes.
5. `gh api -X POST repos/0thernes/HumanLean/git/refs -f ref=refs/tags/palomar-verify-<challenge> -f sha=<sha>`
6. Secret gist containing the challenge:
   `echo '{"public":false,"files":{"palomar.txt":{"content":"<challenge>"}}}' | gh api -X POST gists --input -`
   (the box's `gh` token has the `gist` scope).
7. `POST /api/verify` with `{"pending_secret": "...", "gist_id": "..."}`.
   It returns `submission_id` and `access_token`. Treat the token as a
   credential: it reads the private review and can register.
8. Delete the tag and the gist (`gh api -X DELETE .../git/refs/tags/palomar-verify-<challenge>`,
   `gh api -X DELETE gists/<id>`).
9. Watch `GET /api/submission`; read `GET /api/review`.
10. Register (`POST /register` with `{"review_sha256": "..."}`) **only** after
    Alex has read the review and explicitly said to register. Registration is
    permanent and public.

Palomar records that the `gh` route proves less than a browser sign-in
(write access plus a self-named account, not one verified person). Agents must
not drive the browser sign-in. Questions go to the #Palomar channel on the
Lean Zulip, never to maintainers directly.
