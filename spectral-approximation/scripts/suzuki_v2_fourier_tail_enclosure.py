#!/usr/bin/env python3
"""Certified Fourier-tail coercivity bound for Suzuki's periodic form core.

For a function supported in (-a,a) whose periodic Fourier coefficients vanish
for |n|<=N, split Suzuki's logarithmic Fourier multiplier at

    R = pi*(N+1)/(2a).

The missing low-frequency mass is bounded explicitly from the Fourier
transforms of the normalized periodic modes.  Prime translations are bounded
by contraction, and on the tested range 2a<=3 the smooth remainder satisfies
||r'' convolution|| <= 8*sinh(a).  The result is a global lower bound on the
orthogonal Fourier tail, not a lower bound on the whole operator.
"""

from __future__ import annotations

import json
from pathlib import Path

import mpmath as mp

from certificate_intervals import (
    arithmetic_prime_sum, interval_endpoints, decimal_interval, decimal_endpoint,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
A_VALUES = [0.25, 0.5, 1.0, 1.5]
REFERENCE_MODES = 24
INTERVAL_DPS = 80


def prime_sum_interval(a: float):
    return arithmetic_prime_sum(a)


def iv_sinh(value):
    return (mp.iv.exp(value) - mp.iv.exp(-value)) / 2


def tail_lower_interval(a: float, modes: int, prime_sum):
    """Return a certified lower bound for Q on modes |n|>modes."""
    a_iv = mp.iv.mpf(str(a))
    m_iv = mp.iv.mpf(modes + 1)
    x_iv = m_iv / 2

    # For |z|<=R and |n|>N, the squared Fourier-evaluation norm is
    # bounded using sum_{k>=0}(x+k)^-2 <= x^-1+x^-2.
    trigamma_upper = 1 / x_iv + 1 / (x_iv * x_iv)
    scaled_radius = mp.iv.pi * m_iv / 2  # a*R
    scaled_integral = (
        scaled_radius
        - mp.iv.mpf(2) / 3 * mp.iv.log(scaled_radius)
        - mp.iv.mpf(8) / 9
    )
    leakage_upper = (
        4 / (mp.iv.pi**3) * trigamma_upper * scaled_integral
    )

    logarithmic_growth = mp.iv.log(m_iv / (4 * a_iv))
    remainder_upper = 8 * iv_sinh(a_iv)
    lower = (
        logarithmic_growth
        - leakage_upper
        - 2 * prime_sum
        - remainder_upper
    )
    return lower, leakage_upper, remainder_upper


def lower_endpoint(a: float, modes: int, prime_sum) -> mp.mpf:
    lower, _, _ = tail_lower_interval(a, modes, prime_sum)
    return interval_endpoints(lower)[0]


def certified_positive_cutoff(a: float, prime_sum) -> int:
    """Find a certified positive tail cutoff by doubling then bisection."""
    low = 0
    high = max(REFERENCE_MODES, 1)
    while lower_endpoint(a, high, prime_sum) <= 0:
        low = high
        high *= 2
    while high - low > 1:
        middle = (low + high) // 2
        if lower_endpoint(a, middle, prime_sum) > 0:
            high = middle
        else:
            low = middle
    return high


def enclosure(a: float) -> dict:
    prime_sum, prime_powers = prime_sum_interval(a)
    prime_left, prime_right = interval_endpoints(prime_sum)
    reference, leakage, remainder = tail_lower_interval(
        a, REFERENCE_MODES, prime_sum
    )
    ref_left, ref_right = interval_endpoints(reference)
    leakage_left, leakage_right = interval_endpoints(leakage)
    remainder_left, remainder_right = interval_endpoints(remainder)

    cutoff = certified_positive_cutoff(a, prime_sum)
    cutoff_interval, cutoff_leakage, _ = tail_lower_interval(a, cutoff, prime_sum)
    cutoff_left, cutoff_right = interval_endpoints(cutoff_interval)
    previous_left = lower_endpoint(a, cutoff - 1, prime_sum)
    cutoff_leakage_left, cutoff_leakage_right = interval_endpoints(cutoff_leakage)
    return {
        "a": a,
        "prime_power_terms": prime_powers,
        "prime_sum_interval": decimal_interval(prime_sum),
        "smooth_remainder_l1_upper_decimal": decimal_endpoint(remainder, "upper"),
        "reference_modes_each_direction": REFERENCE_MODES,
        "reference_tail_lower_interval": decimal_interval(reference),
        "reference_leakage_upper_decimal": decimal_endpoint(leakage, "upper"),
        "reference_tail_coercive": bool(ref_left > 0),
        "certified_positive_tail_cutoff_found": cutoff,
        "corresponding_finite_dimension": 2 * cutoff + 1,
        "cutoff_tail_lower_interval": decimal_interval(cutoff_interval),
        "previous_cutoff_lower_endpoint_decimal": decimal_endpoint(
            tail_lower_interval(a, cutoff-1, prime_sum)[0], "lower"),
        "cutoff_leakage_upper_decimal": decimal_endpoint(cutoff_leakage, "upper"),
        "cutoff_positive_certified": bool(cutoff_left > 0),
        "full_operator_lower_bound_certified": False,
    }


def write_outputs(payload: dict) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / "suzuki_v2_fourier_tail_enclosure.json"
    md_path = RESULTS_DIR / "suzuki_v2_fourier_tail_enclosure.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        "# Suzuki v2 Certified Fourier-Tail Enclosure",
        "",
        f"Status: **{payload['status'].replace('_', ' ')}**.",
        "",
        "| a | tail lower at N=24 | tail coercive? | certified cutoff N | dimension | cutoff lower |",
        "|---:|---:|:---:|---:|---:|---:|",
    ]
    for row in payload["results"]:
        lines.append(
            f"| {row['a']:.2f} | `{row['reference_tail_lower_interval'][0]}` | "
            f"{'yes' if row['reference_tail_coercive'] else 'no'} | "
            f"{row['certified_positive_tail_cutoff_found']} | "
            f"{row['corresponding_finite_dimension']} | "
            f"`{row['cutoff_tail_lower_interval'][0]}` |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "The bounds are outward-rounded and apply to every vector in the",
            "orthogonal Fourier tail. They certify high-mode coercivity, but",
            "they do not control the low-to-tail block coupling and therefore",
            "do not certify a lower bound for the full operator.",
            "",
            "At the two larger apertures the located usable cutoffs are far beyond",
            "direct matrix assembly. A finite Schur-complement certificate at",
            "the current 24-mode cutoff is impossible because its analytic tail",
            "denominator is negative.",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json_path)
    print(md_path)


def main() -> None:
    mp.mp.dps = INTERVAL_DPS
    mp.iv.dps = INTERVAL_DPS
    rows = [enclosure(a) for a in A_VALUES]
    payload = {
        "status": "tail_coercivity_certified_current_schur_cutoff_infeasible",
        "source": "Suzuki arXiv:2606.09096v2, Eqs. (2.5)-(2.8)",
        "unconditional": True,
        "uses_zeta_zero_data": False,
        "no_rh_proof_claim": True,
        "interval_arithmetic_decimal_digits": INTERVAL_DPS,
        "interval_inputs": "exact integer prime bases; direct interval logarithms",
        "interval_export": "decimal endpoints rounded outwards using exact rational arithmetic",
        "reference_modes_each_direction": REFERENCE_MODES,
        "frequency_split": "R=pi*(N+1)/(2a)",
        "logarithmic_tail_bound": (
            "log((N+1)/(4a))-leakage; leakage uses "
            "sum_(k>=0)(x+k)^-2 <= 1/x+1/x^2"
        ),
        "prime_translation_bound": "2*sum_(p^k<=exp(2a)) log(p)/sqrt(p^k)",
        "smooth_remainder_bound": "||r'' convolution|| <= 8*sinh(a) for 2a<=3",
        "smooth_remainder_sign_lemma": (
            "0<=r1''<2<=2*cosh(t/2), hence r''<0 on 0<t<=3"
        ),
        "results": rows,
        "full_operator_positive_lower_bound_certified": False,
        "interpretation": (
            "The omitted Fourier tail is eventually coercive, but the certified "
            "cutoff is too large at a>=1 for the present finite matrix plus "
            "Schur-complement strategy."
        ),
    }
    write_outputs(payload)


if __name__ == "__main__":
    main()
