# LinkedIn Post

I have been developing a reproducibility-gated numerical research note around
Suzuki's screw-function criteria for the Riemann Hypothesis.

The goal is not to claim a proof. The goal is narrower: test RH-equivalent
positivity frameworks carefully enough to separate verified computations from
open mathematical obligations.

Current status:

- Suzuki's 2023 Journal of the London Mathematical Society paper checks out and
  gives a real screw-function route connected to Weil/Li-type positivity.
- The zero fixture has been corrected through the genuine 90th positive
  ordinate, `219.06759634902137898567725659044`.
- The Weil explicit-formula normalization is now verified on the admissible
  Gaussian class, with the prime coefficient pinned at `2`.
- The older exponential and triangular rows are no longer treated as failed
  computations; they are inadmissible inputs for this contour-shift identity.
- Finite Li coefficients remain positive in the local run, but only as a
  pipeline sanity check.
- Kernel positivity remains open: a narrow scripted family behaves well, while
  broader exploratory tests produce many negative cases.

The main conclusion is disciplined: this is not a solution of RH. It is a
verification-and-admissibility note that repairs the Weil normalization side and
keeps the kernel positivity problem honestly open.

I am sharing the manuscript, code, and result files to invite review from
analytic number theorists, computational mathematicians, and anyone experienced
with Weil positivity, Li's criterion, or Suzuki's screw-function framework.
