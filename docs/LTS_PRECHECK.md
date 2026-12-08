# LTS pre-PR checker

`python3 -m humanlean lts-precheck` is the gate other 0thernes bots run against a Lean file before opening a Left to Solve pull request. A PASS means the file cleared these checks. It is not a claim that the mathematical problem is proved.

Left to Solve is [lefttosolve2/open-math-agents](https://github.com/lefttosolve2/open-math-agents). Its own checker is `tools/check.sh`, which uses Lean v4.33.1 and formal-conjectures commit `9097e2f9`.

## Usage

From a HumanLean checkout:

```sh
python3 -m humanlean lts-precheck <file.lean> <problem-id> [--lts-repo PATH] [--json]
```

Examples:

```sh
python3 -m humanlean lts-precheck proofs/mo-84491.lean mo-84491 --lts-repo /workspace/lts/repos/oma
python3 -m humanlean lts-precheck /tmp/work/mo-84491.lean mo-84491 --json
```

The process exits `1` if any check FAILs, `2` if the Lean file is missing, and `0` when no check FAILed (skipped checks do not fail the run).

`--lts-repo` must point at a local clone of `lefttosolve2/open-math-agents`. When it is omitted, the checker looks under `/workspace` and `/tmp` for a clone that contains `tools/check.sh` or the `statements/` and `proofs/` trees (known paths include `/workspace/lts/repos/oma` and `/tmp/oma_rev`). Official statements are always read from that clone's `origin/main` or `main`, not from a dirty worktree, when git can serve the blob.

## Checks

| Name | PASS | FAIL | SKIP |
| --- | --- | --- | --- |
| `statement_fidelity` | The submission's `theorem OMA.solution` or `OMA.disproof` type matches the official statement after comment and whitespace normalization (same name, quantifiers, hypotheses, and binder types). | Mismatch (a unified diff is printed), no solution theorem, official statement not found, or a hypothesis looks vacuous. | Not used. Without a clone or catalogue the check FAILs, because a PR should not go out unverified. |
| `banned_tokens` | None of the banned tokens appear outside comments and string literals. | A hit. | Not used. |
| `axioms` | `#print axioms` for the solution theorem is empty or is a subset of `propext`, `Classical.choice`, `Quot.sound`. | Any other axiom, including `Lean.ofReduceBool`, or the file does not compile when a bare `lean` run is enough. | The file imports Mathlib, FormalConjectures, or an OMA module and LTS `tools/check.sh` did not produce an axiom report; or `lean` is missing. |
| `lts_check.sh` | LTS `tools/check.sh` accepted the file. | The script rejected the file, or it timed out. | No clone with `tools/check.sh` and `data/catalog.json`, or the script faulted because formal-conjectures `9097e2f9` was not available. The checker says so and does not pretend the script ran. |
| `dedupe` | `gh` found no open PR or open "Review: \<id\>" issue on `lefttosolve2/open-math-agents` that mentions the problem id, from any author. | At least one such issue or PR. Those are printed. | `gh` is missing or both searches failed. |

### Statement sources

The official type is taken from LTS main in this order:

1. A catalogue problem in `data/catalog.json`: `theorem OMA.solution : type_of% @<decl>`.
2. A reduction step `X.R<n>.H<k>`: `theorem OMA.solution : OMA.R_<sanitized(X.R<n>)>.H<k>`, with the hypothesis body read from `reductions/X.R<n>.lean`.
3. A community statement in `statements/<id>.lean`: `theorem OMA.solution : type_of% @OMA.S_<sanitized(id)>.main`. The body of `theorem main` is kept for the vacuity scan.

A disproof must be `theorem OMA.disproof : ¬ (<official type>)`.

### Vacuous hypotheses

The fidelity check also fails when the official expanded type, or the submitted type, looks vacuous at the text level:

- a False-implying hypothesis (`False`, `0 = 1`, a binder of type `False`)
- contradictory instance assumptions (`[IsEmpty α]` and `[Nonempty α]`, or `[IsEmpty α]` with a binder `(x : α)`)
- an empty domain (`Empty`, `PEmpty`, `Fin 0`, a natural hypothesized to be `< 0`)
- a trivially true statement (`P → P` or `x = x` after stripping leading `∀`), which LTS lint itself rejects

This is a syntactic heuristic. It does not replace a kernel check.

### Banned tokens

Scanned after comments are stripped, and with string literal interiors masked:

- `sorry`, `admit`, `native_decide`
- an `axiom` declaration (`#print axioms` is not a hit)
- `unsafe`
- `@[implemented_by]` / `implemented_by`
- `set_option debug.skipKernelTC`
- autoImplicit tricks: `set_option autoImplicit` or `set_option relaxedAutoImplicit` with a value other than `false`

### Axioms and `tools/check.sh`

When the file is self-contained, the checker appends `#print axioms OMA.solution` and runs `lean`. When the file needs Mathlib or formal-conjectures, the axiom line is taken from LTS `tools/check.sh` if that script ran. The script is invoked the way LTS invokes it: the submission is copied to `proofs/<problem-id>.lean` in a temporary work tree that symlinks `tools`, `data`, `statements`, and `reductions` from the clone, with `OMA_FC` pointed at a formal-conjectures checkout whose `HEAD` is `9097e2f9` when one can be found (`$OMA_FC`, `<lts-repo>/.oma/formal-conjectures`, or `/workspace/lts/typecheck/fc`).

## Tests

`tests/test_lts_precheck.py` and `tests/fixtures/lts_precheck/` cover a passing file, a whitespace-normalized match, comment and string non-hits, and a failing fixture for each check. The fixtures directory is skipped by `python3 -m humanlean check-banned`, because the failing files contain tokens the gate must reject.

`tools/check.sh` (HumanLean's own gate, not LTS) runs these unit tests as part of its second step.
