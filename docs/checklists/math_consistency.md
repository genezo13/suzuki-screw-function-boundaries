# Mathematical Consistency Checklist

Status: active for the v0.3 rigor pass.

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
- [ ] Speculative claims remain in `docs/audits/` or `manuscripts/quarantine/`
      until cleared.

## v0.3 Gate

- [ ] The only accepted load-bearing v0.2 contribution in this pass is the
      deterministic benchmark appendix.
- [ ] New symbolic layers are deferred unless they pass the source/proof audit.
- [ ] `X_f^(1/2)` is labeled as a repaired base candidate, not a proof bridge.
