# LinkedIn Post

I have been developing a reproducibility-gated numerical research note around
Suzuki's screw-function criteria for the Riemann Hypothesis.

The goal is not to claim a proof. The goal is narrower and more useful right
now: build a transparent computational map around known RH-equivalent positivity
frameworks, then let the data show where the path holds and where it breaks.

Current status:

- Suzuki's 2023 Journal of the London Mathematical Society paper checks out and
  gives a real screw-function route connected to Weil/Li-type positivity.
- The first fifteen finite Li-coefficient estimates are positive in our run,
  which is a useful sanity check but not a new result.
- One Weil explicit-formula row matches to about 0.068% relative error, but a
  scaling audit now suggests it is a Gaussian-width crossing rather than a
  stable validation.
- Eight neighboring Weil-form tests currently fail under the same implementation
  and are now quarantined as a normalization/truncation audit.
- Kernel positivity is also not established: a narrow scripted family behaves
  well, while broader exploratory tests produce many negative cases.

The main conclusion is disciplined: this is an obstruction map, not a solution
of RH. The next gate is mathematical, not cosmetic: formalize the admissible
test class, repair or reject the Weil normalization, align the kernel with the
Weil form, and only then ask whether a positivity bridge remains.

I am sharing the manuscript, code, and result files to invite review from
analytic number theorists, computational mathematicians, and anyone experienced
with Weil positivity, Li's criterion, or Suzuki's screw-function framework.

Feedback especially welcome on whether these obstructions are repairable, or
whether the computations are pointing toward a better formulation.
