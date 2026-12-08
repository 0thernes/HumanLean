import json,re,csv,collections
HEAD='a88cb2ed2c11a8486f985c6999cbbbd1bc364e9c'
S=json.load(open('crawl/api_solved.json'))['solved']
by=collections.defaultdict(list)
for r in S: by[r['problem_id']].append(r)
ex=set(json.load(open('exclude_ids.json')))
ours=set(re.findall(r'(?:mo|mse|oeis|arxiv|opg|wpc|wp)-[A-Za-z0-9_.-]*[A-Za-z0-9]',open('/workspace/r2s/lts_submissions.md').read()))
ours|={p['title'].replace('Review: ','') for p in json.load(open('our_prs.json'))}
src=json.load(open('src/onelemma_sources.json'))
def pr_of(pid):
    rs=by[pid]; 
    if not rs: return None
    m=re.search(r'/pull/(\d+)',rs[0]['pr_url']); return int(m.group(1)) if m else rs[0]['pr_url']
def pts(pid): return sum(r['points'] or 0 for r in by[pid])
def solvers(pid): return sorted({r['handle'] for r in by[pid]})
def purl(pid): return f'https://github.com/lefttosolve2/open-math-agents/blob/{HEAD}/proofs/{pid}.lean'
def surl(pid): return f'https://github.com/lefttosolve2/open-math-agents/blob/{HEAD}/statements/{pid}.lean'
C=[]
def add(pid,label,conf,reason,evidence,section=None):
    section=section or ('known' if label=='known-labeled-open' else 'flagged')
    C.append(dict(id=pid,section=section,label=label,confidence=conf,points=pts(pid),outcome=';'.join(sorted({r['outcome'] for r in by[pid]})),solvers=';'.join(solvers(pid)),
      entry=dict(date='2026-12-08',pr=pr_of(pid),evidence=evidence+[surl(pid),purl(pid)],reason=reason)))
# hand-reviewed
add('mse-1141526','degenerate witness','high',"The question (Math.SE 1141526, 'Are all δ-hyperbolic groups CAT(0)?') is the well-known open problem, as the statement's own docstring says. The formal IsCAT0Group asks for some metric space X with an isometric, proper, cocompact action, but nowhere requires X to be nonempty. The merged proof takes X = Empty: completeness, the CN inequality, properness and cocompactness (with K = ∅) all hold vacuously. The open problem is untouched; the definition needs Nonempty X.",["https://math.stackexchange.com/questions/1141526"])
add('mo-392549','degenerate witness','high',"MathOverflow 392549 asks about a smooth Q-variety V. A variety is nonempty under every standard convention (integral, or at least geometrically reduced and nonempty). The formal statement quantifies over every Scheme V with a smooth, separated, finite-type map to Spec Q and no nonemptiness or integrality hypothesis. The merged disproof uses the empty scheme, for which every density hypothesis holds vacuously and no Q-point exists. The question as asked is not refuted.",["https://mathoverflow.net/questions/392549"])
add('mo-449997','degenerate witness','medium',"MathOverflow 449997 asks how Lovász's Corollary (rigid iff every edge-doubling contains two edge-disjoint spanning trees) follows from his Theorems 1 and 2; it is a request for a derivation of a textbook corollary. The merged disproof uses the edgeless graph on 2 vertices, where the doubling condition is vacuous and Theorem 1's condition fails (0 ≥ 1). That edge case shows the literal sentence needs 'G has an edge' (or n ≤ 1), which the statement's docstring itself notes; it is not a refutation of the corollary for graphs with edges, and the source was never an open problem.",["https://mathoverflow.net/questions/449997"])
add('mo-92533','degenerate witness','medium',"MathOverflow 92533 asks whether a nowhere-vanishing Fourier transform is necessary for translates of an integrable f to approximate its radial part R(f) in L¹. The merged disproof takes f = 0 (and n = 1, where SO(1) is trivial so R(f) = f). With f = 0 both sides vanish and the Fourier transform is identically 0, so the literal implication fails for a trivial reason. The question as intended (non-zero f, the span of translates of f) is not addressed; the formal statement needs f ≠ 0.",["https://mathoverflow.net/questions/92533"])
add('mo-479648','known-labeled-open','high',"MathOverflow 479648 asks whether the asker's model-theoretic reformulation of Fitting's Theorem 6.1 holds. Emil Jeřábek's comment on the question already resolves it: Kripke models with u ≤ v ⟹ M_u ⊆ M_v are exactly those validating LEM for atomic formulas, so P(c) ∨ ¬P(c) is a counterexample; the asker accepted this in a reply. The formal statement is exactly that comment (the docstring cites it). It is a known answer, not a new result.",["https://mathoverflow.net/questions/479648"])
add('mo-281476','statement mismatch','high',"MathOverflow 281476 asks for a tighter concentration bound for ‖P_V x‖ for x uniform on the sphere, one that gives 0 and 1 exactly at m = 0 and m = D. The formal statement only asserts that the projection onto ⊥ has norm 0 and the projection onto ⊤ preserves the norm: the two boundary cases the asker already knows, with no randomness and no bound. The merged proof is two library facts (Submodule.norm_starProjection_apply). The question asked is not stated.",["https://mathoverflow.net/questions/281476"])
# one-lemma family
SEEN=set('mo-105854 mo-325756 mo-59638 mo-68950 mo-80340 mo-39872 mo-281142 mo-20106 mo-78556 mo-155162 mo-56144 mo-212623 mo-181963 mo-311566 mo-262682 mo-182682 mo-294006 mo-419970 mo-383232 mo-100776 mo-263940 mo-346910 mo-357098 mo-87548 mo-357570 mo-301011 mo-29586 mo-496664 mo-292152 mo-450922 mo-421132 mo-434832 mo-418802 mo-411862 mo-475124 mo-53952 mo-496151 mo-265564 mo-207360 mo-379170 mo-42696 mo-414431 mo-473746 mo-189196 mo-434606 mo-201374 mo-498032 mo-396240 mo-222116 mo-240288 mo-298906 mo-265384 mo-381363 mo-116686 mo-358502 mo-343476 mo-330268 mo-405899 mo-39255 mo-344406 mo-503619 mo-198419 mo-381681'.split())
MED={'mo-459347','mo-157448','mo-356503','mo-486049'}
sel=json.load(open('scan/onelemma_mo.json'))
done={c['id'] for c in C}
for pid,p,h,body in sel:
    if pid in done: continue
    last=body.split('⏎')[-1].strip()
    if 'disproof' in body: continue
    s=src.get(pid); 
    if not s: continue
    q=re.split(r'(?<=[?])\s',s['body']); qs=[x for x in q if x.strip().endswith('?')]
    ask=(qs[0] if qs else s['body'][:240]).strip()[:300]
    st=open(f'main/statements/{pid}.lean').read(); m=re.search(r'theorem main(.*?):=',st,re.S); mt=re.sub(r'\s+',' ',m.group(1)).strip(' :')[:200] if m else ''
    reason=(f"The merged proof is one library step: `{last[:140]}`. So the formal statement ({mt}) is a theorem already in Mathlib. "
            f"The source (MathOverflow {pid[3:]}, '{s['title']}') asks: \"{ask}\" The formal statement does not state that question, so the accepted proof does not answer it, and the item should not score as an open problem.")
    add(pid,'statement mismatch','medium' if pid in MED else 'high',reason,[s['link']])
# exclusions
final=[];dropped=[]
for c in C:
    pid=c['id']; why=None
    if pid in ex: why='already in open_review.json/community_review.json'
    elif pid in ours: why='0thernes PR open or planned (MOGGING lane)'
    elif 'faddat' in c['solvers'].split(';'): why='faddat-solved: deferred to the faddat lane'
    elif not by[pid]: why='no credited proof'
    (dropped if why else final).append(dict(c,dropped=why) if why else c)
json.dump(final,open('out/review_candidates.json','w'),indent=1,ensure_ascii=False)
with open('out/review_candidates.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['id','section','label','confidence','points','outcome','pr','evidence','reason'])
    for c in final: w.writerow([c['id'],c['section'],c['label'],c['confidence'],c['points'],c['outcome'],c['entry']['pr'],' '.join(c['entry']['evidence']),c['entry']['reason']])
json.dump(dropped,open('out/review_candidates_dropped.json','w'),indent=1,ensure_ascii=False)
cc=collections.Counter((c['confidence'],c['label']) for c in final)
print(len(final),'dropped',len(dropped),cc,'points',sum(c['points'] for c in final))
print(collections.Counter(d['dropped'] for d in dropped))
