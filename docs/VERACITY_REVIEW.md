# Veracity Review: Suzuki Screw-Function Boundary Manuscript

Date: June 15, 2026

## Bottom Line

The Suzuki reference is real, relevant, and should be cited in its published
Journal of the London Mathematical Society form. The current project is best
framed as a reproducible boundary-mapping manuscript: the explicit formula
normalization is verified on the admissible Gaussian class, while the tested
kernel positivity route fails broadly outside a narrow scripted family.

The public claim should be:

> Finite Li positivity is reproduced as a sanity check. The Weil explicit
> formula is normalized and verified on admissible Gaussian test functions. The
> exponential and triangular families are inadmissible for this contour-shift
> identity. The current kernel normalization is not robustly positive in
> broader exploratory tests. No RH proof is claimed.

## Confirmed

- Suzuki (2023) exists, is published, and introduces a screw function
  corresponding to the Riemann zeta-function.
- The Suzuki abstract explicitly describes several RH-equivalent conditions,
  including an analog of Weil positivity or Li's criterion.
- The first 90 positive zero ordinates fixture has been corrected; `gamma_90`
  is now `219.06759634902137898567725659044`.
- `results/weil_normalization_verification.md` verifies the corrected
  explicit-formula normalization on Gaussian widths `s=2,5,8,12,20,30`.
- The prime coefficient is pinned at `2.0` for `s=1,1.5,2`.
- The old exponential and triangular rows are invalid inputs, not evidence
  against the repaired formula.
- The restricted random-combination kernel run reports `0/100` negative trials,
  with minimum `Q` at numerical roundoff scale.
- The broader positivity exploration reports `162/200` negative random trials,
  minimum `Q = -14.108775068623805`, and a discretized operator with `819`
  negative eigenvalues.
- The Odlyzko first-100,000-zero fixture has been added for wide-Gaussian scale
  auditing, but its public source accuracy is about `3e-9`, so it is not a
  `1e-28` precision certificate.

## Corrected Or Demoted Claims

- Do not describe the old `gaussian_l1` crossing as a validation result.
- Do not describe the old exponential/triangular rows as current Weil failures;
  they are inadmissible inputs.
- Do not present the Suzuki kernel as proven positive semi-definite. The broader
  file `results/positivity_exploration.json` reports many negative exploratory
  trials, so the current kernel route is a mapped empirical obstruction.
- Do not state that the Odlyzko 100k sweep proves `1e-28` residuals; the source
  table is not accurate enough for that claim.
- Do not upgrade any RH-equivalent criterion into an RH proof.

## Bibliography Fixes Applied

- Suzuki upgraded to the published JLMS citation with DOI `10.1112/jlms.12785`.
- Li corrected to: "The Positivity of a Sequence of Numbers and the Riemann
  Hypothesis," Journal of Number Theory 65(2), 325-333, DOI
  `10.1006/jnth.1997.2137`.
- Bombieri--Lagarias corrected to pages 274-287 and DOI
  `10.1006/jnth.1999.2392`.
- Weil corrected to the Lund proceedings citation, pages 252-265.
- Odlyzko table source added for the zero fixture provenance and for the
  source-limited first-100,000-zero scale audit.

## Venue Recommendation

1. arXiv is reasonable after the current deep-audit pass if the manuscript is
   framed as boundary mapping and keeps the no-proof boundary explicit.
2. Experimental Mathematics remains the best eventual journal target if the
   kernel-boundary narrative is sharpened into a compact computational note.
3. Mathematics of Computation requires certified error bounds and stronger
   computational scale.
4. Journal of Number Theory likely requires a new theorem or a materially
   stronger analytic-number-theory contribution.
5. Google Scholar is not a publication venue; it indexes papers hosted by
   publishers, repositories, preprint servers, and scholarly websites.
