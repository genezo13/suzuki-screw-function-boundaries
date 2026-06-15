# Numerical Experiments and Obstruction Mapping for Suzuki Screw-Function Criteria toward the Riemann Hypothesis

**Author:** Alberto Farinez  
**Version:** v0.1  
**Date:** June 15, 2026  
**Status:** reproducibility-gated numerical note; no proof claim

---

## Abstract

We report reproducible numerical experiments around Riemann Hypothesis-equivalent criteria associated with Suzuki's screw-function framework. The experiments use the first 90 non-trivial zeta-zero ordinates, pinned in `data/fixtures/zeta_zeros_90.csv`.

The strongest clean result is a finite sanity check: the Li-coefficient estimates $\lambda_n$ are positive for $n=1,\dots,15$. This is expected and should be read as a pipeline check, not as a new finding. The more interesting part is obstruction mapping. A single Weil explicit-formula computation at `gaussian_l1` matches to about $0.068\%$, but a scaling audit shows this is an isolated Gaussian-width crossing rather than robust validation. Eight neighboring test-function runs fail at tens-to-hundreds of percent relative error under the current normalization/truncation. Likewise, one restricted kernel-positivity script has zero violations to floating-point tolerance, while broader exploratory tests produce many negative values.

The conclusion is therefore negative-but-useful: the Suzuki/Weil/Li route remains a real RH-equivalent framework, but the current implementation does not yet supply a reliable bridge. The next mathematical task is to repair or reject the Weil normalization and kernel admissibility assumptions.

---

## 1. Purpose and Boundary

Suzuki's 2023 work introduces a screw function corresponding to the Riemann zeta-function and gives several criteria equivalent to RH, including an analog of Weil positivity or Li's criterion. This makes the framework a credible target for reproducible experimental mathematics.

This note does **not** claim to prove RH. It maps what the current computations reproduce, what they fail to reproduce, and which obstructions must be cleared before the project can become a serious positivity bridge.

---

## 2. Data and Reproducibility

The computations use the first 90 non-trivial zero ordinates:

- Input fixture: `data/fixtures/zeta_zeros_90.csv`
- Range: $\gamma_1 = 14.134725141734693$ to $\gamma_{90}=213.80520946815828$
- Recorded precision: decimal ordinates as listed in the fixture
- Main scripts: `scripts/suzuki_validation.py`, `scripts/build_D_CC.py`, `scripts/positivity_test.py`
- Main result files: `results/suzuki_validation.json`, `results/d_cc_decomposition.json`, `results/positivity_exploration.json`

Environment recorded during the run:

| Package | Version |
|---|---|
| Python | 3.13.5 |
| NumPy | 2.3.3 |
| mpmath | 1.3.0 |
| SymPy | 1.14.0 |

---

## 3. Results

### 3.1 Li Coefficients: Sanity Check Passed

The finite Li-coefficient estimates are positive for $n=1,\dots,15$:

| $n$ | $\lambda_n$ |
|---:|---:|
| 1 | 0.01981558 |
| 2 | 0.07922525 |
| 3 | 0.17811790 |
| 4 | 0.31630883 |
| 5 | 0.49354048 |
| 6 | 0.70948340 |
| 7 | 0.96373754 |
| 8 | 1.25583377 |
| 9 | 1.58523574 |
| 10 | 1.95134188 |
| 11 | 2.35348775 |
| 12 | 2.79094860 |
| 13 | 3.26294208 |
| 14 | 3.76863128 |
| 15 | 4.30712790 |

Interpretation: this confirms the local pipeline is behaving plausibly on a well-known finite test. It is expected from prior computation and is not a new RH result.

### 3.2 Weil Explicit Formula: One Scale Crossing, Eight Quarantined Failures

The closest current explicit-formula calculation is:

| Quantity | Value |
|---|---:|
| Test case | `gaussian_l1` |
| Left side $L(f)$ | 5.68304939 |
| Right side $R(f)$ | 5.67917472 |
| Difference | 0.00387467 |
| Relative error | 0.068179% |

This is not enough to claim a working implementation of the Weil identity. A new scaling audit in `results/weil_scaling_audit.md` shows that the signed Gaussian error changes sign around `lambda=1`: `lambda=0.9` already has `13.497024%` relative error and `lambda=1.1` has `11.581182%`. The `gaussian_l1` row is therefore best read as a diagnostic crossing, not as evidence that the normalization is correct.

The same script reports eight other test cases with relative errors ranging from about 35% to 170%. Those rows are quarantined as an audit problem, not presented as supporting evidence. The scaling audit further shows:

- Changing from 10 to 90 zero ordinates has negligible effect on the failures, so zero-count truncation is not the observed driver.
- The gamma-integral cutoff is stable from `xi_max=50` to `xi_max=400`.
- The exponential rows remain sensitive to the prime cutoff; the triangular rows show a stable sign/normalization imbalance rather than a zero-truncation problem.
- A fitted global right-side scale still has `106.5275%` median relative error and `191.6127%` max relative error.
- A two-coefficient fit `a*prime_half + b*gamma` still has `65.8505%` median relative error and `94.7086%` max relative error.

Interpretation: the failure is now partially characterized. It is not explained by missing more zeros or by one simple global constant. The next step is an analytic re-derivation of the exact Weil/Suzuki normalization and admissible test class before broad tables are reported.

### 3.3 Kernel Positivity: Restricted Positive Family, Broad Negative Exploration

Two facts must be stated together:

- The restricted random-combination run in `scripts/suzuki_validation.py` reports 0/100 negative trials, with minimum $Q \approx -4.49\times 10^{-16}$, consistent with non-negativity at floating-point precision.
- The broader exploration in `results/positivity_exploration.json` reports 162/200 negative random trials.

Interpretation: the current kernel experiment does not establish positivity on the admissible test class. It shows that a narrow scripted family behaves non-negatively to numerical tolerance, while broader naive tests are negative. The next gate is to define the admissible space and kernel normalization precisely enough that positivity is a theorem or the route is rejected.

### 3.4 Screw-Function Monotonicity: Diagnostic Only

Finite differencing of the computed screw function gives 30 negative grid values, with minimum derivative exactly $-31.41592653589793=-10\pi$ at the displayed precision.

Interpretation: the round value is a phase-unwrapping/grid clue worth preserving. It does not prove distributional monotonicity. The monotonicity criterion must be justified from Suzuki's framework, not inferred from this diagnostic.

---

## 4. Obstructions Identified

1. The closest Weil explicit-formula row is a Gaussian scale crossing near `lambda=1`, not a stable validation across nearby widths.
2. The eight quarantined Weil rows are not explained by missing more zeros or by a single global normalization factor.
3. Exponential test-family rows remain sensitive to prime cutoff, while triangular rows expose a stable sign/normalization imbalance.
4. Kernel positivity is not observed in broader naive exploration.
5. The admissible test class is not yet formalized tightly enough for the experiments to be proof-relevant.
6. Code-level Fourier-side boundary assumptions must be replaced with analytic verification for every proposed test family.

These are useful failures. They define the next mathematical work.

---

## 5. Next Gates

1. Re-derive the exact Weil/Suzuki normalization before adding more numerical rows.
2. Prove or explicitly reject the admissibility of each test family.
3. Choose test functions whose prime-side sums are provably convergent under the stated normalization.
4. Re-run kernel positivity only after the admissible function space is fixed.
5. Keep Li coefficients as a sanity check, not the headline result.

---

## References

1. Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann zeta-function," *Journal of the London Mathematical Society* **108** no. 4 (2023), 1448-1487. DOI: 10.1112/jlms.12785; arXiv:2206.03682.
2. Xian-Jin Li, "The Positivity of a Sequence of Numbers and the Riemann Hypothesis," *Journal of Number Theory* **65** no. 2 (1997), 325-333. DOI: 10.1006/jnth.1997.2137.
3. Enrico Bombieri and Jeffrey C. Lagarias, "Complements to Li's Criterion for the Riemann Hypothesis," *Journal of Number Theory* **77** no. 2 (1999), 274-287. DOI: 10.1006/jnth.1999.2392.
4. Andre Weil, "Sur les 'formules explicites' de la theorie des nombres premiers," *Comm. Sem. Math. Univ. Lund [Medd. Lunds Univ. Mat. Sem.]* Tome Supplementaire (1952), 252-265.
5. Andrew M. Odlyzko, "On the distribution of spacings between zeros of the zeta function," *Mathematics of Computation* **48** no. 177 (1987), 273-308.
6. Xavier Gourdon, "The $10^{13}$ first zeros of the Riemann Zeta function, and zeros computation at very large height," unpublished manuscript, 2004.
