#!/usr/bin/env python3
"""Replay the full a=1 certificate from exact rational witnesses."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from suzuki_v2_aperture_one_certificate import ROOT,source_hashes,evaluate


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('certificate',nargs='?',type=Path,default=ROOT/'results/suzuki_v2_aperture_one_certificate.json')
    args=parser.parse_args()
    payload=json.loads(args.certificate.read_text())
    if payload['source_sha256']!=source_hashes():raise ValueError('source hashes changed; regenerate and review')
    result=evaluate(payload,propose=False)
    if result!=payload['verified_result']:raise ValueError('saved interval bounds did not replay')
    if Fraction(result['full_aperture_one_lower_bound'])<=0:raise ValueError('positive published bound required')
    report={'status':'reproduced','source_sha256':source_hashes(),
        'full_aperture_one_lower_bound':result['full_aperture_one_lower_bound'],
        'both_parities_verified':True,'all_omitted_modes_included':True,
        'checker_calls_eigensolver':False,'checker_solves_inverse':False,
        'external_mathematical_review_performed':False,'no_rh_proof_claim':True}
    args.certificate.with_name(args.certificate.stem+'_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Both full-form sector certificates reproduced.',flush=True)


if __name__=='__main__':main()
