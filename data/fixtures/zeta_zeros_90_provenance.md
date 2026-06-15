# Zeta Zero Fixture Provenance

Fixture: `data/fixtures/zeta_zeros_90.csv`

Regenerated on June 15, 2026 with `mpmath.zetazero(n)` at 80 decimal digits.
The values are the first 90 positive ordinates of non-trivial zeros of
the Riemann zeta function.

Cross-check source: Andrew Odlyzko, Tables of zeros of the Riemann zeta
function, first 100 zeros table:
https://www-users.cse.umn.edu/~odlyzko/zeta_tables/index.html

`gamma_1 = 14.134725141734693790457251983562`
`gamma_90 = 219.06759634902137898567725659044`

Correction note: the previous fixture ended at `213.80520946815828`,
which is not the 90th positive ordinate. The corrected 90th ordinate is
`219.06759634902137898567725659044`.
