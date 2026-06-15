"""
Test A/B benchmark for the Conic-Curvature / Stern-Brocot Corridor framework (v0.1.1).
Implements the paper's own definitions:
  - Stern-Brocot corridors I=[a/b,c/d] with bc-ad=1, invariant ad
  - Delta_eta = (1/2)log(1+1/ad);  P_SB = 1/Delta_eta^2  (rank-equiv to ad, Prop 4.5)
  - K_SB(I) corridor curvature, N-independent (Prop 4.8), = cosh(eta*)/cosh(eta_M)
  - M_N(r) = sqrt(N) cosh((1/2)log r); clamped M_est; isqrt; kappa_F (Sec 4.1)
Test A: does a corridor scan recover factors, and at what trial cost vs baselines?
Test B: does any corridor-intrinsic ordering localize M_true better than random?
All integer arithmetic exact. Floats only for ranking keys.
"""
import math, random, statistics
from math import isqrt, gcd

random.seed(20260612)

# ---------- exact helpers ----------
def is_square(n):
    if n < 0: return False
    r = isqrt(n); return r*r == n

def ceil_sqrt(n):
    r = isqrt(n); return r if r*r == n else r+1

# ---------- prime generation ----------
def sieve(limit):
    bs = bytearray([1])*(limit+1); bs[0:2]=b'\x00\x00'
    for i in range(2,isqrt(limit)+1):
        if bs[i]:
            bs[i*i::i] = bytearray(len(bs[i*i::i]))
    return [i for i in range(limit+1) if bs[i]]

PRIMES = sieve(200003)
PRIMES_IN = lambda lo,hi:[p for p in PRIMES if lo<=p<=hi]

# ---------- Stern-Brocot corridor enumeration ----------
# Generate adjacent pairs (a/b, c/d), bc-ad=1, with bounded denominators, ratio>1 side.
# We build corridors around ratio 1 outward, since q/p>=1. Use mediant recursion from [1/1,2/1]? 
# General: enumerate Farey-adjacent pairs with b,d <= DEN and a/b<c/d, both positive, near 1..R.
def corridors(den_max, ratio_cap):
    out = []
    seen = set()
    # Stern-Brocot adjacent pairs via stack starting from (0/1,1/0) restricted to finite positive
    # Simpler: for each d in 1..den_max, c in ..., find left neighbor a/b with bc-ad=1.
    for d in range(1, den_max+1):
        for c in range(1, d*ratio_cap+1):
            if gcd(c,d)!=1: continue
            # left Farey neighbor a/b of c/d with bc-ad=1, b<=den_max, a/b<c/d
            # solve b*c - a*d = 1 ; for each b find a
            for b in range(1, den_max+1):
                # need a = (b*c-1)/d integer
                num = b*c - 1
                if num < 0: continue
                if num % d: continue
                a = num//d
                if a < 1: continue
                if gcd(a,b)!=1: continue
                rL, rR = a/b, c/d
                if not (1.0 <= rL < rR <= ratio_cap+1e-9): 
                    continue
                key=(a,b,c,d)
                if key in seen: continue
                seen.add(key)
                out.append((a,b,c,d))
                break
    return out

# ---------- corridor metrics ----------
def eta(r): return 0.5*math.log(r)

def metrics(a,b,c,d):
    rL, rM, rR = a/b, (a+c)/(b+d), c/d
    eL, eM, eR = eta(rL), eta(rM), eta(rR)
    ad = a*d
    # K_SB, N-independent form (Prop 4.8)
    sL = (math.cosh(eM)-math.cosh(eL))/(eM-eL)
    sR = (math.cosh(eR)-math.cosh(eM))/(eR-eM)
    K = (2.0/math.cosh(eM))*((sR - sL)/(eR-eL))
    Delta = eR - eL
    P = 1.0/(Delta*Delta)
    return dict(ad=ad, K=K, P=P, rM=rM, eM=eM, b=b, d=d, depth=b+d)

# ---------- midpoint lift & fermat check ----------
def M_est(N, rM):
    M = math.floor(math.sqrt(N)*(rM+1.0)/(2.0*math.sqrt(rM)))
    return max(M, ceil_sqrt(N))

def fermat_recover(N, M):
    D0 = M*M - N
    if D0 < 0: return None
    if is_square(D0):
        d = isqrt(D0)
        return (M-d, M+d)
    return None

# ---------- baselines for trial cost ----------
def fermat_trials(N):
    M = ceil_sqrt(N); t=0
    while True:
        t+=1
        if is_square(M*M-N): return t
        M+=1

# ---------- semiprime sets ----------
def balanced_semiprimes(n, lo, hi):
    # p,q close: pick p prime, q = next primes a few steps up
    ps = PRIMES_IN(lo,hi); out=[]
    while len(out)<n:
        p = random.choice(ps)
        # q within ~2% of p
        cand=[q for q in ps if p< q <= int(p*1.02)+50]
        if not cand: continue
        q=random.choice(cand)
        out.append((p,q,p*q))
    return out

def random_semiprimes(n, lo, hi):
    ps=PRIMES_IN(lo,hi); out=[]
    while len(out)<n:
        p=random.choice(ps); q=random.choice(ps)
        if p>q: p,q=q,p
        if p==q: continue
        out.append((p,q,p*q))
    return out

# ---------- run ----------
DEN=12; RCAP=3
CORR = corridors(DEN, RCAP)
# precompute metrics once (N-independent)
CM = [(c, metrics(*c)) for c in CORR]

def run_testB(semiset, label):
    # For each N, true M, measure |M_est - M_true| under each corridor;
    # then which ORDERING puts a small-error corridor first.
    orderings = {
        'random': lambda cm: random.random(),
        'depth(b+d)': lambda cm: cm['depth'],
        'b+d_desc': lambda cm: -cm['depth'],
        'ad(==P_SB)': lambda cm: -cm['ad'],   # high P_SB first
        'K_SB': lambda cm: -abs(cm['K']-1.0), # most-curved first
    }
    rank_of_best = {k:[] for k in orderings}
    for (p,q,N) in semiset:
        Mtrue=(p+q)/2
        errs=[]
        for (c,cm) in CM:
            Me=M_est(N, cm['rM'])
            errs.append((abs(Me-Mtrue), c, cm))
        # the corridor with minimal error is the "target"
        best_err = min(e[0] for e in errs)
        targets = set(i for i,e in enumerate(errs) if e[0]==best_err)
        for name,key in orderings.items():
            order=sorted(range(len(errs)), key=lambda i: key(errs[i][2]))
            # position (1-indexed) at which we first hit a target corridor
            pos=next(j for j,i in enumerate(order) if i in targets)+1
            rank_of_best[name].append(pos)
    print(f"\n=== Test B ({label}, n={len(semiset)}, corridors={len(CM)}) ===")
    print("Mean rank-position of best corridor (lower=better; random is the null):")
    for name in orderings:
        v=rank_of_best[name]
        print(f"  {name:14s}: mean={statistics.mean(v):5.2f}  median={statistics.median(v):4.1f}")
    return rank_of_best

def run_testA(semiset, label):
    solved=0; trials_corr=[]; trials_fermat=[]
    # order corridors by ad desc (the paper's strongest intrinsic key) for the scan
    order=sorted(CM, key=lambda x:-x[1]['ad'])
    for (p,q,N) in semiset:
        hit=None
        for t,(c,cm) in enumerate(order,1):
            Me=M_est(N, cm['rM'])
            r=fermat_recover(N, Me)
            if r and r[0]*r[1]==N and 1<r[0]<N:
                hit=t; break
        if hit:
            solved+=1; trials_corr.append(hit)
        trials_fermat.append(fermat_trials(N))
    print(f"\n=== Test A ({label}, n={len(semiset)}, corridors={len(CM)}) ===")
    print(f"  solved by corridor scan: {solved}/{len(semiset)} ({100*solved/len(semiset):.0f}%)")
    if trials_corr:
        print(f"  corridor trials to hit (solved only): mean={statistics.mean(trials_corr):.1f} median={statistics.median(trials_corr)}")
    print(f"  plain Fermat trials:                  mean={statistics.mean(trials_fermat):.1f} median={statistics.median(trials_fermat)}")
    return solved, trials_corr, trials_fermat

LO,HI=5000,50000
bal = balanced_semiprimes(60, LO, HI)
rnd = random_semiprimes(60, LO, HI)

print(f"corridors enumerated: {len(CM)} (den_max={DEN}, ratio_cap={RCAP})")
print("ad range:", min(m['ad'] for _,m in CM), "to", max(m['ad'] for _,m in CM))
print("K_SB range:", round(min(m['K'] for _,m in CM),6), "to", round(max(m['K'] for _,m in CM),6))

run_testA(bal,"balanced")
run_testA(rnd,"random")
run_testB(bal,"balanced")
run_testB(rnd,"random")
