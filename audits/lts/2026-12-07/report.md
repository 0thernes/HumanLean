# LTS audit 2026-12-07

Times are America/Los_Angeles. This file is a hostile-referee audit. It does not open issues on Left to Solve.

## Pins

- open-math-agents `8557e03ddfae04127636307143deb48ed1d4cd64`
- formal-conjectures pin from catalog meta `9097e2f90e66d2f6244209cb1c07f7120d17ec53`
- multinomial-tv-conjecture `e5c248d038e58f49859d27f7ae01bd05d65c4070`
- HumanLean `d790b2aecb1a8b791a38e31f8d45776ef92cf225`

## Counts

- Lean files scanned under proofs/: 54929
- Typechecked with tools/check.sh in this report's older sample: 3

## Claim map and typecheck

Claim map rows: 88441. Merge SHA on 88.58% (78340). Lean path on 99.61%.
Outcomes: `{"step": 72061, "known": 6748, "warmup": 82, "open": 3099, "pending": 4053, "misstated": 2398}`.
Reference snapshot 2026-12-07T10:26:00Z: 48593 rows, sha256 `29f0e5f565ead49813a087781ea6ed40687202102bd7efbe5a53f1c7210d2659`, about 97.4% with a merge SHA and 99.6% with a Lean path. Their outcomes: `{"step": 19038, "pending": 16133, "known": 8320, "open": 3093, "misstated": 1927, "warmup": 82}`. Their Erdős count: 12899. This map's Erdős flag: 28276.
The reference was not fetched. This map is every proofs/, reductions/, and statements/ file plus squash subjects that name an id no longer on disk, built from `git log` subjects ending in `(#PR)`. Warmup matches (82). Open is 3099 against their 3093. The row count is higher because their snapshot is not this full file set. A proof id that is not in catalog.json, extra.json, or statements.json is a step here; their pending count is much larger, so they label many of those ids pending. Files whose landing commit is a site batch or a conflict resolution have no `(#PR)` subject, which is why the merge-SHA rate is below 97.4%.

Typecheck rows: 193. Bucket a is every Erdős proof whose outcome is open. Bucket c is the vacuity-pattern files and was run before the rest of bucket b. Bucket b is every misstated proof; rows here are the prefix of that queue, and `humanlean typecheck-lts` continues from this jsonl. Bucket d, the seeded sample, starts after b. Exit 137 is the process being killed, not a Lean error.
- bucket a: attempted 11, built 10, failed 1
- bucket b: attempted 111, built 110, failed 1
- bucket c: attempted 71, built 69, failed 2
- bucket d: attempted 0, built 0, failed 0

reductions/ comment-stripped scan: 24272 files, hits `{"sinf_empty": 23}`.

- Findings by severity: high 5, medium 3, low 0, info 406
- Comment-stripped token hits: `{"sorry": 0, "admit": 0, "native_decide": 0, "implemented_by": 0, "extern": 0, "axiom": 0, "trivial_main": 3, "sinf_empty": 74}`
- Catalog rows with a proof file and erdosState open: 647 (77 headlines)
- Catalog rows with a proof file and kind known: 1554

Built means tools/check.sh returned verdict accepted on the declared formal-conjectures commit, toolchain leanprover/lean4:v4.33.1 from that checkout's lean-toolchain. The other proof files were not built.

## Our findings

### SELF-leanchecker-sorry (medium, high)

leanchecker exit 0 does not reject a module whose proof is sorry

Replay status failed for [{'module': 'PalomarSolution', 'exit': 124, 'tail': "[Errno 2] No such file or directory: 'lake'"}, {'module': 'FormalAtlas.CollatzContFrac', 'exit': 124, 'tail': "[Errno 2] No such file or directory: 'lake'"}]. PalomarChallenge exit 124. leanchecker exit 0 on PalomarChallenge, which contains sorry. The replay checks compiled oleans. It is not a sorry filter. Toolchain: [Errno 2] No such file or directory: 'lean'. leanchecker sha256 None. nanoda: nanoda_bin is in the v4.35.0 toolchain and requires a JSON config plus a lean4export file. No export was replayed. tail=[Errno 2] No such file or directory: 'lake'. lean4lean: Invoked as `lake env lean4lean PalomarSolution`. A replay is not claimed from this output. tail=[Errno 2] No such file or directory: 'lake'.

Evidence: https://github.com/0thernes/HumanLean/blob/main/PalomarChallenge.lean

Repro: `lake env leanchecker PalomarSolution; lake env leanchecker PalomarChallenge`

### SELF-challenge-sorry (info, high)

Challenge files contain sorry on purpose

sorry remains in PalomarChallenge.lean, RefutationChallenge.lean. The banned-token check allows that filename suffix. Solution files are held to the scan. Root lakefile does not require mathlib.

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

proofs/Erdos602.erdos_602.lean exists. data/catalog.json records kind open and erdosState open for Erdos602.erdos_602. tools/check.sh on this checkout accepted it against FormalConjectures.ErdosProblems.602 at upstreamCommit 9097e2f90e66d2f6244209cb1c07f7120d17ec53 with axioms propext, Classical.choice, Quot.sound, and the verdict JSON still says kind open. Fetched https://www.erdosproblems.com/602: problem-text id is 'neutral', proof expositions 0, proof claims 1. The stylesheet's solved id is the string solved. This page's id is not solved. This audit does not judge the combinatorial argument, and it did not post on the site. Typechecked in 17.45s. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.

Evidence: https://www.erdosproblems.com/602

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64 && tools/check.sh proofs/Erdos602.erdos_602.lean verdict.json`

### LTS-erdos-708 (high, high)

Erdős 708: checker-accepted upper bound contradicts the lower bound in the statement comment

statements/erdos-708.lean defines g as sInf of AdmissibleSize and its theorem main is sorry. The comment records Erdős and Surányi: g(n) ≥ (2-o(1))n. proofs/erdos-708.lean proves g n ≤ n + 1, with a branch that rewrites an empty admissible set through Nat.sInf_empty (sInf of the empty set of naturals is 0). g(n) ≤ n+1 and g(n) ≥ (2-o(1))n cannot both hold for large n, so the formal g is not the g in that comment. tools/check.sh accepted the proof: axioms propext, Classical.choice, Quot.sound. The stronger source question g(n) ≤ 2n is discussed in the comment and is not a separate theorem. Live page https://www.erdosproblems.com/708: problem-text id 'neutral', proof expositions 0, proof claims 1. Typechecked in 21.01s. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.

Evidence: https://www.erdosproblems.com/708

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64 && git clone https://github.com/google-deepmind/formal-conjectures .oma/formal-conjectures && git -C .oma/formal-conjectures checkout 9097e2f90e66d2f6244209cb1c07f7120d17ec53 && (cd .oma/formal-conjectures && lake exe cache get) && tools/check.sh proofs/erdos-708.lean verdict.json`

### LTS-trivial-1 (high, high)

Main solution is trivial in proofs/oeis-a131396.lean

statements/oeis-a131396.lean defines both A131394_is_permutation and A131396_is_complement_of_A131397 as True. The proof is intro _; exact trivial. The comment describes an OEIS complement conjecture. This file was not in the typecheck sample. Typechecked in 66.83s. Axioms: OMA.solution: [].

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/8557e03ddfae04127636307143deb48ed1d4cd64/proofs/oeis-a131396.lean

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64`

### LTS-trivial-2 (high, medium)

Main solution is trivial in proofs/Erdos373.erdos_373.variants.maximal_solution.R1.H1.lean

The solution theorem is `:= by trivial` for reduction hypothesis H1. This file was not in the typecheck sample, so acceptance by tools/check.sh is not claimed here. Typechecked in 40.71s. Axioms: OMA.solution: [].

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/8557e03ddfae04127636307143deb48ed1d4cd64/proofs/Erdos373.erdos_373.variants.maximal_solution.R1.H1.lean

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64`

### LTS-trivial-3 (high, high)

Main solution is trivial in proofs/wpc-hilbert-twelfth-problem.lean

statements/wpc-hilbert-twelfth-problem.lean says the general case is open and that isAnalyticOnDomain and specialValuesGenerateAllAbelianExtensions are Prop fields. The proof is exact ⟨⟨fun z => z, True, True⟩, True.intro, True.intro⟩. The statement file says the theorem body stays sorry. This file was not in the typecheck sample. Typechecked in 237.74s. Axioms: OMA.solution: propext, Classical.choice, Quot.sound.

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/8557e03ddfae04127636307143deb48ed1d4cd64/proofs/wpc-hilbert-twelfth-problem.lean

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64`

### LTS-erdos-open-catalog (medium, high)

77 headline Erdős problems have a proof file while catalog erdosState is open

647 catalog rows with a proof file have erdosState open, including variants and parts. 77 of those ids have no .variants or .parts. A file in proofs/ is not, by itself, a claim that erdosproblems.com has changed status. First ids: #142 (Erdos142.erdos_142), #40 (Erdos40.erdos_40), #500 (Erdos500.erdos_500), #593 (Erdos593.erdos_593), #18 (Erdos18.erdos_18a), #18 (Erdos18.erdos_18b), #18 (Erdos18.erdos_18c), #1063 (Erdos1063.erdos_1063.better_upper), #279 (Erdos279.erdos_279), #326 (Erdos326.erdos_326), #75 (Erdos75.erdos_75), #906 (Erdos906.erdos_906).

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/8557e03ddfae04127636307143deb48ed1d4cd64/data/catalog.json

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64 && python3 -c "import json;print(json.load(open('data/catalog.json'))['meta'])"`

### LTS-sinf-empty (medium, high)

74 proof files use sInf_empty after comment stripping

Nat.sInf of an empty set is 0. A bound that is true of 0 can hold because the admissible set was empty. Sample: proofs/Erdos787.erdos_787.variants.sanders.lean, proofs/PierceBirkhoff.pierce_birkhoff_conjecture.lean, proofs/oeis-a251719.lean, proofs/oeis-a298210.lean, proofs/oeis-a375089.lean, proofs/Erdos544.erdos_544.parts.ii.R1.H1.lean, proofs/Erdos393.erdos_393.variants.berend_osgood.R1.H2.lean, proofs/oeis-a370740.R1.H4.lean.

Evidence: https://github.com/lefttosolve2/open-math-agents/blob/8557e03ddfae04127636307143deb48ed1d4cd64

Repro: `git clone --depth 1 https://github.com/lefttosolve2/open-math-agents.git oma && cd oma && git fetch --depth 1 origin 8557e03ddfae04127636307143deb48ed1d4cd64 && git checkout 8557e03ddfae04127636307143deb48ed1d4cd64 && rg -n sInf_empty proofs`

## Typecheck sample

The sample was chosen before the verdicts: proofs/erdos-708.lean and proofs/Erdos602.erdos_602.lean because those problems were named in the audit brief, and proofs/erdos-1011.lean because it is the lexicographically first proofs/erdos-*.lean. Three files out of the proofs/ tree.
These verdicts were produced at `4c8bf1e15683669538b3e6d175badaccc12b5a9d`, which is not the pinned checkout `8557e03ddfae04127636307143deb48ed1d4cd64`.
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
