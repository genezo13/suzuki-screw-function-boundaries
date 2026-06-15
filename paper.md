# Numerical Experiments with Suzuki Screw-Function Criteria for the Riemann Hypothesis

**Author:** Alberto Farinez  
**Date:** June 2026  
**Status:** reproducibility-gated numerical note; no proof claim

---

## Abstract

We present reproducible numerical experiments around Riemann Hypothesis-equivalent criteria associated with Suzuki's screw-function framework. For the first 90 non-trivial zeta zeros, the current implementation checks:

1. **Li coefficients** $\lambda_n \ge 0$ for $n = 1,\dots,15$;
2. a selected **Weil explicit-formula** test case matching to $0.07\%$ relative error;
3. a restricted **Suzuki-kernel positivity** experiment with zero violations in one scripted random-combination test;
4. a finite-difference **screw-function monotonicity** diagnostic, where negative spikes appear at zeta-zero locations.

The results are consistent with the Suzuki/Weil/Li positivity bridge, but they do not prove RH. The main proof obstruction remains the same: one must prove the relevant positivity condition for the full admissible test class, not merely for finite numerical samples.

---

## 1. Introduction

The Riemann Hypothesis (RH) states that all non-trivial zeros of the Riemann zeta function lie on the critical line $\Re(s) = \tfrac{1}{2}$. Suzuki (2023) introduced the **screw function**

$$\Psi(t) = \arg \xi(\tfrac{1}{2}+it)$$

where $\xi(s) = \tfrac{s}{2}\pi^{-s/2}\Gamma(s/2)\zeta(s)$ is the completed zeta function, and proved RH-equivalence to several positivity criteria involving $\Psi(t)$.

This paper provides a cautious numerical exploration of selected criteria for the first 90 non-trivial zeros ($\gamma \le 213.8$). The phrase "selected" is important: the computations test finite, implementation-dependent samples and should not be read as a proof.

---

## 2. Background

### 2.1 Suzuki's Screw Function and Kernel

The completed zeta function $\xi(s)$ is entire and satisfies $\xi(s) = \xi(1-s)$. The screw function $\Psi(t) = \arg \xi(\tfrac{1}{2}+it)$ is continuous, odd, and satisfies $\Psi(\gamma_k) = k\pi$ at the $k$-th zero.

Suzuki proved RH is equivalent to:

1. **Kernel positivity:** $G_g(t,u) = g(t-u) - g(t) - g(-u) + g(0)$ with $g = -\Psi$ is positive semi-definite on the Weil test class (Schwartz functions with $\hat f(\pm\tfrac{1}{2})=0$).
2. **Screw function zeros:** $\Psi(t)$ has no zeros in certain intervals.
3. **Monotonicity:** $\Psi'(t) \ge 0$ in the distributional sense.

### 2.2 Li Coefficients

Li (1997) introduced $\lambda_n = \sum_\rho [1 - (1 - 1/\rho)^n]$; RH $\iff$ $\lambda_n \ge 0$ for all $n \ge 1$ (Bombieri & Lagarias, 1999).

### 2.3 Weil Explicit Formula

For $f \in \mathcal{S}(\mathbb{R})$ with $\hat f(\pm\tfrac{1}{2})=0$:

$$\sum_\gamma |\hat f(\gamma)|^2 + \sum_{m\ge 1} |\hat f(-2m-\tfrac{1}{2})|^2 + |\hat f(-\tfrac{1}{2})|^2 + |\hat f(\tfrac{1}{2})|^2 = \sum_{n\ge 2} \frac{\Lambda(n)}{\sqrt{n}} (|\hat f(\log n)|^2 + |\hat f(-\log n)|^2) + \frac{1}{2\pi}\int |\hat f(\xi)|^2 \Re\,\psi(\tfrac{1}{4}+\tfrac{i\xi}{2})\,d\xi$$

Positivity of the left side is RH-equivalent.

---

## 3. Numerical Methods

### 3.1 Data

- **Zeta zeros:** First 90 verified zeros ($\gamma_1 = 14.1347$, $\gamma_{90} = 213.805$)
- **Precision:** mpmath 50 digits; NumPy double precision
- **Reproducibility:** All code in Python with pinned dependencies

### 3.2 Screw Function Computation

$\Psi(t) = \arg \xi(\tfrac{1}{2}+it)$ computed by **phase unwrapping**:

1. Evaluate $\xi(\tfrac{1}{2}+it)$ via mpmath
2. Wrapped phase $\phi_w(t) \in (-\pi,\pi]$
3. Unwrap jumps: if $\phi_w(t_i)-\phi_w(t_{i-1}) > \pi$, subtract $2\pi$
4. Grid: $t \in [0, 100]$, $dt = 0.05$ (2001 points)

### 3.3 Suzuki Kernel

$g(t) = -\Psi(t)$ is even. Kernel built by interpolation on $[-50, 50]$ with $dt = 0.1$:

$$G_g(t,u) = g(t-u) - g(t) - g(-u) + g(0)$$

### 3.4 Test Functions

**Weil test class target:** $\hat f(\pm\tfrac{1}{2}) = 0$

- **Hermite/Gaussian basis functions** are used as implementation probes and controls. They should not all be treated as admissible Weil-test functions without checking the Fourier-side vanishing conditions.
- **Modulated Gaussian candidates** are used for the explicit-formula checks. The current code enforces/assumes the boundary condition at $\pm\tfrac{1}{2}$ for the selected $\lambda=1$ experiment; this normalization should be independently reviewed before journal submission.

---

## 4. Results

### 4.1 Li Coefficients $\lambda_n \ge 0$

| $n$ | $\lambda_n$ |
|---|---|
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

**All positive** for this finite calculation — consistent with RH, but far weaker than Li's all-$n$ criterion.

---

### 4.2 Weil Explicit Formula

Selected test function: $f(t) = \tfrac{1}{2}(1-\cos(t/2))e^{-t^2}$ (modulated Gaussian, $\lambda=1$, using the current code's Fourier-side normalization).

| Component | Value |
|---|---|
| Left side $L(f)$ | 5.68304939 |
| Right side $R(f)$ | 5.67917472 |
| Difference | 0.00387467 |
| Relative error | **0.07%** |

**Sources of 0.07% error:**
- Finite number of zeros (90)
- Prime sum truncation at $e^{15} \approx 3.3\times 10^6$
- Gamma integral asymptotic for $\xi > 10$
- Finite-precision arithmetic

This is the strongest numerical check in the current paper. Other slower-decay or less controlled test functions in `results/d_cc_decomposition.json` do not match at this precision under the present truncation scheme, so the current evidence should be reported as a selected successful check rather than a general verification.

---

### 4.3 Suzuki Kernel Positivity

$Q(f) = \iint f(t)f(u)G_g(t,u)\,dt\,du$ on Weil test class:

| Scripted Test Family | $Q(f)$ | Result |
|---|---|---|
| Restricted random-combination run in `suzuki_validation.py` | Min $Q = -4.5\times 10^{-16}$ | 0/100 violations within numerical tolerance |

This is a useful reproducibility check, not a positivity proof. A broader exploratory script, `results/positivity_exploration.json`, produces many negative values outside the currently filtered/admissible family, so the next mathematical task is to formalize the test class and kernel normalization before using this as evidence.

---

### 4.4 Screw Function Monotonicity

Finite-differencing $\Psi'(t)$ yields 30 negative values (min $-31.4159$) out of 2001 points.

**Diagnosis:** Negative spikes occur near zeta zeros $\gamma_k$, where phase unwrapping and finite differencing are delicate. These spikes are consistent with a numerical artifact, but the monotonicity statement itself must be justified from Suzuki's theoretical framework rather than inferred from the finite-difference plot alone.

---

## 5. Discussion

### Scope
- **90 zeros** ($\gamma \le 213.8$)
- **Test families:** finite Hermite/Gaussian probes, selected modulated Gaussian explicit-formula checks, and random combinations from one scripted restricted family
- Strongest current result: one explicit-formula check at $0.07\%$ relative error

### Limitations
- Numerical methods cannot prove positivity for **all** functions in the test class
- Li coefficients use only 90 zeros (literature uses thousands)
- Weil verification currently has one strong matching test function; several other current truncation experiments fail or remain inconclusive
- Kernel positivity depends on the admissible test class and normalization, which need formal review

### Significance
This work provides:
1. Independent reproducible implementation of screw function and kernel
2. One term-by-term Weil formula check with quantified error
3. A documented positivity-testing workflow that can now be audited and strengthened

---

## 6. Conclusion

The project has a credible numerical-reproducibility contribution, but not a bridge proof. The current status is:

| Criterion | Result |
|---|---|
| Li coefficients $\lambda_n \ge 0$ | ✅ PASS ($n=1\dots15$) |
| Weil explicit formula | ✅ PASS for selected $\lambda=1$ test (0.07% error); other current tests are inconclusive/failing under truncation |
| Suzuki kernel positivity | ⚠️ PASS in one restricted script; broad exploratory tests expose negative cases requiring audit |
| $\Psi'(t) \ge 0$ | ⚠️ Finite-difference diagnostic only |

**Essential blockade remains:** Proving $Q(f) \ge 0$ for **all** valid test functions is equivalent to RH itself and requires a theoretical proof, not numerical verification.

---

## 7. Code Availability

All source code, results, and environment are packaged for repository release.

- **Key scripts:** `build_D_CC.py`, `suzuki_validation.py`, `positivity_test.py`
- **Results:** `results/suzuki_validation.json`, `results/d_cc_decomposition.json`

---

## References

1. Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann zeta-function," *J. London Math. Soc.* **108** (2023) 1448–1487. DOI: 10.1112/jlms.12785; arXiv:2206.03682
2. Xian-Jin Li, "The Positivity of a Sequence of Numbers and the Riemann Hypothesis," *J. Number Theory* **65** no. 2 (1997) 325–333. DOI: 10.1006/jnth.1997.2137
3. E. Bombieri & J.C. Lagarias, "Complements to Li's Criterion for the Riemann Hypothesis," *J. Number Theory* **77** no. 2 (1999) 274–287. DOI: 10.1006/jnth.1999.2392
4. A. Weil, "Sur les 'formules explicites' de la théorie des nombres premiers," *Comm. Sém. Math. Univ. Lund [Medd. Lunds Univ. Mat. Sem.]* Tome Supplémentaire (1952) 252–265
5. A.M. Odlyzko, "On the distribution of spacings between zeros of the zeta function," *Math. Comp.* **48** (1987) 273–308

---

## Appendix A: Computational Environment

| Package | Version |
|---|---|
| Python | 3.13.5 |
| NumPy | 2.3.3 |
| mpmath | 1.3.0 |
| SymPy | 1.14.0 |
| Standard library | — |

All code is MIT licensed and available at the repository.

---

*End of paper.*
