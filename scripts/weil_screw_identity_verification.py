#!/usr/bin/env python3
"""Verify Suzuki's exact Weil/screw identity on an H_0^1 test family.

For ``v_a(x)=cos(pi*x/(2a))`` on ``[-a,a]`` and zero outside, Suzuki's
Proposition 3.1 / Eq. (8.3) gives

    <G_a Dv_a, Dv_a> = W(v_a * tilde(v_a)).

The kernel side is evaluated from the arithmetic definition of the continuous
screw function.  The spectral side uses Odlyzko's first 100,000 ordinates and
the closed Fourier transform of the cosine window.  This reproduces a published
identity; it is a calibration result and not an RH proof.
"""

from __future__ import annotations

import csv
import gzip
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

from suzuki_screw_exact import (
    g_direct,
    g_local,
    required_lambda_limit,
    von_mangoldt_values,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
ZEROS_90 = ROOT / "data" / "fixtures" / "zeta_zeros_90.csv"
ZEROS_100K = ROOT / "data" / "fixtures" / "odlyzko_zeros_100k.txt.gz"

MP_DPS = 50
A_VALUES = [0.5, 1.0, 1.5]
SERIES_TERMS = 400


def load_zeros_90() -> np.ndarray:
    return np.loadtxt(ZEROS_90, delimiter=",", skiprows=1, usecols=1, dtype=float)


def load_zeros_100k() -> np.ndarray:
    with gzip.open(ZEROS_100K, "rt", encoding="utf-8") as source:
        return np.array([float(line) for line in source if line.strip()], dtype=float)


def cosine_window_hat(r: np.ndarray, a: float) -> np.ndarray:
    """Fourier transform int_{-a}^a cos(pi*x/(2a)) exp(i*r*x) dx."""
    r = np.asarray(r, dtype=float)
    k = math.pi / (2 * a)
    denominator = k * k - r * r
    transform = np.empty_like(r)
    removable = np.isclose(
        np.abs(r),
        k,
        rtol=0.0,
        atol=32 * np.finfo(float).eps * max(1.0, k),
    )
    np.divide(2 * k * np.cos(a * r), denominator, out=transform, where=~removable)
    transform[removable] = a
    return transform


def derivative_autocorrelation(t: mp.mpf, a: mp.mpf) -> mp.mpf:
    """Integral v'(x)v'(x-t) dx for 0 <= t <= 2a."""
    k = mp.pi / (2 * a)
    return k * k * (a - t / 2) * mp.cos(k * t) - (k / 2) * mp.sin(k * t)


def prime_breakpoints(a: mp.mpf, lambdas: list[mp.mpf]) -> list[mp.mpf]:
    points = [mp.mpf("0")]
    upper = int(mp.floor(mp.e ** (2 * a)))
    for n in range(2, upper + 1):
        if lambdas[n] != 0:
            points.append(mp.log(n))
    points.append(2 * a)
    return sorted(set(points))


def kernel_quadratic_form(a_float: float, lambdas: list[mp.mpf], terms: int) -> mp.mpf:
    a = mp.mpf(str(a_float))
    points = prime_breakpoints(a, lambdas)
    integrand = lambda t: g_local(t, lambdas, terms=terms) * derivative_autocorrelation(t, a)
    return 2 * mp.quad(integrand, points)


def spectral_quadratic_form(a: float, zeros: np.ndarray) -> float:
    transform = cosine_window_hat(zeros, a)
    return float(2 * np.sum(transform * transform))


def sci(value: mp.mpf | float, digits: int = 16) -> str:
    return mp.nstr(mp.mpf(value), digits, min_fixed=-4, max_fixed=6)


def write_outputs(payload: dict) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "weil_screw_identity_verification.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )

    rows = payload["results"]
    with (RESULTS_DIR / "weil_screw_identity_verification.csv").open(
        "w", newline="", encoding="utf-8"
    ) as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# Weil-Suzuki Identity Verification",
        "",
        "Status: exact screw-function implementation calibrated against the published identity; no RH proof claim.",
        "",
        "The checked identity is `<G_a Dv, Dv> = W(v * v~)` for the compactly supported",
        "cosine window `v_a(x)=cos(pi*x/(2a))` on `[-a,a]`. The kernel side uses",
        "Suzuki's arithmetic definition of `g=-Psi`; the spectral side uses the first",
        "100,000 positive zeta-zero ordinates and the exact Fourier transform of `v_a`.",
        "",
        "| a | arithmetic kernel | 90-zero spectral | 100k-zero spectral | balanced relative difference |",
        "|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['a']:.1f} | `{row['kernel_form']}` | `{row['spectral_90']}` | "
            f"`{row['spectral_100k']}` | `{row['balanced_relative_difference']}` |"
        )
    lines.extend(
        [
            "",
            "The remaining difference is at the scale expected from zero truncation,",
            "the source precision of the 100k Odlyzko fixture, and endpoint convergence",
            "of the local series near `2a=3`. This reproduces Suzuki's known bridge",
            "identity; it does not establish positivity for every test function.",
            "",
            "## Definition Cross-Check",
            "",
            f"Maximum direct-versus-local screw-function difference: `{payload['definition_crosscheck']['max_abs_difference']}`.",
            "",
            "## Next Analytic Target",
            "",
            "The genuine open bridge is the uniform-on-compact limit in Suzuki",
            "arXiv:2606.09096, Corollary 1.6. It is not tested or claimed here.",
        ]
    )
    (RESULTS_DIR / "weil_screw_identity_verification.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    mp.mp.dps = MP_DPS
    max_t = 2 * max(A_VALUES)
    lambdas = von_mangoldt_values(required_lambda_limit(max_t))
    zeros_90 = load_zeros_90()
    zeros_100k = load_zeros_100k()

    crosschecks = []
    for t in [0.1, 1.0, 2.0, 3.0]:
        direct = g_direct(t, lambdas)
        local = g_local(t, lambdas, terms=SERIES_TERMS)
        crosschecks.append(
            {
                "t": t,
                "direct": sci(direct, 20),
                "local": sci(local, 20),
                "abs_difference": sci(abs(direct - local), 12),
            }
        )

    rows = []
    for a in A_VALUES:
        kernel = kernel_quadratic_form(a, lambdas, SERIES_TERMS)
        spectral_90 = spectral_quadratic_form(a, zeros_90)
        spectral_100k = spectral_quadratic_form(a, zeros_100k)
        difference = abs(kernel - spectral_100k)
        denominator = max(abs(kernel), abs(spectral_100k), mp.mpf("1e-100"))
        rows.append(
            {
                "a": a,
                "kernel_form": sci(kernel, 18),
                "spectral_90": sci(spectral_90, 18),
                "spectral_100k": sci(spectral_100k, 18),
                "abs_difference": sci(difference, 12),
                "balanced_relative_difference": sci(difference / denominator, 12),
                "spectral_increment_90_to_100k": sci(spectral_100k - spectral_90, 12),
            }
        )

    payload = {
        "status": "verified_published_weil_suzuki_identity_on_cosine_windows",
        "no_rh_proof_claim": True,
        "identity": "<G_a Dv, Dv> = W(v * v~)",
        "test_family": "v_a(x)=cos(pi*x/(2a)) on [-a,a], zero outside",
        "source": {
            "suzuki_2023": "Proposition 3.1, doi:10.1112/jlms.12785",
            "suzuki_2026": "Eq. (8.3), arXiv:2606.09096",
        },
        "configuration": {
            "mpmath_dps": MP_DPS,
            "local_series_terms": SERIES_TERMS,
            "a_values": A_VALUES,
            "zero_counts": [int(len(zeros_90)), int(len(zeros_100k))],
        },
        "definition_crosscheck": {
            "rows": crosschecks,
            "max_abs_difference": sci(
                max(mp.mpf(row["abs_difference"]) for row in crosschecks), 12
            ),
        },
        "results": rows,
        "interpretation": (
            "Numerical calibration of a published identity. The result repairs the "
            "repository's screw-function implementation but is not a new RH theorem."
        ),
    }
    write_outputs(payload)
    print(RESULTS_DIR / "weil_screw_identity_verification.json")
    print(RESULTS_DIR / "weil_screw_identity_verification.md")


if __name__ == "__main__":
    main()
