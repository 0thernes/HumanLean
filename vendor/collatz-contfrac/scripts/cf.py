from decimal import Decimal as D, getcontext
getcontext().prec=300
a=D(3).ln()/D(2).ln()
x=a; cf=[]
for i in range(40):
    t=int(x); cf.append(t); x=1/(x-t)
print(cf)
# convergents
P=[0,1];Q=[1,0]
for t in cf:
    P.append(t*P[-1]+P[-2]); Q.append(t*Q[-1]+Q[-2])
conv=list(zip(P[2:],Q[2:]))
print(conv[:25])
# enumerate unimodular pairs (U upper, V lower): semiconvergents
pairs=[]
for n in range(1,len(conv)-1):
    pn,qn=conv[n]; pm,qm=conv[n-1]
    t=cf[n+1]
    for k in range(0,t+1):
        p,q=pm+k*pn,qm+k*qn  # intermediate between conv n-1 and n+1
        # pair is (this, conv n)
        f1,f2=(p,q),(pn,qn)
        U,V=(f1,f2) if D(f1[0])/f1[1]>a else (f2,f1)
        if not (D(U[0])/U[1]>a and D(V[0])/V[1]<a): continue
        assert U[0]*V[1]-V[0]*U[1]==1,(U,V)
        pairs.append((U,V))
import math
def ok(L,U):
    p,q=U
    # need p - q*log2(3+1/L) > 0
    return D(p)-q*((3+D(1)/L).ln()/D(2).ln())>0
for L in [2**18+1, 2**40+1, 2**60+1,2**68+1, 2**71+1]:
    best=max((U[1]+V[1],U,V) for U,V in pairs if ok(L,U))
    print(L.bit_length()-1, best)
