import json,subprocess,time,re
C=json.load(open('out/review_candidates.json'))
out={}
for c in C:
    pid=c['id']
    for attempt in range(4):
        p=subprocess.run(['gh','api','-X','GET','search/issues','-f',f'q=repo:lefttosolve2/open-math-agents in:title "{pid}"','-f','per_page=50','--jq','[.items[]|{n:.number,t:.title,s:.state,pr:(.pull_request!=null),u:.user.login,c:.created_at}]'],capture_output=True,text=True)
        if p.returncode==0: break
        time.sleep(20)
    items=json.loads(p.stdout) if p.returncode==0 else None
    if items is not None:
        # exact id token match in a title starting with Review
        items=[i for i in items if re.search(r'review',i['t'],re.I) and re.search(r'(?<![\w.-])'+re.escape(pid)+r'(?![\w.-])',i['t'])]
    out[pid]=items
    print(pid, 'ERR' if items is None else len(items), flush=True)
    time.sleep(2.3)
json.dump(out,open('dedupe_hits.json','w'),indent=1)
