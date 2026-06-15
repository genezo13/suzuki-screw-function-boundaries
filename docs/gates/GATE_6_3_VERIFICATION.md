# Gate 6.3 Explicit Formula Verification

**Status**: numerical Weil target verified on admissible Gaussians; symbolic
zero-coupling reduction and positivity proof remain open.

## Current Result

The Gate 6.3 numerical target has been repaired. With the convention

```text
g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr,
h(r) = int g(u) exp(i*u*r) du,
```

the verified positive-ordinate explicit formula is

```text
2 sum_{gamma>0} h(gamma)
  = 2 h(i/2)
    + (1 / 2*pi) int h(r)[Re psi(1/4 + i*r/2) - log pi] dr
    - 2 sum_{n>=2} Lambda(n)/sqrt(n) g(log n).
```

For Gaussian test functions

```text
h_s(r) = exp(-r^2 / (2s^2)),
g_s(u) = s / sqrt(2*pi) exp(-s^2 u^2 / 2),
```

the identity is verified on the corrected first-90-zero fixture with balanced
relative residuals below `1e-30` at `s=2,5,8,12`; the widest displayed row,
`s=30`, is truncation-limited by the 90-zero fixture at `8.65e-13`. Here
`balanced relative residual` means
`|zero - (pole + arch - prime)| / max(|zero|, |pole + arch|, |prime|, 1)`.
The independently inferred prime coefficient is `2.0` at `s=1.0`, `s=1.5`,
and `s=2.0`.

## Data Correction

The pinned zero fixture is now
`data/fixtures/zeta_zeros_90.csv`, with
`gamma_90 = 219.06759634902137898567725659044`.

The earlier endpoint `213.80520946815828` was not the 90th positive ordinate
and should be treated only as a corrected data-integrity issue.

## Admissibility Correction

The previous table mixed admissible and inadmissible test families. This has
now been resolved:

| Family | Gate 6.3 status | Reason |
|---|---|---|
| Gaussian | Valid test family | Entire, even, and suitably decaying in horizontal strips. |
| Two-sided exponential | Invalid input | Not holomorphic at `r=0`; the contour-shift formula cannot evaluate `h(i/2)` in the required way. |
| Triangular compact support | Invalid input | Nonzero compact support is incompatible with analyticity. |

The former `gaussian_l1` near-match is not treated as a validation result. It
occurred in a width regime where the prime term was numerically negligible, so
it masked the earlier prime-side normalization problem.

## Gate 6.3 Status Update

| Component | Status | Evidence |
|---|---|---|
| Fourier convention | Verified | `results/weil_normalization_verification.json` |
| Prime coefficient | Verified | coefficient pin gives `2.0` at `s=1,1.5,2` |
| Pole term `2h(i/2)` | Verified numerically | included in the Gaussian identity checks |
| Archimedean term | Verified numerically | included in the Gaussian identity checks |
| Admissible test class | Partly defined | Gaussian class accepted; Hermite-Gaussian extension remains to test |
| Symbolic zero-coupling reduction | Open | no formal derivation from the project operators yet |
| Kernel positivity | Open | restricted positivity is numerical only; broader exploration has negative cases |

## Remaining Proof Obligations

1. Extend the verified explicit formula only inside admissible analytic test
   families.
2. Prove the symbolic zero-coupling reduction to the checked Weil target.
3. Define the Suzuki kernel space and normalization tightly enough to prove or
   reject positivity on the full admissible class.
4. Keep finite Li-coefficient positivity as a sanity check, not as the main
   evidence.
5. Do not upgrade this RH-equivalent criterion into an RH proof.

## Files

- `scripts/weil_normalization_admissibility.py` - current verification script
- `results/weil_normalization_verification.md` - human-readable result
- `results/weil_normalization_verification.json` - machine-readable result
- `data/fixtures/zeta_zeros_90.csv` - corrected zero fixture
- `data/fixtures/zeta_zeros_90_provenance.md` - fixture provenance
- `results/legacy_invalid_weil_rows.json` - preserved invalid-input table

## Conclusion

Gate 6.3 has a verified numerical target now: the term-by-term Weil explicit
formula is normalized correctly on admissible Gaussian tests. The proof gate is
still closed because the symbolic reduction and full positivity theorem are not
established.
