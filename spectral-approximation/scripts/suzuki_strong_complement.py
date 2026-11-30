"""Validated C_64>=1.5 via modes 65..512 and every exterior mode."""
import numpy as np
import mpmath as mp
from suzuki_float_balls import Ball,exact,from_intervals,inv_pi_integer,verify_spd
from suzuki_aperture_one_tail import complement_lower
from certificate_intervals import decimal_endpoint


def fourier_block(form,rows,columns,parity):
    n=np.asarray(rows,dtype=np.int64)[:,None];m=np.asarray(columns,dtype=np.int64)[None,:]
    fn=from_intervals([[form.spectral_data(int(i))[0]] for i in rows])
    fm=from_intervals([[form.spectral_data(int(j))[0] for j in columns]])
    diff=n-m;safe=np.where(diff==0,1,diff)
    block=fn.add(fm.scale(mp.iv.mpf(-1))).mul(inv_pi_integer(safe)).mul(exact((-1.)**diff))
    # Replace the diagonal contribution before adding the reflected entry.
    for i,nn in enumerate(rows):
        if nn in columns:
            j=columns.index(nn)
            diag=from_intervals([form.spectral_data(nn)[1]])
            block.c[i,j]=diag.c[0]
            if diag.r>block.r:block.r=diag.r
    reflected=fn.add(fm).mul(inv_pi_integer(n+m)).mul(exact((-1.)**(n+m)))
    return block.add(reflected.scale(mp.iv.mpf(1 if parity=='even' else -1)))


def far_raw_gram(form,parity,J=512,M=4096,N=64,order=3):
    """Retain signed moment outer products; only the geometric remainder
    is charged isotropically through its Hilbert--Schmidt bound.
    """
    modes=list(range(N+1,J+1));F=form.high_f_bound(M)
    fm={m:form.spectral_data(m)[0] for m in modes}
    root=lambda p:mp.iv.sqrt(mp.iv.mpf(M)**(1-2*p)/(2*p-1))
    vectors=[]
    for k in range(order):
        if parity=='even':sp,tp,ps,pt=2*k,2*k+1,2*k+1,2*k+2
        else:sp,tp,ps,pt=2*k+1,2*k,2*k+2,2*k+1
        vectors.append([2*(-1)**m*mp.iv.mpf(m)**sp*F*root(ps)/mp.iv.pi for m in modes])
        vectors.append([2*(-1)**m*mp.iv.mpf(m)**tp*fm[m]*root(pt)/mp.iv.pi for m in modes])
    if parity=='even':sp,tp,ps,pt=2*order,2*order+1,2*order+1,2*order+2
    else:sp,tp,ps,pt=2*order+1,2*order,2*order+2,2*order+1
    remainders=[2*(F*mp.iv.mpf(m)**sp*root(ps)+abs(fm[m])*mp.iv.mpf(m)**tp*root(pt))
                /(mp.iv.pi*(1-(mp.iv.mpf(J)/(M+1))**2)) for m in modes]
    rho=mp.iv.sqrt(sum((u**2 for u in remainders),mp.iv.mpf(0))).b
    # Positive dyadic weights are allowed to be proposed from approximate
    # norms; Cauchy--Schwarz is valid for any such weights.
    blocks=[from_intervals([[v] for v in vector]) for vector in vectors]
    weights=[mp.iv.mpf(float(np.linalg.norm(v.c))) for v in blocks]
    weights.append(mp.iv.mpf(float(rho.b)))
    if any(not w>0 for w in weights):raise ArithmeticError('positive Cauchy weights required')
    total=sum(weights,mp.iv.mpf(0))
    out=exact(np.eye(len(modes))).scale(total*rho**2/weights[-1])
    for vector,weight in zip(blocks,weights[:-1]):
        out=out.add(vector.dot(vector.T).scale(total/weight))
    return out


def build_schur(form,prime,parity,beta_text='1.5'):
    gamma,_=complement_lower(form,512,prime)
    if beta_text not in ('1.5','1.8'):raise ValueError('unsupported complement target')
    beta=mp.iv.mpf(beta_text);denominator=(gamma-beta).a
    if not denominator>0:raise ArithmeticError('shifted outer complement not positive')
    modes=list(range(65,513))
    A=fourier_block(form,modes,modes,parity)
    B=fourier_block(form,list(range(513,4097)),modes,parity)
    E=B.T.dot(B).add(far_raw_gram(form,parity))
    S=A.add(exact(-np.eye(len(modes))).scale(beta)).add(E.scale(-1/denominator))
    return S,gamma


def verify_complement(form,prime,witness):
    parity=witness['parity']
    if parity not in ('even','odd'):raise ValueError('invalid parity')
    beta=witness.get('complement_lower','1.5')
    S,gamma=build_schur(form,prime,parity,beta)
    margin,error=verify_spd(S,witness['inverse_cholesky_hex'])
    return {'parity':parity,'full_complement_lower':beta,
        'outer_tail_at_512_lower':decimal_endpoint(gamma,'lower',60),
        'entry_radius_upper':decimal_endpoint(S.r,'upper',60),
        'congruence_error_norm_upper':decimal_endpoint(error,'upper',60),
        'congruence_margin_lower':decimal_endpoint(margin,'lower',60),
        'all_omitted_modes_included':True,'validated':True}
