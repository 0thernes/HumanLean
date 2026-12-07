# For each Farey pair (U upper, V lower) around log2(3): the verification bound B needed so that
# 2^p L^q > (3L+1)^q with L=B+1, i.e. log2(3+1/L) < p/q  <=>  L > 1/(2^(p/q)-3). Excluded window: o < q+q'.
from decimal import Decimal as D, getcontext
getcontext().prec=300
exec(open('scripts/cf.py').read().split('import math')[0].replace('print','(lambda *a:None)'))
seen={}
for U,V in pairs:
    p,q=U
    Lmin=1/((D(2)**(D(p)/q))-3)
    R=U[1]+V[1]
    if R not in seen or seen[R][0]>Lmin: seen[R]=(Lmin,U,V)
best=[]
for R in sorted(seen):
    Lmin,U,V=seen[R]
    best.append((R,Lmin,U,V))
# Pareto front: windows reachable with smaller L
cur=None
print("window K=q+q' | needs B >= ~2^x | U | V")
for R,Lmin,U,V in best:
    import math
    x=float(Lmin.ln()/D(2).ln())
    if x<200: print(R, round(x,3), U, V)
