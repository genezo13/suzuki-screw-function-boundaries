# Suzuki Screw-Function Criteria: Numerical Diagnostic Audit

**Status**: Revised obstruction map, not a validation report  
**Date**: June 15, 2026  
**Reference**: Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann zeta-function," J. London Math. Soc. 108, no. 4 (2023): 1448-1487. DOI: 10.1112/jlms.12785; arXiv:2206.03682

---

## Verdict

This gate does not establish a Riemann Hypothesis bridge. It records a useful
negative/diagnostic state:

- finite Li-coefficient checks are positive, as expected;
- one Weil explicit-formula case is close, but the scaling audit diagnoses it
  as a Gaussian-width crossing rather than robust validation;
- eight neighboring Weil cases fail badly under the current implementation;
- restricted Suzuki-kernel tests are nonnegative, but a broader exploration
  produces many negative cases;
- the screw-derivative diagnostic is not currently proof-grade.

The correct public framing is obstruction mapping around Suzuki/Weil/Li
criteria, not numerical confirmation of all computable RH-equivalent criteria.

---

## Current Diagnostic Table

| Object | RH relevance | Current result | Status |
|---|---|---:|---|
| Li coefficients | Equivalent in the full theorem | `lambda_1..lambda_15 > 0` | Expected sanity check |
| Weil explicit formula, `gaussian_l1` | Central positivity route | `0.068179%` relative error | Diagnostic scale crossing |
| Weil explicit formula, other rows | Central positivity route | `35.505672%` to `169.658445%` relative error | Quarantined |
| Suzuki kernel, restricted random family | Suzuki/Weil positivity route | `0/100` negative trials | Restricted support only |
| Suzuki kernel, broader exploration | Suzuki/Weil positivity route | `162/200` negative trials | Naive broad test fails |
| Screw derivative grid diagnostic | Related screw-function behavior | `30/2001` negative grid values | Inconclusive |
| Enneper/FRC/prime-error claims | No verified implication here | Not tested as RH route | Quarantined |

---

## Data Provenance

The current runs use the pinned zero fixture:

- `data/fixtures/zeta_zeros_90.csv`
- zero count: `90`
- first ordinate: `14.134725141734693`
- last ordinate: `213.80520946815828`

This fixture is included so future reruns can distinguish code changes from
changes in upstream zero data or precision.

---

## Gate 6.3 Implication

Gate 6.3 remains closed. A legitimate bridge would require a derived
term-by-term identity with the Weil quadratic form, including:

1. exact admissibility conditions on the test class;
2. correct normalization of the screw/Weil kernel;
3. controlled truncation errors for zeros, prime sums, pole terms, gamma terms,
   and trivial-zero terms;
4. a proof that positivity holds for the full admissible class, not a finite
   test family.

The isolated `gaussian_l1` agreement is now best treated as a scale crossing:
neighboring Gaussian widths fail at `13.497024%` and `11.581182%` relative error
for `lambda=0.9` and `lambda=1.1`, respectively. It is worth debugging, but it
is not enough to promote the Suzuki route to a proof claim.

---

## Files

| File | Purpose |
|---|---|
| `scripts/suzuki_validation.py` | Li/kernel/screw diagnostics using the pinned zero fixture |
| `scripts/build_D_CC.py` | Explicit-formula decomposition audit |
| `results/suzuki_validation.json` | Raw Suzuki diagnostic output |
| `results/d_cc_decomposition.json` | Explicit-formula table with quarantine statuses |
| `docs/WEIL_TABLE_AUDIT.md` | Detailed audit of the one close row and eight failures |
| `results/weil_scaling_audit.md` | Scaling diagnosis for the quarantined Weil table |

---

## Recommended Next Steps

1. Re-derive the exact Weil/Suzuki identity before tuning code or adding rows.
2. Audit admissibility of every test family in `build_D_CC.py`.
3. Add certified truncation/error estimates.
4. Re-run the full Weil table only after the normalization is fixed.
5. Keep the current public note framed as an obstruction-mapping numerical
   note until the broad failures are resolved.

Bottom line: Suzuki remains a serious literature anchor for RH-equivalent
positivity criteria, but the current project has not yet produced a proper
bridge or proof.
