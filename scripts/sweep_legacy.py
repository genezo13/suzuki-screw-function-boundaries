"""
Wider sweep for the Conic-Curvature / Stern-Brocot Corridor framework (v0.1.1).
Extends bench.py across:
  - magnitude:        N in three bands (1e6-1e7, 1e9-1e10, 1e12-1e13)
  - corridor depth:   den_max in {12, 30, 60}
  - semiprime type:   balanced(<2%), moderate(2-20% gap), random(any)
Same exact-integer machinery: clamped M_est, isqrt, kappa_F, N-independent K_SB.
Reports per cell: Test A solve-rate + trial costs, Test B mean rank vs random null.
"""
import math, random, statistics
from math import isqrt, gcd
random.seed(20260612)

def is_square(n):
    if n<0: return False
    r=isqrt(n); return r*r==n
def ceil_sqrt(n):
    r=isqrt(n); return r if r*r==n else r+1

def sieve(limit):
    bs=bytearray([1])*(limit+1); bs[0:2]=b'\x00\x00'
    for i in range(2,isqrt(limit)+1):
        if bs[i]: bs[i*i::i]=bytearray(len(bs[i*i::i]))
    return [i for i in range(limit+1) if bs[i]]
PRIMES=sieve(4000000)
import bisect
def primes_between(lo,hi):
    i=bisect.bisect_left(PRIMES,lo); j=bisect.bisect_right(PRIMES,hi)
    return PRIMES[i:j]

def eta(r): return 0.5*math.log(r)

def corridors(den_max, ratio_cap):
    out=[]; seen=set()
    for d in range(1,den_max+1):
        for c in range(1,d*ratio_cap+1):
            if gcd(c,d)!=1: continue
            for b in range(1,den_max+1):
                num=b*c-1
                if num<0 or num%d: continue
                a=num//d
                if a<1 or gcd(a,b)!=1: continue
                rL,rR=a/b,c/d
                if not (1.0<=rL<rR<=ratio_cap+1e-9): continue
                key=(a,b,c,d)
                if key in seen: continue
                seen.add(key); out.append((a,b,c,d)); break
    return out

def metrics(a,b,c,d):
    rM=(a+c)/(b+d); eL,eM,eR=eta(a/b),eta(rM),eta(c/d); ad=a*d
    sL=(math.cosh(eM)-math.cosh(eL))/(eM-eL)
    sR=(math.cosh(eR)-math.cosh(eM))/(eR-eM)
    K=(2.0/math.cosh(eM))*((sR-sL)/(eR-eL))
    Delta=eR-eL; P=1.0/(Delta*Delta)
    return dict(ad=ad,K=K,P=P,rM=rM,depth=b+d)

def M_est(N,rM):
    M=math.floor(math.sqrt(N)*(rM+1.0)/(2.0*math.sqrt(rM)))
    return max(M,ceil_sqrt(N))
def fermat_recover(N,M):
    D0=M*M-N
    if D0<0: return None
    if is_square(D0):
        d=isqrt(D0); return (M-d,M+d)
    return None
def fermat_trials(N,cap=200000):
    M=ceil_sqrt(N); t=0
    while t<cap:
        t+=1
        if is_square(M*M-N): return t
        M+=1
    return None

def make_set(kind,n,lo,hi):
    ps=primes_between(lo,hi); out=[]; tries=0
    while len(out)<n and tries<n*400:
        tries+=1
        p=random.choice(ps)
        if kind=='balanced':
            band=[q for q in ps if p<q<=int(p*1.02)]
        elif kind=='moderate':
            band=[q for q in ps if int(p*1.02)<q<=int(p*1.20)]
        else:
            q=random.choice(ps)
            if q==p: continue
            a,b=sorted((p,q)); out.append((a,b,a*b)); continue
        if not band: continue
        q=random.choice(band); out.append((p,q,p*q))
    return out

ORDER_KEYS={
 'random':    lambda m: random.random(),
 'b+d':       lambda m: m['depth'],
 'b+d_desc':  lambda m: -m['depth'],
 'ad(=P_SB)': lambda m: -m['ad'],
 'K_SB':      lambda m: -abs(m['K']-1.0),
}

def testB(semiset,CM):
    res={k:[] for k in ORDER_KEYS}
    for (p,q,N) in semiset:
        Mtrue=(p+q)/2
        errs=[(abs(M_est(N,cm['rM'])-Mtrue),cm) for (_,cm) in CM]
        be=min(e[0] for e in errs)
        tgt=set(i for i,e in enumerate(errs) if e[0]==be)
        for name,key in ORDER_KEYS.items():
            order=sorted(range(len(errs)),key=lambda i:key(errs[i][1]))
            pos=next(j for j,i in enumerate(order) if i in tgt)+1
            res[name].append(pos)
    return {k:statistics.mean(v) for k,v in res.items()}

def testA(semiset,CM):
    order=sorted(CM,key=lambda x:-x[1]['ad'])
    solved=0; tc=[]; tf=[]
    for (p,q,N) in semiset:
        hit=None
        for t,(_,cm) in enumerate(order,1):
            r=fermat_recover(N,M_est(N,cm['rM']))
            if r and r[0]*r[1]==N and 1<r[0]<N: hit=t; break
        if hit: solved+=1; tc.append(hit)
        ft=fermat_trials(N)
        if ft is not None: tf.append(ft)
    return solved,len(semiset),tc,tf

BANDS=[("1e6-1e7",10**6,10**7),("1e9-1e10",10**9,10**10),("1e12-1e13",10**12,10**13)]
# note: prime table caps at 4e6, so the two larger bands sample via random*random of capped primes
# -> rebuild larger primes on the fly for big bands
def primes_between_big(lo,hi,count_needed):
    # sympy randprime for big ranges
    from sympy import randprime
    s=set()
    while len(s)<count_needed*3:
        s.add(randprime(lo,hi))
    return sorted(s)

def make_set_big(kind,n,lo,hi):
    from sympy import randprime, nextprime
    out=[]; tries=0
    while len(out)<n and tries<n*200:
        tries+=1
        p=randprime(lo,hi)
        if kind=='balanced':
            q=nextprime(p+random.randint(0,int(p*0.01)))
        elif kind=='moderate':
            q=nextprime(int(p*(1.02+random.random()*0.18)))
        else:
            q=randprime(lo,hi)
        if q==p: continue
        a,b=sorted((p,q)); out.append((a,b,a*b))
    return out

DENS=[12,30,60]
RCAP=3
N_PER=40

print("WIDER SWEEP — corridor framework Test A/B")
print("seed=20260612, N_per_cell=%d, ratio_cap=%d\n"%(N_PER,RCAP))

# precompute corridor sets
CORRSETS={d:[(c,metrics(*c)) for c in corridors(d,RCAP)] for d in DENS}
for d in DENS:
    cm=CORRSETS[d]
    print("den_max=%-3d corridors=%-4d  ad:[%d..%d]  K_SB:[%.5f..%.5f]"%(
        d,len(cm),min(m['ad'] for _,m in cm),max(m['ad'] for _,m in cm),
        min(m['K'] for _,m in cm),max(m['K'] for _,m in cm)))
print()

for (bname,lo,hi) in BANDS:
    for kind in ['balanced','moderate','random']:
        if hi<=10**7:
            s=make_set(kind,N_PER,lo,hi)
        else:
            s=make_set_big(kind,N_PER,lo,hi)
        if len(s)<5: 
            print("  [skip %s %s: only %d samples]"%(bname,kind,len(s))); continue
        # Test A at den_max=60 (deepest, best chance)
        solved,tot,tc,tf=testA(s,CORRSETS[60])
        frate=100*solved/tot
        fmed=statistics.median(tf) if tf else float('nan')
        cmed=statistics.median(tc) if tc else float('nan')
        print("[%s | %-8s] TestA: solve=%2d/%-2d(%3.0f%%) corr_trials_med=%s fermat_trials_med=%.0f"%(
            bname,kind,solved,tot,frate,
            ("%.0f"%cmed) if tc else "--", fmed))
        # Test B across depths
        for d in DENS:
            mb=testB(s,CORRSETS[d])
            null=mb['random']
            winners=[k for k in ORDER_KEYS if k!='random' and mb[k]<null]
            tag = ("BEATS null: "+",".join(winners)) if winners else "none beat null"
            print("        TestB d=%-2d (null=%.1f): ad=%.1f K_SB=%.1f b+d=%.1f b+d_desc=%.1f -> %s"%(
                d,null,mb['ad(=P_SB)'],mb['K_SB'],mb['b+d'],mb['b+d_desc'],tag))
    print()
