#!/usr/bin/env python3
"""Replay the a=1 complement certificate without any numerical witness search."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from suzuki_v2_aperture_one_gate import ROOT,source_hashes,verify_payload


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('certificate',nargs='?',type=Path,default=ROOT/'results/suzuki_v2_aperture_one_gate.json')
    args=parser.parse_args()
    payload=json.loads(args.certificate.read_text())
    if payload['source_sha256']!=source_hashes():
        raise ValueError('source hashes changed; regenerate and review')
    result=verify_payload(payload)
    declared=payload['verified_result']
    # Validate every reported numeric enclosure as well as the main bound.
    # Deterministic replay uses the same fixed interval precision and rationals.
    if result!=declared:
        raise ValueError('saved report differs from the reconstructed interval result')
    lower=Fraction(result['certified_tail_at_48_lower'])
    if not lower>0:
        raise ValueError('positive published lower bound required')
    verification={'status':'reproduced','source_sha256':source_hashes(),
        'certified_tail_at_48_lower':result['certified_tail_at_48_lower'],
        'both_coupling_obstructions_reproduced':True,
        'full_aperture_one_positivity_certified':False,
        'checker_calls_eigensolver':False}
    path=args.certificate.with_name(args.certificate.stem+'_verification.json')
    path.write_text(json.dumps(verification,indent=2)+'\n')
    print('VERIFIED a=1 full Fourier complement beyond N=48: gamma >= '+result['certified_tail_at_48_lower'])
    print('VERIFIED both N=64 Y=0 coupling obstructions. Full a=1 positivity remains open.')


if __name__=='__main__':
    main()
