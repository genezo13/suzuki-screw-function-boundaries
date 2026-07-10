#!/usr/bin/env python3
"""Finite-interval discretization of Suzuki's projected operator G_a.

The continuous operator is ``G_a=P_a G P_a`` on the zero-mean subspace of
``L^2(-a,a)``, with convolution kernel ``g(x-y)``.  This script checks weighted
self-adjointness, projection, and equivalence with the full Krein kernel on
zero-mean vectors.  Eigenvalues are discretization diagnostics only.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import mpmath as mp
import numpy as np

from suzuki_screw_exact import g_local, required_lambda_limit, von_mangoldt_values


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
MP_DPS = 50
A_VALUES = [0.5, 1.0, 1.5]
POINTS = [101, 201, 401]
SERIES_TERMS = 400
SEED = 20260710


def sci(value: float, digits: int = 12) -> str:
    return f"{value:.{digits}g}"


def operator_diagnostic(a: float, points: int, lambdas: list[mp.mpf], rng) -> dict:
    x = np.linspace(-a, a, points)
    dx = float(x[1] - x[0])
    weights = np.full(points, dx)
    weights[[0, -1]] *= 0.5
    sqrt_weights = np.sqrt(weights)

    g_values = np.array(
        [float(g_local(j * dx, lambdas, terms=SERIES_TERMS)) for j in range(points)]
    )
    indices = np.abs(np.arange(points)[:, None] - np.arange(points)[None, :])
    convolution = g_values[indices]
    weighted = sqrt_weights[:, None] * convolution * sqrt_weights[None, :]

    constant = sqrt_weights.copy()
    projection = np.eye(points) - np.outer(constant, constant) / np.dot(constant, constant)
    projected = projection @ weighted @ projection

    g_x = np.array([float(g_local(abs(value), lambdas, terms=SERIES_TERMS)) for value in x])
    full_krein = convolution - g_x[:, None] - g_x[None, :]
    weighted_krein = sqrt_weights[:, None] * full_krein * sqrt_weights[None, :]

    vector = rng.normal(size=points)
    vector = projection @ vector
    q_convolution = float(vector @ weighted @ vector)
    q_krein = float(vector @ weighted_krein @ vector)
    eigenvalues = np.linalg.eigvalsh(projected)

    return {
        "a": a,
        "points": points,
        "dx": dx,
        "self_adjoint_error": float(np.max(np.abs(projected - projected.T))),
        "projection_error": float(np.linalg.norm(projection @ constant)),
        "krein_form_difference": abs(q_convolution - q_krein),
        "min_discrete_eigenvalue": float(eigenvalues[0]),
        "negative_eigenvalues_below_1e_10": int(np.sum(eigenvalues < -1e-10)),
    }


def write_outputs(payload: dict) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    rows = payload["results"]
    (RESULTS_DIR / "suzuki_operator_2026.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    with (RESULTS_DIR / "suzuki_operator_2026.csv").open(
        "w", newline="", encoding="utf-8"
    ) as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# Suzuki 2026 Projected-Operator Diagnostics",
        "",
        "Status: finite discretization of the exact projected operator `G_a=P_a G P_a`; no RH proof claim.",
        "",
        "| a | points | self-adjoint error | projection error | Krein-form difference | min discrete eigenvalue | negative below -1e-10 |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['a']:.1f} | {row['points']} | `{sci(row['self_adjoint_error'])}` | "
            f"`{sci(row['projection_error'])}` | `{sci(row['krein_form_difference'])}` | "
            f"`{sci(row['min_discrete_eigenvalue'])}` | {row['negative_eigenvalues_below_1e_10']} |"
        )
    lines.extend(
        [
            "",
            "The eigenvalue column is a discretization diagnostic only. Positivity or",
            "negativity must not be inferred without convergence and independent",
            "quadratic-form checks. The exact identity verification is reported in",
            "`results/weil_screw_identity_verification.md`.",
        ]
    )
    (RESULTS_DIR / "suzuki_operator_2026.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    mp.mp.dps = MP_DPS
    lambdas = von_mangoldt_values(required_lambda_limit(2 * max(A_VALUES)))
    rng = np.random.default_rng(SEED)
    rows = [
        operator_diagnostic(a, points, lambdas, rng)
        for a in A_VALUES
        for points in POINTS
    ]
    payload = {
        "status": "exact_projected_operator_discretization",
        "no_rh_proof_claim": True,
        "operator": "G_a=P_a G P_a on zero-mean L^2(-a,a)",
        "seed": SEED,
        "configuration": {
            "mpmath_dps": MP_DPS,
            "local_series_terms": SERIES_TERMS,
            "a_values": A_VALUES,
            "points": POINTS,
        },
        "results": rows,
    }
    write_outputs(payload)
    print(RESULTS_DIR / "suzuki_operator_2026.json")
    print(RESULTS_DIR / "suzuki_operator_2026.md")


if __name__ == "__main__":
    main()

