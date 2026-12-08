import csv,re,json,collections
from pathlib import Path
R=Path('/workspace/faddat-review/root')
T=list(csv.DictReader(open('HumanLean/audits/lts/targets/faddat_2026-12-07.csv')))
step=lambda i: bool(re.search(r'\.R\d+\.H\d+',i))
def rd(p):
    try: return (R/p).read_text(errors='replace')
    except Exception: return None
out=[]
for t in T:
    i=t['problem_id']; pf=rd(t['lean_path']) if t['lean_path'] else None
    sf=rd(f'statements/{i}.lean')
    if sf is None and pf:
        m=re.search(r'import (OMA\w+)\.(\w+)',pf)
        if m:
            d='statements' if m.group(1)=='OMAStatements' else 'reductions'
            nm=m.group(2)
            # reductions R_<id with _> ; find file
            sf=None
    s=sf or ''; p=pf or ''
    body=re.sub(r'--.*','',p); body=re.sub(r'/-[\s\S]*?-/','',body)
    mainm=re.search(r'theorem main[\s\S]*?:=',s); main=mainm.group(0) if mainm else ''
    tags=[]
    tbl=re.findall(r'def (\w+)[^\n]*:=\s*\n?\s*\[[\s\S]*?\]\s*\.(?:getD|get!|get\?|getI)',s)
    if tbl and main and any(re.search(r'\b'+re.escape(n)+r'\b',main) for n in tbl): tags.append('table_defined_sequence')
    bb=re.sub(r'\s+',' ',body)
    if re.search(r'theorem OMA\.(solution|disproof)[^:]*: type_of% @[\w.]+ := by (decide|norm_num|rfl|simp|decide \+kernel|norm_num \[[^\]]*\]|simp \[[^\]]*\])\s*$',bb.strip()): tags.append('one_tactic_closed_form')
    if main and not re.search(r'∀|forall|∃|exists|Tendsto|∫',main) and re.search(r'\d',main): tags.append('ground_numeric_main')
    if re.search(r'structure \w+[^\n]*\n(\s+\w+\s*:\s*(Type|Prop|[\w.]+\s*->\s*Prop|[\w.]+\s*→\s*Prop|[^\n]*→\s*Prop|[^\n]*->\s*Prop)\s*\n)+',s): tags.append('prop_field_interface')
    if 'disproof' in body and re.search(r'\b(Empty|PEmpty|Fin 0|ULift Empty|IsEmpty|Subsingleton\.elim|fun _ _ => False|fun _ => False)\b',body): tags.append('empty_or_trivial_model_in_disproof')
    if re.search(r'exact trivial|⟨trivial|True\.intro',body) and re.search(r':\s*True\b|:= True\b|fun _ => True',s+body): tags.append('true_standin')
    if re.search(r'sInf_empty|sSup_empty|Real\.sInf_empty|limsup_eq|div_zero|inv_zero|zero_div',body): tags.append('junk_value_lemma')
    if re.search(r'\bsorry\b|\badmit\b|native_decide|implemented_by|\bextern\b|^axiom ',body,re.M): tags.append('banned_token')
    out.append(dict(problem_id=i,front=t['front'],points=int(t['points'] or 0),step=step(i),lts_outcome=t['lts_outcome'],lean4_status=t['lean4_status'],tags=';'.join(tags),has_proof=pf is not None,has_statement=sf is not None))
with open('patterns.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
c=collections.defaultdict(lambda:[0,0,0,0])
for o in out:
    for tg in (o['tags'].split(';') if o['tags'] else ['(none)']):
        k=c[tg]; k[0]+=1; k[1]+=o['points']; k[2]+= (not o['step']); k[3]+= o['points'] if not o['step'] else 0
for k,v in sorted(c.items(),key=lambda kv:-kv[1][1]): print(k,v)
print('no proof file at pin:',sum(not o['has_proof'] for o in out),'no statement file (steps use reductions):',sum(not o['has_statement'] for o in out))
