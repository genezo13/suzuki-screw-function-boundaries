# LinkedIn Post

I have been developing a reproducibility-gated numerical research note around
Suzuki's screw-function criteria for the Riemann Hypothesis.

The goal is not to claim a proof. The goal is narrower and, I think, more
useful: build a transparent computational bridge around known RH-equivalent
positivity frameworks, then let the data show where the path holds and where it
breaks.

Current status:

- Suzuki's 2023 Journal of the London Mathematical Society paper checks out and
  gives a real screw-function route connected to Weil/Li-type positivity.
- The first fifteen finite Li-coefficient estimates are positive in our run.
- One selected Weil explicit-formula test matches to about 0.07% relative error.
- Broader tests show exactly why caution is needed: positivity is not proven,
  and some exploratory cases need audit.

The main conclusion is disciplined: this is a reproducible numerical note, not
a solution of RH. The next gate is mathematical, not cosmetic: formalize the
admissible test class, align the kernel normalization with the Weil form, and
prove positivity on the full class.

I am sharing the manuscript, code, and result files to invite review from
analytic number theorists, computational mathematicians, and anyone experienced
with Weil positivity, Li's criterion, or Suzuki's screw-function framework.

Feedback especially welcome on whether this bridge is worth deepening, or
whether the computations are pointing us toward a better formulation.

