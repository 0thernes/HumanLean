# Errata and challenge-ledger format

HumanLean records problems with other people's formal statements, and with its
own, as **errata**. The format follows two write-ups by Kim Morrison (both
Apache-2.0; no code copied):

- [`sheaf-of-rings`](https://github.com/kim-em/sheaf-of-rings) at
  `7eb40322036df339e7a7ca0528514db98eb43032`: a checked counterexample to a
  published Isabelle/HOL definition, a short note, the corresponding Lean
  statements, and a small repair patch that is itself checked.
- [`sawin-prop3`](https://github.com/kim-em/sawin-prop3) at
  `56bc26e15fbf3751b423ef8ee2a8ad13d082ff21`: a Lean formalization of a
  counterexample to a published proposition, with every definition and claim
  isolated in one `Statement.lean` and proved in `Main.lean`.

What both do, and what this format requires:

1. **State exactly what is wrong, and what is not.** sheaf-of-rings says
   "Nothing false is proved in the entry ... What its theorems assert is weaker
   than their names suggest." An erratum says which statement fails, under which
   reading, and what still stands.
2. **Check the counterexample against the unmodified original.** The object
   is built against the exact published commit or version, never a local copy
   that was edited.
3. **Put the claim in one auditable file.** As in `SawinProp3/Statement.lean`,
   the definitions and the erratum's claims (`def ... : Prop`) live in a short
   `Statement.lean`; proofs live elsewhere.
4. **Offer the repair.** If a small fix exists, give it and check it.
5. **No dunking.** Neutral, precise, fixable. The author is named only as the
   bibliographic author of the source.

## Words

| Word | Use only when |
| --- | --- |
| **erratum** | Default. A formal statement differs from its source, is vacuous, or is weaker than its name or label says. |
| **counterexample** | A specific object is shown, in a kernel-checked file, to violate the stated property. |
| **disproof** | The kernel has checked a proof of the *negation of the claim as stated* (the formal statement, or a formal statement the erratum shows is faithful to the source). Anything less is not a disproof. |
| **open** | The finding is plausible but no checked artifact exists yet. |

Labels (exactly one per erratum, the same five used in `audits/lts/`):
`vacuous formalization`, `statement mismatch`, `degenerate witness`,
`conditional result presented as unconditional`, `known result labeled open`.

## Entry

Each erratum is a directory `errata/<YYYY-MM-DD>-<slug>/` made from
`templates/erratum/`:

| File | Content |
| --- | --- |
| `ERRATUM.md` | The note: target (repo, commit, file, declaration), source (stable reference and locator), label, what is wrong, what still stands, the repair, how to check. |
| `entry.json` | Machine-readable ledger line (schema below). |
| `Statement.lean` | `module`; definitions and the erratum's claims as `def ... : Prop`, copied verbatim from the target where they quote it, with the target commit in a comment. |
| `Counterexample.lean` | `module`; proofs of the claims in `Statement.lean`. Required for `counterexample` and `disproof`. Axioms limited to `propext`, `Classical.choice`, `Quot.sound`, checked with `#guard_msgs` on `#print axioms`. |
| `repair/` | Optional: patch and a check that the patched statement builds. |

`entry.json`:

```json
{
  "id": "2026-12-08-slug",
  "kind": "erratum | counterexample | disproof",
  "label": "statement mismatch",
  "target": {"repo": "owner/name", "commit": "<40 hex>", "path": "...", "declaration": "..."},
  "source": {"title": "...", "id": "DOI/arXiv/URL", "locator": "Problem 12, p. 3"},
  "summary": "One sentence, neutral.",
  "still_stands": "What is not affected.",
  "repair": "One sentence, or null.",
  "lean": {"statement": "Statement.lean", "proof": "Counterexample.lean or null",
           "kernel_checked": false, "axioms": []},
  "status": "open | checked | filed | confirmed | withdrawn",
  "filed": [{"where": "URL", "at": "ISO-8601 with offset"}],
  "history": "append-only; withdrawals stay"
}
```

`kind` may be `disproof` only when `lean.kernel_checked` is true and the proved
proposition is the negation of the target's statement. CI does not yet enforce
this rule; review does.

## Challenge ledger

The ledger of attacks on HumanLean's own claims uses the same entry, with
`target.repo` set to `0thernes/HumanLean`. A successful attack on a HumanLean
claim moves that claim's taxonomy row from `survived` to `open` and is recorded
in `claims/<id>/history.jsonl`. Nothing is deleted.
