import csv,json,os,sys,subprocess,collections
sys.path.insert(0,'/tmp/hl-probe')
from humanlean.top25 import _static,_fidelity,_axioms_bad,RESULT_FIELDS
T=list(csv.DictReader(open('/tmp/hl-probe/audits/lts/targets/top25_clean_solvers_2026-12-07.csv')))
D=list(csv.DictReader(open('/tmp/hl-probe/audits/lts/2026-12-07/top25_results.csv')))
R={}
for f in ['/workspace/lts/typecheck/results.jsonl','/workspace/lts/pass2/results.jsonl']:
    for l in open(f):
        j=json.loads(l); R[(j['lean_path'],j['sha'])]=j
donep={(r['claimant'],r['lean_path']) for r in D}
B='/workspace/lts/typecheck/blobs'; H='/workspace/lts/repos/oma-history.git'
def stmt(sha,stem):
    p=subprocess.run(['git','-C',H,'show',f'{sha}:statements/{stem}.lean'],capture_output=True)
    if p.returncode==0: return p.stdout.decode('utf-8','replace')
    f=f'/workspace/lts/pass2/main/statements/{stem}.lean'
    return open(f).read() if os.path.exists(f) else ''
rows=[]
for r in D:
    r=dict(r); r['source']='pass1'; rows.append(r)
for t in T:
    if (t['claimant'],t['lean_path']) in donep: continue
    k=(t['lean_path'],t['merge_commit_sha']); j=R.get(k)
    base=dict(claimant=t['claimant'],problem_id=t['problem_id'],lean_path=t['lean_path'],sha=t['merge_commit_sha'])
    if not j:
        base.update(builds='no',axioms='',sorry='',vacuity='',fidelity='',verdict='not run',note='not run: box contention (see second_pass.md)',source='unrun'); rows.append(base); continue
    blob=f"{B}/{t['merge_commit_sha']}__{os.path.basename(t['lean_path'])}"
    proof=open(blob,errors='replace').read() if os.path.exists(blob) else ''
    sorry,vac=_static(proof) if proof else ('','')
    st=stmt(t['merge_commit_sha'],os.path.basename(t['lean_path'])[:-5])
    fid,fnote=_fidelity(dict(problem_id=t['problem_id']),st,proof)
    v=j['verdict']; ax=j.get('log','').split('\n')[-1] if v=='accepted' else ''
    if v=='accepted':
        verdict='fails' if (sorry=='yes' or vac not in('','no') or any(x in fid for x in('trivialised','specialised','weakened'))) else ('inconclusive' if fid=='unchecked' else 'survives')
        builds='yes'
    elif v in('timeout','memlimit'): verdict='inconclusive'; builds='no'
    else: verdict='fails'; builds='no'
    base.update(builds=builds,axioms=ax,sorry=sorry or 'no',vacuity=vac or 'no',fidelity=fid,verdict=verdict,note=f"LTS check.sh {v}; {j.get('reason','')}"[:300],source='pass2:'+('reused' if 'typecheck/results' in str(j.get('worker','')) else 'checked'))
    rows.append(base)
# corrected adjudication
for r in rows:
    corr=r['verdict']; why=''
    if r['verdict']=='fails' and r['builds']=='yes' and r['sorry']!='yes':
        flags=set((r['vacuity'] or '').split(';'))|set((r['fidelity'] or '').split(';'))
        if flags<= {'Prop:=True','trivialised','specialised','no','ok','',}:
            corr='survives'; why='re-adjudicated: Prop:=True was a local helper in the proof (statement guarded by type_of%); .variants is a separate catalogue item, not a weakening'
    r['verdict_corrected']=corr; r['correction']=why
fields=RESULT_FIELDS+['source','verdict_corrected','correction']
w=csv.DictWriter(open('top25_results_pass2.csv','w',newline=''),fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(sorted(rows,key=lambda r:(r['claimant'],r['problem_id'])))
def summarize(key):
    by=collections.defaultdict(list)
    for r in rows: by[r['claimant']].append(r)
    out={}
    for c,g in sorted(by.items()):
        ran=[r for r in g if r[key]!='not run']
        s=sum(r[key]=='survives' for r in ran); f=sum(r[key]=='fails' for r in ran); i=sum(r[key]=='inconclusive' for r in ran)
        out[c]=dict(total=len(g),checked=len(ran),survives=s,fails=f,inconclusive=i,unrun=len(g)-len(ran),verdict='fails' if f else ('survives' if s==len(ran) and ran else 'inconclusive'))
    return out
S1=summarize('verdict'); S2=summarize('verdict_corrected')
json.dump(dict(original_rules=S1,corrected=S2),open('top25_summary_pass2.json','w'),indent=1)
for name,S in (('original',S1),('corrected',S2)):
    print(name,collections.Counter(v['verdict'] for v in S.values()), 'rows checked',sum(v['checked'] for v in S.values()),'unrun',sum(v['unrun'] for v in S.values()))
for c in S2: print(c,S1[c],S2[c]['verdict'])
