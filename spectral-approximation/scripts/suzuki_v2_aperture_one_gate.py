#!/usr/bin/env python3
"""Certify the a=1 complement and audit the next, distinct Schur obstruction.

The prime weight and finite test directions are frozen decimal rationals.
A negative scalar Schur surrogate is a failure of that sufficient bound,
never a claimed negative direction of the actual Weil operator.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import mpmath as mp

from certificate_intervals import decimal_interval,decimal_endpoint
from suzuki_fourier_certificate import midpoint
from suzuki_fourier_aperture_one import ApertureOneForm
from suzuki_prime_schur import propose_weight,verify_weight
from suzuki_aperture_one_tail import complement_lower
from suzuki_v2_cluster_certificate import tail_column_bounds

ROOT=Path(__file__).resolve().parents[1]
SOURCE_FILES=[
    'scripts/certificate_intervals.py','scripts/suzuki_fourier_certificate.py',
    'scripts/suzuki_v2_structured_schur.py','scripts/suzuki_v2_cluster_certificate.py',
    'scripts/suzuki_fourier_aperture_one.py','scripts/suzuki_prime_schur.py',
    'scripts/suzuki_aperture_one_tail.py','scripts/suzuki_v2_aperture_one_gate.py',
    'scripts/check_suzuki_v2_aperture_one_gate.py',
]


def source_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCE_FILES}


def propose_direction(form,parity,N=64,M=1024):
    H=mp.matrix([[midpoint(x) for x in row] for row in form.finite(N,parity)])
    eigenvalues,U=mp.eigsy(H)
    if not eigenvalues[0]>0:
        raise ArithmeticError('finite ground proposal is not positive')
    return {'parity':parity,'fourier_cutoff':N,'explicit_tail_through':M,
        'tail_expansion_order':16,
        'rational_direction':[mp.nstr(U[i,0]/mp.sqrt(eigenvalues[0]),90) for i in range(U.rows)]}


def verify_direction(form,prime_upper,witness):
    N=witness['fourier_cutoff'];M=witness['explicit_tail_through']
    parity=witness['parity'];order=witness['tail_expansion_order']
    if parity not in ('even','odd') or not isinstance(N,int) or N<1 or not isinstance(M,int) or M<=N:
        raise ValueError('invalid direction configuration')
    if not isinstance(order,int) or not 1<=order<=64:
        raise ValueError('invalid tail expansion order')
    dimension=N+1 if parity=='even' else N
    q=mp.iv.matrix(witness['rational_direction'])
    if q.rows!=dimension or q.cols!=1:
        raise ValueError('wrong direction dimension')
    norm2=(q.T*q)[0,0]
    if not norm2>0:
        raise ArithmeticError('nonzero direction not certified')
    H=mp.iv.matrix(form.finite(N,parity))
    energy=(q.T*H*q)[0,0]
    indices=range(0 if parity=='even' else 1,N+1)
    residual=[]
    for n in range(N+1,M+1):
        residual.append(sum((form.parity_entry(n,m,parity)*q[j] for j,m in enumerate(indices)),mp.iv.mpf(0)))
    near_gram=sum((r*r for r in residual),mp.iv.mpf(0))
    far=tail_column_bounds(form,N,M,parity,q,order)[0]
    gamma,_=complement_lower(form,N,prime_upper)
    if not gamma>0:
        raise ArithmeticError('complement not certified positive')
    # This uses only a finite subset of the true residual: negativity here
    # rules out H-B*B/gamma>0, even with exact treatment of every later row.
    near_surrogate=energy-near_gram/gamma
    full_scalar_lower=energy-(near_gram+far*far)/gamma
    if not energy>0 or not near_surrogate<0:
        raise ArithmeticError('the declared finite-coupling obstruction was not reproduced')
    return {'parity':parity,'fourier_cutoff':N,'explicit_tail_through':M,
        'direction_norm_squared':decimal_interval(norm2,80),
        'finite_energy':decimal_interval(energy,80),
        'finite_rayleigh_quotient':decimal_interval(energy/norm2,80),
        'near_coupling_norm_squared':decimal_interval(near_gram,80),
        'outer_tail_lower':decimal_endpoint(gamma,'lower',80),
        'near_only_schur_surrogate':decimal_interval(near_surrogate,80),
        'analytic_far_coupling_norm_upper':decimal_endpoint(far,'upper',80),
        'complete_scalar_schur_lower':decimal_endpoint(full_scalar_lower,'lower',80),
        'y_zero_bound_ruled_out_at_this_cutoff':True,
        'negative_direction_of_actual_form_claimed':False,
    }


def verify_payload(payload):
    if payload['a']!=1 or payload['smooth_polynomial_degree']!=320 or payload['interval_decimal_digits']!=500:
        raise ValueError('unsupported fixed-aperture certificate settings')
    mp.mp.dps=100;mp.iv.dps=500
    form=ApertureOneForm(payload['smooth_polynomial_degree'])
    prime,prime_report=verify_weight(payload['prime_weight_witness'])
    rows=[complement_lower(form,N,prime)[1] for N in [24,32,48,64,80,96,128]]
    directions=payload['direction_witnesses']
    if len(directions)!=2 or {w['parity'] for w in directions}!={'even','odd'}:
        raise ValueError('both parity directions required exactly once')
    diagnostics=[]
    for witness in directions:
        print('Verifying a=1 '+witness['parity']+' finite-coupling obstruction',flush=True)
        diagnostics.append(verify_direction(form,prime,witness))
    lower=complement_lower(form,48,prime)[0]
    if not lower>0:
        raise ArithmeticError('declared positive infinite complement did not verify')
    return {'joint_prime_certificate':prime_report,'complement_table':rows,
        'coupling_obstructions':diagnostics,
        'smooth_derivative_upper_bounds':[decimal_endpoint(k,'upper',80) for k in form.derivative_bounds()],
        'smooth_uniform_error_upper':decimal_endpoint(form.smooth_error,'upper',100),
        'certified_tail_at_48_lower':decimal_endpoint(lower,'lower',80),
        'complement_gate_passed':True,'full_aperture_one_positivity_certified':False,
        'uses_zeta_zero_data':False,'no_rh_proof_claim':True}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results/suzuki_v2_aperture_one_gate.json')
    args=parser.parse_args()
    mp.mp.dps=100;mp.iv.dps=500
    form=ApertureOneForm()
    payload={'a':1,'smooth_polynomial_degree':320,'interval_decimal_digits':500,
        'source_sha256':source_hashes(),
        'environment':{'python':sys.version,**{name:importlib.metadata.version(name) for name in ['mpmath','numpy','sympy']}},
        'prime_weight_witness':{'bins':128,'rational_weight':propose_weight(128)},
        'direction_witnesses':[propose_direction(form,parity) for parity in ['even','odd']]}
    payload['verified_result']=verify_payload(payload)
    payload['status']='aperture_one_infinite_complement_certified_full_form_open'
    args.output.write_text(json.dumps(payload,indent=2)+'\n')
    report=payload['verified_result']
    lines=['# Aperture-one complement gate','',
        '**Passed:** positivity of the entire Fourier complement beyond mode 48 at a=1.',
        '**Still open:** positivity of the full form at a=1. The Y=0 sufficient Schur bound fails at N=64.',
        '', 'Joint prime norm upper: `'+report['joint_prime_certificate']['joint_prime_norm_upper']+'`.',
        '', '| Fourier cutoff | full complement lower bound |', '|---:|---:|']
    for row in report['complement_table']:
        lines.append(f"| {row['fourier_cutoff']} | {row['outer_tail_lower']} |")
    lines+=['','| sector at N=64 | finite energy | near coupling squared | upper endpoint of near-only Schur surrogate |',
        '|---|---:|---:|---:|']
    for row in report['coupling_obstructions']:
        lines.append(f"| {row['parity']} | {row['finite_energy'][0]} | {row['near_coupling_norm_squared'][0]} | {row['near_only_schur_surrogate'][1]} |")
    lines+=['','These negative surrogates concern a sufficient lower-bound test, not the actual form.',
        'They include only modes 65 through 1024, so tightening the far-tail remainder alone cannot fix that test.',
        '', 'Replay: `python3 scripts/check_suzuki_v2_aperture_one_gate.py`.',
        'Proof: `docs/audits/SUZUKI_V2_APERTURE_ONE_COMPLEMENT.md`.',
        'No zero data or RH assumption enter. External mathematical review remains outstanding.']
    args.output.with_suffix('.md').write_text('\n'.join(lines)+'\n')
    print(args.output,flush=True)


if __name__=='__main__':
    main()
