import json,collections,os,re
S=json.load(open('crawl/api_solved.json'))['solved']
cred=re.compile(r'Credit:\s*@([A-Za-z0-9-_]+)')
stat={}
self_rows=[];tot=collections.Counter();selfp=collections.Counter()
for r in S:
    pid=r['problem_id']
    if r['outcome'] not in ('pending','open','misstated','known'): continue
    if pid not in stat:
        f=f'main/statements/{pid}.lean'
        stat[pid]=None
        if os.path.exists(f):
            m=cred.search(open(f,errors='replace').read(4000)); stat[pid]=m.group(1) if m else ''
    a=stat[pid]
    tot[r['outcome']]+=r['points'] or 0
    if a and a.lower()==r['handle'].lower():
        selfp[r['outcome']]+=r['points'] or 0; self_rows.append((pid,r['handle'],r['outcome'],r['points']))
print('statement files found',sum(1 for v in stat.values() if v is not None),'with credit',sum(1 for v in stat.values() if v))
print('points by outcome',dict(tot)); print('self-formalized+proved points',dict(selfp),'rows',len(self_rows))
c=collections.Counter(h for _,h,o,_ in self_rows if o=='pending'); print(c.most_common(15))
json.dump(self_rows,open('scan/self_stmt.json','w'))
# trivial steps
st=[r for r in S if r['outcome']=='step']
triv=[];P=re.compile(r'theorem\s+OMA\.solution\b[^\n]*:=\s*(?:by\s+(?:trivial|simp|decide|rfl|exact\s+trivial|intros?\s*;?\s*trivial)\s*$|trivial\s*$|True\.intro\s*$|⟨⟩\s*$)',re.M)
for r in st:
    f=f"main/proofs/{r['problem_id']}.lean"
    if os.path.exists(f):
        t=open(f,errors='replace').read()
        if P.search(t): triv.append((r['problem_id'],r['handle'],r['points']))
print('trivial one-tactic steps',len(triv),sum(p or 0 for _,_,p in triv))
json.dump(triv,open('scan/trivial_steps.json','w'))
print(collections.Counter(h for _,h,_ in triv).most_common(10))
