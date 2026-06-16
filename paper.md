# Empirical Boundaries of Kernel Positivity and Test-Function Admissibility in Suzuki's Screw-Function Framework

**Author:** Alberto Farinez  
**Date:** June 15, 2026  
**Status:** reproducible boundary-mapping manuscript; no RH proof claim

---

## Abstract

We present reproducible numerical experiments on explicit-formula normalization and kernel positivity conditions within Suzuki's screw-function framework for the Riemann zeta-function. The Weil explicit-formula target is verified on an admissible class of entire, rapidly decaying Gaussian test functions, with balanced relative residuals below `1e-30` on the high-precision rows `s = 2, 5, 8, 12`. A larger Odlyzko first-100,000-zero fixture is added as a truncation and scaling audit for wider Gaussians; because that public table is advertised as accurate to about `3e-9`, it is not used as a `1e-28` precision certificate. The earlier exponential and triangular discrepancies are explained by admissibility failure: the explicit formula requires test functions holomorphic in the strip `|Im r| <= 1/2 + delta`, whereas the exponential family has a kink at the origin and nonzero compactly supported triangular functions cannot be analytic. The main negative finding is empirical: kernel positivity holds in one narrow scripted family but fails broadly in exploratory tests, including `162/200` negative random trials and a discretized operator with many negative eigenvalues. These computations map a practical boundary for the present approach. Under the tested kernel normalization and standard families, the current construction does not supply a positive-definite bridge to the Riemann Hypothesis; any future proof route through this framework requires a structurally constrained analytic family or a corrected kernel normalization with an actual positivity theorem. No RH proof is claimed.

---

## 1. Purpose and Boundary

Suzuki's 2023 work introduces a screw function corresponding to the Riemann zeta-function and gives several criteria equivalent to RH, including an analog of Weil positivity or Li's criterion. This makes the framework a credible target for reproducible experimental mathematics.

This manuscript does **not** claim to prove RH. It records two separable outcomes:

1. The explicit-formula normalization is positive and reproducible on the admissible Gaussian class.
2. Kernel positivity is the current empirical boundary: it survives a narrow hand-built family but fails under broader exploratory tests.

The contribution is therefore a boundary map for the current computational route, not a bridge theorem.

---

## 2. Data and Reproducibility

The zero fixture has been corrected. The computations now use the genuine first 90 positive zeta-zero ordinates:

- Input fixture: `data/fixtures/zeta_zeros_90.csv`
- Provenance note: `data/fixtures/zeta_zeros_90_provenance.md`
- Range: `gamma_1 = 14.134725141734693790457251983562`
- Corrected endpoint: `gamma_90 = 219.06759634902137898567725659044`
- Public code repository: https://github.com/genezo13/suzuki-screw-function-boundaries
- Scale-audit fixture: `data/fixtures/odlyzko_zeros_100k.txt.gz`
- Main scripts: `scripts/regenerate_zeta_zeros_fixture.py`, `scripts/weil_normalization_admissibility.py`, `scripts/weil_odlyzko_100k_sweep.py`, `scripts/suzuki_validation.py`
- Main result files: `results/weil_normalization_verification.json`, `results/weil_normalization_verification.md`, `results/weil_odlyzko_100k_sweep.json`, `results/weil_odlyzko_100k_sweep.md`, `results/suzuki_validation.json`, `results/positivity_exploration.json`

The previous fixture ended at `213.80520946815828`, which is not the 90th ordinate. It has been replaced using `mpmath.zetazero(n)` and cross-checked against Odlyzko's first-100-zero table source listing.

For wide Gaussian scale checks, the public Odlyzko first-100,000-zero table was also added. This fixture removes the first-90-zero truncation bottleneck for `s = 30, 50, 75, 100`, with observed balanced relative residuals from approximately `3.30e-12` down to `1.46e-13`. Because Odlyzko's table index advertises the first-100,000-zero file as accurate only to about `3e-9`, this run is used as a scaling audit rather than as a high-precision residual certificate.

Environment recorded during the run:

| Package | Version |
|---|---|
| Python | 3.13.5 |
| NumPy | 2.3.3 |
| mpmath | 1.3.0 |
| SymPy | 1.14.0 |

---

## 3. Explicit-Formula Convention

The verified Fourier convention is

```text
g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr,
h(r) = int g(u) exp(i*u*r) du.
```

Under this convention, the positive-ordinate form tested here is

```text
2 sum_{gamma>0} h(gamma)
  = 2 h(i/2)
    + (1 / 2*pi) int h(r) [Re psi(1/4 + i*r/2) - log pi] dr
    - 2 sum_{n>=2} Lambda(n)/sqrt(n) g(log n).
```

The three right-hand groups are the pole term, the archimedean integral, and the prime-power sum. The prime coefficient is `2`.

---

## 4. Gaussian Verification

For

```text
h_s(r) = exp(-r^2 / (2s^2)),
g_s(u) = s / sqrt(2*pi) * exp(-s^2 u^2 / 2),
```

the identity is verified on the corrected first-90-zero fixture with prime powers through `200000`.

| `s` | zero side | pole + arch | prime term | balanced relative residual |
|---:|---:|---:|---:|---:|
| 2 | `2.85130376034000532e-11` | `0.40878466013120442` | `0.408784660102691382` | `4.73825971991e-41` |
| 5 | `0.0370825834626389645` | `0.0419027086721473171` | `0.00482012520950835259` | `9.75561871524e-33` |
| 8 | `0.500227717535708843` | `0.500228375620029388` | `6.58084320545613203e-7` | `4.05884566366e-32` |
| 12 | `1.81005885169290729` | `1.81005885169291174` | `4.44681530904470377e-15` | `1.92794610427e-32` |
| 20 | `5.92186759948766063` | `5.92186759948766063` | `1.45098181220793866e-41` | `2.37448668326e-27` |
| 30 | `12.8590819471825743` | `12.8590819471936988` | `1.4901501749139519e-93` | `8.65107370495e-13` |

Here "balanced relative residual" means `|zero - (pole + arch - prime)| / max(|zero|, |pole + arch|, |prime|, 1)`. The widest row is limited by 90-zero truncation. The narrower rows show that the normalization itself is stable to high precision.

The prime coefficient was pinned independently by the narrow-width regime:

| `s` | inferred coefficient `(pole+arch-zero)/bare_prime` |
|---:|---:|
| 1.0 | `2.0` |
| 1.5 | `2.0` |
| 2.0 | `2.0` |

There is no missing global constant.

---

## 5. Admissibility Criterion

The formula requires `h` to be even and holomorphic in a strip at least as wide as `|Im r| <= 1/2 + delta`, with suitable decay. This is not a cosmetic condition: the pole term evaluates `h(i/2)`.

| Family | Status | Reason |
|---|---|---|
| Gaussian `exp(-r^2 / 2s^2)` | Admissible | Entire, even, and suitably decaying in horizontal strips. |
| Two-sided exponential `exp(-a |r|)` | Inadmissible | Not analytic at `r = 0`; `h(i/2)` is not defined by the needed contour shift. |
| Triangular compact support | Inadmissible | A nonzero compactly supported function cannot be analytic; its transform is slowly decaying and oscillatory. |

The earlier exponential and triangular rows were therefore invalid inputs for this explicit formula. They should be removed from the main test set rather than tuned.

---

## 6. Earlier Gaussian Crossing

The previous `gaussian_l1` near-match is no longer treated as evidence. It sits in a wide-width regime where the prime term is effectively absent, so the wrong prime-side implementation was masked. The corrected computation resolves the issue by using the true Fourier transform `g_s(u)` and the coefficient `2`.

---

## 7. Empirical Boundaries of Kernel Positivity

The central unresolved requirement in this route is kernel positivity. The present computations isolate that requirement as the primary failure point of the current methodology.

Two diagnostic regimes must be kept together:

- The restricted random-combination run in `scripts/suzuki_validation.py` reports `0/100` negative trials, with minimum `Q approx -4.49e-16`, consistent with non-negativity at floating-point precision in one hand-built family.
- The broader exploration in `results/positivity_exploration.json` reports `162/200` negative random trials, with minimum `Q = -14.108775068623805`.
- The same exploratory file reports a discretized operator spectrum with minimum eigenvalue `-308.74588526021284` and `819` negative eigenvalues.

These outcomes do not disprove Suzuki's RH-equivalent criteria. They do show that the current kernel normalization and standard exploratory families do not produce a robust positive-definite object. Positivity appears confined to a narrow scripted regime, while broader numerical exploration finds negative evaluations. The next step is therefore analytic, not merely computational: either identify a structurally constrained admissible family for which positivity can be proved, or revise the kernel normalization and repeat the boundary test.

---

## 8. Li Coefficients

The finite Li-coefficient estimates remain positive for `n = 1..15`:

| `n` | `lambda_n` |
|---:|---:|
| 1 | 0.01979243 |
| 2 | 0.07913265 |
| 3 | 0.17790954 |
| 4 | 0.31593843 |
| 5 | 0.49296176 |
| 6 | 0.70865008 |
| 7 | 0.96260336 |
| 8 | 1.25435250 |
| 9 | 1.58336114 |
| 10 | 1.94902775 |
| 11 | 2.35068792 |
| 12 | 2.78761691 |
| 13 | 3.25903241 |
| 14 | 3.76409754 |
| 15 | 4.30192402 |

Interpretation: this remains a pipeline sanity check, not a new result.

---

## 9. Gate 6.3 Relation

The verified identity is the term-by-term Weil form required at zero coupling: pole contribution, archimedean integral, and prime-power sum are now reproduced numerically on admissible test functions. This discharges the numerical target for Gate 6.3. The symbolic zero-coupling reduction remains the analytic obligation.

---

## 10. Conclusion and Remaining Work

This study validates the Weil normalization mechanics within Suzuki's framework and separates admissible from inadmissible test-function families. It also maps the current kernel-positivity obstruction: under the tested kernel normalization and standard exploratory families, positivity is not robust. That negative result redirects the project from larger numerical sweeps toward the analytic search for a non-standard positive family or a corrected kernel identity.

1. Keep the explicit-formula verification restricted to admissible, entire, suitably decaying test functions.
2. Extend the admissible class from Gaussians to Hermite-Gaussian or other analytic families.
3. Rework kernel positivity on the same admissible-function footing and treat the `162/200` exploratory failure rate as the baseline obstruction to beat.
4. Preserve finite Li positivity as a sanity check only.
5. Do not upgrade any RH-equivalent criterion into an RH proof.

---

## References

1. Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann zeta-function," *Journal of the London Mathematical Society* **108** no. 4 (2023), 1448-1487. DOI: 10.1112/jlms.12785; arXiv:2206.03682.
2. Xian-Jin Li, "The Positivity of a Sequence of Numbers and the Riemann Hypothesis," *Journal of Number Theory* **65** no. 2 (1997), 325-333. DOI: 10.1006/jnth.1997.2137.
3. Enrico Bombieri and Jeffrey C. Lagarias, "Complements to Li's Criterion for the Riemann Hypothesis," *Journal of Number Theory* **77** no. 2 (1999), 274-287. DOI: 10.1006/jnth.1999.2392.
4. Andre Weil, "Sur les 'formules explicites' de la theorie des nombres premiers," *Comm. Sem. Math. Univ. Lund [Medd. Lunds Univ. Mat. Sem.]* Tome Supplementaire (1952), 252-265.
5. Andrew M. Odlyzko, "Tables of zeros of the Riemann zeta function," https://www-users.cse.umn.edu/~odlyzko/zeta_tables/index.html.
6. Andrew M. Odlyzko, "On the distribution of spacings between zeros of the zeta function," *Mathematics of Computation* **48** no. 177 (1987), 273-308.
7. Xavier Gourdon, "The $10^{13}$ first zeros of the Riemann Zeta function, and zeros computation at very large height," unpublished manuscript, 2004.
