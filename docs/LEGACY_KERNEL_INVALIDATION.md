# Legacy Kernel Invalidation

Date: July 10, 2026

## Verdict

The repository's June 15 phase/step-function kernel experiments are invalid as
tests of Suzuki's screw-function criteria. They substitute either the unwrapped
argument of `xi(1/2+it)` or `pi*N(t)` for Suzuki's continuous even function
`Psi(t)`. Suzuki instead defines `Psi` by an explicit prime, pole, and
archimedean formula, equivalently by a convergent zero sum.

In short, these experiments used the wrong screw function for the theorem they
claimed to test.

The following headline values are withdrawn:

- `0/100` negative restricted trials;
- `162/200` negative broad trials;
- `819` negative discretized eigenvalues;
- the derivative spike near `-10*pi`;
- any conclusion that these values map a boundary of Suzuki positivity.

The numerical records remain preserved for provenance, but they are marked
`do_not_use_for_suzuki_claims`.

## Invalidated Scripts

- `scripts/suzuki_validation.py`
- `scripts/positivity_test.py`
- `scripts/positivity_test_class.py`
- `scripts/positivity_kernel_test.py`
- `scripts/positivity_weil_direct.py`
- `scripts/fast_screw.py`
- `scripts/check_psi.py`
- `scripts/debug_phase.py`

## Correct Replacement

- `scripts/suzuki_screw_exact.py` implements Suzuki's continuous arithmetic
  screw function `g=-Psi`.
- `scripts/suzuki_operator_2026.py` constructs the projected operator
  `G_a=P_a G P_a` on the zero-mean finite-interval space.
- `scripts/weil_screw_identity_verification.py` verifies the published identity
  `<G_a Dv,Dv> = W(v*v~)` on compactly supported cosine windows.

## Test-Space Correction

For Suzuki's 2023 Theorem 1.3, the relevant dense test class is
`C_c^infinity(-a,a)` with zero integral after differentiation/projecting to the
zero-mean space. Conditions such as `fhat(0)=fhat(1)=0` or
`fhat(+/-1/2)=0` appearing in legacy scripts mixed distinct Fourier
conventions and are not the test-space definition used by the implemented
operator.

## Scope

The replacement computations reproduce a published Weil-Suzuki identity. They
do not prove RH. The open bridge is Suzuki's 2026 uniform-on-compact limit for
the characteristic functions of self-adjoint extensions.
