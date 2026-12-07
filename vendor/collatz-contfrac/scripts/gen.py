# Generates interval-exponentiation certificate chains for 3^n (upper / lower), as Lean literals.
import sys
from decimal import Decimal as D, getcontext
getcontext().prec=300
alpha=D(3).ln()/D(2).ln()
PBITS=128
def chain(n, up):
    bits=bin(n)[2:]
    # start state n=0,m=1,e=0 ; process bits from top
    cur_n,m,e=0,1,0
    out=[]
    for b in bits:
        t=int(b)
        x=m*m*3**t
        s=max(0,x.bit_length()-PBITS)
        if up: m2=-(-x>>s) if s>0 else x
        else: m2=x>>s
        # ceil: (x + 2^s -1) >> s
        if up and s>0: m2=(x+(1<<s)-1)>>s
        e2=2*e+s
        cur_n=2*cur_n+t
        out.append((t,m2,e2)); m,e=m2,e2
    assert cur_n==n
    if up: assert 3**n<=m*2**e if n<5000 else True
    else: assert m*2**e<=3**n if n<5000 else True
    return out,m,e
def lean_list(c):
    return "[" + ", ".join(f"({t}, {m}, {e})" for t,m,e in c) + "]"
def emit(name,L,p,q,pv,qv,K,Dm1):
    cu,m,e=chain(q,True); cl,mv,ev=chain(qv,False); ck,mk,ek=chain(K,False)
    b=3*L+1
    assert p*qv==pv*q+1
    assert e<=p and m*b < 2**(p-e)*(b-q), "cert fails"
    assert ev<=pv and 2**(pv-ev) < mv, "V fails"
    assert ek<=Dm1 and 2**(Dm1-ek) <= mk, "D fails"
    print(f"-- {name}: L={L} U=({p},{q}) V=({pv},{qv}) K={K} D={Dm1+1}", file=sys.stderr)
    print(f"-- margin log2(m*b/(2^(p-e)(b-q))) = {float((D(m*b)/(D(2)**(p-e)*(b-q))).ln()/D(2).ln())}", file=sys.stderr)
    print(f"-- frac(K*alpha) = {float(K*alpha-int(K*alpha))}", file=sys.stderr)
    return f"""
@[expose] public def {name}_up : List (Nat × Nat × Nat) := {lean_list(cu)}
@[expose] public def {name}_lo : List (Nat × Nat × Nat) := {lean_list(cl)}
@[expose] public def {name}_K : List (Nat × Nat × Nat) := {lean_list(ck)}
-- final states: up ({q}, {m}, {e}); lo ({qv}, {mv}, {ev}); K ({K}, {mk}, {ek})
""", dict(m=m,e=e,mv=mv,ev=ev,mk=mk,ek=ek)
import json
res={}
txt=""
for name,L,p,q,pv,qv in [("c18",2**18+1,485,306,1054,665),("c40",2**40+1,301994,190537,16785921,10590737),("c60",2**60+1,272500658,171928773,357638239,225644606),("c71",2**71+1,10439860591,6586818670,103768467013,65470613321)]:
    K=q+qv; Dm1=int(K*alpha)
    t,d=emit(name,L,p,q,pv,qv,K,Dm1); txt+=t; d.update(L=L,p=p,q=q,pv=pv,qv=qv,K=K,D=Dm1+1); res[name]=d
open("certs.lean.txt","w").write(txt)
json.dump(res,open("certs.json","w"),indent=1)
