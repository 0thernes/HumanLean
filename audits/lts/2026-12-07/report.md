# LTS audit 2026-12-07

Times are America/Los_Angeles. This file is a hostile-referee audit. It does not open issues on Left to Solve.

## Pins

- open-math-agents `412e8b9bf1c130c7e6569fd05f5f7f07460b78ba`
- formal-conjectures pin from catalog meta `9097e2f90e66d2f6244209cb1c07f7120d17ec53`
- multinomial-tv-conjecture `e5c248d038e58f49859d27f7ae01bd05d65c4070`
- HumanLean `c981a7eca016c534a715bf7728738f87c71af30e`

## Counts

- Lean files scanned under proofs/: 53261
- Typechecked with tools/check.sh: 3 (purposive sample, not a random sample of the tree)
- Findings by severity: high 5, medium 3, low 0, info 406
- Comment-stripped token hits: `{"sorry": 0, "admit": 0, "native_decide": 0, "implemented_by": 0, "extern": 0, "axiom": 0, "trivial_main": 3, "sinf_empty": 70}`
- Catalog rows with a proof file and erdosState open: 647 (77 headlines)
- Catalog rows with a proof file and kind known: 1554

Built means tools/check.sh returned verdict accepted on the declared formal-conjectures commit, toolchain leanprover/lean4:v4.33.1 from that checkout's lean-toolchain. The other proof files were not built.

## Our findings

### SELF-leanchecker-sorry (medium, high)

leanchecker exit 0 does not reject a module whose proof is sorry

Replay status verified for [{'module': 'PalomarSolution', 'exit': 0, 'tail': ''}, {'module': 'FormalAtlas.CollatzContFrac', 'exit': 0, 'tail': ''}]. PalomarChallenge exit 0. leanchecker exit 0 on PalomarChallenge, which contains sorry. The replay checks compiled oleans. It is not a sorry filter. Toolchain: Lean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release). leanchecker sha256 12c38901cdbfab178f1bf6145dd30012e9a3b2c11ca695292a5884fa3cbaddb6. nanoda: nanoda_bin is in the v4.35.0 toolchain and requires a JSON config plus a lean4export file. No export was replayed. tail=nanoda_bin 0.4.19 | A type checker for the Lean 4 programming language and theorem prover | ... | } | ```. lean4lean: Invoked as `lake env lean4lean PalomarSolution`. A replay is not claimed from this output. tail=lean4lean found a problem in PalomarSolution: | failed to read file '/workspace/.lake/build/lib/lean/PalomarSolution.olean', incompatible header.

Evidence: https://github.com/0thernes/HumanLean/blob/main/PalomarChallenge.lean

Repro: `lake env leanchecker PalomarSolution; lake env leanchecker PalomarChallenge`

### SELF-challenge-sorry (info, high)

Challenge files contain sorry on purpose

sorry remains in RefutationChallenge.lean, PalomarChallenge.lean. The banned-token check allows that filename suffix. Solution files are held to the scan. Root lakefile does not require mathlib.

Evidence: https://github.com/0thernes/HumanLean/blob/main/PalomarChallenge.lean

Repro: `python3 -m humanlean check-banned`

### SELF-mathlib-label (info, high)

The Zero-Mathlib label is not in this checkout; the Mathlib dependency is disclosed

lakefile require mathlib is True. 1 occurrence(s) of the substring zero-mathlib. First: lean/MultinomialTVConjecture/LTSArxiv261017046Bridge.lean:23 Note: This repository imports pinned **Mathlib v4.35.0** (not zero-Mathlib), matching the analytic. The sentence says the repository imports Mathlib and is not zero-Mathlib. Docs also say Challenge.lean is Mathlib-only and has zero proof-library imports, which means it imports Mathlib and not this repo's other Lean files.

Evidence: https://github.com/0thernes/multinomial-tv-conjecture/blob/e5c248d038e58f49859d27f7ae01bd05d65c4070/lean/MultinomialTVConjecture/LTSArxiv261017046Bridge.lean#L23

Repro: `git clone --depth 1 https://github.com/0thernes/multinomial-tv-conjecture.git mtv && rg -n -i zero-mathlib mtv`

### SELF-multinomial-not-typechecked (info, high)

multinomial-tv-conjecture was not typechecked in this audit

The repo pins Mathlib v4.35.0. This run did not download that cache. The static scan above is the check that was run. The README's six-kernel claim was not re-executed here.

Evidence: https://github.com/0thernes/multinomial-tv-conjecture/blob/e5c248d038e58f49859d27f7ae01bd05d65c4070/README.md

Repro: `cd lean && lake exe cache get && lake build`

## Top findings

### LTS-erdos-602 (high, high)

Erdős 602 is kernel-accepted in open-math-agents while the catalog and erdosproblems.com do not mark it solved

proofs/Erdos602.erdos_602.lean exists. data/catalog.json records kind open and erdosState open for Erdos602.erdos_602. tools/check.sh on this checkout accepted it against FormalConjectures.ErdosProblems.602 at upstreamCommit 9097e2f90e66d2f6244209cb1c07f7120d17ec53 with axioms propext, Classical.choice, Quot.sound, and the verdict JSON still says kind open. Fetched https://www.erdosproblems.com/602: problem-text id is 'neutral', proof expositions 0, proof claims 1. The stylesheet's solved id is the string solved. This page's id is not solved. This audit does not judge the combinatorial argument, and it did not post on the site.

Evidence: https://www.erdosproblems.com/602

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && tools/check.sh proofs/Erdos602.erdos_602.lean verdict.json`

### LTS-erdos-708 (high, high)

Erdős 708: checker-accepted upper bound contradicts the lower bound in the statement comment

statements/erdos-708.lean defines g as sInf of AdmissibleSize and its theorem main is sorry. The comment records Erdős and Surányi: g(n) ≥ (2-o(1))n. proofs/erdos-708.lean proves g n ≤ n + 1, with a branch that rewrites an empty admissible set through Nat.sInf_empty (sInf of the empty set of naturals is 0). g(n) ≤ n+1 and g(n) ≥ (2-o(1))n cannot both hold for large n, so the formal g is not the g in that comment. tools/check.sh accepted the proof: axioms propext, Classical.choice, Quot.sound. The stronger source question g(n) ≤ 2n is discussed in the comment and is not a separate theorem. Live page https://www.erdosproblems.com/708: problem-text id 'neutral', proof expositions 0, proof claims 1.

Evidence: https://www.erdosproblems.com/708

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git clone https://github.com/google-deepmind/formal-conjectures .oma/formal-conjectures && git -C .oma/formal-conjectures checkout 9097e2f90e66d2f6244209cb1c07f7120d17ec53 && (cd .oma/formal-conjectures && lake exe cache get) && tools/check.sh proofs/erdos-708.lean verdict.json`

### LTS-trivial-1 (high, high)

Main solution is trivial in proofs/oeis-a131396.lean

statements/oeis-a131396.lean defines both A131394_is_permutation and A131396_is_complement_of_A131397 as True. The proof is intro _; exact trivial. The comment describes an OEIS complement conjecture. This file was not in the typecheck sample.

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/412e8b9bf1c130c7e6569fd05f5f7f07460b78ba/proofs/oeis-a131396.lean

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba`

### LTS-trivial-2 (high, high)

Main solution is trivial in proofs/wpc-hilbert-twelfth-problem.lean

statements/wpc-hilbert-twelfth-problem.lean says the general case is open and that isAnalyticOnDomain and specialValuesGenerateAllAbelianExtensions are Prop fields. The proof is exact ⟨⟨fun z => z, True, True⟩, True.intro, True.intro⟩. The statement file says the theorem body stays sorry. This file was not in the typecheck sample.

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/412e8b9bf1c130c7e6569fd05f5f7f07460b78ba/proofs/wpc-hilbert-twelfth-problem.lean

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba`

### LTS-trivial-3 (high, medium)

Main solution is trivial in proofs/Erdos373.erdos_373.variants.maximal_solution.R1.H1.lean

The solution theorem is `:= by trivial` for reduction hypothesis H1. This file was not in the typecheck sample, so acceptance by tools/check.sh is not claimed here.

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/412e8b9bf1c130c7e6569fd05f5f7f07460b78ba/proofs/Erdos373.erdos_373.variants.maximal_solution.R1.H1.lean

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba`

### LTS-erdos-open-catalog (medium, high)

77 headline Erdős problems have a proof file while catalog erdosState is open

647 catalog rows with a proof file have erdosState open, including variants and parts. 77 of those ids have no .variants or .parts. A file in proofs/ is not, by itself, a claim that erdosproblems.com has changed status. First ids: #142 (Erdos142.erdos_142), #40 (Erdos40.erdos_40), #500 (Erdos500.erdos_500), #593 (Erdos593.erdos_593), #18 (Erdos18.erdos_18a), #18 (Erdos18.erdos_18b), #18 (Erdos18.erdos_18c), #1063 (Erdos1063.erdos_1063.better_upper), #279 (Erdos279.erdos_279), #326 (Erdos326.erdos_326), #75 (Erdos75.erdos_75), #906 (Erdos906.erdos_906).

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/412e8b9bf1c130c7e6569fd05f5f7f07460b78ba/data/catalog.json

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && python3 -c "import json;print(json.load(open('data/catalog.json'))['meta'])"`

### LTS-sinf-empty (medium, high)

70 proof files use sInf_empty after comment stripping

Nat.sInf of an empty set is 0. A bound that is true of 0 can hold because the admissible set was empty. Sample: proofs/Erdos1177.erdos_1177.parts.i.lean, proofs/Green2.green_2_lower_bound_sanders.lean, proofs/oeis-a087403.lean, proofs/oeis-a177900.R1.H2.lean, proofs/oeis-a090257.R1.H1.lean, proofs/opg-shuffle-exchange-conjecture.lean, proofs/oeis-a343144.lean, proofs/arxiv-2302.13040.lean.

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/412e8b9bf1c130c7e6569fd05f5f7f07460b78ba

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && git checkout 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba && rg -n sInf_empty proofs`

## Typecheck sample

The sample was chosen before the verdicts: proofs/erdos-708.lean and proofs/Erdos602.erdos_602.lean because those problems were named in the audit brief, and proofs/erdos-1011.lean because it is the lexicographically first proofs/erdos-*.lean. Three files out of the proofs/ tree.
These verdicts were produced at `4c8bf1e15683669538b3e6d175badaccc12b5a9d`, which is not the pinned checkout `412e8b9bf1c130c7e6569fd05f5f7f07460b78ba`.
- `proofs/Erdos602.erdos_602.lean` verdict accepted kind open: kernel accepted; axioms within propext, Classical.choice, Quot.sound
- `proofs/erdos-1011.lean` verdict accepted kind open: kernel accepted; axioms within propext, Classical.choice, Quot.sound
- `proofs/erdos-708.lean` verdict accepted kind open: kernel accepted; axioms within propext, Classical.choice, Quot.sound
- sample index: `{"commit": "4c8bf1e15683669538b3e6d175badaccc12b5a9d", "repo": "https://github.com/lefttosolve2/open-math-agents", "toolchain": "leanprover/lean4:v4.33.1", "upstreamCommit": "9097e2f90e66d2f6244209cb1c07f7120d17ec53", "command": "tools/check.sh", "sample": "erdos-708 and Erdos602.erdos_602 were named in the audit brief; erdos-1011 is the lexicographically first proofs/erdos-*.lean", "also_present_at": "412e8b9bf1c130c7e6569fd05f5f7f07460b78ba", "diff": "git diff 4c8bf1e15683669538b3e6d175badaccc12b5a9d 412e8b9bf1c130c7e6569fd05f5f7f07460b78ba -- proofs/erdos-708.lean proofs/Erdos602.erdos_602.lean proofs/erdos-1011.lean was empty"}`

## What this run did not check

- reductions/ holds the split files. This scan read proofs/ only, which VERIFY.md points at for a merged proof.
- proofs/ files other than the three above were not passed to `tools/check.sh`. The Mathlib cache for formal-conjectures at v4.33.1 is about 8690 oleans; CI does not download it.
- multinomial-tv-conjecture was not `lake build` here.
- `#print axioms` was taken from tools/check.sh on the three sampled files only. It was not run on every main theorem.
- Live erdosproblems.com status was fetched for 602, 708, and eight other headline ids chosen by SHA-256 of the catalog id. The rest of the open-but-proved set is compared only to LTS's own erdosState field.
- No comment, issue, or wiki edit was sent to lefttosolve2.

## Live Erdős pages fetched

```json
{
  "602": {
    "url": "https://www.erdosproblems.com/602",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 1,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "708": {
    "url": "https://www.erdosproblems.com/708",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 1,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "691": {
    "url": "https://www.erdosproblems.com/691",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 0,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "1110": {
    "url": "https://www.erdosproblems.com/1110",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 3,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "906": {
    "url": "https://www.erdosproblems.com/906",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 2,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "332": {
    "url": "https://www.erdosproblems.com/332",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 0,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "311": {
    "url": "https://www.erdosproblems.com/311",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 0,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "295": {
    "url": "https://www.erdosproblems.com/295",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 1,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "124": {
    "url": "https://www.erdosproblems.com/124",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_expositions": 0,
    "proof_claims": 0,
    "stylesheet": {
      "open": "#E9967A",
      "neutral": "#F0E68C",
      "solved": "#8FBC8F"
    },
    "note": "The status is the id attribute of div.problem-text. style.css maps open, neutral, and solved to different colors. neutral is not the solved id."
  },
  "50": {
    "url": "https://www.erdosproblems.com/50",
    "http": 200,
    "problem_text_id": "neutral",
    "proof_exposit
```
