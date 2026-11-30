#!/usr/bin/env python3
"""Finite complement-inverse witnesses and interval Schur gate at a=1.

The bounded grid uses N=64, inverse supports 128/256, and explicit residual
rows through 1024. A negative finite-residual surrogate is an obstruction
to this sufficient certificate, not a negative direction of the Weil form.
"""
import argparse
import hashlib
import json
from pathlib import Path
import mpmath as mp

from certificate_intervals import decimal_interval,decimal_endpoint,interval_endpoints
from suzuki_fourier_aperture_one import ApertureOneForm
from suzuki_fourier_certificate import midpoint
from suzuki_prime_schur import verify_weight
from suzuki_aperture_one_tail import complement_lower
from suzuki_v2_cluster_certificate import tail_column_bounds,verified_ldl
from suzuki_v2_aperture_one_gate import ROOT,SOURCE_FILES as BASE_SOURCES
from suzuki_inverse_certificate_math import weighted_column_gram_upper,reconstruction_lower

SOURCE_FILES=BASE_SOURCES+['scripts/suzuki_inverse_certificate_math.py',
    'scripts/suzuki_v2_aperture_one_inverse.py','scripts/check_suzuki_v2_aperture_one_inverse.py']


def source_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCE_FILES}


def prepare_form():
    mp.mp.dps=100;mp.iv.dps=500
    form=ApertureOneForm(320)
    for n in range(1025):
        form.spectral_data(n)
    # All cancellation-prone moment recurrences are already enclosed.
    # Subsequent operations on those intervals remain outward rounded.
    mp.iv.dps=100
    return form


def propose_basis(form,parity,J):
    N=64;d=N+1 if parity=='even' else N
    A=mp.matrix([[midpoint(x) for x in row] for row in form.finite(J,parity)])
    H=A[:d,:d];B=A[d:,:d];C=A[d:,d:]
    Y=C**-1*B
    K=H-B.T*Y;K=(K+K.T)/2
    eigenvalues,U=mp.eigsy(K)
    if not eigenvalues[0]>0:
        raise ArithmeticError('positive effective-matrix proposal unavailable')
    T=U*mp.diag([1/mp.sqrt(e) for e in eigenvalues])
    V=mp.matrix(J+1 if parity=='even' else J,d)
    V[:d,:]=T;V[d:,:]=-Y*T
    return {'parity':parity,'fourier_cutoff':N,'inverse_support_through':J,
        'explicit_residual_through':1024,'tail_expansion_order':24,'scaled_margin':'0.01',
        'rational_corrected_basis':[[mp.nstr(V[i,j],90) for j in range(d)] for i in range(V.rows)]}


def propose_test_direction(form,witness):
    """Search eight effective low directions; this step makes no proof claim."""
    J=witness['inverse_support_through'];parity=witness['parity'];lo=0 if parity=='even' else 1
    V=mp.matrix(witness['rational_corrected_basis']);rank=8
    block=mp.matrix([[midpoint(form.parity_entry(n,m,parity)) for m in range(lo,J+1)]
                     for n in range(J+1,1025)])
    R=block*V[:,:rank]
    E=R.T*R
    eigenvalues,U=mp.eigsy(E)
    q=[mp.nstr(U[i,rank-1],90) if i<rank else '0' for i in range(V.cols)]
    return q


def validate_witness(witness):
    parity=witness['parity'];N=witness['fourier_cutoff'];J=witness['inverse_support_through']
    if parity not in ('even','odd') or N!=64 or J not in (128,256):
        raise ValueError('witness lies outside the declared bounded grid')
    if witness['explicit_residual_through']!=1024 or witness['tail_expansion_order']!=24 or witness['scaled_margin']!='0.01':
        raise ValueError('unsupported residual configuration')
    d=N+1 if parity=='even' else N
    V=mp.iv.matrix(witness['rational_corrected_basis'])
    if V.rows!=(J+1 if parity=='even' else J) or V.cols!=d:
        raise ValueError('corrected-basis dimensions do not match support')
    q=mp.iv.matrix(witness['rational_test_direction'])
    if q.rows!=d or q.cols!=1 or not (q.T*q)[0,0]>0:
        raise ValueError('nonzero test direction required in the full low block')
    return V,q


def verify_sector(form,prime,witness):
    V,q=validate_witness(witness)
    N=64;J=witness['inverse_support_through'];M=1024;parity=witness['parity']
    lo=0 if parity=='even' else 1;d=V.cols;T=V[:d,:];Z=-V[d:,:]
    gamma,_=complement_lower(form,N,prime)
    if not gamma>0:
        raise ArithmeticError('positive full complement required')
    gram_pivots=verified_ldl(T.T*T)
    A=mp.iv.matrix(form.finite(J,parity))
    AV=A*V;K=V.T*AV
    delta=mp.iv.mpf(witness['scaled_margin'])
    effective_pivots=verified_ldl(K-delta*mp.iv.eye(d))
    v=V*q
    energy=(q.T*K*q)[0,0]
    if not energy>0:
        raise ArithmeticError('test-direction energy enclosure is not positive')
    inner_residual=AV[d:,:]*q
    inner_squared=sum((r**2 for r in inner_residual),mp.iv.mpf(0))
    outer=[]
    for n in range(J+1,M+1):
        outer.append(sum((form.parity_entry(n,m,parity)*v[m-lo] for m in range(lo,J+1)),mp.iv.mpf(0)))
    outer_squared=sum((r**2 for r in outer),mp.iv.mpf(0))
    near_squared=inner_squared+outer_squared
    far=tail_column_bounds(form,J,M,parity,v,24)[0]
    near_surrogate=energy-near_squared/gamma
    full_direction_lower=energy-(near_squared+far*far)/gamma
    select_min=lambda values:min(values,key=lambda value:interval_endpoints(value)[0])
    result={'parity':parity,'fourier_cutoff':N,'inverse_support_through':J,
        'explicit_residual_through':M,'complement_lower':decimal_endpoint(gamma,'lower',80),
        'minimum_congruence_gram_pivot_lower':decimal_endpoint(select_min(gram_pivots),'lower',80),
        'minimum_effective_ldl_pivot_lower':decimal_endpoint(select_min(effective_pivots),'lower',80),
        'scaled_effective_margin':witness['scaled_margin'],
        'test_effective_energy':decimal_interval(energy,80),
        'residual_inside_inverse_support_squared':decimal_interval(inner_squared,120),
        'explicit_exterior_residual_squared':decimal_interval(outer_squared,80),
        'near_residual_schur_surrogate':decimal_interval(near_surrogate,80),
        'far_residual_norm_upper':decimal_endpoint(far,'upper',80),
        'complete_direction_schur_lower':decimal_endpoint(full_direction_lower,'lower',80),
        'necessary_scalar_denominator_from_finite_rows':decimal_endpoint(near_squared/energy,'lower',80),
        'full_form_negative_direction_claimed':False}
    if near_surrogate<0:
        result['status']='positive_effective_matrix_but_finite_residual_schur_test_ruled_out'
        result['full_form_positivity_certified']=False
        return result
    # A direction passing is not a certificate. Only this full matrix branch
    # may publish positivity, and it includes the complete infinite residual.
    exterior=mp.iv.matrix([[form.parity_entry(n,m,parity) for m in range(lo,J+1)] for n in range(J+1,M+1)])
    residual=mp.iv.matrix(M-N,d)
    residual[:J-N,:]=AV[d:,:]
    residual[J-N:,:]=exterior*V
    E=residual.T*residual
    far_columns=tail_column_bounds(form,J,M,parity,V,24)
    E+=weighted_column_gram_upper(far_columns)
    pivots=verified_ldl(K-E/gamma-delta*mp.iv.eye(d))
    hs=mp.iv.sqrt(sum((x**2 for x in residual),mp.iv.mpf(0))+sum((u**2 for u in far_columns),mp.iv.mpf(0))).b
    lower,mapnorm=reconstruction_lower(T,Z,hs,gamma,delta)
    result.update(status='full_form_positivity_certified',full_form_positivity_certified=True,
        minimum_schur_ldl_pivot_lower=decimal_endpoint(select_min(pivots),'lower',80),
        full_form_lower=decimal_endpoint(lower,'lower',100),
        inverse_coordinate_map_norm_upper=decimal_endpoint(mapnorm,'upper',80))
    return result


def verify_payload(payload):
    if (payload['a'],payload['entry_interval_digits'],payload['matrix_interval_digits'],payload['smooth_polynomial_degree'])!=(1,500,100,320):
        raise ValueError('unsupported certificate arithmetic settings')
    form=prepare_form();prime,_=verify_weight(payload['prime_weight_witness'])
    expected={(J,p) for J in [128,256] for p in ['even','odd']}
    seen=set();results=[]
    for witness in payload['witnesses']:
        key=witness['inverse_support_through'],witness['parity']
        if key not in expected or key in seen:
            raise ValueError('duplicate or unexpected support/parity')
        seen.add(key)
        print(f'Verifying inverse support {key[0]}, {key[1]}',flush=True)
        result=verify_sector(form,prime,witness)
        results.append(result)
        print(result['status'],flush=True)
    if seen!=expected:
        raise ValueError('bounded grid incomplete')
    return results


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--reuse-proposals',action='store_true',help='Reuse numerical proposals from tmp; all are still verified')
    parser.add_argument('--output',type=Path,default=ROOT/'results/suzuki_v2_aperture_one_inverse.json')
    args=parser.parse_args()
    base=json.loads((ROOT/'results/suzuki_v2_aperture_one_gate.json').read_text())
    form=prepare_form()
    payload={'a':1,'entry_interval_digits':500,'matrix_interval_digits':100,'smooth_polynomial_degree':320,
        'source_sha256':source_hashes(),'prime_weight_witness':base['prime_weight_witness'],
        'uses_zeta_zero_data':False,'no_rh_proof_claim':True,'witnesses':[]}
    for J in [128,256]:
        for parity in ['even','odd']:
            print(f'Proposing inverse support {J}, {parity}',flush=True)
            if args.reuse_proposals:
                witness=json.loads((ROOT/f'tmp/a1_inverse_{J}_{parity}.json').read_text())
            else:
                witness=propose_basis(form,parity,J)
            witness['rational_test_direction']=propose_test_direction(form,witness)
            payload['witnesses'].append(witness)
    # Checkpoint is explicitly not a certificate until the entire replay passes.
    checkpoint=args.output.with_suffix('.pending.json')
    checkpoint.write_text(json.dumps(payload,indent=2)+'\n')
    payload['verified_sectors']=verify_payload(payload)
    payload['status']='bounded_inverse_gate_evaluated'
    payload['full_aperture_one_positivity_certified']=any(
        all(r['full_form_positivity_certified'] for r in payload['verified_sectors'] if r['inverse_support_through']==J)
        for J in [128,256])
    args.output.write_text(json.dumps(payload,indent=2)+'\n')
    checkpoint.unlink()
    print(args.output,flush=True)


if __name__=='__main__':
    main()
