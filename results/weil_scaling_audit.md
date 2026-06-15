# Legacy Weil Scaling Audit

**Status:** superseded by `results/weil_normalization_verification.md`.

This file is retained as a historical audit of the pre-repair implementation
and invalid-input table. The current result is that the Weil normalization is
verified on the admissible Gaussian class, while the former exponential and
triangular rows are inadmissible for the contour-shift identity.

Date: June 15, 2026

## Verdict

The eight quarantined Weil rows are not merely a display problem. The
scaling audit localizes three different issues in the current code:

1. The selected `gaussian_l1` match is a scale crossing, not a robust
   validation. Nearby Gaussian widths fail on both sides of lambda=1.
2. The exponential rows have prime half-density tails that keep moving
   as the prime cutoff increases; the triangular rows are more a stable
   sign/normalization imbalance than a zero-truncation problem.
3. No single global rescaling of the right side repairs the table.

This supports the obstruction-map framing: the current implementation
must be re-derived before any positive Weil-form claim is made.

## Current Component Table

| Test | Left | Right | Rel. Error | Row Scale L/R |
|---|---:|---:|---:|---:|
| `gaussian_l05` | 9.7988287 | 2.8521706 | 70.892739% | 3.435569 |
| `gaussian_l1` | 5.6830494 | 5.6791747 | 0.068179% | 1.000682 |
| `gaussian_l2` | 3.2904933 | 7.3924234 | 55.488300% | 0.445117 |
| `exponential_l05` | 8.0270186 | -5.0469506 | 162.874535% | -1.590469 |
| `exponential_l1` | 5.20874 | 3.3593419 | 35.505672% | 1.550524 |
| `exponential_l2` | 1.9648241 | 9.5636403 | 79.455270% | 0.205447 |
| `triangular_t3` | 110.57747 | -1.8742315 | 101.694949% | -58.998835 |
| `triangular_t5` | 415.2842 | -289.28052 | 169.658445% | -1.435576 |
| `triangular_t8` | 350.07387 | -1810.8452 | 119.332070% | -0.193321 |

## Gaussian Scale Scan

The best Gaussian row in this scan is lambda=1.0, with relative error 0.068179%. The signed
error changes sign around lambda=1, which is consistent with an isolated
crossing rather than a stable identity.

| lambda | Left | Right | Signed Error | Rel. Error |
|---:|---:|---:|---:|---:|
| 0.250 | 15.243825 | -2.3018012 | 17.545626 | 115.099893% |
| 0.375 | 12.007611 | 1.0691771 | 10.938434 | 91.095838% |
| 0.500 | 9.7988287 | 2.8521706 | 6.9466581 | 70.892739% |
| 0.750 | 7.1564168 | 4.707422 | 2.4489948 | 34.220964% |
| 0.900 | 6.184436 | 5.3497212 | 0.83471485 | 13.497024% |
| 1.000 | 5.6830494 | 5.6791747 | 0.0038746668 | 0.068179% |
| 1.100 | 5.2654181 | 5.9550877 | -0.68966956 | 11.581182% |
| 1.250 | 4.755274 | 6.2974529 | -1.5421789 | 24.488930% |
| 1.500 | 4.1171094 | 6.7436316 | -2.6265222 | 38.948186% |
| 2.000 | 3.2904933 | 7.3924234 | -4.1019301 | 55.488300% |
| 3.000 | 2.4151975 | 8.3418923 | -5.9266949 | 71.047367% |
| 4.000 | 1.9486247 | 9.1876994 | -7.2390747 | 78.790940% |

## Prime Cutoff Sensitivity

Prime half-density spread from `t_max=8` to `t_max=15`:

| Test | Prime min | Prime max | Relative spread |
|---|---:|---:|---:|
| `gaussian_l05` | 7.8438372 | 7.8438372 | 0.0000% |
| `gaussian_l1` | 8.4256491 | 8.4256491 | 0.0000% |
| `gaussian_l2` | 8.8271561 | 8.8271613 | 0.0001% |
| `exponential_l05` | 3.2210511 | 3.5006766 | 7.9878% |
| `exponential_l1` | 5.1483143 | 6.254401 | 17.6849% |
| `exponential_l2` | 6.1757618 | 10.410597 | 40.6781% |
| `triangular_t3` | 55.850426 | 57.330145 | 2.5810% |
| `triangular_t5` | 69.583222 | 71.333246 | 2.4533% |
| `triangular_t8` | 16.824813 | 18.497913 | 9.0448% |

## Gamma Cutoff Sensitivity

Gamma-term spread from `xi_max=50` to `xi_max=400`:

| Test | Gamma min | Gamma max | Relative spread |
|---|---:|---:|---:|
| `gaussian_l05` | -4.9916666 | -4.9916666 | 0.0000% |
| `gaussian_l1` | -2.7464743 | -2.7464743 | 0.0000% |
| `gaussian_l2` | -1.4347379 | -1.4347379 | 0.0000% |
| `exponential_l05` | -8.5476302 | -8.5476272 | 0.0000% |
| `exponential_l1` | -2.8950709 | -2.8950589 | 0.0004% |
| `exponential_l2` | -0.84700339 | -0.84695565 | 0.0056% |
| `triangular_t3` | -59.204394 | -59.204376 | 0.0000% |
| `triangular_t5` | -360.61378 | -360.61376 | 0.0000% |
| `triangular_t8` | -1829.3432 | -1829.3431 | 0.0000% |

## Zero Truncation Sensitivity

Changing from 10 to 90 zeros has negligible effect in the current rows;
the zero-side contribution is too small to explain the failures.

| Test | Zero-sum min | Zero-sum max | Relative spread |
|---|---:|---:|---:|
| `gaussian_l05` | 1.0722296e-86 | 1.0722296e-86 | 0.0000% |
| `gaussian_l1` | 1.2977882e-43 | 1.2977882e-43 | 0.0000% |
| `gaussian_l2` | 3.1926173e-22 | 3.1926173e-22 | 0.0000% |
| `exponential_l05` | 3.6166217e-05 | 3.7082343e-05 | 2.4705% |
| `exponential_l1` | 0.00014380842 | 0.00014747174 | 2.4841% |
| `exponential_l2` | 0.00056187666 | 0.00057651101 | 2.5384% |
| `triangular_t3` | 0.0001329624 | 0.00013721187 | 3.0970% |
| `triangular_t5` | 0.00014122385 | 0.00014659112 | 3.6614% |
| `triangular_t8` | 2.6505076e-05 | 3.4285468e-05 | 22.6930% |

## Normalization Probe

A single right-side scale factor fitted across all nine rows gives:

- scale = `-0.22425642`
- median relative error = `106.5275%`
- max relative error = `191.6127%`

A two-coefficient fit `a*prime_half + b*gamma` gives:

- a = `3.5534253`
- b = `-0.16455633`
- median relative error = `65.8505%`
- max relative error = `94.7086%`

These residuals are still too large for a repaired identity. The failure
is not explained by a single missing global constant.

## Screw-Derivative Clue

The recorded minimum finite-difference derivative is `-31.41592653589793`,
exactly `-10*pi` at the displayed precision. This should be treated as a
phase-unwrapping/grid diagnostic clue, not as evidence for monotonicity.

## Next Action

Re-derive the exact Weil/Suzuki form before adding more numerical tests.
The next implementation should first enforce analytic admissibility,
then choose test functions whose prime-side sums are provably convergent
under the stated normalization, and only then report broad Weil tables.
