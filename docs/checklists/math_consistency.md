# Mathematical Consistency Checklist

Status: active for the v0.4 Weil-Suzuki calibration.

## Corridor Layer

- [ ] `P_SB(I)` is treated as a monotone function of `ad`; it is not reported as
      an independent ranking statistic.
- [ ] `K_SB(I)` is treated as corridor-intrinsic and independent of `N`.
- [ ] Any factor recovery uses exact integer square roots after the midpoint
      estimate is formed.
- [ ] Benchmark tables are regenerated from saved fixture/result files, not
      manually copied from terminal output.
- [ ] Random-null comparisons use repeated deterministic null trials with
      confidence intervals.

## RH Bridge Layer

- [ ] No manuscript claim upgrades an RH-equivalent criterion into a proof.
- [ ] Weil positivity, Li positivity, and screw-function positivity are labeled
      as equivalent criteria unless a separate positivity proof is actually
      supplied.
- [ ] Any Gate 6.3 reattempt uses the half-density normalization
      `Lambda(n) n^(-1/2)`, not raw `Lambda(n)`.
- [ ] A half-density prime-power term is not treated as the completed Weil form
      until pole terms, archimedean/gamma terms, symmetrization, test-function
      class, involution, and Hermitian kernel identity are supplied.
- [ ] New spectral/operator claims include a primary source, exact theorem
      statement, proof status, and whether the theorem implies RH.
- [ ] Every Suzuki kernel computation uses the continuous arithmetic
      `g=-Psi`, never an unwrapped zeta phase or `pi*N(t)` surrogate.
- [ ] Finite operator computations use the projected object `G_a=P_a G P_a`
      and state the underlying function space and quadrature weights.
- [ ] Numerical reproduction of `<G_a Dv,Dv>=W(v*tilde(v))` is described as
      calibration of Suzuki's theorem, not as a new derivation.
- [ ] Any characteristic-function experiment chooses `theta(a)` and its
      normalization by a predeclared rule, not by fitting known zeta zeros.
- [ ] Compact-convergence claims include complex-grid, precision,
      discretization, and interval-refinement controls.
- [ ] Speculative claims remain in `docs/audits/` or `manuscripts/quarantine/`
      until cleared.

## v0.4 Gate

- [ ] The phase/step-function kernel figures remain explicitly invalidated.
- [ ] Stern-Brocot and spectral mod-24 remain retired as RH bridges.
- [ ] The open target is Suzuki's 2026 uniform-on-compact limit, not another
      zero-fitting exercise.
- [ ] No release claims the compact limit, positivity, or RH has been proved.
