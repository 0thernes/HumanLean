"""Our Lean pass: LTS tools/check.sh (pinned FC 9097e2f, Lean/Mathlib v4.33.1) on the file bytes at the merge commit,
plus HumanLean banned-token rules and extra source scans. Resumable: appends to results.jsonl."""
import json, os, sys, time, subprocess, threading, queue, signal, re, pandas as pd
from pathlib import Path
TC=Path('/workspace/lts/typecheck'); ROOT=TC/'root'
NW=int(os.environ.get('NW','5')); PHASES=set(os.environ.get('PHASES','1').split(','))
TIMEOUT=int(os.environ.get('TMO','900'))
MEMCAP=int(float(os.environ.get('MEMCAP_GB','5.5'))*1e6)
def pg_rss(pgid):
    tot=0
    for d in os.listdir('/proc'):
        if not d.isdigit(): continue
        try:
            st=open(f'/proc/{d}/stat').read().rsplit(')',1)[1].split()
            if int(st[3])==pgid:
                for ln in open(f'/proc/{d}/status'):
                    if ln.startswith('RssAnon:'): tot+=int(ln.split()[1]); break
        except Exception: pass
    return tot
def kill_session(sid):
    for d in os.listdir('/proc'):
        if not d.isdigit(): continue
        try:
            st=open(f'/proc/{d}/stat').read().rsplit(')',1)[1].split()
            if int(st[3])==sid: os.kill(int(d),signal.SIGKILL)
        except Exception: pass
out=Path('/workspace/lts/pass2/results.jsonl')
done=set()
if out.exists():
    for l in out.read_text().splitlines():
        if l.strip(): done.add(json.loads(l)['lean_path'])
import json as _j
_td=_j.load(open('/workspace/lts/pass2/todo.json'))
t=pd.DataFrame([dict(user=r['claimant'],problem_id=r['problem_id'],front=r['front'],lean_path=r['lean_path'],sha=r['merge_commit_sha'],pr_url=r['pr_url']) for r in _td])
t=t[~t.lean_path.isin(done)]
q=queue.Queue()
for r in t.to_dict('records'): q.put(r)
lock=threading.Lock()
def write_checkpoint():
    import collections
    L=[]
    for l in open(out):
        try: L.append(json.loads(l))
        except Exception: pass
    T=pd.read_csv(TC/'targets.csv'); tot=T.groupby('user').size(); p1=T[T.phase==1].groupby('user').size()
    c=collections.Counter(r['user'] for r in L); v=collections.Counter(r['verdict'] for r in L)
    lines=['# Lean re-check checkpoint','',f"Updated {time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())}. Rows in results.jsonl: {len(L)}. Verdicts: {dict(v)}.",'',
      'Resume: `cd /workspace/lts/typecheck && NW=2 PHASES=1 MEMCAP_GB=7 nohup python3 run_checks.py >> run_phase1.log 2>&1 &` (skips rows already in results.jsonl). Then `python3 analyze.py && python3 ../scripts/add_lean_recheck.py` (check /workspace/lts/.crawl.lock first) and `python3 ../scripts/verify_xlsx.py`.','',
      '| user | done | phase-1 target | all LTS-confirmed |','|-|-|-|-|']
    for u in T.drop_duplicates('user').user: lines.append(f"| {u} | {c.get(u,0)} | {p1.get(u,0)} | {tot[u]} |")
    open(TC/'CHECKPOINT.md','w').write('\n'.join(lines)+'\n')
env=os.environ.copy(); env['PATH']=str(Path.home()/'.elan/bin')+':'+env['PATH']
def worker(i):
    wr=TC/f'w/{i}'; (wr/'proofs').mkdir(parents=True,exist_ok=True)
    for n in ('tools','data','statements','reductions','content'):
        if not (wr/n).exists(): (wr/n).symlink_to(ROOT/n)
    fcdir=TC/f'fc{i}'
    while True:
        try: r=q.get_nowait()
        except queue.Empty: return
        blob=TC/'blobs'/f"{r['sha']}__{os.path.basename(r['lean_path'])}"
        rec=dict(r); rec['worker']=i
        if not blob.exists():
            rec.update(verdict='nofile',reason='merge-commit blob not fetched',log='',elapsed=0)
        else:
            for f in (wr/'proofs').glob('*'): f.unlink()
            dest=wr/r['lean_path']; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(blob.read_bytes())
            vp=Path(f'/workspace/lts/pass2/verdicts/{i}.json'); vp.parent.mkdir(exist_ok=True)
            if vp.exists(): vp.unlink()
            e=dict(env); e['OMA_FC']=str(fcdir)
            st=time.time()
            p=subprocess.Popen(['bash','tools/check.sh',r['lean_path'],str(vp)],cwd=wr,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
            to=False; mem=False; peak=0
            while p.poll() is None:
                time.sleep(3)
                rss=pg_rss(p.pid); peak=max(peak,rss)
                if rss>MEMCAP: mem=True; kill_session(p.pid); break
                if time.time()-st>TIMEOUT: to=True; kill_session(p.pid); break
            so,se=p.communicate(); rec['peak_rss_gb']=round(peak/1e6,2)
            rec['elapsed']=round(time.time()-st,1); rec['times']=(se or '').strip().splitlines()[-1:] 
            if mem:
                rec.update(verdict='memlimit',reason=f'killed by our {MEMCAP/1e6:.1f} GB anonymous-memory cap (box has 16 GB shared)',log=(se or '')[-2000:])
            elif to:
                rec.update(verdict='timeout',reason=f'our wall-clock cap {TIMEOUT}s',log=(se or '')[-2000:])
            elif vp.exists():
                try:
                    d=json.loads(vp.read_text()); rec.update(verdict=d.get('verdict'),reason=d.get('reason'),log=d.get('log',''),lint_errors=d.get('errors'),theorem=d.get('theorem'),imports=d.get('imports'),kind=d.get('kind'),polarity=d.get('polarity'),decl=d.get('decl'),prerequisite=d.get('prerequisite'))
                except Exception as ex: rec.update(verdict='fault',reason='verdict json unreadable '+str(ex),log=(se or '')[-2000:])
            else: rec.update(verdict='fault',reason='no verdict file',log=(se or '')[-2000:])
            for f in fcdir.glob('OMASubmission_*'): 
                try: f.unlink()
                except: pass
        with lock:
            with open(out,'a') as fh: fh.write(json.dumps(rec)+'\n')
            print(time.strftime('%H:%M:%S'),i,rec['user'],rec['problem_id'],rec['verdict'],rec.get('elapsed'),flush=True)
ths=[threading.Thread(target=worker,args=(i,)) for i in (3,4,5)[:NW]]
for th in ths: th.start()
for th in ths: th.join()
print('DONE',flush=True)
