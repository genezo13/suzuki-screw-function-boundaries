# Odlyzko 100k-Zero Weil Scale Audit

Date: June 15, 2026

## Verdict

This is a scale and truncation audit, not a high-precision residual
certificate. Odlyzko's first-100,000-zero table is advertised as
accurate to about `3e-9`, so it is unsuitable for a `1e-28` residual
claim. The high-precision normalization certificate remains the
`mpmath`-generated 90-zero Gaussian run.

## Source

- URL: `https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros1.gz`
- advertised accuracy: `3e-9`
- zero count: `100000`
- gamma_100000: `74920.827498994`

## Results

| s | zero side | pole + arch | prime term | balanced rel. residual |
|---:|---:|---:|---:|---:|
| 30 | `12.8590819471511998` | `12.8590819471936988` | `1.4901501749139519e-93` | `3.30497548771e-12` |
| 50 | `30.4536342222960698` | `30.4536342223164983` | `2.94174199921566859e-260` | `6.70805648501e-13` |
| 75 | `56.9368436622193152` | `56.9368436622311722` | `4.13452769057210257e-586` | `2.08247621882e-13` |
| 100 | `86.8091445911376877` | `86.8091445911503209` | `2.00348793931920647e-1042` | `1.4552817716e-13` |

Interpretation: the larger zero table removes the 90-zero truncation
bottleneck for wide Gaussians, but the public table's `3e-9` ordinate
accuracy prevents using it as evidence for `1e-28` residuals.
