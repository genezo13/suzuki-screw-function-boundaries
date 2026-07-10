# Numerical Calibration of the Weil-Suzuki Identity: Explicit-Formula Normalization and Exact Screw-Function Implementation

**Author:** Alberto Farinez
**Date:** July 10, 2026
**Status:** reproducible calibration manuscript; no new theorem and no RH proof claim

---

## Abstract

We report a reproducible numerical calibration of two established constructions related to the Riemann hypothesis: the Weil explicit formula and Suzuki's screw-function realization of the Weil quadratic form. First, under the Fourier convention `g(u)=(1/2pi) int h(r)e^(-iur)dr`, the positive-ordinate Weil formula is reproduced on entire Gaussian test functions, including the prime coefficient `2`, with balanced relative residuals below `1e-30` on the high-precision widths. Second, we correct a material implementation error in earlier repository versions: Suzuki's continuous even function `Psi(t)` is not the unwrapped argument of `xi(1/2+it)` and is not `pi*N(t)`. We implement Suzuki's arithmetic definition of `g=-Psi`, construct the projected finite-interval operator `G_a=P_a G P_a`, and independently compare `<G_a Dv,Dv>` with the spectral Weil form for compactly supported cosine windows. Using Odlyzko's first 100,000 positive zero ordinates, the two sides agree to approximately `1e-10` balanced relative error for `a=0.5,1.0,1.5`. The former claims of `162/200` negative kernel trials and `819` negative eigenvalues are withdrawn because they tested the wrong function and lacked a reproducible generator. The present work therefore calibrates a published identity rather than proving positivity. The genuine open bridge is Suzuki's 2026 uniform-on-compact limit for characteristic functions of self-adjoint extensions; no part of that limit is proved here.

---

## 1. Purpose and Boundary

Suzuki's 2023 paper introduces a continuous function associated with the Riemann zeta-function and proves several conditions equivalent to RH. His 2026 preprint develops the corresponding Weil quadratic form, projected integral operator, Friedrichs extension, and a conjectural operator limit that would imply RH.

This manuscript makes no RH proof claim and no claim of a new equivalence. Its contribution is computational and corrective:

1. preserve the verified Weil explicit-formula normalization;
2. replace the incorrect phase/step-function kernel with Suzuki's actual continuous arithmetic function;
3. reproduce the published identity `<G_a Dv,Dv>=W(v*v~)` through independent arithmetic-kernel and zero-spectral calculations;
4. state precisely what remains open.

---

## 2. Correction of the Earlier Kernel Experiment

Earlier repository scripts defined `Psi(t)` as either the unwrapped argument of `xi(1/2+it)` or the zero-counting step function `pi*N(t)`. Those are not Suzuki's `Psi`. The resulting derivative spikes, random quadratic-form counts, and discretized eigenvalues therefore do not test Suzuki's theorem.

The following values are withdrawn from the scientific argument:

- `0/100` negative trials in a restricted scripted family;
- `162/200` negative trials in the saved broad exploration;
- `819` negative eigenvalues in the saved discretization;
- the finite-difference value near `-10*pi`;
- any conclusion that these values establish a boundary of Suzuki positivity.

The underlying records remain in the repository with explicit invalidation metadata. No replacement positivity claim is made.

---

## 3. Data and Reproducibility

The public repository is:

https://github.com/genezo13/suzuki-screw-function-boundaries

Primary inputs:

- `data/fixtures/zeta_zeros_90.csv`: 90 high-precision ordinates generated with `mpmath.zetazero`;
- `data/fixtures/odlyzko_zeros_100k.txt.gz`: Odlyzko's first 100,000 ordinates, source accuracy about `3e-9`;
- `scripts/weil_normalization_admissibility.py`: Gaussian explicit-formula verification;
- `scripts/suzuki_screw_exact.py`: exact arithmetic screw function;
- `scripts/suzuki_operator_2026.py`: projected operator diagnostics;
- `scripts/weil_screw_identity_verification.py`: independent identity calibration.

Environment:

| Package | Version |
|---|---|
| Python | 3.13.5 |
| NumPy | 2.3.3 |
| mpmath | 1.3.0 |
| SymPy | 1.14.0 |

The Odlyzko fixture is byte-identical to the public source archive. The 90-zero fixture agrees with a fresh 80-digit regeneration to within `4.8e-30` in absolute ordinate difference.

---

## 4. Weil Explicit-Formula Calibration

The Fourier convention is

```text
g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr,
h(r) = int g(u) exp(i*u*r) du.
```

For even admissible `h`, the positive-ordinate formula is

```text
2 sum_{gamma>0} h(gamma)
  = 2 h(i/2)
    + (1 / 2*pi) int h(r)[Re digamma(1/4+i*r/2)-log pi] dr
    - 2 sum_{n>=2} Lambda(n)/sqrt(n) g(log n).
```

For `h_s(r)=exp(-r^2/(2s^2))`, the transform is `g_s(u)=s/sqrt(2pi) exp(-s^2u^2/2)`.

| `s` | zero side | pole + arch | prime term | balanced relative residual |
|---:|---:|---:|---:|---:|
| 2 | `2.85130376034000532e-11` | `0.40878466013120442` | `0.408784660102691382` | `4.73825971991e-41` |
| 5 | `0.0370825834626389645` | `0.0419027086721473171` | `0.00482012520950835259` | `9.75561871524e-33` |
| 8 | `0.500227717535708843` | `0.500228375620029388` | `6.58084320545613203e-7` | `4.05884566366e-32` |
| 12 | `1.81005885169290729` | `1.81005885169291174` | `4.44681530904470377e-15` | `1.92794610427e-32` |

The prime coefficient is independently recovered as `2.0` at `s=1,1.5,2`. Recalculation at 50, 80, and 100 decimal digits preserves the displayed residuals. This confirms the implementation of a standard identity; it is not a new number-theoretic theorem.

---

## 5. Suzuki's Continuous Arithmetic Function

For `t>=0`, Suzuki defines `g(t)=-Psi(t)` by

```text
g(t) = -4(exp(t/2)+exp(-t/2)-2)
       + sum_{n<=exp(t)} Lambda(n)/sqrt(n) (t-log n)
       - t/2 (digamma(1/4)-log pi)
       - 1/4 (zeta(2,1/4)-exp(-t/2) Phi(exp(-2t),2,1/4)),
```

extended evenly to the real line. The implementation also uses Suzuki's convergent local expansion, which isolates the `|t| log|t|` cusp. Across `t=0.1,1,2,3`, the maximum direct-versus-series difference is `9.10e-14`; at `t<=2`, agreement is better than `1e-50` at the working precision.

Let `G` be convolution by `g`, and let `P_a` project onto the zero-mean subspace of `L^2(-a,a)`. The finite-interval operator is

```text
G_a = P_a G P_a.
```

Weighted discretizations at `101`, `201`, and `401` points for `a=0.5,1.0,1.5` have self-adjointness errors below `2e-18`, projection errors below `2e-15`, and agreement between the convolution and full Krein-kernel quadratic forms below `6e-17`.

---

## 6. Weil-Suzuki Identity Calibration

For

```text
v_a(x)=cos(pi*x/(2a)), |x|<=a,
v_a(x)=0,              |x|>a,
```

we have `v_a in H_0^1(-a,a)`. Its Fourier transform is

```text
vhat_a(r) = 2k cos(ar)/(k^2-r^2),  k=pi/(2a),
```

with removable values at `r=+/-k`. Its derivative autocorrelation is available in closed form, reducing the arithmetic kernel calculation to one dimension and preserving the logarithmic cusp of `g`.

The checked published identity is

```text
<G_a Dv_a,Dv_a> = W(v_a*v_a~).
```

| `a` | arithmetic kernel | 90-zero spectral | 100k-zero spectral | balanced relative difference |
|---:|---:|---:|---:|---:|
| 0.5 | `0.00161150670545119433` | `0.00161072906670530554` | `0.00161150670497792973` | `2.94e-10` |
| 1.0 | `1.25345653484271558e-4` | `1.25165080811180825e-4` | `1.25345653496621468e-4` | `9.85e-11` |
| 1.5 | `1.92042003067033817e-4` | `1.91960622027233566e-4` | `1.92042003138202496e-4` | `3.71e-10` |

The 90-to-100,000-zero change is much larger than the final arithmetic-versus-spectral difference, showing why the deeper fixture is necessary for this compactly supported family. The remaining discrepancy is consistent with zero truncation, source precision, and endpoint convergence of the local expansion.

This result reproduces Suzuki's Proposition 3.1 and the 2026 operator identity. It does not prove the identity anew and does not prove positivity for all test functions.

---

## 7. Gate 6.3 Status

The earlier project question was whether a zero-coupling object could reproduce the Weil form. After removing the unsupported conic and residue corrections, the correct base is now explicit:

```text
Q_CC^0(v) := <G_a Dv,Dv> = W(v*v~).
```

Thus the identity target can be met exactly by importing Suzuki's established operator. This closes the normalization and implementation subgate, but it does not create a new project-derived bridge: the imported equality is already part of the Weil-Suzuki framework.

The remaining proof obligation is not another normalization. It is a new analytic argument that forces the required positivity or establishes Suzuki's operator limit.

---

## 8. The Genuine Open Bridge

Suzuki's 2026 construction gives entire functions `W(a,theta;z)` whose zeros are real because they are spectra of self-adjoint extensions. His Corollary 1.6 states that RH would follow if one can choose `theta(a)` and a nonvanishing normalization `exp(phi(a,z))` such that

```text
exp(phi(a,z)) W(a,theta(a);z)
  -> z^2 xi(1/2-iz)/xi'(1/2-iz)
```

uniformly on every compact subset of the complex plane as `a->infinity`.

This is an actual bridge: the approximants have real zeros, and sufficiently controlled compact convergence would transfer the required zero structure. It is also entirely open. The difficult term is the arithmetic contribution of the primes as the interval grows.

The next research version should therefore:

1. solve the finite Fredholm equations defining the deficiency vectors;
2. construct `W(a,theta;z)` without fitting to known zeros;
3. choose `theta(a)` and any normalization by an a priori analytic rule;
4. test compact convergence on complex grids with precision, interval, and discretization controls;
5. seek analytic bounds for the prime contribution strong enough to prove convergence.

---

## 9. Conclusion

The project now has a correct computational base. The Weil explicit formula is normalized, Suzuki's actual continuous screw function is implemented, the projected operator is self-adjoint to numerical precision, and the published Weil-Suzuki identity is reproduced independently to about `1e-10` relative error on three finite-interval tests.

This is meaningful repair and calibration, not progress toward a proof by itself. The previous kernel-obstruction narrative is withdrawn. The only current bridge with a stated implication to RH is Suzuki's 2026 uniform-limit problem, and future work should concentrate there rather than return to Stern-Brocot, mod-24 spectral fitting, or phase-based kernels.

---

## References

1. Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann zeta-function," *Journal of the London Mathematical Society* **108** no. 4 (2023), 1448-1487. DOI: 10.1112/jlms.12785; arXiv:2206.03682.
2. Masatoshi Suzuki, "Weil's quadratic form via the screw function," arXiv:2606.09096, 2026.
3. Xian-Jin Li, "The Positivity of a Sequence of Numbers and the Riemann Hypothesis," *Journal of Number Theory* **65** no. 2 (1997), 325-333.
4. Enrico Bombieri and Jeffrey C. Lagarias, "Complements to Li's Criterion for the Riemann Hypothesis," *Journal of Number Theory* **77** no. 2 (1999), 274-287.
5. Andre Weil, "Sur les formules explicites de la theorie des nombres premiers," *Comm. Sem. Math. Univ. Lund*, Tome Supplementaire (1952), 252-265.
6. Andrew M. Odlyzko, "Tables of zeros of the Riemann zeta function," https://www-users.cse.umn.edu/~odlyzko/zeta_tables/index.html.
7. Andrew M. Odlyzko, "On the distribution of spacings between zeros of the zeta function," *Mathematics of Computation* **48** no. 177 (1987), 273-308.
