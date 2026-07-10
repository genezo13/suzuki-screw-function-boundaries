# Weil Explicit-Formula Normalization and Admissibility Audit

Date: June 15, 2026

## Verdict

The Weil explicit-formula component is now repaired on the admissible Gaussian
class. The current result is positive but scoped:

> With the stated Fourier convention, the term-by-term Weil normalization is
> verified to high precision on admissible Gaussian test functions. The earlier
> exponential and triangular rows were invalid inputs because they violate the
> analyticity assumptions required by the contour-shift identity.

This is not an RH proof. It is a verified normalization-and-admissibility result
that supplies the numerical target for the Gate 6.3 zero-coupling reduction.

## Verified Formula

Convention:

`g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr`.

Checked identity:

`2 sum_{gamma>0} h(gamma) = 2 h(i/2) + (1 / 2*pi) int h(r)(Re psi(1/4 + i*r/2) - log pi) dr - 2 sum Lambda(n)/sqrt(n) g(log n)`.

For Gaussian `h_s(r)=exp(-r^2/(2s^2))`, the true transform is
`g_s(u)=s/sqrt(2*pi)*exp(-s^2 u^2/2)`.

## Current Results

See `results/weil_normalization_verification.md` and
`results/weil_normalization_verification.json`.

| Width `s` | Balanced relative residual |
|---:|---:|
| 2 | `4.73825971991e-41` |
| 5 | `9.75561871524e-33` |
| 8 | `4.05884566366e-32` |
| 12 | `1.92794610427e-32` |
| 20 | `2.37448668326e-27` |
| 30 | `8.65107370495e-13` |

Here "balanced relative residual" means
`|zero - (pole + arch - prime)| / max(|zero|, |pole + arch|, |prime|, 1)`.
The widest row is limited by the first-90-zero truncation. The narrower rows
verify the normalization to high precision.

## Odlyzko 100k-Zero Scale Audit

See `results/weil_odlyzko_100k_sweep.md` and
`results/weil_odlyzko_100k_sweep.json`.

The public Odlyzko first-100,000-zero fixture was added to test whether the
wide-Gaussian row is a truncation artifact. It removes the first-90-zero
truncation bottleneck for `s=30,50,75,100`, with balanced relative residuals
from about `3.30e-12` down to `1.46e-13`.

This run is **not** a `1e-28` precision certificate. Odlyzko's table index
advertises the first-100,000-zero file as accurate to about `3e-9`, so the
100k fixture is used here only as a source-limited scaling and truncation audit.

## Prime Coefficient

The narrow-width coefficient pin gives:

| Width `s` | `(pole+arch-zero)/bare_prime` |
|---:|---:|
| 1.0 | `2.0` |
| 1.5 | `2.0` |
| 2.0 | `2.0` |

The prime coefficient is therefore `2`; there is no missing global constant.

## Legacy Failure Table

The former bad table is preserved in `results/legacy_invalid_weil_rows.json`.
It should not be used as evidence against the repaired formula.

Interpretation of the old rows:

1. Gaussian `lambda=1` was a masking artifact in a regime where the prime term
   was effectively absent.
2. Exponential rows are inadmissible because `exp(-a|r|)` is not holomorphic at
   `r=0`.
3. Triangular rows are inadmissible because nonzero compact support is
   incompatible with analyticity, and the prime side is slowly
   decaying/oscillatory.

## Required Next Steps

1. Keep current explicit-formula tests restricted to admissible, entire,
   suitably decaying functions.
2. Extend the admissible family from Gaussians to Hermite-Gaussian or other
   analytic test classes.
3. Use `results/legacy_invalid_weil_rows.json` only as a record of invalid
   inputs, not as a current failure table.
4. Use the exact Suzuki function `g=-Psi` for all subsequent operator work.
   The older phase/step-function kernel trials are invalidated and are not an
   empirical boundary. The next genuine target is Suzuki's 2026
   uniform-on-compact characteristic-function limit.
