# Veracity Review: Suzuki Screw-Function Numerical Note

Date: June 15, 2026

## Bottom Line

The Suzuki reference is real, relevant, and should be cited in its published
Journal of the London Mathematical Society form. The project is defensible as a
reproducible numerical note, but not as a proof or complete validation of
Suzuki's RH-equivalent criteria.

The public claim should be:

> Numerical experiments around Suzuki/Weil/Li RH-equivalent positivity criteria
> are consistent with the framework, with one strong selected Weil-form check,
> but the full positivity proof remains open and RH-equivalent.

## Confirmed

- Suzuki (2023) exists, is published, and introduces a screw function
  corresponding to the Riemann zeta-function.
- The Suzuki abstract explicitly describes several RH-equivalent conditions,
  including an analog of Weil positivity or Li's criterion.
- The first fifteen finite Li-coefficient estimates in
  `results/suzuki_validation.json` are positive.
- `results/d_cc_decomposition.json` contains one strong selected Weil
  explicit-formula match: `gaussian_l1`, relative error about 0.068%.
- The restricted random-combination run in `results/suzuki_validation.json`
  reports 0/100 negative trials, with minimum `Q` at numerical roundoff scale.

## Corrected Or Demoted Claims

- Do not say "comprehensive validation" or "all computable RH-equivalent
  criteria pass." Say "selected numerical experiments."
- Do not state the Weil identity is generally verified. Only one selected test
  case currently matches at high accuracy; several other entries in
  `results/d_cc_decomposition.json` have large relative error under the present
  truncation.
- Do not present the kernel as proven positive semi-definite. The broader file
  `results/positivity_exploration.json` reports many negative exploratory
  trials, so the admissible test class and normalization need audit.
- Treat finite-difference screw-function derivative spikes as diagnostics, not
  as proof of distributional monotonicity.

## Bibliography Fixes Applied

- Suzuki upgraded to the published JLMS citation with DOI `10.1112/jlms.12785`.
- Li corrected to: "The Positivity of a Sequence of Numbers and the Riemann
  Hypothesis," Journal of Number Theory 65(2), 325-333, DOI
  `10.1006/jnth.1997.2137`.
- Bombieri--Lagarias corrected to pages 274-287 and DOI
  `10.1006/jnth.1999.2392`.
- Weil corrected to the Lund proceedings citation, pages 252-265.

## Venue Recommendation

1. arXiv first, after the cautious title and claim-language cleanup.
2. Experimental Mathematics next, if the paper is framed as experimental
   mathematics with code, data, and explicit limitations.
3. Mathematics of Computation only after certified error bounds, stronger
   computational scale, and a more formal algorithmic/error analysis.
4. Journal of Number Theory only after a new theorem or materially stronger
   analytic-number-theory contribution.
5. Google Scholar is not a publication venue; it indexes papers hosted by
   publishers, repositories, preprint servers, and scholarly websites.

