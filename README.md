# Numerical Experiments on Suzuki Screw-Function RH Criteria

This repository contains a reproducibility-gated numerical note on Suzuki's
screw-function criteria for the Riemann Hypothesis.

Current title:

**Numerical Experiments on Suzuki Screw-Function RH Criteria: Explicit-Formula
Normalization, Test-Function Admissibility, and Kernel-Positivity
Obstructions**

## Status

This project does **not** claim to prove the Riemann Hypothesis.

The current public claim is narrower and stronger than the earlier obstruction
map:

- Suzuki's published screw-function reference is real and relevant.
- The pinned zero fixture has been corrected through the genuine 90th positive
  ordinate, `gamma_90 = 219.06759634902137898567725659044`.
- The Weil explicit-formula normalization is verified on the admissible
  Gaussian test class under the stated Fourier convention.
- The prime-side coefficient is pinned as `2.0` at `s = 1.0, 1.5, 2.0`.
- The former exponential and triangular Weil rows are classified as
  inadmissible inputs, not as current failures of the repaired formula.
- The former single Gaussian near-match is treated as a masking artifact, not
  as standalone validation.
- Kernel positivity remains open: one restricted family is nonnegative to
  floating-point precision, while broader exploration gives negative cases.
- Finite Li-coefficient positivity is retained only as a pipeline sanity
  check.

## Main Files

- `paper.tex` - LaTeX source for the note.
- `paper.md` - readable Markdown version.
- `references.bib` - BibTeX bibliography with the published Suzuki JLMS
  citation.
- `manuscripts/current/Farinez_RH_screw_function_numerical_experiments_v0.1_2026-06-15.docx` -
  rendered Word document.
- `manuscripts/current/Farinez_RH_screw_function_numerical_experiments_v0.1_2026-06-15.pdf` -
  rendered PDF.
- `data/fixtures/zeta_zeros_90.csv` - corrected pinned first-90-zero fixture.
- `data/fixtures/zeta_zeros_90_provenance.md` - fixture provenance and
  correction note.
- `results/weil_normalization_verification.md` - human-readable
  normalization/admissibility result.
- `results/weil_normalization_verification.json` - machine-readable
  normalization/admissibility result.
- `results/legacy_invalid_weil_rows.json` - preserved old invalid-input rows.
- `docs/WEIL_TABLE_AUDIT.md` - audit of the repaired Weil calculation.
- `docs/gates/SUZUKI_VALIDATION.md` - Suzuki validation gate status.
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

Run the main diagnostics:

```bash
python3 scripts/suzuki_validation.py
python3 scripts/build_D_CC.py
python3 scripts/weil_normalization_admissibility.py
```

Run the broader project consistency gate:

```bash
python3 scripts/check_consistency.py
```

## Boundary

The verified explicit formula gives a reproducible numerical target for the
Gate 6.3 zero-coupling program. It does not prove RH. The remaining hard
mathematical work is the symbolic zero-coupling reduction and the full
kernel-positivity theorem or obstruction.
