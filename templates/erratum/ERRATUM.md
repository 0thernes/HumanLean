# Erratum: <short title>

- **Target:** `<owner/repo>` at `<40-hex commit>`, `<path>`, declaration `<name>`
- **Source:** <title>, <DOI / arXiv / URL>, <locator>
- **Label:** <one of: vacuous formalization | statement mismatch | degenerate witness | conditional result presented as unconditional | known result labeled open>
- **Kind:** erratum <!-- counterexample or disproof only if kernel-checked; see docs/ERRATA_FORMAT.md -->

## What the formal statement says

<Quote the Lean statement exactly, from the pinned commit.>

## What the source says

<Quote or paraphrase the source, with the locator.>

## The difference

<One paragraph. Neutral. Say which reading is used.>

## What still stands

<What the target does prove correctly.>

## Repair

<The smallest change that makes the statement faithful, or "none known".>

## Check

<Commands. If there is a Lean artifact: toolchain, `lake build`, and the
`#print axioms` output.>
