#!/usr/bin/env python3
"""Full a=1 certificate: strengthened complement plus a complete residual.

Numerical inverse-Cholesky factors only propose congruences. Replay encloses
every entry and matrix product and checks distance from the identity.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import numpy as np
import mpmath as mp

from certificate_intervals import decimal_endpoint
from suzuki_fourier_aperture_one import ApertureOneForm
from suzuki_prime_schur import verify_weight
from suzuki_float_balls import exact,from_intervals,verify_spd,point
from suzuki_strong_complement import build_schur
from suzuki_residual_moments import moments,explicit_moment_rows,far_corrected_gram
from suzuki_inverse_certificate_math import reconstruction_lower
from suzuki_v2_cluster_certificate import verified_ldl
from suzuki_v2_aperture_one_inverse import ROOT,SOURCE_FILES as BASE_SOURCES

SOURCE_FILES=BASE_SOURCES+['scripts/suzuki_float_balls.py','scripts/suzuki_strong_complement.py',
    'scripts/suzuki_residual_moments.py','scripts/suzuki_v2_aperture_one_certificate.py',
    'scripts/check_suzuki_v2_aperture_one_certificate.py']


def source_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCE_FILES}


def prepare_form():
    mp.mp.dps=100;mp.iv.dps=500
    form=ApertureOneForm(320)
    for n in range(65):form.spectral_data(n)
    mp.iv.dps=100
    for n in range(65,4097):form.spectral_data(n)
    return form


def propose_factor(ball):
    W=np.linalg.inv(np.linalg.cholesky(ball.c).T)
    return [[float(x).hex() for x in row] for row in W]


def build_residual(form,V,parity):
    d=V.cols;lo=0 if parity=='even' else 1
    T=V[:d,:];Z=-V[d:,:]
    verified_ldl(T.T*T)
    A=mp.iv.matrix(form.finite(256,parity));AV=A*V
    K=from_intervals((V.T*AV).tolist())
    inside=from_intervals(AV[d:,:].tolist())
    block=mp.iv.matrix([[form.parity_entry(n,m,parity) for m in range(lo,257)] for n in range(257,513)])
    near=from_intervals((block*V).tolist())
    print('Direct residual rows verified: '+parity,flush=True)
    moment=moments(form,V,parity,order=64)
    outer=explicit_moment_rows(form,V,moment,parity,order=64)
    far=far_corrected_gram(form,V,moment,parity,order=24)
    E=inside.T.dot(inside).add(near.T.dot(near)).add(outer.T.dot(outer)).add(far)
    return K,E,T,Z,{
        'effective_entry_radius_upper':decimal_endpoint(K.r,'upper',70),
        'moment_residual_entry_radius_upper':decimal_endpoint(outer.r,'upper',70),
        'complete_residual_gram_entry_radius_upper':decimal_endpoint(E.r,'upper',70)}


def evaluate(payload,propose=False):
    expected={'a':1,'fourier_cutoff':64,'inverse_support_through':256,
        'complement_support_through':512,'explicit_residual_through':4096,
        'smooth_polynomial_degree':320,'low_entry_interval_digits':500,
        'matrix_interval_digits':100,'explicit_moment_order':64,'far_moment_order':24,
        'complement_lower':'1.8','scaled_schur_margin':'0.01'}
    if payload['configuration']!=expected:raise ValueError('unsupported certificate configuration')
    form=prepare_form();prime,prime_report=verify_weight(payload['prime_weight_witness'])
    print('All interval spectral data ready.',flush=True)
    witnesses=payload['sector_witnesses']
    if len(witnesses)!=2 or {w['parity'] for w in witnesses}!={'even','odd'}:
        raise ValueError('both parities required exactly once')
    beta=mp.iv.mpf('1.8');delta=mp.iv.mpf('.01');results=[]
    for witness in witnesses:
        parity=witness['parity'];d=65 if parity=='even' else 64
        V=mp.iv.matrix(witness['rational_corrected_basis'])
        if V.rows!=(257 if parity=='even' else 256) or V.cols!=d:
            raise ValueError('invalid corrected basis dimensions')
        S_tail,gamma=build_schur(form,prime,parity,'1.8')
        if propose:witness['complement_congruence_hex']=propose_factor(S_tail)
        tail_margin,tail_error=verify_spd(S_tail,witness['complement_congruence_hex'])
        print('Full complement >=1.8 verified: '+parity,flush=True)
        K,E,T,Z,budgets=build_residual(form,V,parity)
        S=K.add(E.scale(-1/beta)).add(exact(-np.eye(d)).scale(delta))
        if propose:witness['schur_congruence_hex']=propose_factor(S)
        margin,error=verify_spd(S,witness['schur_congruence_hex'])
        trace=(sum((point(E.c[i,i]) for i in range(d)),mp.iv.mpf(0))+d*E.r).b
        if not trace>=0:raise ArithmeticError('nonnegative residual trace required')
        hs=mp.iv.sqrt(trace).b
        lower,mapnorm=reconstruction_lower(T,Z,hs,beta.a,delta.a)
        if not lower>0:raise ArithmeticError('positive full-form lower bound required')
        results.append({'parity':parity,'full_complement_lower':'1.8',
            'outer_tail_at_512_lower':decimal_endpoint(gamma,'lower',70),
            'complement_congruence_error_upper':decimal_endpoint(tail_error,'upper',70),
            'complement_congruence_margin_lower':decimal_endpoint(tail_margin,'lower',70),
            'schur_congruence_error_upper':decimal_endpoint(error,'upper',70),
            'schur_congruence_margin_lower':decimal_endpoint(margin,'lower',70),
            'scaled_schur_margin':'0.01','residual_hilbert_schmidt_upper':decimal_endpoint(hs,'upper',70),
            'coordinate_reconstruction_norm_upper':decimal_endpoint(mapnorm,'upper',70),
            'full_form_lower_bound':decimal_endpoint(lower,'lower',100),
            'all_omitted_modes_included':True,'validated':True,**budgets})
        print('FULL FORM VERIFIED: '+parity+' c >= '+results[-1]['full_form_lower_bound'],flush=True)
    return {'prime_certificate':prime_report,'sectors':results,
        'full_aperture_one_lower_bound':min((r['full_form_lower_bound'] for r in results),key=mp.mpf),
        'full_aperture_one_positivity_certified':True,'no_rh_proof_claim':True,'uses_zeta_zero_data':False}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results/suzuki_v2_aperture_one_certificate.json')
    args=parser.parse_args()
    old=json.loads((ROOT/'results/suzuki_v2_aperture_one_inverse.json').read_text())
    payload={'configuration':{'a':1,'fourier_cutoff':64,'inverse_support_through':256,
        'complement_support_through':512,'explicit_residual_through':4096,
        'smooth_polynomial_degree':320,'low_entry_interval_digits':500,'matrix_interval_digits':100,
        'explicit_moment_order':64,'far_moment_order':24,'complement_lower':'1.8','scaled_schur_margin':'0.01'},
        'source_sha256':source_hashes(),'environment':{'python':sys.version,
            **{name:importlib.metadata.version(name) for name in ['numpy','mpmath','sympy']}},
        'prime_weight_witness':old['prime_weight_witness'],
        'sector_witnesses':[{'parity':w['parity'],'rational_corrected_basis':w['rational_corrected_basis']}
            for w in old['witnesses'] if w['inverse_support_through']==256]}
    payload['verified_result']=evaluate(payload,propose=True)
    payload['status']='fixed_aperture_one_full_form_positivity_certified'
    args.output.write_text(json.dumps(payload,indent=2)+'\n')
    lines=['# Full aperture-one certificate','',
        '**Passed:** the full unshifted form at a=1 has a strictly positive lower bound, including both parities and all omitted modes.',
        '', '| Parity | Full-form lower bound, rounded down |','|---|---:|']
    for row in payload['verified_result']['sectors']:
        lines.append(f"| {row['parity']} | {row['full_form_lower_bound']} |")
    lines+=['','The full complement beyond mode 64 is certified >=1.8. The saved inverse remains supported through mode 256.',
        'Residual rows are enclosed through 4096, followed by an analytic infinite remainder.',
        '', 'Replay: `python3 scripts/check_suzuki_v2_aperture_one_certificate.py`.',
        'Proof: `docs/audits/SUZUKI_V2_APERTURE_ONE_CERTIFICATE.md`.',
        'This is a local computer-assisted result, without external mathematical review; it does not prove RH.']
    args.output.with_suffix('.md').write_text('\n'.join(lines)+'\n')
    print(args.output,flush=True)


if __name__=='__main__':main()
