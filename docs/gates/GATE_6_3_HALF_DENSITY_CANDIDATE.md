# Gate 6.3 Half-Density Candidate

> **Historical note, superseded in v0.4.** The exact zero-coupling base now
> uses Suzuki's projected operator and published identity. This candidate is
> retained only to document the earlier normalization investigation.

Status: candidate advanced; gate still closed.

## Candidate

Replace the raw arithmetized density

`X_f(t) = sum_{n >= 1} Lambda(n) f(t - log n)`

with the critical-line normalized density

`X_f^(1/2)(t) = sum_{n >= 1} Lambda(n) n^(-1/2) f(t - log n)`.

This is the minimal repair demanded by the first Gate 6.3 zero-coupling attempt.

## What This Fixes

The previous candidate had the wrong leading scale. For the triangular test
function `tau_t(y) = (t - y)_+`, the raw prime-power sum

`sum_{n <= exp(t)} Lambda(n) (t - log n)`

has leading scale `exp(t)`, while the Weil/Suzuki screw-function prime
contribution uses the half-density weighted sum

`sum_{n <= exp(t)} Lambda(n) n^(-1/2) (t - log n)`,

whose leading continuous model is

`4 exp(t/2) - 2t - 4`.

The deterministic probe in `scripts/half_density_probe.py` confirms this scale
transition numerically for `t = 4, ..., 12`.

## Probe Result

Generated outputs:

- `results/half_density_probe.csv`
- `results/half_density_probe.json`
- `results/half_density_probe.md`

Summary of the last tested point:

- at `t = 12`, `raw/exp(t) = 0.999903`;
- at `t = 12`, `half/exp(t/2) = 3.910857`;
- the relative error against the continuous half-density model is about
  `-0.005022`.

This means the candidate fixes the scale obstruction identified in
`GATE_6_3_ZERO_COUPLING_ATTEMPT.md`.

## What This Still Does Not Fix

The half-density candidate is necessary but not sufficient. It is still not the
Weil quadratic form, and it is not a proof bridge.

Missing pieces:

1. pole terms from the completed zeta function;
2. archimedean/gamma terms;
3. a precise test-function class;
4. the involution `f~` and convolution convention;
5. positive/negative log-prime symmetrization where required by the explicit
   formula;
6. a Hermitian kernel identity;
7. a positivity theorem.

## Term-by-Term Status

| Weil/Suzuki component | Present after half-density repair? | Status |
| --- | --- | --- |
| Prime-power support at `log n` | Yes | Retained from `X_f`. |
| von Mangoldt weights `Lambda(n)` | Yes | Retained from `X_f`. |
| critical-line half-density `n^(-1/2)` | Yes | Fixed by `X_f^(1/2)`. |
| positive/negative log-prime symmetrization | Not yet | Needs exact explicit-formula convention. |
| pole contribution from completed zeta | No | Must be added separately. |
| archimedean/gamma contribution | No | Must be added separately. |
| exact test-function space and involution | No | Must be specified before `Q_CC` is meaningful. |
| Hermitian kernel identity | No | Still the core bridge obligation. |
| positivity proof | No | Not attempted. |

## New Gate 6.3 Target

The next bridge candidate should not be just `X_f^(1/2)`. It should be a
completed explicit-formula distribution:

`D_CC = D_prime^(1/2) + D_pole + D_gamma`,

where `D_prime^(1/2)` is the correctly normalized and symmetrized prime-power
distribution. The Gate 6.3 target then becomes:

`Q_CC(f) = <D_CC, f * f~> ?= W(f * f~)`.

Until `D_pole`, `D_gamma`, the test-function class, and the involution are
explicitly defined, this remains a promising repair step rather than a bridge.

## Verdict

`X_f^(1/2)` is accepted as the new zero-coupling base candidate. Gate 6.3 remains
closed.
