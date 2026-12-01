"""Certify the third real crossing, given the spectral inputs and two-zero prefix."""
import argparse
import json
import os
from pathlib import Path
import sys

from flint import arb, arb_mat, ctx

HERE = Path(__file__).resolve().parent
BASE = Path(os.environ.get("WEIL_BASE", HERE.parent))
sys.path.insert(0, str(BASE / "scripts"))
from check_weil_ground_gap import projected_derivative_error, trial_slope
from check_weil_ground_transform_zero import (GROUND_LOWER, SECOND_EVEN_LOWER,
                                             SPECTRAL_HASH, TRIAL_UPPER, checked_record)

SAMPLES_HASH = "6bc49883cd728d7c037cf53b3f93474da31e312699d1f4f16762b6027315c91a"
# Integer indices of sixteenth-unit knots. Each coarse cell has 25 fine cells.
BANDS = {"value": (340, 376), "slope": (376, 402)}
LOCAL = "25.01085758"
LOCAL_RADIUS = "0.00000001"
ZERO_INTERVAL = ("25.010857579938", "25.010857580353")
OFFSET = "2.07e-10"


def samples():
    return checked_record("weil_ground_transform_second_witness.json", SAMPLES_HASH)


def propose():
    """Only proposes coefficients. Every coefficient is checked by analytic integrals."""
    import numpy as np
    x, quadrature = np.polynomial.legendre.leggauss(512)
    root = np.sqrt(quadrature)
    nodes = np.asarray(samples()["ordinates"], dtype=float)
    design = root[:, None] * np.cos(x[:, None] * nodes)
    u, s, vt = np.linalg.svd(design, full_matrices=False)
    inverse = vt.T * (s / (s*s + 1e-24))

    def fit(ts, slope):
        phase = x[:, None] * np.asarray(ts)
        target = -x[:, None]*np.sin(phase) if slope else np.cos(phase)
        coeffs = inverse @ (u.T @ (root[:, None] * target))
        return [[format(c, ".8f") for c in row] for row in coeffs.T]

    out = {kind: fit(np.arange(start, stop+1)/16, kind == "slope")
           for kind, (start, stop) in BANDS.items()}
    out["local"] = fit([float(LOCAL)], True)
    return out


def value_error(t, nodes, weights, gram, distance, upper, eta):
    c = arb_mat([[w] for w in weights])
    cross = arb_mat([[(t-g).sinc() + (t+g).sinc() for g in nodes]])
    squared = 1 + (2*t).sinc() + (c.transpose()*gram*c - 2*cross*c)[0, 0]
    if not squared > 0:
        raise ArithmeticError("Unresolved value residual")
    return (distance*squared.sqrt() + (2*upper*sum(w*w for w in weights)).sqrt()
            + distance*(arb(2)/3).sqrt()*eta*sum(abs(w) for w in weights))


def trial_value(coeffs, t):
    return (arb(2).sqrt()*coeffs[0]*t.sinc()
            + sum(c*((t-n*arb.pi()).sinc() + (t+n*arb.pi()).sinc())
                  for n, c in enumerate(coeffs[1:], 1)))


def certify(proposal):
    ctx.prec = 256
    data = samples()
    nodes = [arb(g) for g in data["ordinates"]]
    eta = arb(data["ordinate_absolute_error"])
    sizes = {kind: stop-start+1 for kind, (start, stop) in BANDS.items()}
    sizes["local"] = 1
    if set(proposal) != set(sizes) or any(
            len(proposal[k]) != count or any(len(row) != len(nodes) for row in proposal[k])
            for k, count in sizes.items()):
        raise ValueError("Incomplete witness mesh")
    spec = checked_record("suzuki_v2_spectral_isolation.json", SPECTRAL_HASH)
    base = checked_record("suzuki_v2_aperture_one_certificate.json", spec["base_certificate_sha256"])
    sector = next(s for s in base["sector_witnesses"] if s["parity"] == "even")
    raw = [arb(row[0]) for row in sector["rational_corrected_basis"]]
    norm = sum(c*c for c in raw).sqrt()
    coeffs = [c/norm for c in raw[:25]]
    tail = sum(c*c for c in raw[25:]).sqrt()/norm
    upper, low = arb(TRIAL_UPPER), arb(GROUND_LOWER)
    p = (upper-low)/(arb(SECOND_EVEN_LOWER)-low)
    d = (2*p/(2-p)).sqrt()
    gram = arb_mat([[(a-b).sinc() + (a+b).sinc() for b in nodes] for a in nodes])
    args = (gram, d, upper, eta)
    result = {}
    for kind, (start, stop) in BANDS.items():
        slope = kind == "slope"
        error = projected_derivative_error if slope else value_error
        trial = trial_slope if slope else trial_value
        k = int(slope)
        kernel_norm = (arb(2)/(2*k+1)).sqrt()
        curvature = (arb(2)/(2*k+5)).sqrt()
        errors = [error(arb(start+i)/16, nodes, list(map(arb, row)), *args)
                  for i, row in enumerate(proposal[kind])]
        # Two interpolation errors. D has norm at most d, and the trial prefix at most one.
        extras = tail*kernel_norm + curvature*(d/(8*16**2) + arb(1)/(8*400**2))
        vals = [trial(coeffs, arb(i)/400) for i in range(start*25, stop*25+1)]
        bounds = []
        for i, (left, right) in enumerate(zip(vals, vals[1:])):
            j = i//25
            radius = max(errors[j].upper(), errors[j+1].upper()) + extras
            if slope:
                bounds.append((max(left.upper(), right.upper()) + radius).upper())
            else:
                bounds.append((min(left.lower(), right.lower()) - radius).lower())
        bound = max(bounds) if slope else min(bounds)
        if not (bound < arb("-0.000005") if slope else bound > arb("0.000014")):
            raise ArithmeticError("Insufficient " + kind + " margin")
        result[kind] = {"cells": len(bounds), "bound": str(bound)}

    center, radius = arb(LOCAL), arb(LOCAL_RADIUS)
    err = projected_derivative_error(center, nodes, list(map(arb, proposal["local"][0])), *args)
    margin = (-trial_slope(coeffs, center) - tail*(arb(2)/3).sqrt() - err
              - radius*(arb(2)/5).sqrt())
    if not margin > arb("0.00000839"):
        raise ArithmeticError("Insufficient local slope margin")
    offset = (upper/2).sqrt()/margin
    left, right = nodes[2]-eta-offset, nodes[2]+eta+offset
    if not (center-radius < left and right < center+radius and offset < arb(OFFSET)
            and arb(ZERO_INTERVAL[0]) < left and right < arb(ZERO_INTERVAL[1])):
        raise ArithmeticError("Failed printed enclosure or local containment")
    result["third_zero"] = {"enclosure": ZERO_INTERVAL, "absolute_error_upper": OFFSET,
                            "local_slope_magnitude_lower": str(margin.lower()),
                            "computed_offset_upper": str(offset.upper())}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witness", type=Path, default=HERE / "third-witness.json")
    parser.add_argument("--generate", type=Path, help="write a newly proposed witness to an unused path")
    args = parser.parse_args()
    if args.generate:
        with args.generate.open("x") as out:
            json.dump(propose(), out, separators=(",", ":"))
            out.write("\n")
    else:
        print(json.dumps(certify(json.loads(args.witness.read_text())), indent=2))
