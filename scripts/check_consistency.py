#!/usr/bin/env python3
"""Project consistency checks for the v0.3 rigor pass."""

from __future__ import annotations

import csv
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_PATH = ROOT / "scripts" / "rh_benchmarks.py"
RESULTS_JSON = ROOT / "results" / "benchmark_results.json"
SPECTRAL_JSON = ROOT / "results" / "spectral_mod24_results.json"
APPENDIX = ROOT / "results" / "appendix_c.md"
APPENDIX_D = ROOT / "results" / "appendix_d.md"
HALF_DENSITY_JSON = ROOT / "results" / "half_density_probe.json"
HALF_DENSITY_NOTE = ROOT / "results" / "half_density_probe.md"
WEIL_SCALING_JSON = ROOT / "results" / "weil_scaling_audit.json"
WEIL_SCALING_NOTE = ROOT / "results" / "weil_scaling_audit.md"
WEIL_NORMALIZATION_JSON = ROOT / "results" / "weil_normalization_verification.json"
WEIL_NORMALIZATION_NOTE = ROOT / "results" / "weil_normalization_verification.md"
LEGACY_INVALID_WEIL = ROOT / "results" / "legacy_invalid_weil_rows.json"
FIXTURES = ROOT / "data" / "fixtures" / "semiprimes.csv"
ZETA_FIXTURE = ROOT / "data" / "fixtures" / "zeta_zeros_90.csv"
ZETA_PROVENANCE = ROOT / "data" / "fixtures" / "zeta_zeros_90_provenance.md"
README = ROOT / "README.md"
AUDIT = ROOT / "docs" / "audits" / "spectral_claims_audit.md"
GATE_6_3_ATTEMPT = ROOT / "docs" / "gates" / "GATE_6_3_ZERO_COUPLING_ATTEMPT.md"
GATE_6_3_HALF = ROOT / "docs" / "gates" / "GATE_6_3_HALF_DENSITY_CANDIDATE.md"


def load_benchmarks():
    spec = importlib.util.spec_from_file_location("rh_benchmarks", BENCHMARK_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load benchmark module")
    module = importlib.util.module_from_spec(spec)
    sys.modules["rh_benchmarks"] = module
    spec.loader.exec_module(module)
    return module


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    print(f"OK: {message}")


def run_sweep_capture() -> str:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "sweep.py")],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    )
    return proc.stdout


def main() -> None:
    bench = load_benchmarks()

    metrics = bench.corridor_sets()[60]
    by_p = sorted(range(len(metrics)), key=lambda i: -metrics[i].p_sb)
    p_ranked_ad = [metrics[i].ad for i in by_p]
    ad_desc = sorted((metric.ad for metric in metrics), reverse=True)
    check(p_ranked_ad == ad_desc, "P_SB ranking equals ad ranking at den_max=60, up to equal-ad ties")

    sample = metrics[10]
    k_before = sample.k_sb
    recomputed = bench.corridor_metric(sample.a, sample.b, sample.c, sample.d).k_sb
    check(abs(k_before - recomputed) < 1e-15, "K_SB recomputes as corridor-intrinsic")

    recovered = bench.fermat_recover(8051, 90)
    check(recovered == (83, 97), "Fermat recovery uses exact isqrt on N=8051")

    source = BENCHMARK_PATH.read_text(encoding="utf-8")
    check("isqrt" in source and "math.sqrt(" not in source, "factor recovery path avoids floating square roots")

    first = run_sweep_capture()
    second = run_sweep_capture()
    check(first == second, "sweep.py output is byte-identical across two runs")

    check(FIXTURES.exists(), "semiprime fixture CSV exists")
    with FIXTURES.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == bench.N_PER_CELL * len(bench.FACTOR_BANDS) * len(bench.GAPS), "fixture row count is complete")

    check(RESULTS_JSON.exists(), "benchmark JSON exists")
    data = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    check(data["seed"] == bench.SEED, "benchmark JSON records the deterministic seed")
    check(APPENDIX.exists() and "generated from saved fixtures" in APPENDIX.read_text(encoding="utf-8"), "Appendix C is generated from saved results")

    check(SPECTRAL_JSON.exists(), "spectral mod-24 JSON exists")
    spectral = json.loads(SPECTRAL_JSON.read_text(encoding="utf-8"))
    check(spectral["seed"] == 20260613, "spectral JSON records the deterministic seed")
    expected_rows = len(spectral["n_values"]) * len(spectral["alphas"]) * 5
    check(len(spectral["results"]) == expected_rows, "spectral result grid is complete")
    check(
        all(abs(row["self_adjoint_error"]) < 1e-12 for row in spectral["results"]),
        "L_24,N and controls are numerically self-adjoint",
    )
    check(
        all(abs(row["max_imag_error"]) < 1e-8 for row in spectral["results"]),
        "all tested spectra are real within numerical tolerance",
    )
    summary_rows = len(spectral["n_values"]) * len(spectral["alphas"])
    check(len(spectral["summary"]) == summary_rows, "spectral summary covers every N/alpha cell")
    check(
        all("mod24_beats_all_controls" in row for row in spectral["summary"]),
        "spectral summary reports out-of-sample control comparison",
    )
    appendix_d = APPENDIX_D.read_text(encoding="utf-8") if APPENDIX_D.exists() else ""
    check("falsification test only" in appendix_d, "Appendix D states falsification-only boundary")

    readme = README.read_text(encoding="utf-8")
    check("does **not** claim to prove" in readme, "README contains non-proof boundary")

    check(ZETA_FIXTURE.exists(), "corrected zeta-zero fixture exists")
    with ZETA_FIXTURE.open(newline="", encoding="utf-8") as f:
        zeta_rows = list(csv.DictReader(f))
    check(len(zeta_rows) == 90, "corrected zeta-zero fixture has 90 rows")
    check(
        zeta_rows[-1]["gamma"].startswith("219.06759634902137898567725659044"),
        "corrected zeta-zero fixture records true gamma_90",
    )
    check(
        ZETA_PROVENANCE.exists() and "213.80520946815828" in ZETA_PROVENANCE.read_text(encoding="utf-8"),
        "zeta-zero provenance records corrected bad endpoint",
    )

    check(WEIL_NORMALIZATION_JSON.exists(), "Weil normalization verification JSON exists")
    normalization = json.loads(WEIL_NORMALIZATION_JSON.read_text(encoding="utf-8"))
    check(
        normalization["status"] == "verified_normalization_on_admissible_gaussian_class",
        "Weil normalization JSON records verified status",
    )
    check(
        normalization["input_data"]["gamma_90"].startswith("219.06759634902137898567725659044"),
        "Weil normalization JSON uses corrected gamma_90",
    )
    by_width = {row["s"]: row for row in normalization["results"]}
    check(float(by_width[2.0]["balanced_rel_error"]) < 1e-30, "Weil normalization verifies s=2 to high precision")
    check(float(by_width[30.0]["balanced_rel_error"]) < 1e-12, "Weil normalization keeps s=30 within truncation tolerance")
    for width in [1.0, 1.5, 2.0]:
        check(by_width[width]["coefficient_pin"].startswith("2.0"), f"Weil prime coefficient pinned at 2 for s={width}")
    note = WEIL_NORMALIZATION_NOTE.read_text(encoding="utf-8") if WEIL_NORMALIZATION_NOTE.exists() else ""
    check("Two-sided exponential" in note and "Inadmissible" in note, "Weil normalization note records inadmissible families")
    check(LEGACY_INVALID_WEIL.exists(), "legacy invalid Weil rows are preserved")

    check(WEIL_SCALING_JSON.exists(), "legacy Weil scaling audit JSON exists")
    scaling = json.loads(WEIL_SCALING_JSON.read_text(encoding="utf-8"))
    check(
        scaling["diagnosis"]["gaussian_l1_interpretation"] == "scale_crossing_not_robust_validation",
        "legacy Weil scaling audit demotes gaussian_l1 to scale crossing",
    )
    check(
        WEIL_SCALING_NOTE.exists() and "superseded" in WEIL_SCALING_NOTE.read_text(encoding="utf-8"),
        "legacy Weil scaling note is marked superseded",
    )

    audit = AUDIT.read_text(encoding="utf-8")
    for label in ["Retrieved", "Inferred", "Conjectural", "Unsupported", "Rejected"]:
        check(label in audit, f"audit includes {label} label")
    check("Finite spectral mod-24 operator" in audit, "audit includes L_24,N experimental route")
    check("correspond to zeta-zero ordinates" in audit, "audit rejects unsupported zero-correspondence claim")

    gate_attempt = GATE_6_3_ATTEMPT.read_text(encoding="utf-8")
    check("gate remains closed" in gate_attempt, "Gate 6.3 attempt records closed status")
    check("n^(-1/2)" in gate_attempt, "Gate 6.3 attempt records missing half-density normalization")
    check("archimedean/gamma" in gate_attempt, "Gate 6.3 attempt records missing archimedean terms")

    check(HALF_DENSITY_JSON.exists(), "half-density probe JSON exists")
    half_density = json.loads(HALF_DENSITY_JSON.read_text(encoding="utf-8"))
    check("X_f^(1/2)" in half_density["candidate"], "half-density JSON records corrected density")
    check(len(half_density["results"]) == len(half_density["t_values"]), "half-density result grid is complete")
    last = half_density["results"][-1]
    check(last["raw_over_exp_t"] > 0.99, "raw triangular sum has exp(t) scale at last probe point")
    check(last["half_over_exp_half_t"] > 3.8, "half-density triangular sum has exp(t/2) scale at last probe point")
    for required in ["pole terms", "archimedean/gamma terms", "Hermitian kernel identity"]:
        check(required in half_density["missing_for_weil_identity"], f"half-density JSON records missing {required}")
    half_note = HALF_DENSITY_NOTE.read_text(encoding="utf-8")
    check("does not reproduce the Weil form" in half_note, "half-density note preserves non-proof boundary")
    half_gate = GATE_6_3_HALF.read_text(encoding="utf-8")
    half_gate_flat = " ".join(half_gate.split())
    check("accepted as the new zero-coupling base candidate" in half_gate, "half-density gate records candidate status")
    check("Gate 6.3 remains closed" in half_gate_flat, "half-density gate keeps Gate 6.3 closed")

    print("All consistency checks passed.")


if __name__ == "__main__":
    main()
