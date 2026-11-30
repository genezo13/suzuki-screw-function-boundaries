#!/usr/bin/env python3
"""Construct and validate a full-form block Schur positivity witness.

Numerical eigensolvers only propose a rational congruence matrix. Certification
rebuilds all form entries, outer residual bounds and LDL pivots with intervals.
The successful branch keeps the entire finite Fourier block and uses Y=0;
matrix-valued coupling already suffices, so no approximate tail inverse is needed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import importlib.metadata
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

from certificate_intervals import (
    arithmetic_prime_sum, decimal_interval, decimal_endpoint, interval_endpoints,
)
from suzuki_fourier_certificate import FourierForm, magnitude, midpoint
from suzuki_v2_structured_schur import structured_tail_lower_interval

ROOT=Path(__file__).resolve().parents[1]
SOURCE_FILES=["scripts/certificate_intervals.py", "scripts/suzuki_fourier_certificate.py",
              "scripts/suzuki_v2_cluster_certificate.py",
              "scripts/check_suzuki_v2_cluster_certificate.py",
              "scripts/suzuki_v2_structured_schur.py"]


def source_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCE_FILES}


def verified_ldl(matrix):
    """Positive interval pivots certify SPD for every symmetric enclosed matrix."""
    dimension=matrix.rows
    L=mp.iv.eye(dimension);pivots=[]
    for i in range(dimension):
        pivot=matrix[i,i]-sum((L[i,k]**2*pivots[k] for k in range(i)),mp.iv.mpf(0))
        if not pivot>0:
            raise ArithmeticError(f"LDL positivity unresolved at pivot {i}: {decimal_interval(pivot,30)}")
        pivots.append(pivot)
        for j in range(i+1,dimension):
            L[j,i]=(matrix[j,i]-sum((L[j,k]*L[i,k]*pivots[k] for k in range(i)),mp.iv.mpf(0)))/pivot
    return pivots


def tail_column_bounds(form,N,M,parity,T,order=3):
    """Upper l2 norms of each BT column over all n>M in one parity sector.

    Expand 1/(n^2-m^2) as a finite geometric sum plus its exact remainder.
    Apply Minkowski and sum n^(-2p)<=M^(1-2p)/(2p-1). See theorem note.
    """
    F=form.high_f_bound(M)
    positive=list(range(1,N+1))
    f={m:form.spectral_data(m)[0] for m in positive}
    root_tail=lambda p:mp.iv.sqrt(mp.iv.mpf(M)**(1-2*p)/(2*p-1))
    offset=0 if parity=='even' else -1
    bounds=[]
    for col in range(T.cols):
        def signed_sum(power,with_f=False):
            return sum((2*(-1)**m*mp.iv.mpf(m)**power*T[m+offset,col]*(f[m] if with_f else 1)
                        for m in positive),mp.iv.mpf(0))
        total=mp.iv.mpf(0)
        for k in range(order):
            if parity=='even':
                sk=signed_sum(2*k)
                if k==0:
                    sk+=mp.iv.sqrt(2)*T[0,col]
                tk=signed_sum(2*k+1,True);ps,pt=2*k+1,2*k+2
            else:
                sk=signed_sum(2*k+1);tk=signed_sum(2*k,True);ps,pt=2*k+2,2*k+1
            total+=F*magnitude(sk)*root_tail(ps)+magnitude(tk)*root_tail(pt)
        if parity=='even':
            sp,tp,ps,pt=2*order,2*order+1,2*order+1,2*order+2
        else:
            sp,tp,ps,pt=2*order+1,2*order,2*order+2,2*order+1
        sa=sum((2*mp.iv.mpf(m)**sp*magnitude(T[m+offset,col]) for m in positive),mp.iv.mpf(0))
        ta=sum((2*mp.iv.mpf(m)**tp*magnitude(f[m]*T[m+offset,col]) for m in positive),mp.iv.mpf(0))
        total+=(F*sa*root_tail(ps)+ta*root_tail(pt))/(1-(mp.iv.mpf(N)/(M+1))**2)
        bounds.append((total/mp.iv.pi).b)
    return bounds


def propose_basis(form,N,parity):
    H=np.array([[float(midpoint(x)) for x in row] for row in form.finite(N,parity)])
    eigenvalues,U=np.linalg.eigh(H)
    if min(eigenvalues)<=0:
        raise ArithmeticError('proposal eigensystem not positive; no certified conclusion')
    T=U/np.sqrt(eigenvalues)[None,:]
    # Freeze decimal coefficients; these exact rationals define the witness.
    return [[format(x,'.17g') for x in row] for row in T]


def verify_sector(witness,form=None):
    a=witness['a'];N=witness['fourier_cutoff'];M=witness['explicit_tail_through']
    parity=witness['parity'];delta=mp.iv.mpf(witness['scaled_schur_margin'])
    if N<1 or M<=N or parity not in ('even','odd') or not delta>0:
        raise ValueError('invalid witness configuration')
    form=form or FourierForm(a,witness['smooth_polynomial_degree'])
    if not form.derivative_bound()<8:
        raise ArithmeticError('analytic smooth derivative bound M3=8 not validated')
    T=mp.iv.matrix([[mp.iv.mpf(x) for x in row] for row in witness['rational_congruence']])
    dimension=N+1 if parity=='even' else N
    if T.rows!=dimension or T.cols!=dimension:
        raise ValueError('congruence dimension mismatch')
    gram_pivots=verified_ldl(T.T*T)
    H=mp.iv.matrix(form.finite(N,parity))
    indices=range(0 if parity=='even' else 1,N+1)
    B=mp.iv.matrix([[form.parity_entry(n,m,parity) for m in indices] for n in range(N+1,M+1)])
    BT=B*T
    E=BT.T*BT
    far=tail_column_bounds(form,N,M,parity,T,witness['tail_expansion_order'])
    for j,u in enumerate(far):
        E[j,j]+=dimension*u*u
    gamma=structured_tail_lower_interval(a,N,arithmetic_prime_sum(a)[0])[0].a
    if not gamma>0:
        raise ArithmeticError('outer tail not certified positive')
    scaled=T.T*H*T-E/gamma-delta*mp.iv.eye(dimension)
    pivots=verified_ldl(scaled)
    Tnorm2=sum((T[i,j]**2 for i in range(dimension) for j in range(dimension)),mp.iv.mpf(0)).b
    schur_lower=(delta/Tnorm2).a
    # A separate raw-basis HS estimate bounds ||B||, without T inverse bounds.
    raw_far=tail_column_bounds(form,N,M,parity,mp.iv.eye(dimension),witness['tail_expansion_order'])
    Bnorm2=(sum((B[i,j]**2 for i in range(B.rows) for j in range(B.cols)),mp.iv.mpf(0))
            +sum((u*u for u in raw_far),mp.iv.mpf(0))).b
    inverse_coupling=mp.iv.sqrt(Bnorm2)/gamma
    minimum=schur_lower if schur_lower<gamma else gamma
    full_lower=minimum/(1+inverse_coupling)**2
    if not full_lower>0:
        raise ArithmeticError('full coercivity margin not certified')
    return {
        'a':a,'parity':parity,'fourier_cutoff':N,'explicit_tail_through':M,
        'finite_block_dimension':dimension,'outer_tail_lower':decimal_endpoint(gamma,'lower'),
        'minimum_congruence_gram_pivot_lower':decimal_endpoint(min(gram_pivots,key=lambda v:interval_endpoints(v)[0]),'lower'),
        'minimum_scaled_schur_ldl_pivot_lower':decimal_endpoint(min(pivots,key=lambda v:interval_endpoints(v)[0]),'lower'),
        'scaled_schur_margin':witness['scaled_schur_margin'],
        'unscaled_schur_lower':decimal_endpoint(schur_lower,'lower'),
        'coupling_hilbert_schmidt_upper':decimal_endpoint(mp.iv.sqrt(Bnorm2),'upper'),
        'smooth_derivative_upper':decimal_endpoint(form.derivative_bound(),'upper'),
        'full_form_lower_bound':decimal_endpoint(full_lower,'lower'),
        'all_omitted_modes_included':True,'validated':True,
    }


def feasibility_grid(form,a):
    """Diagnostic grid only. No diagnostic eigenvalue is a certificate input."""
    rows=[];M=256
    values=np.array([float(midpoint(form.spectral_data(n)[0])) for n in range(M+1)])
    for N in [24,32,48]:
        gamma=float(midpoint(structured_tail_lower_interval(a,N,arithmetic_prime_sum(a)[0])[0]))
        for parity in ['even','odd']:
            H=np.array([[float(midpoint(x)) for x in row] for row in form.finite(N,parity)])
            eigenvalues,U=np.linalg.eigh(H)
            m=np.arange(0 if parity=='even' else 1,N+1)[None,:]
            n=np.arange(N+1,M+1)[:,None]
            B=(-1.)**(n-m)/np.pi*((values[n]-values[m])/(n-m)
                +(1 if parity=='even' else -1)*(values[n]+values[m])/(n+m))
            if parity=='even':
                B[:,0]/=np.sqrt(2)
            for r in [2,4,8,16]:
                r=min(r,len(eigenvalues)-1)
                remainder_min=eigenvalues[r]
                sampled_norm=np.linalg.norm(B@U[:,r:],ord=2)
                surrogate=(remainder_min+gamma-np.sqrt((remainder_min-gamma)**2+4*sampled_norm**2))/2
                rows.append({'a':a,'parity':parity,'fourier_cutoff':N,'cluster_rank':r,
                    'finite_remainder_minimum':float(remainder_min),
                    'sampled_complement_coupling_norm':float(sampled_norm),
                    'sampled_two_block_surrogate':float(surrogate),
                    'infinite_complement_certified':False,
                    'interpretation':'screening value only; exterior rows stop at 256'})
    return rows


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results/suzuki_v2_cluster_certificate.json')
    args=parser.parse_args()
    mp.mp.dps=70;mp.iv.dps=100
    payload={'status':'in_progress','interval_decimal_digits':100,'no_rh_proof_claim':True,
        'uses_zeta_zero_data':False,'method':'full Fourier block, matrix Schur bound, Y=0',
        'environment':{'python':sys.version,**{name:importlib.metadata.version(name)
                        for name in ['mpmath','numpy','sympy']}},
        'source_sha256':source_hashes(),'feasibility_grid':[], 'witnesses':[], 'verified_sectors':[]}
    for a in [.25,.5]:
        form=FourierForm(a)
        payload['feasibility_grid']+=feasibility_grid(form,a)
        for parity in ['even','odd']:
            witness={'a':a,'parity':parity,'fourier_cutoff':48,'explicit_tail_through':1024,
                'smooth_polynomial_degree':56,'tail_expansion_order':3,'scaled_schur_margin':'0.01',
                'rational_congruence':propose_basis(form,48,parity)}
            print(f'Verifying a={a}, {parity}',flush=True)
            result=verify_sector(witness,form)
            payload['witnesses'].append(witness);payload['verified_sectors'].append(result)
            print(json.dumps(result),flush=True)
    payload['status']='fixed_aperture_full_form_positivity_certified'
    payload['aperture_lower_bounds']={str(a):min(
        (row['full_form_lower_bound'] for row in payload['verified_sectors'] if row['a']==a),
        key=lambda s:mp.mpf(s)) for a in [.25,.5]}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(payload,indent=2)+'\n')
    lines=['# Validated fixed-aperture full-form bounds','',
        'The full Fourier block and its entire complement pass a matrix Schur',
        'certificate at a=0.25 and a=0.5. All entries and error bounds are evaluated',
        'with 100-digit outward-rounded interval arithmetic. No zeta-zero data enter.',
        '', '| a | sector | outer tail lower | full form lower |',
        '|---:|---|---:|---:|']
    for row in payload['verified_sectors']:
        lines.append(f"| {row['a']} | {row['parity']} | {row['outer_tail_lower']} | {row['full_form_lower_bound']} |")
    lines+=['','The certificate uses |n|<=48 in the low block, explicit exterior rows',
        'through 1024, and an analytic geometric-series remainder for every further',
        'row. The rational congruence matrices are frozen in the JSON witness.',
        '', 'Replay with `python3 scripts/check_suzuki_v2_cluster_certificate.py`.',
        'See `docs/audits/SUZUKI_V2_CLUSTER_CERTIFICATE.md` for the analytic proof.',
        'This is a local computer-assisted result, not positivity for all apertures',
        'or a proof of RH. The checker shares the analytic implementation with',
        'the generator; external mathematical review has not been performed.']
    args.output.with_suffix('.md').write_text('\n'.join(lines)+'\n')
    print(args.output,flush=True)


if __name__=='__main__':
    main()
