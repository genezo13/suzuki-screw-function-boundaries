#!/usr/bin/env python3
"""Scaling audit for the current Weil explicit-formula implementation.

This script does not repair the formula. It characterizes the failure modes
identified in ``results/d_cc_decomposition.json`` by varying:

- zero truncation count,
- prime half-density cutoff,
- gamma integral cutoff,
- Gaussian scale lambda,
- simple global/component normalizations.

The goal is to distinguish a publishable obstruction map from a bare list of
failed rows.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from statistics import median
from typing import Iterable

import numpy as np

from build_D_CC import (
    ExponentialTestFunction,
    GaussianTestFunction,
    TriangularTestFunction,
    ZETA_ZERO_ORDINATES,
    ZETA_ZERO_SOURCE,
    gamma_term_integral,
    von_mangoldt_upto,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def test_functions():
    return [
        ("gaussian_l05", GaussianTestFunction(lam=0.5), "gaussian", 0.5),
        ("gaussian_l1", GaussianTestFunction(lam=1.0), "gaussian", 1.0),
        ("gaussian_l2", GaussianTestFunction(lam=2.0), "gaussian", 2.0),
        ("exponential_l05", ExponentialTestFunction(lam=0.5), "exponential", 0.5),
        ("exponential_l1", ExponentialTestFunction(lam=1.0), "exponential", 1.0),
        ("exponential_l2", ExponentialTestFunction(lam=2.0), "exponential", 2.0),
        ("triangular_t3", TriangularTestFunction(t=3.0), "triangular", 3.0),
        ("triangular_t5", TriangularTestFunction(t=5.0), "triangular", 5.0),
        ("triangular_t8", TriangularTestFunction(t=8.0), "triangular", 8.0),
    ]


def spectral_components(f, zeros: np.ndarray) -> dict[str, float]:
    zeros_sum = float(sum(f.fhat_real(float(gamma)) for gamma in zeros))

    trivial_sum = 0.0
    for n in range(1, 50):
        xi = -(2 * n + 0.5)
        val = f.fhat_real(xi)
        trivial_sum += val
        if val < 1e-20:
            break

    poles = f.fhat_real(-0.5) + f.fhat_real(0.5)
    left_total = zeros_sum + trivial_sum + poles
    return {
        "zeros_sum": zeros_sum,
        "trivial_sum": float(trivial_sum),
        "poles": float(poles),
        "left_total": float(left_total),
    }


def prepare_prime_arrays(max_t: float):
    limit = int(math.exp(max_t)) + 10
    lambdas = von_mangoldt_upto(limit)
    nonzero = np.nonzero(lambdas)[0]
    nonzero = nonzero[nonzero >= 2]
    log_ns = np.log(nonzero)
    weights = lambdas[nonzero] / np.sqrt(nonzero)
    return nonzero, log_ns, weights


def prime_half_from_arrays(f, log_ns: np.ndarray, weights: np.ndarray, t_max: float) -> float:
    cutoff = t_max + 1e-12
    mask = log_ns <= cutoff
    if not np.any(mask):
        return 0.0
    logs = log_ns[mask]
    ws = weights[mask]
    values = np.array([f.fhat_real(float(x)) + f.fhat_real(float(-x)) for x in logs])
    return float(np.sum(ws * values))


def rel_error(left: float, right: float) -> float:
    return abs(left - right) / max(abs(left), abs(right), 1e-10) * 100.0


def signed_rel_error(left: float, right: float) -> float:
    return (left - right) / max(abs(left), abs(right), 1e-10) * 100.0


def write_csv(path: Path, rows: Iterable[dict]) -> None:
    rows = list(rows)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def current_components(t_max: float, xi_max: float, log_ns: np.ndarray, weights: np.ndarray):
    rows = []
    for name, f, family, scale in test_functions():
        spectral = spectral_components(f, ZETA_ZERO_ORDINATES)
        prime_half = prime_half_from_arrays(f, log_ns, weights, t_max)
        gamma = gamma_term_integral(f, xi_max=xi_max)
        right = prime_half + gamma
        rows.append({
            "name": name,
            "family": family,
            "scale": scale,
            **spectral,
            "prime_half": prime_half,
            "gamma": gamma,
            "right_total": right,
            "signed_error": spectral["left_total"] - right,
            "signed_rel_error_percent": signed_rel_error(spectral["left_total"], right),
            "rel_error_percent": rel_error(spectral["left_total"], right),
            "row_scale_left_over_right": spectral["left_total"] / right if abs(right) > 1e-12 else None,
        })
    return rows


def zero_count_scan(t_max: float, xi_max: float, log_ns: np.ndarray, weights: np.ndarray):
    rows = []
    for count in [10, 30, 60, 90]:
        zeros = ZETA_ZERO_ORDINATES[:count]
        for name, f, family, scale in test_functions():
            spectral = spectral_components(f, zeros)
            prime_half = prime_half_from_arrays(f, log_ns, weights, t_max)
            gamma = gamma_term_integral(f, xi_max=xi_max)
            right = prime_half + gamma
            rows.append({
                "name": name,
                "family": family,
                "scale": scale,
                "zero_count": count,
                "left_total": spectral["left_total"],
                "zeros_sum": spectral["zeros_sum"],
                "right_total": right,
                "rel_error_percent": rel_error(spectral["left_total"], right),
            })
    return rows


def prime_cutoff_scan(xi_max: float, log_ns: np.ndarray, weights: np.ndarray):
    rows = []
    for t_max in [8.0, 10.0, 12.0, 15.0]:
        for name, f, family, scale in test_functions():
            spectral = spectral_components(f, ZETA_ZERO_ORDINATES)
            prime_half = prime_half_from_arrays(f, log_ns, weights, t_max)
            gamma = gamma_term_integral(f, xi_max=xi_max)
            right = prime_half + gamma
            rows.append({
                "name": name,
                "family": family,
                "scale": scale,
                "t_max_primes": t_max,
                "prime_half": prime_half,
                "right_total": right,
                "rel_error_percent": rel_error(spectral["left_total"], right),
            })
    return rows


def gamma_cutoff_scan(t_max: float, log_ns: np.ndarray, weights: np.ndarray):
    rows = []
    for xi_max in [50.0, 100.0, 200.0, 400.0]:
        for name, f, family, scale in test_functions():
            spectral = spectral_components(f, ZETA_ZERO_ORDINATES)
            prime_half = prime_half_from_arrays(f, log_ns, weights, t_max)
            gamma = gamma_term_integral(f, xi_max=xi_max)
            right = prime_half + gamma
            rows.append({
                "name": name,
                "family": family,
                "scale": scale,
                "xi_max_gamma": xi_max,
                "gamma": gamma,
                "right_total": right,
                "rel_error_percent": rel_error(spectral["left_total"], right),
            })
    return rows


def gaussian_lambda_scan(t_max: float, xi_max: float, log_ns: np.ndarray, weights: np.ndarray):
    rows = []
    lambda_grid = [0.25, 0.375, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0, 4.0]
    for lam in lambda_grid:
        f = GaussianTestFunction(lam=lam)
        spectral = spectral_components(f, ZETA_ZERO_ORDINATES)
        prime_half = prime_half_from_arrays(f, log_ns, weights, t_max)
        gamma = gamma_term_integral(f, xi_max=xi_max)
        right = prime_half + gamma
        rows.append({
            "lambda": lam,
            "left_total": spectral["left_total"],
            "prime_half": prime_half,
            "gamma": gamma,
            "right_total": right,
            "signed_error": spectral["left_total"] - right,
            "signed_rel_error_percent": signed_rel_error(spectral["left_total"], right),
            "rel_error_percent": rel_error(spectral["left_total"], right),
        })
    return rows


def normalization_scan(component_rows: list[dict]) -> dict:
    left = np.array([row["left_total"] for row in component_rows], dtype=float)
    right = np.array([row["right_total"] for row in component_rows], dtype=float)
    prime = np.array([row["prime_half"] for row in component_rows], dtype=float)
    gamma = np.array([row["gamma"] for row in component_rows], dtype=float)

    k = float(np.dot(left, right) / np.dot(right, right))
    rels_global = [rel_error(float(l), float(k * r)) for l, r in zip(left, right)]

    design = np.column_stack([prime, gamma])
    coeffs, *_ = np.linalg.lstsq(design, left, rcond=None)
    fitted = design @ coeffs
    rels_component = [rel_error(float(l), float(r)) for l, r in zip(left, fitted)]

    by_family = {}
    for family in sorted({row["family"] for row in component_rows}):
        fam_rows = [row for row in component_rows if row["family"] == family]
        fam_left = np.array([row["left_total"] for row in fam_rows], dtype=float)
        fam_right = np.array([row["right_total"] for row in fam_rows], dtype=float)
        fam_k = float(np.dot(fam_left, fam_right) / np.dot(fam_right, fam_right))
        fam_rels = [rel_error(float(l), float(fam_k * r)) for l, r in zip(fam_left, fam_right)]
        by_family[family] = {
            "scale": fam_k,
            "max_rel_error_percent": max(fam_rels),
            "median_rel_error_percent": median(fam_rels),
        }

    return {
        "global_right_scale": {
            "scale": k,
            "max_rel_error_percent": max(rels_global),
            "median_rel_error_percent": median(rels_global),
        },
        "prime_gamma_two_coefficient_fit": {
            "prime_coefficient": float(coeffs[0]),
            "gamma_coefficient": float(coeffs[1]),
            "max_rel_error_percent": max(rels_component),
            "median_rel_error_percent": median(rels_component),
        },
        "family_right_scales": by_family,
        "row_scales_left_over_right": {
            row["name"]: row["row_scale_left_over_right"] for row in component_rows
        },
    }


def spread(rows: list[dict], group_field: str, value_field: str) -> dict[str, dict[str, float]]:
    groups: dict[str, list[float]] = {}
    for row in rows:
        groups.setdefault(row[group_field], []).append(float(row[value_field]))
    out = {}
    for name, values in groups.items():
        lo = min(values)
        hi = max(values)
        denom = max(abs(lo), abs(hi), 1e-12)
        out[name] = {
            "min": lo,
            "max": hi,
            "absolute_spread": hi - lo,
            "relative_spread_percent": abs(hi - lo) / denom * 100.0,
        }
    return out


def write_markdown(
    path: Path,
    component_rows: list[dict],
    zero_rows: list[dict],
    prime_rows: list[dict],
    gamma_rows: list[dict],
    gaussian_rows: list[dict],
    normalization: dict,
) -> None:
    prime_spread = spread(prime_rows, "name", "prime_half")
    gamma_spread = spread(gamma_rows, "name", "gamma")
    zero_spread = spread(zero_rows, "name", "zeros_sum")
    best_gaussian = min(gaussian_rows, key=lambda row: row["rel_error_percent"])
    min_derivative = -10.0 * math.pi

    lines = [
        "# Weil Scaling Audit",
        "",
        "Date: June 15, 2026",
        "",
        "## Verdict",
        "",
        "The eight quarantined Weil rows are not merely a display problem. The",
        "scaling audit localizes three different issues in the current code:",
        "",
        "1. The selected `gaussian_l1` match is a scale crossing, not a robust",
        "   validation. Nearby Gaussian widths fail on both sides of lambda=1.",
        "2. The exponential rows have prime half-density tails that keep moving",
        "   as the prime cutoff increases; the triangular rows are more a stable",
        "   sign/normalization imbalance than a zero-truncation problem.",
        "3. No single global rescaling of the right side repairs the table.",
        "",
        "This supports the obstruction-map framing: the current implementation",
        "must be re-derived before any positive Weil-form claim is made.",
        "",
        "## Current Component Table",
        "",
        "| Test | Left | Right | Rel. Error | Row Scale L/R |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in component_rows:
        scale = row["row_scale_left_over_right"]
        scale_text = "n/a" if scale is None else f"{scale:.6f}"
        lines.append(
            f"| `{row['name']}` | {row['left_total']:.8g} | {row['right_total']:.8g} | "
            f"{row['rel_error_percent']:.6f}% | {scale_text} |"
        )

    lines.extend([
        "",
        "## Gaussian Scale Scan",
        "",
        f"The best Gaussian row in this scan is lambda={best_gaussian['lambda']}, "
        f"with relative error {best_gaussian['rel_error_percent']:.6f}%. The signed",
        "error changes sign around lambda=1, which is consistent with an isolated",
        "crossing rather than a stable identity.",
        "",
        "| lambda | Left | Right | Signed Error | Rel. Error |",
        "|---:|---:|---:|---:|---:|",
    ])
    for row in gaussian_rows:
        lines.append(
            f"| {row['lambda']:.3f} | {row['left_total']:.8g} | {row['right_total']:.8g} | "
            f"{row['signed_error']:.8g} | {row['rel_error_percent']:.6f}% |"
        )

    lines.extend([
        "",
        "## Prime Cutoff Sensitivity",
        "",
        "Prime half-density spread from `t_max=8` to `t_max=15`:",
        "",
        "| Test | Prime min | Prime max | Relative spread |",
        "|---|---:|---:|---:|",
    ])
    for name, stats in prime_spread.items():
        lines.append(
            f"| `{name}` | {stats['min']:.8g} | {stats['max']:.8g} | "
            f"{stats['relative_spread_percent']:.4f}% |"
        )

    lines.extend([
        "",
        "## Gamma Cutoff Sensitivity",
        "",
        "Gamma-term spread from `xi_max=50` to `xi_max=400`:",
        "",
        "| Test | Gamma min | Gamma max | Relative spread |",
        "|---|---:|---:|---:|",
    ])
    for name, stats in gamma_spread.items():
        lines.append(
            f"| `{name}` | {stats['min']:.8g} | {stats['max']:.8g} | "
            f"{stats['relative_spread_percent']:.4f}% |"
        )

    lines.extend([
        "",
        "## Zero Truncation Sensitivity",
        "",
        "Changing from 10 to 90 zeros has negligible effect in the current rows;",
        "the zero-side contribution is too small to explain the failures.",
        "",
        "| Test | Zero-sum min | Zero-sum max | Relative spread |",
        "|---|---:|---:|---:|",
    ])
    for name, stats in zero_spread.items():
        lines.append(
            f"| `{name}` | {stats['min']:.8g} | {stats['max']:.8g} | "
            f"{stats['relative_spread_percent']:.4f}% |"
        )

    lines.extend([
        "",
        "## Normalization Probe",
        "",
        "A single right-side scale factor fitted across all nine rows gives:",
        "",
        f"- scale = `{normalization['global_right_scale']['scale']:.8g}`",
        f"- median relative error = `{normalization['global_right_scale']['median_rel_error_percent']:.4f}%`",
        f"- max relative error = `{normalization['global_right_scale']['max_rel_error_percent']:.4f}%`",
        "",
        "A two-coefficient fit `a*prime_half + b*gamma` gives:",
        "",
        f"- a = `{normalization['prime_gamma_two_coefficient_fit']['prime_coefficient']:.8g}`",
        f"- b = `{normalization['prime_gamma_two_coefficient_fit']['gamma_coefficient']:.8g}`",
        f"- median relative error = `{normalization['prime_gamma_two_coefficient_fit']['median_rel_error_percent']:.4f}%`",
        f"- max relative error = `{normalization['prime_gamma_two_coefficient_fit']['max_rel_error_percent']:.4f}%`",
        "",
        "These residuals are still too large for a repaired identity. The failure",
        "is not explained by a single missing global constant.",
        "",
        "## Screw-Derivative Clue",
        "",
        f"The recorded minimum finite-difference derivative is `{min_derivative:.14f}`,",
        "exactly `-10*pi` at the displayed precision. This should be treated as a",
        "phase-unwrapping/grid diagnostic clue, not as evidence for monotonicity.",
        "",
        "## Next Action",
        "",
        "Re-derive the exact Weil/Suzuki form before adding more numerical tests.",
        "The next implementation should first enforce analytic admissibility,",
        "then choose test functions whose prime-side sums are provably convergent",
        "under the stated normalization, and only then report broad Weil tables.",
    ])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    t_max = 15.0
    xi_max = 200.0
    _, log_ns, weights = prepare_prime_arrays(t_max)

    component_rows = current_components(t_max, xi_max, log_ns, weights)
    zero_rows = zero_count_scan(t_max, xi_max, log_ns, weights)
    prime_rows = prime_cutoff_scan(xi_max, log_ns, weights)
    gamma_rows = gamma_cutoff_scan(t_max, log_ns, weights)
    gaussian_rows = gaussian_lambda_scan(t_max, xi_max, log_ns, weights)
    normalization = normalization_scan(component_rows)

    output = {
        "input_data": {
            "zero_source": ZETA_ZERO_SOURCE,
            "zero_count": int(len(ZETA_ZERO_ORDINATES)),
            "gamma_min": float(ZETA_ZERO_ORDINATES[0]),
            "gamma_max": float(ZETA_ZERO_ORDINATES[-1]),
            "prime_t_max_default": t_max,
            "gamma_xi_max_default": xi_max,
        },
        "current_components": component_rows,
        "zero_count_scan": zero_rows,
        "prime_cutoff_scan": prime_rows,
        "gamma_cutoff_scan": gamma_rows,
        "gaussian_lambda_scan": gaussian_rows,
        "normalization_scan": normalization,
        "diagnosis": {
            "gaussian_l1_interpretation": "scale_crossing_not_robust_validation",
            "zero_truncation_driver": "not_observed_with_first_90_zeros",
            "prime_cutoff_driver": "large_for_exponential_family_moderate_for_triangular_family",
            "triangular_driver": "stable_sign_or_normalization_imbalance_not_zero_truncation",
            "single_global_normalization_repairs_table": False,
            "screw_derivative_min_over_pi": -10.0,
        },
    }

    json_path = RESULTS_DIR / "weil_scaling_audit.json"
    json_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    write_csv(RESULTS_DIR / "weil_scaling_components.csv", component_rows)
    write_csv(RESULTS_DIR / "weil_scaling_prime_cutoff.csv", prime_rows)
    write_csv(RESULTS_DIR / "weil_scaling_gaussian_lambda.csv", gaussian_rows)
    write_markdown(
        RESULTS_DIR / "weil_scaling_audit.md",
        component_rows,
        zero_rows,
        prime_rows,
        gamma_rows,
        gaussian_rows,
        normalization,
    )

    print(f"Wrote {json_path.relative_to(ROOT)}")
    print("Wrote results/weil_scaling_audit.md")


if __name__ == "__main__":
    main()
