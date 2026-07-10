# Veracity Review: Weil-Suzuki Calibration Manuscript

Date: July 10, 2026

## Bottom Line

The repository now supports a narrow, accurate claim: it implements Suzuki's
continuous arithmetic screw function and numerically reproduces his published
Weil quadratic-form identity on three compactly supported test functions. It
does not prove positivity, establish a new RH-equivalent criterion, or advance
Suzuki's 2026 limiting argument analytically.

The former kernel-boundary narrative is withdrawn. Its scripts used the wrong
function, so their random-trial and eigenvalue counts have no evidentiary value
for Suzuki's theorem.

## Confirmed

- Suzuki (2023) is a peer-reviewed source for the screw function and its
  Weil/Li-type RH equivalences.
- Suzuki (2026), arXiv:`2606.09096`, supplies a concrete conditional operator
  bridge through a uniform-on-compact characteristic-function limit.
- The explicit-formula convention, pole term, archimedean term, and prime
  coefficient `2` are reproduced on admissible Gaussian tests.
- The exact arithmetic and local-series implementations of `g=-Psi` agree on
  the audit grid to at worst `9.10e-14`.
- The finite operator passes weighted self-adjointness, projection, and
  convolution-form checks at approximately `1e-15` or better.
- The arithmetic form `<G_a Dv,Dv>` and the spectral Weil form agree to about
  `1e-10` balanced relative error for `a=0.5,1.0,1.5` with 100,000 zeros.
- The 100,000-zero source is suitable for truncation auditing, not for claims
  beyond its published ordinate precision.

## Withdrawn

- `0/100` restricted negative trials;
- `162/200` broad negative trials;
- `819` negative eigenvalues;
- the derivative spike near `-10*pi`;
- any conclusion that those numbers mapped the boundary of Suzuki positivity.

The underlying records remain available with explicit invalidation metadata.

## Novelty Boundary

The corrected computations are valuable as reproducibility and calibration,
but the identity itself is Suzuki's theorem. A publication claim must not
present numerical reproduction of that theorem as a new RH bridge. A genuinely
new contribution would require at least one of the following:

1. construction and convergent computation of Suzuki's 2026 characteristic
   functions without fitting to known zeta zeros;
2. a proved uniform estimate toward the required compact limit;
3. a rigorously certified numerical theorem that controls discretization,
   truncation, and extension-parameter selection on a nontrivial regime.

## Release Recommendation

The v0.4 manuscript is appropriate to share as a transparent computational
calibration note. It should not yet be marketed as a journal-ready theorem or a
solution path. The strongest next research step is the first reproducible
construction of the 2026 finite-interval characteristic functions, followed by
out-of-sample compact-convergence tests and analytic error bounds.
