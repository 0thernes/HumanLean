# Roadmap pattern: human-owned targets, AI implementers

Documentation only. Nothing here is wired into CI.

Kim Morrison's [Arcturus](https://github.com/kim-em/Arcturus) (read at
`5f0dbe9bf912ca8dcddb1e49a655092c2930a7de`) and
[ArcturusRoadmap](https://github.com/kim-em/ArcturusRoadmap) (read at
`53c190bef436fa4a4b825b38213639c3c451f0a1`), both Apache-2.0, split a Lean
project in two:

- **The roadmap repository is human-owned.** Each area is a directory with a
  `README.md` describing the work in layers, a `Suggested.lean` giving the
  target signatures with `sorry`, and a small `metadata.toml` (for example
  `topic = "math.CO"`). Completed areas move to `Completed/`. The roadmap
  says what is *not* in scope ("Do not create a parallel metric-space
  hierarchy") and when the programme is done.
- **The content repository is where AI agents work.** It may only implement
  targets the roadmap authorizes; the starter placeholder authorizes nothing.
  Policy and pinned tool versions are in `tauceti.toml` (`codeowners`, roadmap
  repo, merge checks `build`, `bump-guard`, `scope`).

## How HumanLean would use it

1. **`roadmap/` is Alex's.** One directory per programme, for example
   `roadmap/collatz-cycle-bounds/` with `README.md` (layers, scope, "done
   when"), `Suggested.lean` (signatures with `sorry`, file name ending in
   `Challenge.lean` so `check-banned` allows it), and `metadata.toml`
   (`topic`, `msc2020`, `owner = "0thernes"`). Agents do not edit it. A
   change to `roadmap/` is a human commit.
2. **Agents implement, gates decide.** An agent may add a claim under
   `claims/<id>/` only if its statement matches a `Suggested.lean`
   signature. The existing gates then apply unchanged: `lake build`, the
   banned-token scan, the axiom whitelist, comparator, non-vacuity,
   adversarial, and the seventh kernel when TeX is present.
3. **Scope check.** The analogue of Arcturus's `scope` check is a diff rule:
   a commit that touches `roadmap/` and `claims/` together, or adds a claim
   with no matching roadmap signature, fails. Not built yet.
4. **Git differs from Arcturus.** Arcturus merges reviewed pull requests.
   HumanLean commits straight to `main` and records history in Issues and
   `CHANGELOG.md`, so the gates run on every push to `main` and a failing
   gate is fixed forward by a new commit, not by a rejected PR.
5. **Labels stay honest.** A roadmap target is a target. Nothing on the
   roadmap is reported as proved until its claim passes the gates.

## What this does not give

Review. Arcturus pairs AI implementers with an AI reviewer service
(TauCetiReview) and human code owners. HumanLean's equivalent is Alex reading
`STATEMENT_FIDELITY.md` for each claim; that step is not automated.
