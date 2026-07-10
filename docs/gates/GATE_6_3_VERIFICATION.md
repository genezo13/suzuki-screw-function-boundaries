# Gate 6.3: Weil-Suzuki Identity Verification

**Status**: explicit-formula normalization verified; exact Suzuki identity
calibrated numerically; new RH bridge not established.

## Explicit-Formula Target

Under

```text
g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr,
```

the tested positive-ordinate formula is

```text
2 sum_{gamma>0} h(gamma)
  = 2 h(i/2)
    + (1 / 2*pi) int h(r)[Re psi(1/4 + i*r/2) - log pi] dr
    - 2 sum_{n>=2} Lambda(n)/sqrt(n) g(log n).
```

Admissible Gaussian tests reproduce this identity below `1e-30` at the
high-precision narrow widths. The `s=30` first-90-zero run is
truncation-limited. Exponential and triangular rows from earlier drafts are
invalid inputs because they are not holomorphic in the required strip.

## Zero-Coupling Derivation

With project-specific couplings set to zero, define

```text
Q_CC^0(v) := <G_a Dv,Dv>,
```

where `G_a=P_a G P_a` is built from Suzuki's exact `g=-Psi`. Suzuki's published
identity gives

```text
Q_CC^0(v) = W(v*tilde(v)).
```

This is the requested form `Q_CC(f)=W(f*f~)`, but it is obtained by adopting
Suzuki's established operator rather than deriving the equality from the
retired Stern-Brocot or Aeonic layers. It closes the implementation subgate,
not the RH proof gate.

## Independent Numerical Check

For `v_a(x)=cos(pi*x/(2a))` on `[-a,a]` and zero outside, the arithmetic kernel
form and the spectral form computed from 100,000 positive zero ordinates agree
as follows:

| `a` | arithmetic form | spectral form | balanced difference |
|---:|---:|---:|---:|
| 0.5 | `1.61150670545e-3` | `1.61150670498e-3` | `2.94e-10` |
| 1.0 | `1.25345653484e-4` | `1.25345653497e-4` | `9.85e-11` |
| 1.5 | `1.92042003067e-4` | `1.92042003138e-4` | `3.71e-10` |

## Remaining Proof Obligation

The meaningful bridge is now Suzuki's 2026 finite-interval operator limit.
The project has not constructed the required characteristic functions, chosen
the extension parameter without zero fitting, or proved uniform convergence on
compact subsets. Those are the next gates; numerical agreement with an already
proved identity is not evidence that RH has been solved.
