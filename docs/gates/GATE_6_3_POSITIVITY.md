# Gate 6.3 Positivity: Corrected Status

## Withdrawal

The June 15 positivity study did not evaluate Suzuki's screw function. It used
`pi*N(t)` or an unwrapped phase in place of Suzuki's continuous arithmetic
`Psi(t)`. Its tabulated quadratic forms, random-trial counts, matrix
eigenvalues, and derivative spikes are invalid for claims about Suzuki's
criterion and are withdrawn.

The exact record is preserved in `docs/LEGACY_KERNEL_INVALIDATION.md` and in
the result JSON files carrying `invalidated: true` metadata.

## Correct Present Result

The v0.4 implementation now uses the exact even function `g=-Psi`, the kernel

```text
G_g(t,u)=g(t-u)-g(t)-g(-u)+g(0),
```

and the projected operator `G_a=P_a G P_a`. Small finite discretizations pass
self-adjointness, projection, and convolution-form checks. No negative
eigenvalue below the numerical tolerance appears in the tested small-interval
diagnostics, but this observation is not a positivity proof and is not used as
an RH claim.

## Gate Status: Open

The equality `<G_a Dv,Dv>=W(v*tilde(v))` is a published Suzuki identity and is
numerically reproduced here. The project has not proved the full positivity
condition equivalent to RH. Future positivity experiments must use the exact
arithmetic function, the correct projected space, convergent discretizations,
and predeclared test families.
