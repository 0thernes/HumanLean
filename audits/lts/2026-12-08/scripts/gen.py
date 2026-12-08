import json,re,os
H=json.load(open('scan/hits_pts.json'))
C=[h for h in H if h['points']>0]
TACS=[('intro_trivial','intros; trivial'),('empty_refine','intros; refine ⟨∅, ?_⟩ <;> simp'),('zero_refine','intros; refine ⟨0, ?_⟩ <;> simp'),('fun_True','intros; exact ⟨fun _ => True, by simp⟩')]
meta={}
B=15
for bi in range(0,len(C),B):
    batch=C[bi:bi+B]; lines=['import Mathlib','set_option autoImplicit true','set_option relaxedAutoImplicit true','set_option maxHeartbeats 100000','set_option maxErrors 100000','']
    for k,h in enumerate(batch):
        s=open(f"main/statements/{h['pid']}.lean").read()
        s=re.sub(r'^import[^\n]*\n','',s,flags=re.M)
        ns=re.search(r'^namespace\s+(\S+)',s,re.M)
        if not ns: continue
        lines.append(f'section SEC{k}'); lines+=s.splitlines(); lines.append(f'end SEC{k}')
        for tn,t in TACS:
            meta[(bi//B,len(lines)+1)]=(h['pid'],tn)
            lines.append(f'theorem VAC_{k}_{tn} : type_of% @{ns.group(1)}.main := by {t}')
        lines.append('')
    open(f'battery/B{bi//B:03d}.lean','w').write('\n'.join(lines)+'\n')
json.dump({f'{a}:{b}':v for (a,b),v in meta.items()},open('battery/meta.json','w'))
print(len(C), (len(C)+B-1)//B)
