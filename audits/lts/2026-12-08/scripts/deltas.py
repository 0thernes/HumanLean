import json,sys,collections,re
sys.path.insert(0,'/workspace/lts/scripts')
import importlib.util
spec=importlib.util.spec_from_file_location('f','/workspace/lts/scripts/fetch_lts.py'); f=importlib.util.module_from_spec(spec); spec.loader.exec_module(f)
B=json.load(open('/workspace/lts/snapshots/20261207T115655Z.json'))
S=json.load(open('crawl/api_solved.json'))
rows=S['solved']
oc=collections.Counter(r['outcome'] for r in rows); pts=collections.Counter()
for r in rows: pts[r['outcome']]+=r.get('points') or 0
tot=sum(pts.values())
html=open('crawl/contributors').read()
txt=f.rsc_text(html); i=txt.find('"rows":[{"rank":1')
board=json.JSONDecoder().raw_decode(txt,i+7)[0] if i>=0 else []
hdr=re.search(r'"children":\["([\d,]+)"," ","(?:with points|active in this window)"," · ","([\d,]+)"',txt)
out={'fresh_solved_count':S['count'],'outcomes':dict(oc),'points_by_outcome':dict(pts),'total_points':tot,
 'baseline_outcomes':B['outcomes'],'baseline_points':B['points_by_outcome'],
 'board_rows':len(board),'board_hdr':hdr.groups() if hdr else None}
bt=sum(B['points_by_outcome'].values())
out['unreviewed_share_now']=pts['pending']/tot; out['unreviewed_share_base']=B['points_by_outcome']['pending']/bt
out['baseline_total']=bt
# per-user api deltas
bu=collections.Counter(); nu=collections.Counter(); bpend=collections.Counter(); npend=collections.Counter()
for u,v in B['users'].items(): bu[u]=v.get('points_api_solved') or 0; bpend[u]=v.get('pending',0)
for r in rows: nu[r['handle']]+=r.get('points') or 0
for r in rows:
    if r['outcome']=='pending': npend[r['handle']]+=1
bb={r['handle']:r for r in B['board_top500']}
nb={r['handle']:r for r in board}
top=[]
for r in board[:30]:
    h=r['handle']; o=bb.get(h)
    top.append(dict(rank=r['rank'],handle=h,points=r['points'],solved=r.get('solved'),base_rank=o['rank'] if o else None,base_points=o['points'] if o else None,delta=r['points']-(o['points'] if o else 0)))
out['top30']=top
gain=sorted(((nb[h]['points']-(bb[h]['points'] if h in bb else 0),h) for h in nb),reverse=True)[:15]
out['top_gainers']=gain
loss=sorted(((nb[h]['points']-bb[h]['points'],h) for h in nb if h in bb))[:10]
out['top_losers']=loss
out['dropped_from_board']=[h for h in list(bb)[:100] if h not in nb]
# outcome transitions on claims present in both
bc=B['claims']; trans=collections.Counter(); newc=collections.Counter(); newpts=collections.Counter()
for r in rows:
    k=f"{r['problem_id']}|{r['handle']}|{r['pr_url']}"
    if k in bc:
        if bc[k]!=r['outcome']: trans[(bc[k],r['outcome'])]+=1
    else: newc[r['outcome']]+=1; newpts[r['outcome']]+=r.get('points') or 0
out['transitions']={f'{a}->{b}':n for (a,b),n in trans.most_common()}
out['new_claims']=dict(newc); out['new_claim_points']=dict(newpts)
out['0thernes']={'api_rows':[r for r in rows if r['handle'].lower()=='0thernes'],'board':nb.get('0thernes')}
json.dump(out,open('deltas.json','w'),indent=1,default=str)
for k,v in out.items():
    if k!='top30': print(k,':',str(v)[:600])
for t in top: print(t)
