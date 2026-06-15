# Numerical Experiments and Obstruction Mapping for Suzuki Screw-Function Criteria

This repository contains a reproducibility-gated numerical note around
Suzuki's screw-function criteria and related Weil/Li positivity routes toward
the Riemann Hypothesis.

## Status

This project does **not** claim to prove the Riemann Hypothesis.

The current public claim is obstruction-focused:

- Suzuki's published screw-function reference is real and relevant.
- The first fifteen finite Li-coefficient estimates are positive in the local
  run, as expected. This is a sanity check, not a new result.
- One Weil explicit-formula row at `gaussian_l1` matches to about `0.068%`
  relative error, but the scaling audit diagnoses it as a Gaussian-width
  crossing rather than robust validation. Eight neighboring tests fail at large
  relative error under the current normalization/truncation.
- A restricted Suzuki-kernel positivity script reports `0/100` violations, but
  broader exploratory tests report `162/200` negative random trials.
- The admissible test class, kernel normalization, and Weil truncation regime
  still need mathematical audit.

## Main Files

- `paper.tex` - LaTeX source for the numerical note.
- `paper.md` - readable Markdown version.
- `references.bib` - BibTeX bibliography with corrected Suzuki/Li/Bombieri/Weil
  entries.
- `manuscripts/current/Farinez_RH_screw_function_numerical_experiments_v0.1_2026-06-15.docx` -
  rendered Word document.
- `manuscripts/current/Farinez_RH_screw_function_numerical_experiments_v0.1_2026-06-15.pdf` -
  rendered PDF.
- `data/fixtures/zeta_zeros_90.csv` - pinned first 90 zero ordinates used in the
  Suzuki/Weil diagnostics.
- `docs/WEIL_TABLE_AUDIT.md` - quarantine note for the eight failing Weil rows.
- `results/weil_scaling_audit.md` - scaling diagnosis for the Weil failures.
- `scripts/weil_scaling_audit.py` - reproducible scaling-audit generator.
- `docs/VERACITY_REVIEW.md` - claim audit and publication-readiness review.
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

Run the main diagnostics:

```bash
python3 scripts/suzuki_validation.py
python3 scripts/build_D_CC.py
python3 scripts/weil_scaling_audit.py
python3 scripts/positivity_test.py
```

Run the broader project consistency gate:

```bash
python3 scripts/check_consistency.py
```

## Publication Guidance

Do not submit the current version to arXiv as a positive-claims preprint.

Best eventual journal target after strengthening: Experimental Mathematics,
especially if framed as a negative/obstruction-mapping computation around a
real RH-equivalent framework.

Mathematics of Computation and Journal of Number Theory require a higher bar:
certified error bounds, deeper computation, or a new theorem.

Google Scholar is not a publication venue; it indexes scholarly material hosted
elsewhere.
