# Gate 6.3 Zero-Coupling Attempt

> **Historical note, superseded in v0.4.** The exact identity target is now
> reproduced by adopting Suzuki's established projected operator. This file
> remains as the record of the unsuccessful project-specific derivation.

Status: attempted; gate remains closed.

Question:

`Q_CC(f) ?= W(f * f~)` with `alpha_SB = alpha_A = 0`.

## Verdict

No object currently defined in the project reproduces the Weil quadratic form
exactly. The closest object is the arithmetized density

`X_f(t) = sum_{n >= 1} Lambda(n) f(t - log n)`,

but in its present form it cannot equal the Weil/Suzuki positivity kernel. It
captures only a raw prime-power convolution and omits the normalization,
archimedean, pole, and test-space data required by the Weil form.

This is a failed bridge attempt, not a proof attempt.

## Target Form

The project target is the standard RH-equivalent positivity route. A convenient
published version is Suzuki's screw-function formulation. It uses a function
`Psi(t)` attached to the Riemann zeta-function and the kernel

`G_g(t,u) = g(t-u) - g(t) - g(-u) + g(0)`, with `g(t) = -Psi(t)`.

Suzuki proves RH-equivalent positivity/nondegeneracy conditions for the
corresponding Hermitian forms. This is a valid target, but importing `G_g`
directly would merely restate the known criterion; it would not derive it from
the project's conic/residue objects.

Reference: Masatoshi Suzuki, "Aspects of the screw function corresponding to the
Riemann zeta-function," Journal of the London Mathematical Society 108, no. 4
(2023): 1448-1487. doi:10.1112/jlms.12785; arXiv:2206.03682.

## Natural Zero-Coupling Candidate

With `alpha_SB = alpha_A = 0`, the Stern-Brocot and Aeonic correction layers are
removed. The only plausible surviving project object is therefore `X_f`.

The strongest natural attempt is:

1. choose a test family, such as the triangular cutoff
   `tau_t(y) = (t - y)_+`;
2. evaluate the prime-power side through `X_{tau_t}`;
3. try to use the resulting function as the base kernel data for `Q_CC`.

This gives the raw sum

`X_{tau_t}(0) = sum_{n <= exp(t)} Lambda(n) (t - log n)`.

The Weil/Suzuki screw-function prime contribution instead requires the
half-density weighted sum

`sum_{n <= exp(t)} Lambda(n) n^(-1/2) (t - log n)`,

together with explicit non-prime terms from the completed zeta function.

## Term-by-Term Comparison

| Weil/Suzuki component | Present in current `X_f`? | Result |
| --- | --- | --- |
| Prime-power support at `log n` | Partially | `X_f` has the support points. |
| von Mangoldt weights `Lambda(n)` | Yes | This is the strongest surviving match. |
| critical-line half-density `n^(-1/2)` | No | Current `X_f` uses raw `Lambda(n)`, so the normalization is wrong. |
| pole contribution from completed zeta | No | No term in `X_f` supplies it. |
| archimedean/gamma contribution | No | No term in `X_f` supplies it. |
| exact test-function space and involution | No | `f * f~` is named but not formally pinned down. |
| Hermitian kernel identity | No | `K_CC` is only proposed, not derived. |
| positivity proof | No | No nonnegativity theorem is present. |

## Growth Obstruction

The normalization mismatch is not cosmetic. With the triangular cutoff,

`sum_{n <= exp(t)} Lambda(n) (t - log n)`

has main growth on the order of `exp(t)`, while the half-density version

`sum_{n <= exp(t)} Lambda(n) n^(-1/2) (t - log n)`

has main growth on the order of `exp(t/2)`. The completed-zeta archimedean terms
in Suzuki's `Psi(t)` live at the `exp(t/2)` scale. Therefore the present raw
`X_f` cannot be corrected into the Weil/Suzuki object by a constant scalar or by
turning off Stern-Brocot/Aeonic couplings. The missing `n^(-1/2)` normalization
is structurally necessary.

## Gate Result

Gate 6.3 fails under current definitions:

`Q_CC^0 != Q_RH`

where `Q_CC^0` denotes the zero-coupling candidate generated only from the
project's current arithmetized density.

The failure is constructive and useful:

- Stern-Brocot data cannot help at zero coupling.
- The current mod-24 residue data is too coarse to recover the missing analytic
  terms.
- The existing `X_f` must be replaced or refined before another Gate 6.3 attempt.

## Minimal Repair Needed Before Reattempt

A future attempt should not add more geometry first. It should define a corrected
explicit-formula density:

`X_f^(1/2)(t) = sum_{n >= 1} Lambda(n) n^(-1/2) f(t - log n)`,

then add the completed-zeta correction terms explicitly:

1. pole terms;
2. archimedean/gamma terms;
3. exact test-function class;
4. involution `f~`;
5. the Hermitian kernel or distribution identity to be proved.

Only after this corrected zero-coupling base reproduces the Weil/Suzuki form
term by term should any conic, residue, Stern-Brocot, or Aeonic coupling be
considered again.
