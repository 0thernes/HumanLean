import csv,json,re,subprocess
from pathlib import Path
B=Path('/workspace/faddat-review'); PIN='40fbd6ad3ef9900e387cde017af9d17c7429d658'
exec(open(B/'build/decisions.py').read()); exec(open(B/'build/decisions2.py').read())
ALL={**{k:v for k,v in D.items() if v}, **D2}
EXCL_PR={'oeis-a131396','mo-450033','wpc-hilbert-twelfth-problem','mo-187176','mo-474314'}
T={r['problem_id']:r for r in csv.DictReader(open(B/'HumanLean/audits/lts/targets/faddat_2026-12-07.csv'))}
OR=json.load(open(B/'open_review_pinned.json'))
inOR={k for s in ('confirmed','flagged','known','reviewed') for k in (OR.get(s) or {})}
E2={r[0]:r for r in json.load(open(B/'extra2.json'))['rows']}
LAND={'arxiv-2002.03957':('d6ad91aab9fd7d3398ea2fd16c90a849242a6ad3','https://lefttosolve.com/r/18937'),
      'mo-328622':('6fd250e97f5954ef566fe3d2ca17633da8b3038f','https://lefttosolve.com/r/21104'),
      'mo-454369':('f9476bf3305f0f07542ea93feb51a7cc07674ddf','https://lefttosolve.com/r/23819')}
LAND.update({k:tuple(v) for k,v in json.load(open(B/'build/land2.json')).items()})
def src(i):
    if i.startswith('mo-'): return f'https://mathoverflow.net/q/{i[3:]}'
    if i.startswith('oeis-a'): return f'https://oeis.org/A{i[6:]}'
    if i.startswith('arxiv-'): return f'https://arxiv.org/abs/{i[6:]}'
    return E2[i][5] if i in E2 else ''
rows=[];out={'flagged':{},'known':{}};skipped=[]
for i,(lab,conf,reason) in ALL.items():
    t=T[i]
    if i in inOR or i in EXCL_PR: skipped.append((i,'open_review' if i in inOR else '0thernes PR')); continue
    m=re.search(r'/pull/(\d+)',t['pr_url'])
    msha,link=(t['merge_commit_sha'],t['pr_url']) if t['merge_commit_sha'] else LAND[i]
    pr=int(m.group(1)) if m else None
    ev=[f'https://github.com/lefttosolve2/open-math-agents/blob/{PIN}/statements/{i}.lean',
        f'https://github.com/lefttosolve2/open-math-agents/blob/{msha}/proofs/{i}.lean',src(i)]
    ev=[e for e in ev if e]
    if not pr: ev.insert(2,link)
    rows.append(dict(id=i,points=int(t['points']),category=lab,evidence=' '.join(ev),reason=reason,confidence=conf,pr=pr or '',merge_or_landed_commit=msha,lts_outcome_at_crawl=t['lts_outcome'],front=t['front']))
    e={'date':'2026-12-07','pr':pr,'evidence':ev,'reason':reason} if pr else {'date':'2026-12-07','evidence':ev,'reason':reason}
    out['known' if lab.startswith('known') else 'flagged'][i]=e
rows.sort(key=lambda r:(-r['points'],r['id']))
for s in out: out[s]=dict(sorted(out[s].items(),key=lambda kv:-int(T[kv[0]]['points'])))
D_=B/'HumanLean/audits/lts/2026-12-07/faddat'
with open(D_/'review_ready.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
(D_/'review_ready.json').write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
json.dump(skipped,open(B/'build/skipped.json','w'))
import collections
c=collections.defaultdict(lambda:[0,0])
for r in rows: c[(r['confidence'])][0]+=1; c[r['confidence']][1]+=r['points']; c[r['category']][0]+=1; c[r['category']][1]+=r['points']
print(len(rows),sum(r['points'] for r in rows),dict(c),'skipped',skipped)
print('no-pr',[r['id'] for r in rows if not r['pr']])
