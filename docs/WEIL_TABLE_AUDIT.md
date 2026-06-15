# Weil Explicit-Formula Table Audit

Date: June 15, 2026

## Verdict

The current `results/d_cc_decomposition.json` table must not be presented as a
positive validation table. It contains one selected pass and eight large-error
rows. The correct public interpretation is:

> The present explicit-formula implementation has one encouraging audited case
> and eight quarantined failures under the current normalization/truncation.

## Current Results

| Test | Relative Error | Status |
|---|---:|---|
| `gaussian_l05` | 70.892739% | Quarantined |
| `gaussian_l1` | 0.068179% | Selected audited pass |
| `gaussian_l2` | 55.488300% | Quarantined |
| `exponential_l05` | 162.874535% | Quarantined |
| `exponential_l1` | 35.505672% | Quarantined |
| `exponential_l2` | 79.455270% | Quarantined |
| `triangular_t3` | 101.694949% | Quarantined |
| `triangular_t5` | 169.658445% | Quarantined |
| `triangular_t8` | 119.332070% | Quarantined |

## Interpretation

The `gaussian_l1` match may indicate a promising normalization, but the adjacent
failures are too large to treat as mere noise. Before any arXiv submission, the
project must determine which of the following is true:

1. The broad test-family normalization is wrong.
2. The truncation regime is inappropriate for the broader families.
3. Some test functions are inadmissible for the stated Weil/Suzuki criterion.
4. The isolated `gaussian_l1` agreement is partly coincidental.

## Required Next Steps

1. Verify the Fourier-side admissibility condition for each test family.
2. Derive the exact target identity and normalization before coding.
3. Add truncation-error controls for zeros, prime sums, trivial zeros, poles,
   and gamma terms.
4. Re-run the full table only after the analytic setup is repaired.
5. Keep the quarantined rows out of the main positive-evidence narrative until
   they converge or are mathematically excluded.

