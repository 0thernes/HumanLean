import re,os,sys,json,csv
os.chdir('/workspace/faddat-review')
E2={r[0]:r for r in json.load(open('extra2.json'))['rows']}
T={r['problem_id']:r for r in csv.DictReader(open('HumanLean/audits/lts/targets/faddat_2026-12-07.csv'))}
def brief(i,q=450,m=700,p=450):
    s=open(f'root/statements/{i}.lean').read() if os.path.exists(f'root/statements/{i}.lean') else ''
    pr=open(f'root/proofs/{i}.lean').read() if os.path.exists(f'root/proofs/{i}.lean') else ''
    mm=re.search(r'theorem main[\s\S]*?(?=:= by|:=\s*\n|:= sorry)',s)
    print('='*12,i,T[i]['points'],T[i]['polarity'],T[i]['lts_outcome'])
    f=f'src/{i}.txt'
    if os.path.exists(f): print('Q:',re.sub(r'\s+',' ',open(f).read())[:q])
    elif i in E2: print('LTS:',re.sub(r'\s+',' ',str(E2[i][1])+' :: '+str(E2[i][4]))[:q])
    print('MAIN:',re.sub(r'\s+',' ',mm.group(0) if mm else s[-500:])[:m])
    b=re.sub(r'^import.*\n','',pr,flags=re.M); b=re.sub(r'/-[\s\S]*?-/','',b)
    k=b.find('theorem OMA.'); print('PRF:',re.sub(r'\s+',' ',b[k:] if k>=0 else b)[:p])
for i in sys.argv[1:]: brief(i)
