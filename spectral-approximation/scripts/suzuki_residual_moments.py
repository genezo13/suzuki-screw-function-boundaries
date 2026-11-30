"""Enclose the corrected residual using normalized, signed Fourier moments."""
import numpy as np
import mpmath as mp
from suzuki_float_balls import Ball,exact,from_intervals,inv_pi_integer,gamma,point


def moments(form,V,parity,J=256,order=64):
    d=V.cols;lo=0 if parity=='even' else 1
    transform=mp.iv.matrix(2*order,V.rows)
    for k in range(order):
        sp,tp=(2*k,2*k+1) if parity=='even' else (2*k+1,2*k)
        for m in range(1,J+1):
            x=mp.iv.mpf(m)/J
            transform[2*k,m-lo]=2*(-1)**m*x**sp
            transform[2*k+1,m-lo]=2*(-1)**m*x**tp*form.spectral_data(m)[0]
    if parity=='even':transform[0,0]=mp.iv.sqrt(2)
    return transform*V


def remainder_moments(form,V,parity,J,order):
    lo=0 if parity=='even' else 1
    sp,tp=(2*order,2*order+1) if parity=='even' else (2*order+1,2*order)
    sa=[];ta=[]
    for j in range(V.cols):
        sa.append(sum((2*(mp.iv.mpf(m)/J)**sp*abs(V[m-lo,j]) for m in range(1,J+1)),mp.iv.mpf(0)))
        ta.append(sum((2*(mp.iv.mpf(m)/J)**tp*abs(form.spectral_data(m)[0]*V[m-lo,j]) for m in range(1,J+1)),mp.iv.mpf(0)))
    return sa,ta


def explicit_moment_rows(form,V,moment,parity,start=513,stop=4096,J=256,order=64):
    n=np.arange(start,stop+1,dtype=np.int64)[:,None]
    ratio_center=J/n.astype(float)
    ratio=Ball(ratio_center,gamma(2)*point(np.max(ratio_center)))
    x=ratio.mul(ratio)
    s=exact(np.zeros((len(n),V.cols)));t=exact(np.zeros((len(n),V.cols)))
    for k in reversed(range(order)):
        s=s.mul(x).add(from_intervals([[moment[2*k,j] for j in range(V.cols)]]))
        t=t.mul(x).add(from_intervals([[moment[2*k+1,j] for j in range(V.cols)]]))
    fn=from_intervals([[form.spectral_data(int(i))[0]] for i in n[:,0]])
    if parity=='even':out=fn.mul(s).add(ratio.mul(t).scale(mp.iv.mpf(-1)))
    else:out=ratio.mul(fn).mul(s).add(t.scale(mp.iv.mpf(-1)))
    out=out.mul(inv_pi_integer(n)).mul(exact((-1.)**n))
    sa,ta=remainder_moments(form,V,parity,J,order)
    q=mp.iv.mpf(J)/start;F=form.high_f_bound(start-1)
    if parity=='even':rem=[(F*a+q*b)*q**(2*order)/(mp.iv.pi*start*(1-q*q)) for a,b in zip(sa,ta)]
    else:rem=[(q*F*a+b)*q**(2*order)/(mp.iv.pi*start*(1-q*q)) for a,b in zip(sa,ta)]
    upper=max((r.b for r in rem),key=lambda r:float(r))
    return Ball(out.c,out.r+upper)


def far_corrected_gram(form,V,moment,parity,J=256,M=4096,order=24):
    F=form.high_f_bound(M);q=mp.iv.mpf(J)/M
    vectors=[]
    for k in range(order):
        if parity=='even':ps,pt=2*k,2*k+1
        else:ps,pt=2*k+1,2*k
        s_factor=F*q**ps/(mp.iv.pi*mp.iv.sqrt(M*(2*ps+1)))
        t_factor=q**pt/(mp.iv.pi*mp.iv.sqrt(M*(2*pt+1)))
        vectors.append(from_intervals([[moment[2*k,j]*s_factor] for j in range(V.cols)]))
        vectors.append(from_intervals([[moment[2*k+1,j]*t_factor] for j in range(V.cols)]))
    sa,ta=remainder_moments(form,V,parity,J,order)
    if parity=='even':ps,pt=2*order,2*order+1
    else:ps,pt=2*order+1,2*order
    sf=F*q**ps/(mp.iv.pi*mp.iv.sqrt(M*(2*ps+1)))
    tf=q**pt/(mp.iv.pi*mp.iv.sqrt(M*(2*pt+1)))
    norms=[(a*sf+b*tf)/(1-(mp.iv.mpf(J)/(M+1))**2) for a,b in zip(sa,ta)]
    rho=mp.iv.sqrt(sum((u**2 for u in norms),mp.iv.mpf(0))).b
    weights=[point(max(float(np.linalg.norm(v.c)),1e-100)) for v in vectors]
    weights.append(point(max(float(rho),1e-100)))
    total=sum(weights,mp.iv.mpf(0))
    result=exact(np.eye(V.cols)).scale(total*rho**2/weights[-1])
    for v,w in zip(vectors,weights[:-1]):
        result=result.add(v.dot(v.T).scale(total/w))
    return result
