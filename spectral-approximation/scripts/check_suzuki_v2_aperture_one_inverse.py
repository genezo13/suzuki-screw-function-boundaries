#!/usr/bin/env python3
"""Replay the bounded inverse gate; no inverse solve or eigensolver is called."""
import argparse
import json
from pathlib import Path
from suzuki_v2_aperture_one_inverse import ROOT,source_hashes,verify_payload


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('certificate',nargs='?',type=Path,default=ROOT/'results/suzuki_v2_aperture_one_inverse.json')
    args=parser.parse_args()
    payload=json.loads(args.certificate.read_text())
    if payload['source_sha256']!=source_hashes():
        raise ValueError('source hashes changed; regenerate and review')
    results=verify_payload(payload)
    if results!=payload['verified_sectors']:
        raise ValueError('saved interval results not reproduced')
    full_pass=any(all(r['full_form_positivity_certified'] for r in results if r['inverse_support_through']==J) for J in [128,256])
    if full_pass!=payload['full_aperture_one_positivity_certified']:
        raise ValueError('unsupported aperture-level claim')
    report={'status':'reproduced','source_sha256':source_hashes(),
        'verified_grid_cells':len(results),'full_aperture_one_positivity_certified':full_pass,
        'checker_calls_eigensolver':False,'checker_solves_inverse':False}
    args.certificate.with_name(args.certificate.stem+'_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print('All four inverse-support/parity calculations reproduced.',flush=True)
    print('Full a=1 positivity certified: '+str(full_pass),flush=True)


if __name__=='__main__':
    main()
