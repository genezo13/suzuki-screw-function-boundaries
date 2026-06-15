#!/usr/bin/env python3
"""Experimental spectral mod-24 operator tests for Draft v0.3.

This is a falsification scaffold, not a proof engine. It tests finite operators

    L_24,N = Delta_N + alpha * W_24

on l^2(Z/NZ), compares calibrated eigenvalues with known zeta-zero ordinates,
and reports whether the mod-24 weighting beats simple controls out of sample.
"""

from __future__ import annotations

import csv
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
CSV_PATH = RESULTS_DIR / "spectral_mod24_results.csv"
SUMMARY_CSV_PATH = RESULTS_DIR / "spectral_mod24_summary.csv"
JSON_PATH = RESULTS_DIR / "spectral_mod24_results.json"
APPENDIX_PATH = RESULTS_DIR / "appendix_d.md"

SEED = 20260613
RESIDUES_24 = {1, 5, 7, 11, 13, 17, 19, 23}
N_VALUES = [96, 192, 384]
ALPHAS = [0.0, 0.25, 1.0, 2.0]
TRAIN_PREFIX = 8
TEST_COUNT = 20

# First 20 positive imaginary parts of nontrivial zeta zeros, used as a fixed
# comparison target. These are ordinates gamma_n, not complex zeros themselves.
ZETA_ZERO_ORDINATES = np.array(
    [
        14.134725141734693,
        21.022039638771555,
        25.01085758014569,
        30.424876125859512,
        32.93506158773919,
        37.58617815882567,
        40.91871901214749,
        43.327073280914996,
        48.00515088116716,
        49.7738324776723,
        52.97032147771446,
        56.44624769706339,
        59.34704400260235,
        60.83177852460981,
        65.11254404808161,
        67.07981052949417,
        69.54640171117398,
        72.0671576744819,
        75.70469069908393,
        77.1448400688748,
    ],
    dtype=float,
)


@dataclass(frozen=True)
class ExperimentResult:
    control: str
    n: int
    alpha: float
    self_adjoint_error: float
    max_imag_error: float
    train_mae: float
    test_mae: float
    test_rmse: float
    affine_slope: float
    affine_intercept: float


def laplacian_cycle(n: int) -> np.ndarray:
    """Positive cycle graph Laplacian on Z/NZ."""
    matrix = np.zeros((n, n), dtype=float)
    for i in range(n):
        matrix[i, i] = 2.0
        matrix[i, (i - 1) % n] = -1.0
        matrix[i, (i + 1) % n] = -1.0
    return matrix


def base_pattern(control: str) -> np.ndarray:
    if control == "mod24":
        return np.array([1.0 if i in RESIDUES_24 else 0.0 for i in range(24)])
    if control == "unweighted":
        return np.zeros(24, dtype=float)
    if control == "mod6":
        # This intentionally collapses to the same admissibility pattern as
        # mod-24 for primes > 3, illustrating the limited information content.
        return np.array([1.0 if i % 6 in {1, 5} else 0.0 for i in range(24)])
    if control == "shuffled_mod24":
        rng = random.Random(SEED)
        pattern = list(base_pattern("mod24"))
        rng.shuffle(pattern)
        return np.array(pattern, dtype=float)
    if control == "random_periodic":
        rng = random.Random(SEED + 24)
        ones = set(rng.sample(range(24), len(RESIDUES_24)))
        return np.array([1.0 if i in ones else 0.0 for i in range(24)])
    raise ValueError(f"unknown control: {control}")


def weights_for(control: str, n: int) -> np.ndarray:
    pattern = base_pattern(control)
    reps = math.ceil(n / len(pattern))
    return np.tile(pattern, reps)[:n]


def operator(control: str, n: int, alpha: float) -> np.ndarray:
    return laplacian_cycle(n) + alpha * np.diag(weights_for(control, n))


def selected_eigenvalues(matrix: np.ndarray, count: int) -> np.ndarray:
    vals = np.linalg.eigvalsh(matrix)
    vals = np.sort(vals)
    # Drop the exact constant-mode zero when it appears.
    vals = vals[vals > 1e-10]
    return vals[:count]


def affine_fit(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    a, b = np.polyfit(x, y, deg=1)
    return float(a), float(b)


def score(control: str, n: int, alpha: float) -> ExperimentResult:
    mat = operator(control, n, alpha)
    self_adjoint_error = float(np.max(np.abs(mat - mat.T)))
    eig_complex = np.linalg.eigvals(mat)
    max_imag_error = float(np.max(np.abs(np.imag(eig_complex))))
    eig = selected_eigenvalues(mat, TEST_COUNT)
    zeros = ZETA_ZERO_ORDINATES[:TEST_COUNT]
    a, b = affine_fit(eig[:TRAIN_PREFIX], zeros[:TRAIN_PREFIX])
    pred = a * eig + b
    train_mae = float(np.mean(np.abs(pred[:TRAIN_PREFIX] - zeros[:TRAIN_PREFIX])))
    test_err = pred[TRAIN_PREFIX:] - zeros[TRAIN_PREFIX:]
    test_mae = float(np.mean(np.abs(test_err)))
    test_rmse = float(np.sqrt(np.mean(test_err * test_err)))
    return ExperimentResult(
        control=control,
        n=n,
        alpha=alpha,
        self_adjoint_error=self_adjoint_error,
        max_imag_error=max_imag_error,
        train_mae=train_mae,
        test_mae=test_mae,
        test_rmse=test_rmse,
        affine_slope=a,
        affine_intercept=b,
    )


def run() -> list[ExperimentResult]:
    controls = ["mod24", "unweighted", "mod6", "shuffled_mod24", "random_periodic"]
    rows: list[ExperimentResult] = []
    for n in N_VALUES:
        for alpha in ALPHAS:
            for control in controls:
                rows.append(score(control, n, alpha))
    return rows


def write_csv(rows: list[ExperimentResult]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    fieldnames = list(ExperimentResult.__dataclass_fields__.keys())
    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def summarize(rows: list[ExperimentResult]) -> list[dict[str, object]]:
    by_pair: dict[tuple[int, float], list[ExperimentResult]] = {}
    for row in rows:
        by_pair.setdefault((row.n, row.alpha), []).append(row)

    summary: list[dict[str, object]] = []
    for (n, alpha), group in sorted(by_pair.items()):
        ordered = sorted(group, key=lambda r: r.test_mae)
        mod24 = next(r for r in group if r.control == "mod24")
        best = ordered[0]
        best_control = next((r for r in ordered if r.control != "mod24"), None)
        summary.append(
            {
                "n": n,
                "alpha": alpha,
                "best_control": best.control,
                "best_test_mae": best.test_mae,
                "mod24_test_mae": mod24.test_mae,
                "best_non_mod24": best_control.control if best_control else "",
                "best_non_mod24_test_mae": best_control.test_mae if best_control else "",
                "mod24_beats_all_controls": mod24.test_mae < (best_control.test_mae if best_control else float("inf")),
            }
        )
    return summary


def write_summary(summary: list[dict[str, object]]) -> None:
    fieldnames = [
        "n",
        "alpha",
        "best_control",
        "best_test_mae",
        "mod24_test_mae",
        "best_non_mod24",
        "best_non_mod24_test_mae",
        "mod24_beats_all_controls",
    ]
    with SUMMARY_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in summary:
            writer.writerow(row)


def write_json(rows: list[ExperimentResult], summary: list[dict[str, object]]) -> None:
    payload = {
        "seed": SEED,
        "n_values": N_VALUES,
        "alphas": ALPHAS,
        "train_prefix": TRAIN_PREFIX,
        "test_count": TEST_COUNT,
        "zeta_zero_ordinates": ZETA_ZERO_ORDINATES.tolist(),
        "results": [row.__dict__ for row in rows],
        "summary": summary,
    }
    JSON_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_appendix(summary: list[dict[str, object]]) -> None:
    lines = [
        "# Appendix D - Spectral Mod-24 Operator Experiment",
        "",
        "Status: generated by `python3 scripts/spectral_mod24_experiment.py`.",
        "",
        "The test operator is `L_24,N = Delta_N + alpha * W_24` on `l^2(Z/NZ)`, "
        "where `N` is a multiple of 24. The comparison to zeta-zero ordinates is a "
        "falsification test only. Real eigenvalues are guaranteed by self-adjointness "
        "and do not imply RH unless the spectrum is proven to equal zeta-zero ordinates.",
        "",
        "The eigenvalue sequence is affinely calibrated on the first eight zeta-zero "
        "ordinates, then scored out of sample on the remaining twelve ordinates.",
        "",
        "| N | alpha | best control | best test MAE | mod24 test MAE | best non-mod24 | mod24 beats controls? |",
        "| ---: | ---: | --- | ---: | ---: | --- | --- |",
    ]
    for row in summary:
        lines.append(
            "| {n} | {alpha} | {best_control} | {best:.4f} | {mod24:.4f} | {non_mod24} | {beats} |".format(
                n=row["n"],
                alpha=row["alpha"],
                best_control=row["best_control"],
                best=float(row["best_test_mae"]),
                mod24=float(row["mod24_test_mae"]),
                non_mod24=row["best_non_mod24"],
                beats="yes" if row["mod24_beats_all_controls"] else "no",
            )
        )
    wins = sum(1 for row in summary if row["mod24_beats_all_controls"])
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            f"`mod24` beats all controls in `{wins}` of `{len(summary)}` tested `(N, alpha)` cells.",
            "If this count is low or unstable, the spectral-mod-24 path should remain experimental "
            "or be demoted. A future version would need a derived operator with a trace formula, "
            "not merely a numerical resemblance after affine fitting.",
        ]
    )
    APPENDIX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    rows = run()
    summary = summarize(rows)
    write_csv(rows)
    write_summary(summary)
    write_json(rows, summary)
    write_appendix(summary)
    wins = sum(1 for row in summary if row["mod24_beats_all_controls"])
    print("SPECTRAL MOD-24 EXPERIMENT")
    print(f"results: {CSV_PATH.relative_to(ROOT)}")
    print(f"summary: {SUMMARY_CSV_PATH.relative_to(ROOT)}")
    print(f"appendix: {APPENDIX_PATH.relative_to(ROOT)}")
    print(f"mod24 wins: {wins}/{len(summary)} cells")


if __name__ == "__main__":
    main()
