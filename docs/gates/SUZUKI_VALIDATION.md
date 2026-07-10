# Suzuki Screw-Function Calibration Gate

**Status**: exact arithmetic screw function implemented; published Weil-Suzuki identity numerically reproduced; RH bridge open
**Date**: July 10, 2026
**Primary references**: Suzuki (2023), DOI `10.1112/jlms.12785`; Suzuki (2026), arXiv:`2606.09096`

## Verdict

The project now reproduces Suzuki's established quadratic-form identity on a
small finite-interval test family. This is a calibration result, not a new
criterion or a proof of RH.

Earlier scripts used either an unwrapped `arg xi` phase or `pi*N(t)` in place
of Suzuki's continuous arithmetic function. All positivity and spectral claims
from those scripts are withdrawn. See `docs/LEGACY_KERNEL_INVALIDATION.md`.

## Correct Objects

- `Psi(t)` is Suzuki's continuous even prime/pole/archimedean function.
- The implemented screw function is `g(t)=-Psi(t)`.
- `G_g(t,u)=g(t-u)-g(t)-g(-u)+g(0)`.
- On `L^2(-a,a)`, the finite operator is `G_a=P_a G P_a`, where `P_a`
  projects away the constant direction.
- For the established domain, Suzuki proves
  `<G_a Dv,Dv> = W(v*tilde(v))`.

## Reproducible Results

| Check | Maximum error or difference | Interpretation |
|---|---:|---|
| direct vs. local `g=-Psi` | `9.10e-14` | independent implementations agree on the audit grid |
| weighted self-adjointness of `G_a` | `1.68e-18` | finite discretization is symmetric |
| zero-mean projection | `1.40e-15` | `P_a` removes the constant direction |
| convolution vs. discrete Krein form | `5.55e-17` | two finite representations agree |
| arithmetic vs. 100k-zero Weil form | `3.71e-10` | published identity reproduced for `a=0.5,1.0,1.5` |

The 90-to-100,000-zero increment is larger than the final arithmetic-spectral
difference. The residual is therefore consistent with zero truncation, source
precision, and endpoint convergence rather than evidence for a new theorem.

## Gate Status

| Obligation | Status |
|---|---|
| exact `g=-Psi` implementation | passed numerically |
| finite `G_a=P_a G P_a` structure | passed numerically |
| Weil-Suzuki identity on three test windows | passed numerically |
| positivity of the full relevant form | not proved |
| Suzuki 2026 compact-limit condition | not attempted analytically |
| RH | open |

## Genuine Next Step

Suzuki (2026) gives an actual conditional bridge: prove uniform-on-compact
convergence, after a nonvanishing normalization and suitable self-adjoint
extension choice, of the finite-interval characteristic functions to
`z^2*xi(1/2-iz)/xi'(1/2-iz)`. The immediate computational task is to solve the
finite Fredholm equations and construct those characteristic functions without
fitting their parameters to known zeta zeros. The mathematical task is to find
uniform analytic control of the prime contribution as `a` grows.

## Files

- `scripts/suzuki_screw_exact.py`
- `scripts/suzuki_operator_2026.py`
- `scripts/weil_screw_identity_verification.py`
- `results/suzuki_operator_2026.json`
- `results/weil_screw_identity_verification.json`
- `tests/test_suzuki_v04.py`
