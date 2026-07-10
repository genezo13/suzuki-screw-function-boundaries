# Weil-Suzuki Identity Verification

Status: exact screw-function implementation calibrated against the published identity; no RH proof claim.

The checked identity is `<G_a Dv, Dv> = W(v * v~)` for the compactly supported
cosine window `v_a(x)=cos(pi*x/(2a))` on `[-a,a]`. The kernel side uses
Suzuki's arithmetic definition of `g=-Psi`; the spectral side uses the first
100,000 positive zeta-zero ordinates and the exact Fourier transform of `v_a`.

| a | arithmetic kernel | 90-zero spectral | 100k-zero spectral | balanced relative difference |
|---:|---:|---:|---:|---:|
| 0.5 | `0.00161150670545119433` | `0.00161072906670530554` | `0.00161150670497792973` | `2.93678331945e-10` |
| 1.0 | `1.25345653484271558e-4` | `1.25165080811180825e-4` | `1.25345653496621468e-4` | `9.85268264294e-11` |
| 1.5 | `1.92042003067033817e-4` | `1.91960622027233566e-4` | `1.92042003138202496e-4` | `3.70589128538e-10` |

The remaining difference is at the scale expected from zero truncation,
the source precision of the 100k Odlyzko fixture, and endpoint convergence
of the local series near `2a=3`. This reproduces Suzuki's known bridge
identity; it does not establish positivity for every test function.

## Definition Cross-Check

Maximum direct-versus-local screw-function difference: `9.09640923963e-14`.

## Next Analytic Target

The genuine open bridge is the uniform-on-compact limit in Suzuki
arXiv:2606.09096, Corollary 1.6. It is not tested or claimed here.
