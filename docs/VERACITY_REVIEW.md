# Veracity Review: Suzuki Screw-Function Obstruction Note

Date: June 15, 2026

## Bottom Line

The Suzuki reference is real, relevant, and should be cited in its published
Journal of the London Mathematical Society form. The project is worth developing
as a reproducible numerical note, but the current evidence supports an
obstruction-mapping paper, not a positive RH-bridge paper.

The public claim should be:

> Finite Li positivity is reproduced as a sanity check. Naive Weil-form and
> kernel-positivity implementations expose normalization, convergence, and
> admissibility obstructions inside Suzuki's screw-function framework.

## Confirmed

- Suzuki (2023) exists, is published, and introduces a screw function
  corresponding to the Riemann zeta-function.
- The Suzuki abstract explicitly describes several RH-equivalent conditions,
  including an analog of Weil positivity or Li's criterion.
- The first fifteen finite Li-coefficient estimates in
  `results/suzuki_validation.json` are positive.
- `results/d_cc_decomposition.json` contains one close Weil explicit-formula
  row: `gaussian_l1`, relative error about 0.068%.
- `results/weil_scaling_audit.md` diagnoses that close row as a Gaussian-width
  crossing: neighboring `lambda=0.9` and `lambda=1.1` rows already fail at
  `13.497024%` and `11.581182%` relative error.
- The same table contains eight neighboring failures with relative errors from
  about 35% to 170%; these must stay quarantined until repaired or excluded.
- The restricted random-combination run in `results/suzuki_validation.json`
  reports 0/100 negative trials, with minimum `Q` at numerical roundoff scale.
- The broader positivity exploration reports 162/200 negative random trials.

## Corrected Or Demoted Claims

- Do not say "comprehensive validation" or "all computable RH-equivalent
  criteria pass." Say "selected numerical experiments."
- Do not publish the full Weil table as if readers should ignore eight bad rows.
  Move it to `docs/WEIL_TABLE_AUDIT.md` and keep only the close row plus the
  scaling diagnosis in the main note.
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

1. Experimental Mathematics is the best eventual journal target if the paper is
   framed as obstruction mapping with code, data, and explicit limitations.
2. arXiv should wait until the Weil table is repaired or the negative-results
   framing is fully explicit.
3. Mathematics of Computation only after certified error bounds, stronger
   computational scale, and a more formal algorithmic/error analysis.
4. Journal of Number Theory only after a new theorem or materially stronger
   analytic-number-theory contribution.
5. Google Scholar is not a publication venue; it indexes papers hosted by
   publishers, repositories, preprint servers, and scholarly websites.
