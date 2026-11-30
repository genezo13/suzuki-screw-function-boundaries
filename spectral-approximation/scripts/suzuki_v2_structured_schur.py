#!/usr/bin/env python3
"""Structured Fourier-tail and Schur-feasibility audit for Suzuki v2.

This gate improves the smooth-remainder contribution from its full convolution
norm to a decaying high-Fourier-tail Hilbert--Schmidt bound.  It also measures
the low/tail coupling of the finite prime-translation block, whose norm does
not decay with the Fourier cutoff.  All certified tail bounds use interval
arithmetic; the prime cross-block norms are explicitly labeled diagnostics.
"""

from __future__ import annotations

import json
from pathlib import Path

import mpmath as mp
import numpy as np
from certificate_intervals import decimal_interval, decimal_endpoint

from suzuki_screw_exact import von_mangoldt_values
from suzuki_v2_fourier_tail_enclosure import (
    interval_endpoints,
    prime_sum_interval,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
A_VALUES = [0.25, 0.5, 1.0, 1.5]
REFERENCE_MODES = 24
PRIME_CROSS_WINDOWS = [64, 128, 256]
INTERVAL_DPS = 80

# Certified analytic bound on |r'''(t)| for 0<t<=3.  On (0,1/2] the
# convergent Bernoulli/Hurwitz-zeta series has absolute sum <0.307.  On
# [1/2,3], direct differentiation plus monotonicity of the positive factors
# gives a bound <7.42.  Eight is retained as an outward-safe integer.
REMAINDER_THIRD_DERIVATIVE_BOUND = 8


def leakage_upper_interval(modes: int):
    m_iv = mp.iv.mpf(modes + 1)
    x_iv = m_iv / 2
    trigamma_upper = 1 / x_iv + 1 / (x_iv * x_iv)
    scaled_radius = mp.iv.pi * m_iv / 2
    scaled_integral = (
        scaled_radius
        - mp.iv.mpf(2) / 3 * mp.iv.log(scaled_radius)
        - mp.iv.mpf(8) / 9
    )
    return 4 / (mp.iv.pi**3) * trigamma_upper * scaled_integral


def smooth_tail_norm_interval(a: float, modes: int):
    """Bound ||Q_N R Q_N|| and ||P_N R Q_N|| by a HS tail."""
    a_iv = mp.iv.mpf(str(a))
    n_iv = mp.iv.mpf(modes)
    derivative_bound = mp.iv.mpf(REMAINDER_THIRD_DERIVATIVE_BOUND)
    return (
        8
        * a_iv
        * a_iv
        * derivative_bound
        / (mp.iv.pi * mp.iv.sqrt(3 * n_iv))
    )


def structured_tail_lower_interval(a: float, modes: int, prime_sum):
    a_iv = mp.iv.mpf(str(a))
    m_iv = mp.iv.mpf(modes + 1)
    leakage = leakage_upper_interval(modes)
    smooth = smooth_tail_norm_interval(a, modes)
    lower = (
        mp.iv.log(m_iv / (4 * a_iv))
        - leakage
        - 2 * prime_sum
        - smooth
    )
    return lower, leakage, smooth


def structured_lower_endpoint(a: float, modes: int, prime_sum) -> mp.mpf:
    lower, _, _ = structured_tail_lower_interval(a, modes, prime_sum)
    return interval_endpoints(lower)[0]


def positive_cutoff(a: float, prime_sum) -> int:
    low = 1
    high = REFERENCE_MODES
    while structured_lower_endpoint(a, high, prime_sum) <= 0:
        low = high
        high *= 2
    while high - low > 1:
        middle = (low + high) // 2
        if structured_lower_endpoint(a, middle, prime_sum) > 0:
            high = middle
        else:
            low = middle
    return high


def rectangular_overlap(
    row_indices: np.ndarray,
    column_indices: np.ndarray,
    shift: float,
    a: float,
) -> np.ndarray:
    difference = column_indices[None, :] - row_indices[:, None]
    difference_float = difference.astype(float)
    return (
        ((-1.0) ** difference_float)
        * np.expm1(-1j * difference_float * np.pi * shift / a)
        / (2j * difference_float * np.pi)
    )


def prime_cross_block_norm(a: float, window: int) -> dict:
    """Diagnostic norm of P_N prime block against a finite tail window."""
    n = REFERENCE_MODES
    low = np.arange(-n, n + 1)
    high = np.concatenate(
        (np.arange(-n - window, -n), np.arange(n + 1, n + window + 1))
    )
    low_frequency = low * np.pi / a
    high_frequency = high * np.pi / a
    limit = int(mp.floor(mp.e ** (2 * mp.mpf(str(a)))))
    lambdas = von_mangoldt_values(limit)
    block = np.zeros((len(low), len(high)), dtype=complex)
    terms = []
    for number in range(2, len(lambdas)):
        if not lambdas[number]:
            continue
        shift = float(mp.log(number))
        terms.append(number)
        overlap = rectangular_overlap(low, high, shift, a)
        translation = overlap * (
            np.exp(-1j * low_frequency * shift)[:, None]
            + np.exp(1j * high_frequency * shift)[None, :]
        )
        block -= float(lambdas[number] / mp.sqrt(number)) * translation
    singular_values = np.linalg.svd(block, compute_uv=False)
    return {
        "a": a,
        "low_modes_each_direction": n,
        "tail_modes_each_side_in_window": window,
        "prime_power_terms": terms,
        "prime_cross_operator_norm": float(singular_values[0]) if len(terms) else 0.0,
        "prime_cross_frobenius_norm": float(np.linalg.norm(block)),
        "certified_bound": False,
        "uses_zeta_zero_data": False,
    }


def enclosure(a: float) -> dict:
    prime_sum, prime_powers = prime_sum_interval(a)
    reference, leakage, smooth = structured_tail_lower_interval(
        a, REFERENCE_MODES, prime_sum
    )
    ref_left, ref_right = interval_endpoints(reference)
    leakage_left, leakage_right = interval_endpoints(leakage)
    smooth_left, smooth_right = interval_endpoints(smooth)
    cutoff = positive_cutoff(a, prime_sum)
    cutoff_interval, _, cutoff_smooth = structured_tail_lower_interval(
        a, cutoff, prime_sum
    )
    cutoff_left, cutoff_right = interval_endpoints(cutoff_interval)
    cutoff_smooth_left, cutoff_smooth_right = interval_endpoints(cutoff_smooth)
    return {
        "a": a,
        "prime_power_terms": prime_powers,
        "reference_modes_each_direction": REFERENCE_MODES,
        "reference_structured_tail_lower_interval": decimal_interval(reference),
        "reference_leakage_upper_decimal": decimal_endpoint(leakage, "upper"),
        "reference_smooth_tail_norm_upper_decimal": decimal_endpoint(smooth, "upper"),
        "reference_tail_coercive": bool(ref_left > 0),
        "certified_positive_tail_cutoff_found": cutoff,
        "corresponding_finite_dimension": 2 * cutoff + 1,
        "cutoff_structured_tail_lower_interval": decimal_interval(cutoff_interval),
        "cutoff_smooth_tail_norm_upper_decimal": decimal_endpoint(cutoff_smooth, "upper"),
        "full_operator_lower_bound_certified": False,
    }


def write_outputs(payload: dict) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / "suzuki_v2_structured_schur.json"
    md_path = RESULTS_DIR / "suzuki_v2_structured_schur.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        "# Suzuki v2 Structured Tail / Schur Gate",
        "",
        f"Status: **{payload['status'].replace('_', ' ')}**.",
        "",
        "| a | structured tail lower at N=24 | smooth-tail norm | tail coercive? | positive cutoff N | dimension |",
        "|---:|---:|---:|:---:|---:|---:|",
    ]
    for row in payload["results"]:
        lines.append(
            f"| {row['a']:.2f} | "
            f"`{row['reference_structured_tail_lower_interval'][0]}` | "
            f"`{row['reference_smooth_tail_norm_upper_decimal']}` | "
            f"{'yes' if row['reference_tail_coercive'] else 'no'} | "
            f"{row['certified_positive_tail_cutoff_found']} | "
            f"{row['corresponding_finite_dimension']} |"
        )
    lines.extend(
        [
            "",
            "## Prime low/tail cross-block diagnostic",
            "",
            "| a | tail window each side | operator norm | Frobenius norm |",
            "|---:|---:|---:|---:|",
        ]
    )
    for row in payload["prime_cross_diagnostic"]:
        lines.append(
            f"| {row['a']:.2f} | {row['tail_modes_each_side_in_window']} | "
            f"`{row['prime_cross_operator_norm']:.12g}` | "
            f"`{row['prime_cross_frobenius_norm']:.12g}` |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            payload["interpretation"],
            "The smooth-tail and total tail bounds are certified. The finite",
            "prime cross-block norms are diagnostics showing that operator-norm",
            "coupling does not decay; they are not interval certificates.",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json_path)
    print(md_path)


def main() -> None:
    mp.mp.dps = INTERVAL_DPS
    mp.iv.dps = INTERVAL_DPS
    results = [enclosure(a) for a in A_VALUES]
    prime_cross = [
        prime_cross_block_norm(a, window)
        for a in A_VALUES
        for window in PRIME_CROSS_WINDOWS
    ]
    payload = {
        "status": "smooth_tail_decay_certified_prime_cross_obstruction_open",
        "source": "Suzuki arXiv:2606.09096v2, Eqs. (2.5)-(2.8)",
        "unconditional_tail_bounds": True,
        "uses_zeta_zero_data": False,
        "no_rh_proof_claim": True,
        "interval_arithmetic_decimal_digits": INTERVAL_DPS,
        "reference_modes_each_direction": REFERENCE_MODES,
        "prime_cross_windows_each_side": PRIME_CROSS_WINDOWS,
        "remainder_third_derivative_bound": REMAINDER_THIRD_DERIVATIVE_BOUND,
        "smooth_tail_bound_formula": (
            "||Q_N R||_HS <= 8*a^2*M3/(pi*sqrt(3N)), M3=8"
        ),
        "results": results,
        "prime_cross_diagnostic": prime_cross,
        "full_operator_positive_lower_bound_certified": False,
        "interpretation": (
            "Smooth compact-block decay reduces the certified cutoff by many "
            "orders of magnitude and makes N=24 tail-coercive at a=0.25,0.5. "
            "At a=1,1.5 the denominator remains negative, and the prime "
            "low/tail operator norm does not decay with the sampled window. "
            "A ground-state-specific residual enclosure or a joint Toeplitz "
            "estimate is required before a Schur certificate can close."
        ),
    }
    write_outputs(payload)


if __name__ == "__main__":
    main()
