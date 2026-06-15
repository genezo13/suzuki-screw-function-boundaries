# Weil Normalization and Admissibility Verification

Date: June 15, 2026

## Verdict

The Weil explicit-formula normalization is verified on the admissible
Gaussian class. The earlier exponential and triangular rows are now
classified as invalid inputs for this contour-shift identity, not as
failed computations.

## Convention

`g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr`, and
`h(r) = int g(u) exp(i*u*r) du`.

The checked identity is:

`2 sum_{gamma>0} h(gamma) = 2 h(i/2) + (1 / 2*pi) int h(r)(Re psi(1/4 + i*r/2) - log pi) dr - 2 sum Lambda(n)/sqrt(n) g(log n)`

## Corrected Fixture

- zero count: `90`
- gamma_1: `14.1347251417346937904572519836`
- gamma_90: `219.06759634902137898567725659`
- prime-power cutoff: `200000`

## Gaussian Verification

| s | zero side | pole + arch | prime term | balanced rel. residual |
|---:|---:|---:|---:|---:|
| 2 | `2.85130376034000532e-11` | `0.40878466013120442` | `0.408784660102691382` | `4.73825971991e-41` |
| 5 | `0.0370825834626389645` | `0.0419027086721473171` | `0.00482012520950835259` | `9.75561871524e-33` |
| 8 | `0.500227717535708843` | `0.500228375620029388` | `6.58084320545613203e-7` | `4.05884566366e-32` |
| 12 | `1.81005885169290729` | `1.81005885169291174` | `4.44681530904470377e-15` | `1.92794610427e-32` |
| 20 | `5.92186759948766063` | `5.92186759948766063` | `1.45098181220793866e-41` | `2.37448668326e-27` |
| 30 | `12.8590819471825743` | `12.8590819471936988` | `1.4901501749139519e-93` | `8.65107370495e-13` |

Here `balanced rel. residual` means
`|zero - (pole + arch - prime)| / max(|zero|, |pole + arch|, |prime|, 1)`.
The widest width is limited by the 90-zero truncation; the narrower rows
verify the normalization to high precision.

## Prime Coefficient Pin

| s | inferred coefficient `(pole+arch-zero)/bare_prime` |
|---:|---:|
| 1.0 | `2.0` |
| 1.5 | `2.0` |
| 2.0 | `2.0` |

The coefficient is therefore `2`; there is no missing global constant.

## Admissibility

| Family | Status | Reason |
|---|---|---|
| Gaussian `exp(-r^2 / 2s^2)` | Admissible | Entire, even, and suitably decaying in horizontal strips. |
| Two-sided exponential `exp(-a |r|)` | Inadmissible | Kink at `r=0`; not holomorphic, so `h(i/2)` is not defined by the needed contour shift. |
| Triangular compact support | Inadmissible | Nonzero compactly supported functions cannot be analytic; the transform is slowly decaying/oscillatory. |

## Scope

This verifies the numerical Weil normalization and the admissible Gaussian
test class. It does not prove RH and does not resolve Suzuki kernel
positivity on the full admissible space.
