# Numerical Experiments on Suzuki Screw-Function RH Criteria: Explicit-Formula Normalization, Test-Function Admissibility, and Kernel-Positivity Obstructions

**Author:** Alberto Farinez  
**Version:** v0.1  
**Date:** June 15, 2026  
**Status:** verification and admissibility note; no RH proof claim

---

## Abstract

This note reports reproducible numerical experiments around RH-equivalent criteria associated with Suzuki's screw-function framework and resolves the Weil-normalization obstruction identified in earlier drafts. Finite Li-coefficient estimates are positive for `n = 1..15`, as expected, and are kept only as a pipeline sanity check. The substantive result concerns the Weil explicit formula: the correct term-by-term normalization is identified and verified to high precision on Gaussian test-function widths, including balanced relative residuals below `1e-30` at `s = 2, 5, 8, 12`; the widest displayed row, `s = 30`, is truncation-limited by the 90-zero fixture at `8.65e-13`. This pins the prime-side coefficient and the archimedean term unambiguously. The earlier discrepancies decompose into two causes. The exponential and triangular test functions are inadmissible, since the explicit formula requires test functions holomorphic in the strip `|Im r| <= 1/2 + delta`; those rows were invalid inputs, not failed computations. The single previously reported near-match sits at a width where the prime term is numerically negligible, so it masked rather than validated the implementation. A repair prescription on the admissible, entire, suitably decaying test class is given. Kernel positivity remains restricted and is not resolved here. The note therefore upgrades the Weil component from symptom mapping to identified cause with demonstrated repair, while the full positivity proof and kernel route remain open; no RH proof is claimed.

---

## 1. Purpose and Boundary

Suzuki's 2023 work introduces a screw function corresponding to the Riemann zeta-function and gives several criteria equivalent to RH, including an analog of Weil positivity or Li's criterion. This makes the framework a credible target for reproducible experimental mathematics.

This note does **not** claim to prove RH. Its explicit-formula component is now positive and reproducible: the correct term-by-term Weil normalization is identified and verified on the admissible Gaussian class. Its kernel-positivity component remains open: positivity holds only inside one hand-built family and fails under broader exploration.

---

## 2. Data and Reproducibility

The zero fixture has been corrected. The computations now use the genuine first 90 positive zeta-zero ordinates:

- Input fixture: `data/fixtures/zeta_zeros_90.csv`
- Provenance note: `data/fixtures/zeta_zeros_90_provenance.md`
- Range: `gamma_1 = 14.134725141734693790457251983562`
- Corrected endpoint: `gamma_90 = 219.06759634902137898567725659044`
- Main scripts: `scripts/regenerate_zeta_zeros_fixture.py`, `scripts/weil_normalization_admissibility.py`, `scripts/suzuki_validation.py`
- Main result files: `results/weil_normalization_verification.json`, `results/weil_normalization_verification.md`, `results/suzuki_validation.json`, `results/positivity_exploration.json`

The previous fixture ended at `213.80520946815828`, which is not the 90th ordinate. It has been replaced using `mpmath.zetazero(n)` and cross-checked against Odlyzko's first-100-zero table source listing.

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

## 7. Kernel Positivity Status

Two facts remain true and must be kept together:

- The restricted random-combination run in `scripts/suzuki_validation.py` reports `0/100` negative trials, with minimum `Q approx -4.49e-16`, consistent with non-negativity at floating-point precision in one hand-built family.
- The broader exploration in `results/positivity_exploration.json` reports `162/200` negative random trials.

This note does not resolve kernel positivity. The next kernel gate is to define the admissible space and kernel normalization tightly enough that positivity can be proved or rejected on the full class.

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

## 10. Remaining Work

1. Keep the explicit-formula verification restricted to admissible, entire, suitably decaying test functions.
2. Extend the admissible class from Gaussians to Hermite-Gaussian or other analytic families.
3. Rework kernel positivity on the same admissible-function footing.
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
