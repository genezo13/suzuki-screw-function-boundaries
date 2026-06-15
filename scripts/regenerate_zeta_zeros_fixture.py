#!/usr/bin/env python3
"""Regenerate the first 90 positive zeta-zero ordinates fixture.

The project previously carried a corrupted tail in ``zeta_zeros_90.csv``. This
script rebuilds the fixture from ``mpmath.zetazero`` at high precision and
records provenance in a sidecar note. The values can be cross-checked against
Andrew Odlyzko's first-100-zero table.
"""

from __future__ import annotations

from pathlib import Path

import mpmath as mp


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "data" / "fixtures" / "zeta_zeros_90.csv"
PROVENANCE = ROOT / "data" / "fixtures" / "zeta_zeros_90_provenance.md"


def main() -> None:
    mp.mp.dps = 80
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)

    lines = ["index,gamma"]
    for index in range(1, 91):
        ordinate = mp.im(mp.zetazero(index))
        lines.append(f"{index},{mp.nstr(ordinate, 32)}")
    FIXTURE.write_text("\n".join(lines) + "\n", encoding="utf-8")

    first = mp.im(mp.zetazero(1))
    last = mp.im(mp.zetazero(90))
    PROVENANCE.write_text(
        "\n".join([
            "# Zeta Zero Fixture Provenance",
            "",
            "Fixture: `data/fixtures/zeta_zeros_90.csv`",
            "",
            "Regenerated on June 15, 2026 with `mpmath.zetazero(n)` at 80 decimal digits.",
            "The values are the first 90 positive ordinates of non-trivial zeros of",
            "the Riemann zeta function.",
            "",
            "Cross-check source: Andrew Odlyzko, Tables of zeros of the Riemann zeta",
            "function, first 100 zeros table:",
            "https://www-users.cse.umn.edu/~odlyzko/zeta_tables/index.html",
            "",
            f"`gamma_1 = {mp.nstr(first, 32)}`",
            f"`gamma_90 = {mp.nstr(last, 32)}`",
            "",
            "Correction note: the previous fixture ended at `213.80520946815828`,",
            "which is not the 90th positive ordinate. The corrected 90th ordinate is",
            f"`{mp.nstr(last, 32)}`.",
        ]) + "\n",
        encoding="utf-8",
    )
    print(FIXTURE.relative_to(ROOT))
    print(PROVENANCE.relative_to(ROOT))


if __name__ == "__main__":
    main()
