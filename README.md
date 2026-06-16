# Empirical Boundaries in Suzuki's Screw-Function Framework

This repository contains a reproducibility-gated boundary-mapping manuscript on
explicit-formula normalization, test-function admissibility, and kernel
positivity in Suzuki's screw-function framework for the Riemann zeta-function.

Current manuscript title:

**Empirical Boundaries of Kernel Positivity and Test-Function Admissibility in
Suzuki's Screw-Function Framework**

## Status

This project does **not** claim to prove the Riemann Hypothesis.

The current public claim is deliberately narrow:

- Suzuki's published screw-function reference is real and relevant.
- The pinned zero fixture has been corrected through the genuine 90th positive
  ordinate, `gamma_90 = 219.06759634902137898567725659044`.
- The Weil explicit-formula normalization is verified on the admissible
  Gaussian test class under the stated Fourier convention.
- The prime-side coefficient is pinned as `2.0` at `s = 1.0, 1.5, 2.0`.
- The Odlyzko first-100,000-zero fixture is used only as a source-limited
  truncation and scale audit; it is not a `1e-28` precision certificate.
- The former exponential and triangular Weil rows are classified as
  inadmissible inputs, not as current failures of the repaired formula.
- Kernel positivity is the mapped empirical obstruction: one restricted family
  is nonnegative to floating-point precision, while broader exploration gives
  `162/200` negative random trials and a discretized operator with many
  negative eigenvalues.
- Finite Li-coefficient positivity is retained only as a pipeline sanity check.

## Main Files

- `paper.tex` - LaTeX source for the manuscript.
- `paper.md` - readable Markdown version.
- `references.bib` - BibTeX bibliography with the published Suzuki JLMS
  citation.
- `manuscripts/current/Farinez_Suzuki_kernel_positivity_boundaries_2026-06-15.docx`
  - rendered Word document.
- `manuscripts/current/Farinez_Suzuki_kernel_positivity_boundaries_2026-06-15.pdf`
  - rendered PDF.
- `data/fixtures/zeta_zeros_90.csv` - corrected pinned first-90-zero fixture.
- `data/fixtures/zeta_zeros_90_provenance.md` - fixture provenance and
  correction note.
- `data/fixtures/odlyzko_zeros_100k.txt.gz` - Odlyzko first-100,000-zero
  scale-audit fixture.
- `results/weil_normalization_verification.md` - high-precision
  normalization/admissibility result.
- `results/weil_odlyzko_100k_sweep.md` - source-limited first-100,000-zero
  scale audit.
- `results/positivity_exploration.json` - broader kernel-positivity exploration.
- `results/legacy_invalid_weil_rows.json` - preserved old invalid-input rows.
- `docs/WEIL_TABLE_AUDIT.md` - audit of the repaired Weil calculation.
- `docs/gates/SUZUKI_VALIDATION.md` - Suzuki validation and boundary gate.
- `docs/VERACITY_REVIEW.md` - claim audit and venue guidance.
- `docs/LINKEDIN_POST.md` - share-ready LinkedIn post.

## Reproducibility

Python version recorded during the local run:

```bash
Python 3.13.5
```

Install the recorded Python packages:

```bash
python3 -m pip install -r requirements.txt
```

Regenerate the corrected zero fixture:

```bash
python3 scripts/regenerate_zeta_zeros_fixture.py
```

Run the main Suzuki/Weil diagnostics:

```bash
python3 scripts/suzuki_validation.py
python3 scripts/build_D_CC.py
python3 scripts/weil_normalization_admissibility.py
python3 scripts/weil_odlyzko_100k_sweep.py
```

Run the broader project consistency gate:

```bash
python3 scripts/check_consistency.py
```

## Boundary

The verified explicit formula gives a reproducible numerical target for the
Gate 6.3 zero-coupling program. It does not prove RH. The remaining hard
mathematical work is the symbolic zero-coupling reduction and a genuine
kernel-positivity theorem or a formal obstruction.
