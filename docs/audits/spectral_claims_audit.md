# Spectral Claims Audit

Status: v0.4 audit. The document
`manuscripts/quarantine/Structural Re-Alignment and Novel Spectral Bridges to the Riemann Hypothesis.docx`
remains quarantined and is not load-bearing.

## Source Anchors

- Clay Mathematics Institute RH page:
  https://www.claymath.org/millennium/riemann-hypothesis/
- Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann
  zeta-function," Journal of the London Mathematical Society 108, no. 4 (2023):
  1448-1487. https://doi.org/10.1112/jlms.12785; arXiv:2206.03682
- Masatoshi Suzuki, "Weil's quadratic form via the screw function,"
  arXiv:2606.09096 (2026).

## Audit Labels

- `Retrieved` - supported by a primary source or standard reference.
- `Inferred` - reasonable project-level interpretation of sourced material.
- `Conjectural` - plausible research direction, but not proved here.
- `Unsupported` - no adequate source or proof has been supplied.
- `Rejected` - contradicts known status, overclaims a theorem, or claims a proof
  without proof.

## Claim Table

| Claim area | Label | Audit note | RH implication status |
| --- | --- | --- | --- |
| RH remains unsolved and is a Clay Millennium problem. | Retrieved | Clay lists the problem as unsolved and states the critical-line target. | Establishes boundary only. |
| Screw-function criteria for zeta give RH-equivalent positivity conditions. | Retrieved | Suzuki's paper states screw-function equivalents and variants of Weil/Li-type positivity. | Equivalent criterion, not a proof by itself. |
| Suzuki's `Psi` is a continuous arithmetic function, not the unwrapped zeta phase or `pi*N(t)`. | Retrieved | Suzuki gives the prime/pole/archimedean definition and an equivalent zero sum. | Corrects the computational object; no RH implication by itself. |
| `<G_a Dv,Dv>=W(v*tilde(v))` for Suzuki's projected finite-interval operator. | Retrieved | Suzuki 2023 Proposition 3.1 and Suzuki 2026 Eq. (8.3). | Published identity, not a new project theorem. |
| The v0.4 arithmetic and spectral computations reproduce the published identity to about `1e-10`. | Inferred | Independent implementations agree on three compactly supported cosine windows using 100,000 zero ordinates. | Calibration evidence only. |
| Suzuki's 2026 uniform-on-compact characteristic-function limit would imply RH. | Retrieved | Suzuki 2026 Corollary 1.6 states the conditional implication. | Genuine conditional bridge; its hypothesis is not proved here. |
| The project has established Suzuki's 2026 compact limit. | Rejected | No characteristic-function construction, a priori extension rule, or uniform analytic bound is present. | RH remains open. |
| The June phase/step-function random trials map Suzuki kernel positivity. | Rejected | Those scripts use the wrong function and their headline values are formally withdrawn. | No valid evidence about Suzuki positivity. |
| The original Stern-Brocot corridor factorization premise is falsified by the project benchmarks. | Inferred | Supported by the v0.1.1 manuscript and reproducible benchmark direction. | Retires a project subclaim; does not affect RH. |
| Finite spectral mod-24 operator `L_24,N = Delta_N + alpha W_24` can be tested as an experimental bridge candidate. | Conjectural | Draft v0.3 defines a finite self-adjoint test operator and compares calibrated eigenvalues against zeta-zero ordinates and controls. | Numerical falsification scaffold only. |
| Eigenvalues of `L_24,N` correspond to zeta-zero ordinates. | Unsupported | No theorem identifies the finite operator spectrum with zeta-zero ordinates; affine matching is not a proof mechanism. | Must not be stated as an RH bridge claim. |
| Enneper minimal surface Laplacian is spectrally isomorphic to zeta zeros. | Unsupported | No primary theorem/source is supplied in the project folder. | Not load-bearing. |
| Enneper geodesic minimality would prove RH. | Unsupported | Depends on the unsupported spectral-isomorphism claim and an unspecified map. | Not load-bearing. |
| Prime-counting error Fourier operator is compact, self-adjoint, and matches the first 2,000 zeros to `2.7e-12`. | Unsupported | No construction, dataset, code, or primary source is supplied. | Not load-bearing. |
| Finite Ring Continuum makes off-line zeros topologically impossible. | Unsupported | No standard theorem or formal model is supplied. | Not load-bearing. |
| The re-alignment document independently "executed" Gate 6.3. | Rejected | The v0.4 equality is obtained only by adopting Suzuki's established operator; the quarantined architecture did not derive it. | Must not appear as a new project theorem. |
| The architecture is "mathematically flawless" or has completed a transition to proof. | Rejected | This upgrades speculative routes into proof-like language. | Must be removed or rewritten as conjectural motivation. |

## Required Clearance Criteria

Before any quarantined claim can enter the canonical manuscript, add:

1. primary source or full derivation;
2. exact theorem statement;
3. assumptions and domains;
4. proof status: proved here, retrieved theorem, conjectural, or numerical only;
5. whether the claim actually implies RH, is equivalent to RH, or is only
   motivational.

## Recommended Treatment

Use the exact Weil-Suzuki operator as the computational base and direct new work
to the 2026 compact-limit obligation. Keep the spectral-mod-24 route retired
unless it gains an exact trace-formula or Weil/Li derivation. Keep Enneper,
prime-error operator, FRC, phase-kernel, and Stern-Brocot bridge claims out of
the load-bearing manuscript.
