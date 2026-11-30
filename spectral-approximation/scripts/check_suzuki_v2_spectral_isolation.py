#!/usr/bin/env python3
"""Generate or replay spectral isolation, including its full base certificate."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import mpmath as mp
from certificate_intervals import decimal_endpoint, decimal_interval
from suzuki_float_balls import exact, point, verify_spd
from suzuki_inverse_certificate_math import reconstruction_lower
from suzuki_spectral_isolation import shifted_schur, trial_quotient, second_level_lower
from suzuki_v2_aperture_one_certificate import (
    ROOT, source_hashes, prepare_form, verify_weight, build_schur,
    build_residual, propose_factor)

BASE=ROOT/'results/suzuki_v2_aperture_one_certificate.json'
OUTPUT=ROOT/'results/suzuki_v2_spectral_isolation.json'
SOURCES=['scripts/suzuki_spectral_isolation.py',
         'scripts/check_suzuki_v2_spectral_isolation.py']
SHIFT_TARGETS=['5.8e-30','5e-30','4e-30','3e-30','2e-30','1e-30','5e-31','1e-31']


def hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCES}


def evaluate(base, payload, propose=False):
    expected={'shift':payload['configuration']['shift'],'young_epsilon':'1e-20','trial_column':0,
              'omitted_even_coordinate':0}
    if payload['configuration'] != expected or expected['shift'] not in SHIFT_TARGETS:
        raise ValueError('unsupported spectral configuration')
    if base['source_sha256'] != source_hashes():
        raise ValueError('base source hashes changed')
    if payload['base_certificate_sha256'] != hashlib.sha256(BASE.read_bytes()).hexdigest():
        raise ValueError('base witness hash mismatch')
    if payload['source_sha256'] != hashes():
        raise ValueError('spectral source hashes changed')
    form=prepare_form()
    prime,_=verify_weight(base['prime_weight_witness'])
    beta=mp.iv.mpf('1.8');delta=mp.iv.mpf('.01')
    shift=mp.iv.mpf(expected['shift']);eps=mp.iv.mpf(expected['young_epsilon'])
    records=[]
    for witness in base['sector_witnesses']:
        parity=witness['parity'];d=65 if parity=='even' else 64
        V=mp.iv.matrix(witness['rational_corrected_basis'])
        if V.rows != (257 if parity=='even' else 256) or V.cols != d:
            raise ValueError('invalid base dimensions')
        tail,_=build_schur(form,prime,parity,'1.8')
        verify_spd(tail,witness['complement_congruence_hex'])
        print('Base full complement replayed: '+parity,flush=True)
        K,E,T,Z,_=build_residual(form,V,parity)
        S=K.add(E.scale(-1/beta)).add(exact(-np.eye(d)).scale(delta))
        verify_spd(S,witness['schur_congruence_hex'])
        trace=(sum((point(E.c[i,i]) for i in range(d)),mp.iv.mpf(0))+d*E.r).b
        if not trace >= 0:raise ArithmeticError('negative residual trace')
        hs=mp.iv.sqrt(trace).b
        lower,_=reconstruction_lower(T,Z,hs,beta.a,delta.a)
        original=next(r for r in base['verified_result']['sectors'] if r['parity']==parity)
        if decimal_endpoint(lower,'lower',100) != original['full_form_lower_bound']:
            raise ValueError('base full-form bound did not replay')
        row={'parity':parity,'base_lower_reproduced':original['full_form_lower_bound']}
        if parity=='even':
            if propose:
                payload['shift_screening']=[]
                for candidate in SHIFT_TARGETS:
                    shifted=shifted_schur(K,E,V,Z,beta,mp.iv.mpf(candidate),eps)
                    try:
                        factor=propose_factor(shifted)
                        verify_spd(shifted,factor)
                    except (np.linalg.LinAlgError,ArithmeticError) as error:
                        record={'shift':candidate,'status':'sufficient_test_not_passed',
                                'reason':str(error),'operator_counterexample':False}
                        payload['shift_screening'].append(record)
                        print(json.dumps(record),flush=True)
                        continue
                    payload['shift_congruence_hex']=factor
                    payload['configuration']['shift']=candidate
                    expected['shift']=candidate;shift=mp.iv.mpf(candidate)
                    payload['shift_screening'].append({'shift':candidate,'status':'interval_verified'})
                    break
                else:raise ArithmeticError('no declared shifted target passed')
            else:
                shifted=shifted_schur(K,E,V,Z,beta,shift,eps)
            margin,error=verify_spd(shifted,payload['shift_congruence_hex'])
            upper=trial_quotient(K,V,expected['trial_column'])
            second,mapnorm=second_level_lower(T,Z,hs,beta,delta,
                                              expected['omitted_even_coordinate'])
            row.update({'shifted_congruence_error_upper':decimal_endpoint(error,'upper',70),
                'shifted_congruence_margin_lower':decimal_endpoint(margin,'lower',70),
                'trial_rayleigh_interval':decimal_interval(upper,100),
                'second_even_eigenvalue_lower':decimal_endpoint(second,'lower',100),
                'restricted_coordinate_norm_upper':decimal_endpoint(mapnorm,'upper',70)})
            print('Shift and second-even-level bound verified.',flush=True)
        records.append(row)
    if len(records)!=2 or {r['parity'] for r in records}!={'even','odd'}:
        raise ValueError('exactly one certificate per parity required')
    even=next(r for r in records if r['parity']=='even')
    odd=next(r for r in records if r['parity']=='odd')
    odd_lower=mp.iv.mpf(odd['base_lower_reproduced'])
    even_second=mp.iv.mpf(even['second_even_eigenvalue_lower'])
    second=odd_lower if odd_lower < even_second else even_second
    upper=mp.iv.mpf(even['trial_rayleigh_interval'][1])
    if not shift < upper or not upper < second:
        raise ArithmeticError('ground enclosure or spectral isolation failed')
    return {'sectors':records,'ground_eigenvalue_lower':expected['shift'],
        'ground_eigenvalue_upper':even['trial_rayleigh_interval'][1],
        'second_full_eigenvalue_lower':decimal_endpoint(second,'lower',100),
        'spectral_gap_lower':decimal_endpoint(second-upper,'lower',100),
        'ground_state_simple':True,'ground_state_parity':'even',
        'support_monotonicity_lower_for_0_lt_a_le_1':expected['shift'],
        'all_omitted_modes_included':True,'uses_zeta_zero_data':False,
        'external_mathematical_review_performed':False,'no_rh_proof_claim':True}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--generate',action='store_true')
    args=parser.parse_args()
    base=json.loads(BASE.read_text())
    if args.generate:
        payload={'configuration':{'shift':'5.8e-30','young_epsilon':'1e-20',
                 'trial_column':0,'omitted_even_coordinate':0},
                 'base_certificate_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),
                 'source_sha256':hashes()}
    else:
        payload=json.loads(OUTPUT.read_text())
        def prohibited(*args,**kwargs):
            raise AssertionError('spectral replay must not propose or solve')
        for name in ['cholesky','inv','eigh','eigvalsh','eig','solve']:
            setattr(np.linalg,name,prohibited)
        mp.eigsy=mp.eig=mp.inverse=mp.lu_solve=prohibited
    result=evaluate(base,payload,args.generate)
    if args.generate:
        payload['verified_result']=result
        payload['status']='full_form_spectral_isolation_certified'
        OUTPUT.write_text(json.dumps(payload,indent=2)+'\n')
    else:
        if result != payload['verified_result']:
            raise ValueError('spectral bounds did not reproduce')
        OUTPUT.with_name(OUTPUT.stem+'_verification.json').write_text(json.dumps({
            'status':'reproduced','certificate_sha256':hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
            'base_full_form_replayed':True,'eigensolvers_and_inverse_solvers_disabled':True,
            'verified_result':result},indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':main()
