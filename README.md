# Weil-Suzuki Identity: Reproducible Numerical Calibration

This repository audits and numerically calibrates the Weil explicit formula and
Masatoshi Suzuki's screw-function realization of the Weil quadratic form. It
also corrects an earlier repository implementation that used the wrong screw
function.

## Spectral approximation paper · November 2026

At logarithmic half-width one, the first two positive real zeros of the full Weil ground-state transform are simple and lie within 1.58 × 10⁻¹² and 2.20 × 10⁻¹¹ of the corresponding zeta ordinates. The proof uses RH and tabulated zero data. The artifact includes a continuous sign check through height 21.25, the spectral input derivation and offline replay code.

[Paper (PDF)](spectral-approximation/spectral-approximation.pdf) · [Reproduce the calculation](spectral-approximation/README.md)

The [third-zero supplement](spectral-approximation/third-zero/) extends the count to three simple positive real zeros through height 25.125, under the same assumptions.

## Cite the archived release

Farinez, A. (2026). *Weil–Suzuki spectral approximation: Reproducible verification of three consecutive transform zeros* (v0.5.0) [Computer software]. Zenodo. [DOI 10.5281/zenodo.24702794](https://doi.org/10.5281/zenodo.24702794)

## Scientific Status

This work does **not** prove the Riemann Hypothesis and does not establish a new
RH-equivalent theorem.

- **Verified numerically:** the standard Gaussian explicit-formula
  normalization, including prime coefficient `2`.
- **Implemented:** Suzuki's continuous arithmetic function `g=-Psi` and the
  projected finite-interval operator `G_a=P_a G P_a`.
- **Reproduced:** Suzuki's published identity
  `<G_a Dv,Dv> = W(v*tilde(v))` on three compactly supported cosine windows.
- **Withdrawn:** the former phase/step-function random-trial, eigenvalue, and
  derivative claims. Those experiments did not use Suzuki's `Psi`.
- **Open:** full positivity and Suzuki's 2026 uniform-on-compact
  characteristic-function limit.

Using Odlyzko's first 100,000 positive zero ordinates, the arithmetic and
spectral forms agree as follows:

| `a` | arithmetic form | 100k-zero form | balanced relative difference |
|---:|---:|---:|---:|
| 0.5 | `1.61150670545e-3` | `1.61150670498e-3` | `2.94e-10` |
| 1.0 | `1.25345653484e-4` | `1.25345653497e-4` | `9.85e-11` |
| 1.5 | `1.92042003067e-4` | `1.92042003138e-4` | `3.71e-10` |

This is a calibration of a published theorem, not a new proof of the identity.

## Manuscript

- [`paper.md`](paper.md) - readable manuscript.
- [`paper.tex`](paper.tex) - LaTeX manuscript source.
- [`references.bib`](references.bib) - bibliography.
- [`manuscripts/current/Farinez_Weil_Suzuki_identity_calibration_v0_4_2026-07-10.pdf`](manuscripts/current/Farinez_Weil_Suzuki_identity_calibration_v0_4_2026-07-10.pdf) - shareable PDF.
- [`manuscripts/current/Farinez_Weil_Suzuki_identity_calibration_v0_4_2026-07-10.docx`](manuscripts/current/Farinez_Weil_Suzuki_identity_calibration_v0_4_2026-07-10.docx) - shareable Word document.

Earlier Suzuki manuscripts are retained under `manuscripts/previous/` and are
superseded for all kernel claims.

## Reproduce

The recorded environment is Python `3.13.5`, NumPy `2.3.3`, mpmath `1.3.0`,
and SymPy `1.14.0`.

```bash
python3 -m pip install -r requirements.txt
python3 scripts/weil_normalization_admissibility.py
python3 scripts/weil_odlyzko_100k_sweep.py
python3 scripts/weil_screw_identity_verification.py
python3 scripts/suzuki_operator_2026.py
python3 -m unittest tests/test_suzuki_v04.py -v
python3 scripts/check_consistency.py
```

The two new result generators are deterministic: rerunning them produces
byte-identical CSV, JSON, and Markdown outputs.

## Key Files

- `scripts/suzuki_screw_exact.py` - direct and local-series implementations of
  Suzuki's exact continuous arithmetic function.
- `scripts/suzuki_operator_2026.py` - finite weighted discretizations of
  `G_a=P_a G P_a`.
- `scripts/weil_screw_identity_verification.py` - arithmetic-versus-spectral
  calibration of the published identity.
- `results/weil_screw_identity_verification.*` - identity results.
- `results/suzuki_operator_2026.*` - structural operator diagnostics.
- `data/fixtures/zeta_zeros_90.csv` - corrected 90-zero fixture.
- `data/fixtures/odlyzko_zeros_100k.txt.gz` - source-limited 100,000-zero
  truncation fixture.
- `docs/LEGACY_KERNEL_INVALIDATION.md` - exact withdrawal boundary.
- `docs/gates/SUZUKI_VALIDATION.md` - present gate and next obligation.
- `docs/audits/spectral_claims_audit.md` - claim-by-claim status audit.

Legacy-invalid scripts exit immediately with a `LEGACY INVALID` message. Their
source and result records remain only for reproducibility and provenance.

## Next Research Gate

Suzuki's 2026 construction gives finite-interval entire characteristic
functions with real zeros. Corollary 1.6 supplies a conditional RH bridge if a
suitably normalized sequence converges uniformly on compact subsets to
`z^2*xi(1/2-iz)/xi'(1/2-iz)`.

The next credible task is to construct those finite characteristic functions
without fitting to known zeta zeros, test convergence under precision and
discretization refinement, and seek analytic control of the prime contribution.
No part of that compact-limit proof is established here.

## Primary Sources

- Masatoshi Suzuki, "Aspects of the screw function corresponding to the
  Riemann zeta-function," *Journal of the London Mathematical Society* 108(4),
  1448-1487 (2023), [doi:10.1112/jlms.12785](https://doi.org/10.1112/jlms.12785).
- Masatoshi Suzuki, "Weil's quadratic form via the screw function,"
  [arXiv:2606.09096](https://arxiv.org/abs/2606.09096) (2026).
- Andrew M. Odlyzko,
  [Tables of zeros of the Riemann zeta function](https://www-users.cse.umn.edu/~odlyzko/zeta_tables/index.html).

## License

Code and repository materials are released under the MIT License. The cited
papers and external zero tables remain under their respective terms.
