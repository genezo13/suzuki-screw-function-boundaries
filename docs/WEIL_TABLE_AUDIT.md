# Weil Explicit-Formula Table Audit

Date: June 15, 2026

## Verdict

The current `results/d_cc_decomposition.json` table must not be presented as a
positive validation table. It contains one close Gaussian crossing and eight
large-error rows. The correct public interpretation is:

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

The `gaussian_l1` match should no longer be described as a pass without
qualification. The scaling audit in `results/weil_scaling_audit.md` shows that
it is a Gaussian-width crossing:

- `lambda=0.9` has `13.497024%` relative error.
- `lambda=1.0` has `0.068179%` relative error.
- `lambda=1.1` has `11.581182%` relative error.

That pattern is consistent with an isolated crossing, not a robust identity.
The adjacent failures are too large to treat as mere noise. The project must
determine which of the following is true:

1. The broad test-family normalization is wrong.
2. The truncation regime is inappropriate for the broader families.
3. Some test functions are inadmissible for the stated Weil/Suzuki criterion.
4. The isolated `gaussian_l1` agreement is partly coincidental.

## Scaling Diagnosis

The new audit characterizes the obstruction more sharply:

| Probe | Finding |
|---|---|
| Zero count | Changing from 10 to 90 zero ordinates has negligible effect on the failing rows. |
| Gamma cutoff | `xi_max=50` to `xi_max=400` is stable for the current rows. |
| Prime cutoff | Gaussian rows are stable; exponential rows remain cutoff-sensitive; triangular rows are moderately cutoff-sensitive but dominated by sign/normalization imbalance. |
| Global right-side scale | Best single scale still has `106.5275%` median relative error and `191.6127%` max relative error. |
| Two-component fit | Best `a*prime_half + b*gamma` fit still has `65.8505%` median relative error and `94.7086%` max relative error. |

Current conclusion: the failure is not explained by missing more zero ordinates
or by a single absent normalization constant. The formula/test-class setup must
be re-derived analytically.

## Required Next Steps

1. Verify the Fourier-side admissibility condition for each test family.
2. Derive the exact target identity and normalization before coding any new
   broad table.
3. Add truncation-error controls for zeros, prime sums, trivial zeros, poles,
   and gamma terms.
4. Restrict future test functions to analytically admissible families whose
   prime-side sums are provably convergent under the stated normalization.
5. Re-run the full table only after the analytic setup is repaired.
6. Keep the quarantined rows out of the main positive-evidence narrative until
   they converge or are mathematically excluded.
