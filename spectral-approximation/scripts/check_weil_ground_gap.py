"""Arb replay of the sign cover between the two enclosed transform zeros."""
import argparse
import json
from pathlib import Path

from flint import arb, arb_mat, ctx

from check_weil_ground_transform_zero import (GROUND_LOWER, SECOND_EVEN_LOWER,
                                             SPECTRAL_HASH, TRIAL_UPPER, checked_record)


def dsinc(x):
    return (x.cos() - x.sinc()) / x


def projected_derivative_error(t, nodes, weights, gram, distance, energy, eta):
    """Bound the derivative of the ground-minus-trial transform at one height."""
    c = arb_mat([[weight] for weight in weights])
    cross = arb_mat([[dsinc(t-g) + dsinc(t+g) for g in nodes]])
    y = 2*t
    norm_sq = arb(1)/3 - y.sinc() - 2*dsinc(y)/y
    residual_sq = norm_sq + (c.transpose()*gram*c - 2*cross*c)[0, 0]
    if not residual_sq > 0:
        raise ArithmeticError("Inconclusive squared norm of the derivative residual")
    sample_error = (2*energy*sum(v*v for v in weights)).sqrt()
    node_error = distance*(arb(2)/3).sqrt()*eta*sum(abs(v) for v in weights)
    return distance*residual_sq.sqrt() + sample_error + node_error


def trial_slope(coeffs, t):
    slope = arb(2).sqrt()*coeffs[0]*dsinc(t)
    for n, c in enumerate(coeffs[1:], 1):
        shift = n*arb.pi()
        slope += c*(dsinc(t-shift) + dsinc(t+shift))
    return slope


def certify(proposal):
    ctx.prec = 256
    cert = checked_record('suzuki_v2_spectral_isolation.json', SPECTRAL_HASH)
    base = checked_record('suzuki_v2_aperture_one_certificate.json', cert['base_certificate_sha256'])
    samples = checked_record('weil_ground_transform_second_witness.json',
                             '6bc49883cd728d7c037cf53b3f93474da31e312699d1f4f16762b6027315c91a')
    nodes = [arb(v) for v in samples['ordinates']]
    eta = arb(samples['ordinate_absolute_error'])
    if (proposal['first_quarter'], proposal['last_quarter'], len(proposal['rows'])) != (56, 85, 30):
        raise ValueError("Expected every quarter step from 14 to 21.25")
    if any(len(row) != len(nodes) for row in proposal['rows']):
        raise ValueError("Each witness must use all 128 frozen nodes")

    energy, low = arb(TRIAL_UPPER), arb(GROUND_LOWER)
    p = (energy-low)/(arb(SECOND_EVEN_LOWER)-low)
    distance = (2*p/(2-p)).sqrt()
    sector = next(s for s in base['sector_witnesses'] if s['parity'] == 'even')
    raw = [arb(row[0]) for row in sector['rational_corrected_basis']]
    norm = sum(v*v for v in raw).sqrt()
    coeffs = [v/norm for v in raw[:25]]
    trunc = (sum(v*v for v in raw[25:])*arb(2)/3).sqrt()/norm

    gram = arb_mat([[(a-b).sinc() + (a+b).sinc() for b in nodes] for a in nodes])
    errors = [projected_derivative_error(arb(56+i)/4, nodes, list(map(arb, row)),
                                         gram, distance, energy, eta)
              for i, row in enumerate(proposal['rows'])]
    # Linear interpolation of a function with bounded second derivative costs M*h^2/8.
    third = (arb(2)/7).sqrt()
    coarse_error = distance*third/(8*16)
    fine_error = third/(8*10000)
    slopes = [trial_slope(coeffs, arb(k)/100) for k in range(1414, 2126)]
    left_upper, drop_upper, bridge_upper, right_lower = [], [], [], []
    for k, (u, v) in enumerate(zip(slopes, slopes[1:]), 1414):
        i = (k-1400)//25
        error = max(errors[i].upper(), errors[i+1].upper()) + coarse_error + fine_error + trunc
        hi = max(u.upper(), v.upper()) + error
        lo = min(u.lower(), v.lower()) - error
        if k < 1550:
            left_upper.append(hi.upper())
        if 1425 <= k < 1450:
            drop_upper.append(hi.upper())
        if 1550 <= k < 1625:
            bridge_upper.append(hi.upper())
        if k >= 1625:
            right_lower.append(lo.lower())
    for passed, label in [(max(left_upper) < arb('-0.00025'), 'left descent'),
                          (max(drop_upper) < arb('-0.002'), 'accumulated negative margin'),
                          (max(bridge_upper) < arb('0.0006'), 'bridge gain'),
                          (min(right_lower) > arb('0.000034'), 'right ascent')]:
        if not passed:
            raise ArithmeticError('Sign cover failed at ' + label)
    return {'left_derivative_upper': str(max(left_upper)), 'drop_derivative_upper': str(max(drop_upper)),
            'bridge_derivative_upper': str(max(bridge_upper)), 'right_derivative_lower': str(min(right_lower)),
            'covered_interval': ['14.14', '21.25'], 'fine_cells': len(slopes)-1}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proposal', type=Path, default=Path(__file__).resolve().parents[1] / 'results/weil_ground_gap_witness.json')
    args = parser.parse_args()
    print(json.dumps(certify(json.loads(args.proposal.read_text())), indent=2))
