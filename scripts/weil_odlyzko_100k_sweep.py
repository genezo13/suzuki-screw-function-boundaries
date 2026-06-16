#!/usr/bin/env python3
"""Run a scale audit of the Weil normalization with Odlyzko's 100k-zero table.

The Odlyzko fixture used here is accurate to about 3e-9, so this script is a
truncation/scaling audit rather than a high-precision residual certificate.
The high-precision certificate remains the mpmath-generated 90-zero fixture.
"""

from __future__ import annotations

import csv
import gzip
import json
import math
from pathlib import Path

import mpmath as mp


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_GZ = ROOT / "data" / "fixtures" / "odlyzko_zeros_100k.txt.gz"
RESULTS_DIR = ROOT / "results"

MP_DPS = 50
WIDTHS = [30.0, 50.0, 75.0, 100.0]
PRIME_LIMIT = 200_000
SOURCE_URL = "https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros1.gz"
SOURCE_ACCURACY = "3e-9"


def load_zeros() -> list[mp.mpf]:
    zeros: list[mp.mpf] = []
    with gzip.open(FIXTURE_GZ, "rt", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if stripped:
                zeros.append(mp.mpf(stripped))
    return zeros


def von_mangoldt_upto(limit: int) -> list[mp.mpf]:
    values = [mp.mpf("0")] * (limit + 1)
    sieve = [True] * (limit + 1)
    sieve[0:2] = [False, False]
    for p in range(2, int(limit**0.5) + 1):
        if sieve[p]:
            for q in range(p * p, limit + 1, p):
                sieve[q] = False
    for p in range(2, limit + 1):
        if sieve[p]:
            log_p = mp.log(p)
            power = p
            while power <= limit:
                values[power] = log_p
                power *= p
    return values


def h_gaussian(r: mp.mpf | mp.mpc, s: mp.mpf) -> mp.mpf | mp.mpc:
    return mp.e ** (-(r * r) / (2 * s * s))


def g_gaussian(u: mp.mpf, s: mp.mpf) -> mp.mpf:
    return (s / mp.sqrt(2 * mp.pi)) * mp.e ** (-(s * s * u * u) / 2)


def archimedean_term(s: mp.mpf) -> mp.mpf:
    def integrand(r: mp.mpf) -> mp.mpf:
        z = mp.mpf("0.25") + mp.mpc(0, r / 2)
        return h_gaussian(r, s) * (mp.re(mp.digamma(z)) - mp.log(mp.pi))

    breakpoints = [mp.mpf("0"), s, 2 * s, 4 * s, 8 * s, 16 * s, mp.inf]
    return (1 / mp.pi) * mp.quad(integrand, breakpoints)


def prime_bare_sum(s: mp.mpf, prime_items: list[tuple[int, mp.mpf, mp.mpf]]) -> mp.mpf:
    total = mp.mpf("0")
    for n, lambda_n, log_n in prime_items:
        total += (lambda_n / mp.sqrt(n)) * g_gaussian(log_n, s)
    return total


def sci(x: mp.mpf | mp.mpc, digits: int = 12) -> str:
    x = mp.re(x)
    if x == 0:
        return "0"
    return mp.nstr(x, digits, min_fixed=-4, max_fixed=6)


def row_for_width(s_float: float, zeros: list[mp.mpf], prime_items: list[tuple[int, mp.mpf, mp.mpf]]) -> dict:
    s = mp.mpf(str(s_float))
    zero_side = 2 * mp.fsum(h_gaussian(gamma, s) for gamma in zeros)
    pole = 2 * h_gaussian(mp.mpc(0, mp.mpf("0.5")), s)
    arch = archimedean_term(s)
    pole_arch = pole + arch
    prime = 2 * prime_bare_sum(s, prime_items)
    right_total = pole_arch - prime
    abs_error = abs(zero_side - right_total)
    balanced_denominator = max(abs(zero_side), abs(pole_arch), abs(prime), mp.mpf("1"))
    balanced_rel_error = abs_error / balanced_denominator
    return {
        "s": float(s),
        "zero_side": sci(zero_side, 18),
        "pole_plus_arch": sci(pole_arch, 18),
        "prime_with_coefficient_2": sci(prime, 18),
        "right_total": sci(right_total, 18),
        "abs_error": sci(abs_error, 12),
        "balanced_rel_error": sci(balanced_rel_error, 12),
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(path: Path, output: dict) -> None:
    rows = output["results"]
    lines = [
        "# Odlyzko 100k-Zero Weil Scale Audit",
        "",
        "Date: June 15, 2026",
        "",
        "## Verdict",
        "",
        "This is a scale and truncation audit, not a high-precision residual",
        "certificate. Odlyzko's first-100,000-zero table is advertised as",
        "accurate to about `3e-9`, so it is unsuitable for a `1e-28` residual",
        "claim. The high-precision normalization certificate remains the",
        "`mpmath`-generated 90-zero Gaussian run.",
        "",
        "## Source",
        "",
        f"- URL: `{SOURCE_URL}`",
        f"- advertised accuracy: `{SOURCE_ACCURACY}`",
        f"- zero count: `{output['input_data']['zero_count']}`",
        f"- gamma_100000: `{output['input_data']['gamma_last']}`",
        "",
        "## Results",
        "",
        "| s | zero side | pole + arch | prime term | balanced rel. residual |",
        "|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['s']:.0f} | `{row['zero_side']}` | `{row['pole_plus_arch']}` | "
            f"`{row['prime_with_coefficient_2']}` | `{row['balanced_rel_error']}` |"
        )
    lines.extend([
        "",
        "Interpretation: the larger zero table removes the 90-zero truncation",
        "bottleneck for wide Gaussians, but the public table's `3e-9` ordinate",
        "accuracy prevents using it as evidence for `1e-28` residuals.",
    ])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    if not FIXTURE_GZ.exists():
        raise SystemExit(f"missing fixture: {FIXTURE_GZ}")
    mp.mp.dps = MP_DPS
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    zeros = load_zeros()
    lambdas = von_mangoldt_upto(PRIME_LIMIT)
    prime_items = [
        (n, lambdas[n], mp.log(n))
        for n in range(2, PRIME_LIMIT + 1)
        if lambdas[n] != 0
    ]
    rows = [row_for_width(width, zeros, prime_items) for width in WIDTHS]
    output = {
        "status": "scale_audit_not_high_precision_certificate",
        "no_rh_proof_claim": True,
        "input_data": {
            "source_url": SOURCE_URL,
            "source_advertised_accuracy": SOURCE_ACCURACY,
            "fixture": str(FIXTURE_GZ.relative_to(ROOT)),
            "zero_count": len(zeros),
            "gamma_1": sci(zeros[0], 18),
            "gamma_last": sci(zeros[-1], 18),
            "mpmath_dps": MP_DPS,
            "prime_power_cutoff": PRIME_LIMIT,
        },
        "results": rows,
        "interpretation": (
            "Odlyzko 100k removes the 90-zero truncation bottleneck for wide "
            "Gaussians but cannot certify 1e-28 residuals because the source "
            "ordinates are only advertised to about 3e-9."
        ),
    }
    (RESULTS_DIR / "weil_odlyzko_100k_sweep.json").write_text(
        json.dumps(output, indent=2),
        encoding="utf-8",
    )
    write_csv(RESULTS_DIR / "weil_odlyzko_100k_sweep.csv", rows)
    write_markdown(RESULTS_DIR / "weil_odlyzko_100k_sweep.md", output)
    print(RESULTS_DIR / "weil_odlyzko_100k_sweep.json")
    print(RESULTS_DIR / "weil_odlyzko_100k_sweep.md")


if __name__ == "__main__":
    main()
