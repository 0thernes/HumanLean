import re,os,json,collections,csv,sys
ST='/workspace/lts/pass2/main/statements'
def strip(s):
    s=re.sub(r'/-.*?-/','',s,flags=re.S); s=re.sub(r'--[^\n]*','',s); return s
def main_type(s):
    m=re.search(r'\btheorem\s+main\b(.*?):=\s*(?:by\b|sorry)',s,re.S)
    return m.group(1) if m else None
STRUCT=re.compile(r'\bstructure\s+(\w+)[^\n]*?\bwhere\b(.*?)(?=\n(?:structure|def|theorem|noncomputable|abbrev|instance|end|namespace|open|class|inductive|@\[|lemma)\b|\Z)',re.S)
FIELD_PROP=re.compile(r'^\s*\(?(\w+)\s*:\s*([^\n]*?)\bProp\b\s*\)?\s*$',re.M)
TRUEDEF=re.compile(r'\b(?:def|abbrev)\s+(\w+)[^\n:=]*?(?::\s*Prop)?\s*:=\s*True\b')
hits=[]
for fn in sorted(os.listdir(ST)):
    if not fn.endswith('.lean'): continue
    raw=open(os.path.join(ST,fn),errors='replace').read(); s=strip(raw)
    mt=main_type(s); pid=fn[:-5]; H=[]
    if mt is None: continue
    m1=mt.strip()
    # True stand-ins
    td=TRUEDEF.findall(s)
    if td: H.append(('true_standin',','.join(td)))
    if re.match(r'^:\s*True\s*$',m1): H.append(('main_is_True',''))
    # Prop-valued structure fields used existentially
    for sm in STRUCT.finditer(s):
        name,body=sm.group(1),sm.group(2)
        pf=[f for f,_ in FIELD_PROP.findall(body)]
        if pf and re.search(r'∃\s*\(?\s*\w+\s*:\s*'+re.escape(name)+r'\b',mt):
            H.append(('prop_field_existential',f'{name}:{",".join(pf)}'))
        elif pf and re.search(r'\b'+re.escape(name)+r'\b',mt) and '∃' in mt:
            H.append(('prop_field_struct_in_main',f'{name}:{",".join(pf)}'))
    # Existential prop variable: ∃ P : Prop / ∃ (p : ... → Prop)
    if re.search(r'∃\s*\(?\s*\w+\s*:\s*(?:[^,()]*→\s*)?Prop\b',mt): H.append(('exists_prop_var',''))
    # False hypothesis
    if re.search(r'\(\s*\w+\s*:\s*False\s*\)|:\s*False\s*→',mt): H.append(('false_hyp',''))
    # trivial implication: main : X → X  or True → ...
    if re.search(r'^:\s*True\s*→',m1) or re.search(r'→\s*True\s*$',m1): H.append(('trivial_implication',''))
    # empty-set witnesses: ∃ s : Finset/Set ..., ∀ x ∈ s, ... with no nonemptiness / card
    if re.search(r'∃\s*\(?\s*\w+\s*:\s*(?:Finset|Set|List|Multiset)\b',mt) and not re.search(r'Nonempty|\.card|ncard|encard|≠\s*∅|length|Infinite|\.Infinite|∈\s*\w|⊆|\bsubset|=\s*\{|\bcard\b',mt):
        H.append(('empty_witness_admitted',''))
    # ∃ n : ℕ with Fin n domain and no positivity guard
    if re.search(r'∃\s*\(?\s*(\w+)\s*:\s*ℕ',mt):
        n=re.search(r'∃\s*\(?\s*(\w+)\s*:\s*ℕ',mt).group(1)
        if re.search(r'Fin\s+'+re.escape(n)+r'\b',mt) and not re.search(r'(0\s*<\s*'+n+r'\b|'+n+r'\s*>\s*0|'+n+r'\s*≠\s*0|1\s*≤\s*'+n+r'\b|'+n+r'\s*≥\s*[1-9]|\d+\s*<\s*'+n+r'\b|\d+\s*≤\s*'+n+r'\b)',mt):
            H.append(('fin_zero_admitted',n))
    # ∀ over types allowing Empty: ∀ (α : Type*) ... ∃ ... with no Nonempty
    if H: hits.append(dict(pid=pid,rules=';'.join(r for r,_ in H),detail=' | '.join(f'{r}:{d}' for r,d in H),main=re.sub(r'\s+',' ',m1)[:400]))
json.dump(hits,open('/workspace/lts/pass2/scan/hits.json','w'),indent=0)
c=collections.Counter(); [c.update(h['rules'].split(';')) for h in hits]
print(len(hits),c)
