import csv,json,re,collections
from pathlib import Path
B=Path('/workspace/faddat-review'); A=B/'HumanLean/audits/lts/2026-12-07/faddat'; PIN='40fbd6ad3ef9900e387cde017af9d17c7429d658'
T={r['problem_id']:r for r in csv.DictReader(open(B/'HumanLean/audits/lts/targets/faddat_2026-12-07.csv'))}
F={r['problem_id']:r for r in csv.DictReader(open(A/'findings.csv'))}
RR={r['id']:r for r in csv.DictReader(open(A/'review_ready.csv'))}
P={r['problem_id']:r['tags'] for r in csv.DictReader(open(B/'patterns.csv'))}
TC={}
if (B/'tc_results.jsonl').exists():
    for l in open(B/'tc_results.jsonl'): d=json.loads(l); TC[d['problem_id']]=d
step=lambda i: bool(re.search(r'\.R\d+\.H\d+',i))
pts=lambda i:int(T[i]['points'] or 0)
FP={'mo-322058':'The critique that the witness is "a proposition" was wrong: the Sierpiński space is a valid topological space.',
    'mo-324135':'The linear counterexample is legitimate for the question as asked.',
    'mo-290324':'The earlier contradictory-bounds tag was wrong: the bounds in the statement are consistent.',
    'mo-322350':'The trivial line-bundle counterexample is literally valid for the question as asked.',
    'mo-373265':'The question as written says g∘T = id_X (left inverse); the statement follows that wording, so the T = 0 counterexample matches the text. The wording looks like a typo for T∘g = id_Y, which is a matter for the asker, not a formalization defect.',
    'mo-495297':'p = X² gives monodromy Z/2 and trivial Gal(X²/ℚ); that is a legitimate counterexample to the literal comparison the question draws.',
    'mo-168909':'ℓ^∞ = (ℕ →ᵇ ℂ) as the C*-algebra makes the algebraic tensor product fail; that is a real counterexample to the literal question.',
    'mo-197787':'On ℙ¹, S³Ω ⊗ O(4) = O(−2) has H¹ = ℂ; the negation is correct mathematics for that special case.',
    'mo-498994':'The negation builds a connected planar group from a Jones-type additive function; it is substantive, not a degenerate witness.',
    'arxiv-1908.10910':'(kept, with a different reason) The earlier contradictory-bounds tag was wrong; the row is in review_ready as a statement mismatch for another reason.'}
HUMAN=['mo-455380','mo-149874','mo-225648','mo-429722','mo-340111','mo-506793','mo-462304','mo-279072','arxiv-1906.09006','mo-314269','mo-474637','mo-366453','mo-137614','mo-302132','arxiv-2312.16766','mo-109820x']
HUMAN=[h for h in HUMAN if h in T]
rows=[]
for i,t in T.items():
    f=F.get(i,{}); tc=TC.get(i,{})
    rows.append(dict(problem_id=i,front=t['front'],step=step(i),lts_outcome=t['lts_outcome'],points=pts(i),
        template_tags=P.get(i,''),prior_verdict=f.get('verdict',''),prior_builds=f.get('builds',''),
        kernel_rerun=tc.get('verdict',''),review_ready=RR[i]['category'] if i in RR else '',
        confidence=RR[i]['confidence'] if i in RR else '',
        note=FP.get(i,'') or ('needs a human read' if i in HUMAN else '')))
with open(A/'deep_dive.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
tot=sum(r['points'] for r in rows)
def tab(key,flt=lambda r:True):
    c=collections.defaultdict(lambda:[0,0])
    for r in rows:
        if flt(r): k=key(r); c[k][0]+=1; c[k][1]+=r['points']
    return sorted(c.items(),key=lambda kv:-kv[1][1])
def md(items,h):
    s=f'| {h} | Claims | Points | Share of {tot:,} |\n| --- | ---: | ---: | ---: |\n'
    for k,(n,p) in items: s+=f'| {k} | {n:,} | {p:,} | {100*p/tot:.2f}% |\n'
    return s
rr=[r for r in rows if r['review_ready']]
J=lambda xs:', '.join(f'`{x}`' for x in xs)
o=[]
o.append(f"""# faddat deep dive, 2026-12-07

Evidence-only. Every Left to Solve (LTS) file below is read at `lefttosolve2/open-math-agents` commit `{PIN}` (3:35 PM PST, Dec 7), and every proof link in `review_ready` points at the commit where faddat's version landed. This document critiques files, not people. It makes no claim about motive or identity, and nothing in it was posted anywhere.

A finding here is an erratum about a formal statement: the file does not certify the problem the source poses. None of these findings is a disproof of faddat's mathematics. Nothing here says the negation of any of his stated claims was kernel-checked by HumanLean.

## Headline

- Claims in the target list: {len(rows):,}, worth {tot:,} points.
- Filing-ready findings (`review_ready.csv`, `review_ready.json`): {len(rr)} claims, {sum(r['points'] for r in rr):,} points ({100*sum(r['points'] for r in rr)/tot:.2f}% of his total).
  - High confidence: {sum(r['confidence']=='high' for r in rr)} claims, {sum(r['points'] for r in rr if r['confidence']=='high'):,} points.
  - Medium confidence: {sum(r['confidence']=='medium' for r in rr)} claims, {sum(r['points'] for r in rr if r['confidence']=='medium'):,} points.
- Points on claims LTS still marks pending (unreviewed): {sum(r['points'] for r in rows if r['lts_outcome']=='pending'):,} ({100*sum(r['points'] for r in rows if r['lts_outcome']=='pending')/tot:.1f}%).
- Conditional results presented as unconditional: 0 found. The four conditional statements (`oeis-a005846`, `oeis-a352337`, `mo-106989`, `oeis-a131396`) state their hypothesis plainly in the formal statement. The first three are filed as "known result labeled open". `oeis-a131396` is excluded because 0thernes already has review PR #225171 open on it.
- `faddat/neon-lean` at `ae25838876d9e4f375d681b38ba388160f08f214` builds with 0 warnings, and its 81 `#print axioms` lines stay within `propext`, `Classical.choice`, and `Quot.sound`. Its conditional theorems carry their hypotheses in their types, and the README describes them as reductions. No README-versus-kernel mismatch of the kinds listed was found.
- No preprint by the account is linked from his LTS files or from `neon-lean`. Section (d) has the details.

## Labels

Each `review_ready` row carries exactly one of the following labels:
- "vacuous formalization": the statement is trivially true or carries no content.
- "statement mismatch": the formal statement differs from the source's wording.
- "degenerate witness": an empty or trivial model settles it.
- "conditional result presented as unconditional".
- "known result labeled open".

""")
o.append(md(tab(lambda r:r['review_ready'],lambda r:r['review_ready']),'Label'))
o.append(f"""
## (c) Points exposure

How points are counted comes from `lib/outcome.ts` at the pin. A proof of an open problem is credited when it merges, but it counts as solved only once a review in `content/open_review.json` confirms it. A `flagged` entry turns the outcome into `misstated`, and `tools/flagged_hold.sh` holds the proof. A `known` entry turns it into `known`. Reduction steps are `step` and carry their own small point values.

### By LTS outcome at crawl time

""")
o.append(md(tab(lambda r:r['lts_outcome']),'LTS outcome'))
o.append("\n### By front and kind\n\n")
o.append(md(tab(lambda r:f"{r['front']} / {'reduction step' if r['step'] else 'top-level'}"),'Front / kind'))
mo_oeis_routine=[r for r in rr]
o.append(f"""
The top-level MathOverflow, arXiv and OEIS rows are scored as open problems. Many are research questions or reference requests whose formal statement is a numeric instance or a finite table. Those are the bulk of the statement-mismatch findings. The {sum(1 for r in rows if r['step']):,} reduction steps are LTS-generated hypothesis steps worth {sum(r['points'] for r in rows if r['step']):,} points in total. None of them is in `review_ready`. A "duplicate" or "special case" fidelity label on a step is not a defect under the filing rules.

### By HumanLean evidence state

""")
def state(r):
    if r['review_ready']: return f"review_ready: {r['review_ready']}"
    if r['note'] and r['problem_id'] in FP: return 're-read, no defect (prior critique withdrawn or legitimate counterexample)'
    if r['note']: return 'template-flagged, needs a human read'
    if r['prior_verdict']=='survives': return 'survives every applied check'
    if r['prior_verdict']=='fails' and r['step']: return 'prior fail on a reduction step (dup / special-case label, not filing-ready)'
    if r['prior_verdict']=='fails': return 'prior fail, excluded (our open PR or already known)'
    return 'inconclusive'
o.append(md(tab(state),'State'))
o.append("\n### Template exposure (b)\n\nThe tags come from `tools/patterns.py` run over every file at the pin. A row can carry several tags. A tag alone puts a claim in the candidate pool, not in `review_ready`. Every `review_ready` row was re-read against its source.\n\n| Template | Claims | Points | In review_ready | Points in review_ready |\n| --- | ---: | ---: | ---: | ---: |\n")
tg=collections.defaultdict(lambda:[0,0,0,0])
for r in rows:
    for t in (r['template_tags'].split(';') if r['template_tags'] else []):
        tg[t][0]+=1; tg[t][1]+=r['points']
        if r['review_ready']: tg[t][2]+=1; tg[t][3]+=r['points']
for t,v in sorted(tg.items(),key=lambda kv:-kv[1][1]): o.append(f'| {t} | {v[0]} | {v[1]:,} | {v[2]} | {v[3]:,} |\n')
o.append("""
A wider literal-list scan found 21 statements (811 points) that define their sequence by a hard-coded table. A Barker-recurrence search matched `oeis-a101348` and `oeis-a335411`. A conditional-hypothesis search matched the four plainly conditional files listed in the headline.

## (a) Public GitHub, read-only

`gh repo list faddat` returns 400 repositories, 105 of them non-forks. Two contain Lean: `neon-lean` and a fork of `open-math-agents`. A code search for `lefttosolve` under the account returned nothing.

`neon-lean` at `ae25838876d9e4f375d681b38ba388160f08f214` (9 commits, Nov 29 2026):
- `lake build` exits 0 with 28 jobs and 0 warnings; the log is `neon_build.log` in the working folder.
- The only `sorry`, `admit`, `native_decide`, or `axiom` tokens are in comments.
- `NeonLean/AxiomCheck.lean` has 81 `#print axioms` lines. 80 depend on a subset of the three standard axioms, and 1 (`hasBoundedDivisor_mono`) depends on none.
- `rsaRecoverKey_breaks_rsa` (`NeonLean/Crypto.lean:584`) takes `oracle : Nat → Bool` with `hOracle : ∀ k, oracle k = true ↔ HasBoundedDivisor N k`. It is a reduction to a DIV oracle, and the README lists it under reductions.
- `DIV_k2_inP` (`NeonLean/Div.lean:796`) is `InP DIV_k2`, and `DIV_k2` is divisibility by 2 (`hasBoundedDivisor_two_iff`). The README calls it DIV_k2 ∈ P, which is accurate.
- `ShubSmaleSmoothHard` (`NeonLean/ShubSmaleBarrier.lean:384`) is a defined `Prop`, not an axiom, and the RSA consequence is stated as an implication from its negation.
- The Wiener, Pollard, and Fermat attacks carry their key-weakness hypotheses in their types.

Verdict: none of these is a conditional result presented as unconditional at the kernel level. The repository has no `OMA.solution` and no link to LTS claims.

## (d) Papers and preprints

No preprint, Zenodo record, or DOI authored by the account is linked from his LTS proof files or from `neon-lean`. The URLs in his LTS files point at:
- other LTS proof files (48 links, attribution of adapted proofs);
- the Apache license (20);
- source problems: arXiv 6, MathOverflow 5, OEIS 5, Wikipedia 3, erdosproblems.com 2;
- three third-party papers cited as sources (alexhealy.net queens, randomwalk.de, kostochk.web.illinois.edu).

There is no paper of his to compare against the formalizations. This section is therefore empty by evidence, not by omission.

## Excluded after re-reading

""")
for k,v in FP.items():
    if k in T and k not in RR: o.append(f'- `{k}` ({pts(k)} pts): {v}\n')
o.append(f"""- `mo-187176` and `oeis-a131396`: open 0thernes review PRs #225190 and #225171.
- `mo-506109`: LTS already marks it `known`.

These template-flagged rows still need a human read; their statements are substantive enough that a quick read could not settle them: {J(HUMAN)}. The 49 `junk_value_lemma` rows outside `review_ready` were not individually triaged.

## Method

- Pin: `{PIN}`.
- For each candidate, the statement at the pin was read next to the source text: MathOverflow bodies from the StackExchange API, OEIS and arXiv problem text from LTS `data/extra2.json`.
- Faddat's proof file at its merge or landed commit was compared byte-for-byte with the pin. 101 of 102 match. For `arxiv-2002.03957`, the later file is a re-golfed proof of the same statement. The landed author is `faddat` per the `lefttosolve.com/r/<n>` receipts for the rows without a GitHub PR.
- Exclusions were checked against `open_review.json` at the pin and on main as of 4:40 PM PST, and against the four open 0thernes review PRs.
""")
(A/'deep_dive.md').write_text(''.join(o))
print('ok',len(rows))
