# Numerical Experiments with Suzuki Screw-Function Criteria for RH

This repository contains a reproducibility-gated numerical note around
Suzuki's screw-function criteria and related Weil/Li positivity routes toward
the Riemann Hypothesis.

## Status

This project does **not** claim to prove the Riemann Hypothesis.

The current public claim is narrower:

- Suzuki's published screw-function reference is real and relevant.
- The first fifteen finite Li-coefficient estimates are positive in the local
  run.
- One selected Weil explicit-formula test matches to about `0.07%` relative
  error.
- A restricted Suzuki-kernel positivity script reports `0/100` violations.
- Broader exploratory tests contain negative cases, so the admissible test class
  and kernel normalization still need mathematical audit.

## Main Files

- `paper.tex` - LaTeX source for the numerical note.
- `paper.md` - readable Markdown version.
- `references.bib` - BibTeX bibliography with corrected Suzuki/Li/Bombieri/Weil
  entries.
- `manuscripts/current/Suzuki_RH_Numerical_Experiments_Shareable.docx` -
  rendered Word document for sharing.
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
python3 scripts/positivity_test.py
```

Run the broader project consistency gate:

```bash
python3 scripts/check_consistency.py
```

## Publication Guidance

Best first destination: arXiv as a cautious preprint after final source review.

Best journal target after strengthening: Experimental Mathematics.

Mathematics of Computation and Journal of Number Theory require a higher bar:
certified error bounds, deeper computation, or a new theorem.

Google Scholar is not a publication venue; it indexes scholarly material hosted
elsewhere.
