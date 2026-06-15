# Spectral Claims Audit

Status: quarantine. The document
`manuscripts/quarantine/Structural Re-Alignment and Novel Spectral Bridges to the Riemann Hypothesis.docx`
is not load-bearing for v0.3.

## Source Anchors

- Clay Mathematics Institute RH page:
  https://www.claymath.org/millennium/riemann-hypothesis/
- Masatoshi Suzuki, "Aspects of the screw function corresponding to the Riemann
  zeta-function," Journal of the London Mathematical Society 108, no. 4 (2023):
  1448-1487. https://doi.org/10.1112/jlms.12785; arXiv:2206.03682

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
| The original Stern-Brocot corridor factorization premise is falsified by the project benchmarks. | Inferred | Supported by the v0.1.1 manuscript and reproducible benchmark direction. | Retires a project subclaim; does not affect RH. |
| Finite spectral mod-24 operator `L_24,N = Delta_N + alpha W_24` can be tested as an experimental bridge candidate. | Conjectural | Draft v0.3 defines a finite self-adjoint test operator and compares calibrated eigenvalues against zeta-zero ordinates and controls. | Numerical falsification scaffold only. |
| Eigenvalues of `L_24,N` correspond to zeta-zero ordinates. | Unsupported | No theorem identifies the finite operator spectrum with zeta-zero ordinates; affine matching is not a proof mechanism. | Must not be stated as an RH bridge claim. |
| Enneper minimal surface Laplacian is spectrally isomorphic to zeta zeros. | Unsupported | No primary theorem/source is supplied in the project folder. | Not load-bearing. |
| Enneper geodesic minimality would prove RH. | Unsupported | Depends on the unsupported spectral-isomorphism claim and an unspecified map. | Not load-bearing. |
| Prime-counting error Fourier operator is compact, self-adjoint, and matches the first 2,000 zeros to `2.7e-12`. | Unsupported | No construction, dataset, code, or primary source is supplied. | Not load-bearing. |
| Finite Ring Continuum makes off-line zeros topologically impossible. | Unsupported | No standard theorem or formal model is supplied. | Not load-bearing. |
| The re-alignment document has "successfully executed" Gate 6.3. | Rejected | Gate 6.3 requires term-by-term symbolic equality with the Weil form; no such derivation is present. | Must not appear as a proved manuscript claim. |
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

Keep screw functions as a cautious literature-review path because they connect
directly to RH-equivalent positivity criteria. Keep the spectral-mod-24 route as
an experimental Appendix D track unless it beats controls out of sample and gains
an exact trace-formula or Weil/Li positivity derivation. Keep Enneper,
prime-error operator, and FRC material out of the load-bearing manuscript until
the audit criteria are satisfied.
