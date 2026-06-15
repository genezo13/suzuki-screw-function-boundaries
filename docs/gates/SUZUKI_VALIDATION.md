# Suzuki Screw-Function Criteria: Verification and Admissibility Gate

**Status**: explicit-formula normalization verified; kernel positivity open  
**Date**: June 15, 2026  
**Reference**: Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann zeta-function," J. London Math. Soc. 108, no. 4 (2023): 1448-1487. DOI: 10.1112/jlms.12785; arXiv:2206.03682

---

## Verdict

This gate still does not establish a Riemann Hypothesis proof. It now records a
stronger and cleaner state:

- the zero fixture has been corrected through the genuine 90th positive
  ordinate, `219.06759634902137898567725659044`;
- finite Li-coefficient checks remain positive, as expected;
- the Weil explicit-formula normalization is verified on the admissible
  Gaussian class;
- exponential and triangular test functions are classified as inadmissible for
  this contour-shift identity;
- Suzuki kernel positivity remains open: one restricted family is nonnegative
  to numerical precision, while broader exploration gives many negative cases.

The correct public framing is a verification-and-admissibility note with an
open kernel-positivity obstruction, not an RH bridge.

---

## Current Diagnostic Table

| Object | RH relevance | Current result | Status |
|---|---|---:|---|
| Li coefficients | Equivalent in the full theorem | `lambda_1..lambda_15 > 0` | Expected sanity check |
| Weil explicit formula | Central positivity route | Gaussian widths verified; balanced relative residuals below `1e-30` on valid narrower rows | Verified on admissible class |
| Prime coefficient | Weil explicit formula | `(pole+arch-zero)/bare_prime = 2.0` at `s=1,1.5,2` | Verified |
| Exponential family | Former test input | Not holomorphic at `r=0` | Inadmissible |
| Triangular family | Former test input | Nonzero compact support incompatible with analyticity | Inadmissible |
| Suzuki kernel, restricted random family | Suzuki/Weil positivity route | `0/100` negative trials | Restricted support only |
| Suzuki kernel, broader exploration | Suzuki/Weil positivity route | `162/200` negative trials | Open obstruction |
| Screw derivative grid diagnostic | Related screw-function behavior | `30/2001` negative grid values | Diagnostic only |

---

## Data Provenance

The current runs use the corrected pinned zero fixture:

- `data/fixtures/zeta_zeros_90.csv`
- provenance: `data/fixtures/zeta_zeros_90_provenance.md`
- zero count: `90`
- first ordinate: `14.134725141734693790457251983562`
- 90th ordinate: `219.06759634902137898567725659044`

The previous fixture endpoint `213.80520946815828` was not the 90th positive
ordinate and has been replaced.

---

## Gate 6.3 Implication

The numerical target for Gate 6.3 is now checked: the pole contribution,
archimedean integral, and prime-power sum reproduce the term-by-term Weil form
on admissible Gaussian test functions under the stated Fourier convention.

Gate 6.3 as a proof gate remains open because the symbolic zero-coupling
reduction and full positivity proof have not been established.

---

## Files

| File | Purpose |
|---|---|
| `scripts/regenerate_zeta_zeros_fixture.py` | Rebuilds the corrected zero fixture |
| `scripts/weil_normalization_admissibility.py` | Verifies the corrected Weil normalization |
| `scripts/build_D_CC.py` | Compatibility entrypoint for the verified normalization audit |
| `results/weil_normalization_verification.md` | Human-readable normalization/admissibility result |
| `results/weil_normalization_verification.json` | Machine-readable normalization/admissibility result |
| `results/legacy_invalid_weil_rows.json` | Preserved old invalid-input table |
| `scripts/suzuki_validation.py` | Li/kernel/screw diagnostics using the pinned zero fixture |
| `results/suzuki_validation.json` | Raw Suzuki diagnostic output |

---

## Recommended Next Steps

1. Extend explicit-formula tests only within admissible analytic families.
2. Rework kernel positivity using the same admissibility discipline.
3. Preserve the old exponential and triangular rows only as invalid-input
   evidence.
4. Keep the no-proof boundary explicit.

Bottom line: the Weil normalization problem is repaired numerically on the
admissible class; the kernel positivity route remains the main unresolved
mathematical obstruction.
