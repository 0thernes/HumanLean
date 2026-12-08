"""Kernel pass for faddat's not-yet-typechecked LTS files: LTS tools/check.sh at pinned upstream
40fbd6ad (file bytes from that commit), formal-conjectures 9097e2f / Lean v4.33.1. Resumable."""
import json, os, time, subprocess, signal, csv, threading, queue
from pathlib import Path
B=Path('/workspace/faddat-review'); ROOT=B/'root'; TC=Path('/workspace/lts/typecheck')
NW=int(os.environ.get('NW','1')); MEMCAP=int(float(os.environ.get('MEMCAP_GB','3.5'))*1e6); TMO=int(os.environ.get('TMO','900'))
FCS=os.environ.get('FCS','4').split(',')
out=B/'tc_results.jsonl'
done={json.loads(l)['lean_path'] for l in open(out)} if out.exists() else set()
T={r['problem_id']:r for r in csv.DictReader(open(B/'HumanLean/audits/lts/targets/faddat_2026-12-07.csv'))}
F=list(csv.DictReader(open(B/'HumanLean/audits/lts/2026-12-07/faddat/findings.csv')))
rows=[x for x in F if x['builds']=='not_run' and x['lean_path'] and x['lean_path'] not in done]
PRI=set(open(B/'priority.txt').read().split()) if (B/'priority.txt').exists() else set()
rows.sort(key=lambda x:(x['problem_id'] not in PRI,-int(T[x['problem_id']]['points'] or 0)))
q=queue.Queue(); [q.put(r) for r in rows]
def pg_rss(sid):
    t=0
    for d in os.listdir('/proc'):
        if not d.isdigit(): continue
        try:
            st=open(f'/proc/{d}/stat').read().rsplit(')',1)[1].split()
            if int(st[3])==sid:
                for ln in open(f'/proc/{d}/status'):
                    if ln.startswith('RssAnon:'): t+=int(ln.split()[1]); break
        except Exception: pass
    return t
def kill(sid):
    for d in os.listdir('/proc'):
        if d.isdigit():
            try:
                st=open(f'/proc/{d}/stat').read().rsplit(')',1)[1].split()
                if int(st[3])==sid: os.kill(int(d),signal.SIGKILL)
            except Exception: pass
env=os.environ.copy(); env['PATH']=str(Path.home()/'.elan/bin')+':'+env['PATH']
lock=threading.Lock()
def worker(fc):
    wr=B/f'w/{fc}'; (wr/'proofs').mkdir(parents=True,exist_ok=True)
    for n in ('tools','data','statements','reductions'):
        if not (wr/n).exists(): (wr/n).symlink_to(ROOT/n)
    fcdir=B/f'fc{fc}'
    while True:
        try: r=q.get_nowait()
        except queue.Empty: return
        src=ROOT/r['lean_path']; rec={'problem_id':r['problem_id'],'lean_path':r['lean_path'],'points':int(T[r['problem_id']]['points'] or 0),'pinned':'40fbd6ad3ef9900e387cde017af9d17c7429d658'}
        if not src.exists(): rec.update(verdict='nofile',reason='path absent at pinned commit')
        else:
            for f in (wr/'proofs').glob('*'): f.unlink()
            (wr/r['lean_path']).write_bytes(src.read_bytes())
            vp=B/f'verdicts/{fc}.json'; vp.parent.mkdir(exist_ok=True)
            if vp.exists(): vp.unlink()
            e=dict(env); e['OMA_FC']=str(fcdir); st=time.time()
            p=subprocess.Popen(['bash','tools/check.sh',r['lean_path'],str(vp)],cwd=wr,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
            mem=to=False; peak=0
            while p.poll() is None:
                time.sleep(2); rs=pg_rss(p.pid); peak=max(peak,rs)
                if rs>MEMCAP: mem=True; kill(p.pid); break
                if time.time()-st>TMO: to=True; kill(p.pid); break
            so,se=p.communicate(); rec['elapsed']=round(time.time()-st,1); rec['peak_rss_gb']=round(peak/1e6,2)
            if mem: rec.update(verdict='memlimit',reason=f'our {MEMCAP/1e6:.1f} GB cap on a shared box')
            elif to: rec.update(verdict='timeout',reason=f'our {TMO}s cap')
            elif vp.exists():
                try:
                    d=json.loads(vp.read_text()); rec.update({k:d.get(k) for k in ('verdict','reason','theorem','kind','polarity')}); rec['log']=(d.get('log') or '')[-1500:]
                except Exception as ex: rec.update(verdict='fault',reason=str(ex))
            else: rec.update(verdict='fault',reason='no verdict file',log=(se or '')[-1500:])
            for f in fcdir.glob('OMASubmission_*'):
                try: f.unlink()
                except Exception: pass
        with lock:
            with open(out,'a') as fh: fh.write(json.dumps(rec)+'\n')
            print(time.strftime('%H:%M:%S'),fc,rec['problem_id'],rec['points'],rec['verdict'],rec.get('elapsed'),flush=True)
ths=[threading.Thread(target=worker,args=(f,)) for f in FCS[:NW]]
[t.start() for t in ths]; [t.join() for t in ths]; print('DONE',flush=True)
