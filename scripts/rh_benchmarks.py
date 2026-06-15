#!/usr/bin/env python3
"""Deterministic v0.2 benchmarks for the corridor framework.

This script replaces the non-reproducible random-prime sweep with saved fixtures
and generated result files. It intentionally reports negative findings plainly:
the benchmark is a falsification scaffold, not a proof engine.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import statistics
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path
from typing import Callable, Iterable

from sympy import nextprime

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "data" / "fixtures" / "semiprimes.csv"
RESULTS_DIR = ROOT / "results"
APPENDIX_PATH = RESULTS_DIR / "appendix_c.md"
JSON_PATH = RESULTS_DIR / "benchmark_results.json"

SEED = 20260612
RATIO_CAP = 3
N_PER_CELL = 40
NULL_REPEATS = 200
DENS = [12, 30, 60]

# These are factor-size bands. The resulting semiprime N is roughly the square
# of the factors, so the label is intentionally explicit in generated outputs.
FACTOR_BANDS = [
    ("factors_1e6_1e7", 10**6, 10**7),
    ("factors_1e9_1e10", 10**9, 10**10),
    ("factors_1e12_1e13", 10**12, 10**13),
]
GAPS = ["balanced", "moderate", "random"]


@dataclass(frozen=True)
class CorridorMetric:
    a: int
    b: int
    c: int
    d: int
    ad: int
    k_sb: float
    p_sb: float
    r_num: int
    r_den: int
    depth: int


@dataclass(frozen=True)
class SemiprimeCase:
    band: str
    gap: str
    index: int
    p: int
    q: int
    n: int


def stable_seed(*parts: object) -> int:
    raw = "|".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")


def is_square(n: int) -> bool:
    if n < 0:
        return False
    r = isqrt(n)
    return r * r == n


def ceil_sqrt(n: int) -> int:
    r = isqrt(n)
    return r if r * r == n else r + 1


def floor_sqrt_fraction(num: int, den: int) -> int:
    """Return floor(sqrt(num / den)) using exact integer arithmetic."""
    guess = isqrt(num // den)
    while (guess + 1) * (guess + 1) * den <= num:
        guess += 1
    while guess * guess * den > num:
        guess -= 1
    return guess


def deterministic_prime(lo: int, hi: int, rng: random.Random) -> int:
    start = rng.randint(lo, hi - 1)
    p = int(nextprime(start))
    if p > hi:
        p = int(nextprime(lo - 1))
    return p


def generate_semiprimes() -> list[SemiprimeCase]:
    cases: list[SemiprimeCase] = []
    for band, lo, hi in FACTOR_BANDS:
        for gap in GAPS:
            rng = random.Random(stable_seed(SEED, band, gap))
            seen: set[tuple[int, int]] = set()
            attempts = 0
            while len([c for c in cases if c.band == band and c.gap == gap]) < N_PER_CELL:
                attempts += 1
                if attempts > N_PER_CELL * 500:
                    raise RuntimeError(f"Could not fill fixture cell {band}/{gap}")
                p = deterministic_prime(lo, hi, rng)
                if gap == "balanced":
                    offset = rng.randint(1, max(2, int(p * 0.019)))
                    q = int(nextprime(p + offset))
                    if q > int(p * 1.02):
                        continue
                elif gap == "moderate":
                    multiplier = 1.02 + (0.18 * rng.random())
                    q = int(nextprime(int(p * multiplier)))
                    ratio = q / p
                    if not (1.02 < ratio <= 1.20):
                        continue
                else:
                    q = deterministic_prime(lo, hi, rng)
                    if q == p:
                        continue
                p2, q2 = sorted((p, q))
                key = (p2, q2)
                if key in seen:
                    continue
                seen.add(key)
                index = len([c for c in cases if c.band == band and c.gap == gap]) + 1
                cases.append(SemiprimeCase(band, gap, index, p2, q2, p2 * q2))
    return cases


def write_fixtures(cases: Iterable[SemiprimeCase]) -> None:
    FIXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with FIXTURE_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["band", "gap", "index", "p", "q", "N", "ratio"])
        writer.writeheader()
        for case in cases:
            writer.writerow(
                {
                    "band": case.band,
                    "gap": case.gap,
                    "index": case.index,
                    "p": case.p,
                    "q": case.q,
                    "N": case.n,
                    "ratio": f"{case.q / case.p:.12f}",
                }
            )


def read_fixtures() -> list[SemiprimeCase]:
    with FIXTURE_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [
            SemiprimeCase(
                band=row["band"],
                gap=row["gap"],
                index=int(row["index"]),
                p=int(row["p"]),
                q=int(row["q"]),
                n=int(row["N"]),
            )
            for row in reader
        ]


def corridors(den_max: int, ratio_cap: int) -> list[tuple[int, int, int, int]]:
    out: list[tuple[int, int, int, int]] = []
    seen: set[tuple[int, int, int, int]] = set()
    for d in range(1, den_max + 1):
        for c in range(1, d * ratio_cap + 1):
            if gcd(c, d) != 1:
                continue
            for b in range(1, den_max + 1):
                num = b * c - 1
                if num < 0 or num % d:
                    continue
                a = num // d
                if a < 1 or gcd(a, b) != 1:
                    continue
                left = Fraction(a, b)
                right = Fraction(c, d)
                if not (Fraction(1, 1) <= left < right <= Fraction(ratio_cap, 1)):
                    continue
                key = (a, b, c, d)
                if key in seen:
                    continue
                seen.add(key)
                out.append(key)
                break
    return out


def eta(r: float) -> float:
    return 0.5 * math.log(r)


def corridor_metric(a: int, b: int, c: int, d: int) -> CorridorMetric:
    r_left = a / b
    r_mid = (a + c) / (b + d)
    r_right = c / d
    e_left = eta(r_left)
    e_mid = eta(r_mid)
    e_right = eta(r_right)
    s_left = (math.cosh(e_mid) - math.cosh(e_left)) / (e_mid - e_left)
    s_right = (math.cosh(e_right) - math.cosh(e_mid)) / (e_right - e_mid)
    k_sb = (2.0 / math.cosh(e_mid)) * ((s_right - s_left) / (e_right - e_left))
    delta = e_right - e_left
    return CorridorMetric(
        a=a,
        b=b,
        c=c,
        d=d,
        ad=a * d,
        k_sb=k_sb,
        p_sb=1.0 / (delta * delta),
        r_num=a + c,
        r_den=b + d,
        depth=b + d,
    )


def corridor_sets() -> dict[int, list[CorridorMetric]]:
    return {den: [corridor_metric(*c) for c in corridors(den, RATIO_CAP)] for den in DENS}


def m_est(n: int, metric: CorridorMetric) -> int:
    rn = metric.r_num
    rd = metric.r_den
    numerator = n * (rn + rd) * (rn + rd)
    denominator = 4 * rn * rd
    midpoint = floor_sqrt_fraction(numerator, denominator)
    return max(midpoint, ceil_sqrt(n))


def fermat_recover(n: int, midpoint: int) -> tuple[int, int] | None:
    d0 = midpoint * midpoint - n
    if d0 < 0:
        return None
    root = isqrt(d0)
    if root * root != d0:
        return None
    return midpoint - root, midpoint + root


def fermat_trials(n: int, cap: int = 200_000) -> int | None:
    midpoint = ceil_sqrt(n)
    for trial in range(1, cap + 1):
        if is_square(midpoint * midpoint - n):
            return trial
        midpoint += 1
    return None


def median_or_none(values: list[int]) -> float | None:
    return float(statistics.median(values)) if values else None


def test_a(cases: list[SemiprimeCase], metrics: list[CorridorMetric]) -> dict[str, object]:
    order = sorted(metrics, key=lambda m: -m.ad)
    solved = 0
    corridor_trials: list[int] = []
    baseline_trials: list[int] = []
    baseline_timeouts = 0
    for case in cases:
        hit = None
        for trial, metric in enumerate(order, 1):
            recovered = fermat_recover(case.n, m_est(case.n, metric))
            if recovered and recovered[0] * recovered[1] == case.n and recovered[0] > 1:
                hit = trial
                break
        if hit is not None:
            solved += 1
            corridor_trials.append(hit)
        baseline = fermat_trials(case.n)
        if baseline is None:
            baseline_timeouts += 1
        else:
            baseline_trials.append(baseline)
    return {
        "solved": solved,
        "total": len(cases),
        "solve_rate": solved / len(cases),
        "corridor_trials_median": median_or_none(corridor_trials),
        "fermat_trials_median": median_or_none(baseline_trials),
        "fermat_timeouts": baseline_timeouts,
    }


OrderKey = Callable[[CorridorMetric], float]


ORDER_KEYS: dict[str, OrderKey] = {
    "depth_asc": lambda m: float(m.depth),
    "depth_desc": lambda m: float(-m.depth),
    "ad_desc_P_SB": lambda m: float(-m.ad),
    "K_SB": lambda m: -abs(m.k_sb - 1.0),
}


def rank_first_target(order: list[int], targets: set[int]) -> int:
    for pos, idx in enumerate(order, 1):
        if idx in targets:
            return pos
    raise AssertionError("target not found")


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    k = (len(ordered) - 1) * pct
    low = math.floor(k)
    high = math.ceil(k)
    if low == high:
        return ordered[int(k)]
    return ordered[low] * (high - k) + ordered[high] * (k - low)


def test_b(
    cases: list[SemiprimeCase],
    metrics: list[CorridorMetric],
    band: str,
    gap: str,
    den: int,
) -> dict[str, object]:
    target_sets: list[set[int]] = []
    deterministic_scores = {name: [] for name in ORDER_KEYS}
    deterministic_orders = {
        name: sorted(range(len(metrics)), key=lambda i, key=key: key(metrics[i]))
        for name, key in ORDER_KEYS.items()
    }
    for case in cases:
        midpoint_true = (case.p + case.q) / 2
        errors = [abs(m_est(case.n, metric) - midpoint_true) for metric in metrics]
        best_error = min(errors)
        targets = {i for i, error in enumerate(errors) if error == best_error}
        target_sets.append(targets)
        for name, order in deterministic_orders.items():
            deterministic_scores[name].append(rank_first_target(order, targets))

    null_means: list[float] = []
    n_corridors = len(metrics)
    for repeat in range(NULL_REPEATS):
        rng = random.Random(stable_seed(SEED, "null", band, gap, den, repeat))
        sampled_positions = []
        for targets in target_sets:
            positions = rng.sample(range(1, n_corridors + 1), len(targets))
            sampled_positions.append(min(positions))
        null_means.append(statistics.mean(sampled_positions))

    result: dict[str, object] = {
        "null_mean": statistics.mean(null_means),
        "null_ci_low": percentile(null_means, 0.025),
        "null_ci_high": percentile(null_means, 0.975),
    }
    for name, values in deterministic_scores.items():
        result[name] = statistics.mean(values)
    return result


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def generate_results(cases: list[SemiprimeCase]) -> dict[str, object]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    csets = corridor_sets()
    summary_rows: list[dict[str, object]] = []
    test_a_rows: list[dict[str, object]] = []
    test_b_rows: list[dict[str, object]] = []

    for den, metrics in csets.items():
        summary_rows.append(
            {
                "den_max": den,
                "corridors": len(metrics),
                "ad_min": min(m.ad for m in metrics),
                "ad_max": max(m.ad for m in metrics),
                "K_SB_min": f"{min(m.k_sb for m in metrics):.12f}",
                "K_SB_max": f"{max(m.k_sb for m in metrics):.12f}",
            }
        )

    for band, _, _ in FACTOR_BANDS:
        for gap in GAPS:
            cell_cases = [case for case in cases if case.band == band and case.gap == gap]
            a = test_a(cell_cases, csets[60])
            test_a_rows.append({"band": band, "gap": gap, "den_max": 60, **a})
            for den in DENS:
                b = test_b(cell_cases, csets[den], band, gap, den)
                test_b_rows.append({"band": band, "gap": gap, "den_max": den, **b})

    write_csv(
        RESULTS_DIR / "corridor_summary.csv",
        summary_rows,
        ["den_max", "corridors", "ad_min", "ad_max", "K_SB_min", "K_SB_max"],
    )
    write_csv(
        RESULTS_DIR / "test_a.csv",
        test_a_rows,
        [
            "band",
            "gap",
            "den_max",
            "solved",
            "total",
            "solve_rate",
            "corridor_trials_median",
            "fermat_trials_median",
            "fermat_timeouts",
        ],
    )
    write_csv(
        RESULTS_DIR / "test_b.csv",
        test_b_rows,
        [
            "band",
            "gap",
            "den_max",
            "null_mean",
            "null_ci_low",
            "null_ci_high",
            "depth_asc",
            "depth_desc",
            "ad_desc_P_SB",
            "K_SB",
        ],
    )

    payload = {
        "seed": SEED,
        "ratio_cap": RATIO_CAP,
        "n_per_cell": N_PER_CELL,
        "null_repeats": NULL_REPEATS,
        "corridor_summary": summary_rows,
        "test_a": test_a_rows,
        "test_b": test_b_rows,
    }
    JSON_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    saved_payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    write_appendix(saved_payload)
    return payload


def fmt_number(value: object) -> str:
    if value is None or value == "":
        return "NA"
    if isinstance(value, float):
        return f"{value:.1f}"
    return str(value)


def write_appendix(payload: dict[str, object]) -> None:
    lines: list[str] = [
        "# Appendix C - Deterministic Computational Results",
        "",
        "Status: generated from saved fixtures and result files by `python3 sweep.py`.",
        "",
        f"Seed: `{payload['seed']}`. Semiprimes per cell: `{payload['n_per_cell']}`. "
        f"Random-null repeats: `{payload['null_repeats']}`. Ratio cap: `{payload['ratio_cap']}`.",
        "",
        "The benchmark cells are factor-size bands, not direct `N` bands. Each semiprime is "
        "formed from deterministic prime factors in the named band; the resulting `N` is "
        "approximately the square of the factor size.",
        "",
        "## Corridor Sets",
        "",
        "| den_max | corridors | ad range | K_SB range |",
        "| --- | ---: | ---: | ---: |",
    ]
    for row in payload["corridor_summary"]:  # type: ignore[index]
        lines.append(
            f"| {row['den_max']} | {row['corridors']} | {row['ad_min']}..{row['ad_max']} | "
            f"{row['K_SB_min']}..{row['K_SB_max']} |"
        )

    lines.extend(
        [
            "",
            "## Test A - Corridor Scan Factorization",
            "",
            "Corridors are ordered by `ad` descending, equivalent to `P_SB` descending.",
            "",
            "| factor band | gap | solved | corridor median trials | Fermat median trials | Fermat timeouts |",
            "| --- | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in payload["test_a"]:  # type: ignore[index]
        solved = f"{row['solved']}/{row['total']}"
        lines.append(
            f"| {row['band']} | {row['gap']} | {solved} | "
            f"{fmt_number(row['corridor_trials_median'])} | "
            f"{fmt_number(row['fermat_trials_median'])} | {row['fermat_timeouts']} |"
        )

    lines.extend(
        [
            "",
            "## Test B - Ordering Value",
            "",
            "Scores are mean rank positions of a best corridor. Lower is better. The null "
            "column is the repeated deterministic random-order mean with a 95% interval.",
            "",
            "| factor band | gap | den | null mean [95%] | ad/P_SB | K_SB | depth asc | depth desc |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in payload["test_b"]:  # type: ignore[index]
        null = f"{row['null_mean']:.1f} [{row['null_ci_low']:.1f}, {row['null_ci_high']:.1f}]"
        lines.append(
            f"| {row['band']} | {row['gap']} | {row['den_max']} | {null} | "
            f"{row['ad_desc_P_SB']:.1f} | {row['K_SB']:.1f} | "
            f"{row['depth_asc']:.1f} | {row['depth_desc']:.1f} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The deterministic pass preserves the v0.1.1 conclusion: the corridor-curvature "
            "layer has no demonstrated factorization value. `P_SB` remains only a monotone "
            "transform of `ad`, and `K_SB` remains a fixed corridor ordering independent of "
            "`N`. Any isolated ordering win against the null is therefore a benchmark signal "
            "to explain, not proof strength.",
            "",
            "The v0.2 contribution is reproducibility: fixed semiprime fixtures, repeated "
            "null comparisons, machine-readable results, and a generated Appendix C.",
        ]
    )
    APPENDIX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def print_summary(payload: dict[str, object]) -> None:
    print("DETERMINISTIC V0.2 CORRIDOR BENCHMARK")
    print(
        "seed={seed}, N_per_cell={n}, null_repeats={r}, ratio_cap={cap}".format(
            seed=payload["seed"],
            n=payload["n_per_cell"],
            r=payload["null_repeats"],
            cap=payload["ratio_cap"],
        )
    )
    print(f"fixtures: {FIXTURE_PATH.relative_to(ROOT)}")
    print(f"results:  {RESULTS_DIR.relative_to(ROOT)}")
    print()
    for row in payload["corridor_summary"]:  # type: ignore[index]
        print(
            "den_max={den_max:<2} corridors={corridors:<4} ad=[{ad_min}..{ad_max}] "
            "K_SB=[{K_SB_min}..{K_SB_max}]".format(**row)
        )
    print()
    print("Test A:")
    for row in payload["test_a"]:  # type: ignore[index]
        print(
            "  {band:>17} | {gap:<8} solved={solved}/{total} "
            "corr_med={corridor_trials_median} fermat_med={fermat_trials_median} "
            "fermat_timeouts={fermat_timeouts}".format(**row)
        )
    print()
    print("Test B outputs written to results/test_b.csv and results/appendix_c.md")


def main() -> None:
    cases = generate_semiprimes()
    write_fixtures(cases)
    cases = read_fixtures()
    payload = generate_results(cases)
    print_summary(payload)


if __name__ == "__main__":
    main()
