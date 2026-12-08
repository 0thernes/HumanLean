import json,collections,os,re
S=json.load(open('crawl/api_solved.json'))['solved']
by=collections.defaultdict(list)
for r in S: by[r['problem_id']].append(r)
H={h['pid']:h for h in json.load(open('scan/hits_pts.json'))}
def strip(s):
    s=re.sub(r'/-.*?-/','',s,flags=re.S); s=re.sub(r'--[^\n]*','',s); return s
PAT=[('prop_field_True',re.compile(r'⟨[^⟩]{0,120}\bTrue\b\s*,|,\s*True\s*⟩|True\.intro\s*,\s*True\.intro')),
('fun_True',re.compile(r'fun\s+_\s*(?:_\s*)?=>\s*True\b|fun\s+_\s*(?:_\s*)?=>\s*False\b')),
('empty_type',re.compile(r'\b(?:Empty|PEmpty)\b(?!\.elim)|isEmptyElim|IsEmpty\b|Fin\.elim0|\.elim0|Homeomorph\.empty|emptyTo')),
('unit_type',re.compile(r'\b(?:Unit|PUnit)\b')),
('empty_set_witness',re.compile(r'⟨\s*∅\s*,|refine\s*⟨\s*∅|use\s+∅|exists\s+∅')),
('zero_witness',re.compile(r'refine\s*⟨\s*0\s*,|⟨\s*0\s*,\s*(?:le_refl|by simp|le_rfl)|use\s+0\b|h(?:\.\d)?\s+0\b|\(h\s+0\)')),
('prop_witness',re.compile(r'⟨[^⟩]{0,40}\bProp\b\s*,')),]
out=[]
for pid,rs in by.items():
    f=f'main/proofs/{pid}.lean'
    if not os.path.exists(f): continue
    t=strip(open(f,errors='replace').read())
    m=re.search(r'theorem\s+OMA\.(solution|disproof)\b',t)
    if not m: continue
    body=t[m.start():m.start()+500]
    hits=[n for n,p in PAT if p.search(body)]
    if not hits: continue
    lines=[l for l in t.splitlines() if l.strip() and not l.startswith('import')]
    h=H.get(pid)
    out.append(dict(pid=pid,polarity=m.group(1),witness=';'.join(hits),stmt_template=h['rules'] if h else '',points=sum(r['points'] or 0 for r in rs),outcome=';'.join(sorted({r['outcome'] for r in rs})),solvers=';'.join(sorted({r['handle'] for r in rs})),pr=';'.join(sorted({r['pr_url'] for r in rs})),proof_lines=len(lines),body=re.sub(r'\s+',' ',body)[:300]))
json.dump(out,open('scan/degenerate.json','w'),indent=0)
c=collections.Counter(o['outcome'] for o in out); print(len(out),c)
both=[o for o in out if o['stmt_template']]
print('with statement template',len(both),sum(o['points'] for o in both))
for o in sorted(both,key=lambda x:-x['points']): print(o['points'],o['outcome'],o['pid'],o['witness'],o['stmt_template'],o['proof_lines'])
