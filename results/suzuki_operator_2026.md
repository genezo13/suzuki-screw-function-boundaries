# Suzuki 2026 Projected-Operator Diagnostics

Status: finite discretization of the exact projected operator `G_a=P_a G P_a`; no RH proof claim.

| a | points | self-adjoint error | projection error | Krein-form difference | min discrete eigenvalue | negative below -1e-10 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 101 | `5.96311194867e-19` | `3.54834708159e-16` | `6.93889390391e-18` | `1.92210108188e-18` | 0 |
| 0.5 | 201 | `3.52365706058e-19` | `2.034291515e-16` | `2.08166817117e-17` | `-1.48462608286e-18` | 0 |
| 0.5 | 401 | `3.38813178902e-19` | `3.24425756469e-16` | `6.93889390391e-18` | `1.56720198386e-18` | 0 |
| 1.0 | 101 | `1.13841228111e-18` | `1.40167374396e-15` | `0` | `2.22816175218e-18` | 0 |
| 1.0 | 201 | `8.94466792301e-19` | `4.90310315319e-16` | `5.55111512313e-17` | `-3.7967306971e-19` | 0 |
| 1.0 | 401 | `6.77626357803e-19` | `8.00893855625e-16` | `2.77555756156e-17` | `1.60678141625e-18` | 0 |
| 1.5 | 101 | `1.68051336735e-18` | `1.32810501827e-15` | `5.55111512313e-17` | `1.95156390108e-18` | 0 |
| 1.5 | 201 | `1.02999206386e-18` | `7.63814328488e-16` | `5.55111512313e-17` | `1.78893358252e-18` | 0 |
| 1.5 | 401 | `1.02999206386e-18` | `2.79371278045e-16` | `2.77555756156e-17` | `1.02365264706e-18` | 0 |

The eigenvalue column is a discretization diagnostic only. Positivity or
negativity must not be inferred without convergence and independent
quadratic-form checks. The exact identity verification is reported in
`results/weil_screw_identity_verification.md`.
