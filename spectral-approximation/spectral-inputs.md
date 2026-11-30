# Derivation of the spectral inputs

These calculations accompany the spectral-approximation paper. Part 1 develops the Fourier estimates at smaller half-widths. Parts 2–4 specialize and strengthen them at half-width one. The frozen inputs and replay scripts are included in this directory. Equation numbers are local to each part.

## Part 1. Fourier entries, analytic tails and the form domain

### 1. Exact Fourier entry reduction

Put `L=2a`, `e_n(x)=exp(i*pi*n*x/a)/sqrt(2a)`, and

```text
r''(t) = -2 cosh(t/2) + exp(t/2)/(2 sinh t) - 1/(2t),  t>0.
I_n = integral_0^L r''(t) sin(pi*n*t/a) dt,
F_n = Si(2*pi*n)/2 + I_n
      + sum_(p^k<=exp(L)) log(p)/sqrt(p^k) sin(pi*n*log(p^k)/a).
```

Then `F_-n=-F_n` and `F_0=0`. Combining the jump and logarithmic
multiplication terms in the real-space Weil form gives, for `n!=m`,

```text
A_nm = (-1)^(n-m) (F_n-F_m)/(pi*(n-m)).                 (1)
```

To check the cancellation explicitly, their off-diagonal jump contribution is

```text
(-1)^(m-n)[Si(2*pi*m)-Si(2*pi*n)-Si(2*pi*(m-n))]
 / [2*pi*(m-n)].
```

The logarithmic multiplication term supplies the opposite last term. Each
smooth or prime translation pair supplies the corresponding sine difference
in (1). No oscillatory quadrature is needed after this reduction.

With `Cin(x)=integral_0^x (1-cos(t))/t dt`, the diagonal is

```text
A_nn = J_n - log L - log(2*pi) - EulerGamma
       - 2 integral_0^L r''(t)(1-t/L) cos(pi*n*t/a) dt
       - 2 sum log(p)/sqrt(p^k) (1-log(p^k)/L)
               cos(pi*n*log(p^k)/a),
J_0=1,  J_n=Cin(2*pi*|n|) for n!=0.                  (2)
```

The orthonormal cosine sector has entries `A_nm+A_n,-m` for positive
indices, `sqrt(2) A_0m` for constant/cosine coupling, and `A_00` at the origin.
The sine sector has entries `A_nm-A_n,-m`. They have dimensions 49 and 48
at `N=48`. Reflection invariance eliminates mixed-parity entries.

The source form and its Fourier core are those of Suzuki's
[v2 Sections 2–3](https://arxiv.org/html/2606.09096v2#S2).
The entry reduction and the bounds below are derived for this implementation.

### 2. Validated special functions and smooth integrals

All certificate arithmetic uses `mpmath.iv` at 100 decimal digits. The
certificate depends on the correctness of this interval backend and ordinary
exact integer/rational arithmetic. NumPy is used only to propose a basis.

For small integer `n`, `Si(2*pi*n)` and `Cin(2*pi*n)` are enclosed using their
convergent power series. After terms decrease with ratio bounded by `r<1/2`,
the absolute omitted sum is bounded by `next_term/(1-r)`; each arithmetic
operation is itself enclosed.

For `n>=16`, put `x=2*pi*n`. Use

```text
f(x)=integral_0^infinity exp(-x*t)/(1+t^2) dt,
g(x)=integral_0^infinity t*exp(-x*t)/(1+t^2) dt.
Si(x)=pi/2-f(x),   Cin(x)=EulerGamma+log(x)+g(x).
```

Expand `1/(1+t^2)` through `t^40` and retain its exact geometric remainder.
The absolute remainders in `f,g` are at most `42!/x^43` and `43!/x^44`.
These bounds hold for every positive `x`; the chosen cutoff merely makes
them small. The Laplace representations are standard; see
[DLMF 6.7](https://dlmf.nist.gov/6.7).

For the smooth part on `0<=t<=L<=1`, use the degree-56 polynomial with
**exact rational** coefficients

```text
c_j = 2^j B_(j+1)(3/4)/(j+1)!
      - [j even] 2/(2^j j!).
```

The Bernoulli Fourier expansion gives
`|B_k(x)|<=2 k! zeta(k)/(2*pi)^k<=4 k!/(2*pi)^k` for `k>=2` and `0<=x<=1`.
See [DLMF 24.8](https://dlmf.nist.gov/24.8). Consequently, for degree `J`,

```text
sup |r''(t)-sum_(j=0)^J c_j t^j|
 <= (2/pi)(L/pi)^(J+1)/(1-L/pi)
    + 2 exp(L/2)(L/2)^(J+1)/(J+1)!.                  (3)
```

The monomial oscillatory integrals are exact recurrences. For nonzero integer
`n`, set `omega=pi*n/a`, `Z_j=integral_0^L t^j exp(i*omega*t) dt`. Then

```text
Z_0=0,   Z_j=L^j/(i*omega)-j Z_(j-1)/(i*omega).
```

For `n=0`, `Z_j=L^(j+1)/(j+1)`. Multiplying (3) by `L` bounds the error in
`I_n`; multiplying by `L/2` bounds the weighted cosine integral in (2).
The defining prime bases are exact integers and their logarithms are interval
evaluations. No approximate log is promoted to an interval point.

Differentiating the same convergent coefficient bounds proves a bound for
`sup |r'''|`. The computed bounds are below `0.304` and `0.596` at the two
apertures; thus the conservative constant `8` required below is independently
validated on this range. Tests compare the closed entries with the older
independent quadrature construction; those comparisons are tests, not the
error certificate.

### 3. Lower bound for the entire outer Fourier tail

Let `Q_N` project onto all periodic modes with `|n|>N`. The existing
logarithmic leakage argument gives

```text
Q_W^a(w) >= gamma_N ||w||^2,  w in Q_N form-domain,
gamma_N = log((N+1)/(4a)) - d_N - 2 sum log(p)/sqrt(p^k)
          -64 a^2/(pi sqrt(3N)),
x=(N+1)/2,
d_N=(4/pi^3)(1/x+1/x^2)
       [pi(N+1)/2 -(2/3)log(pi(N+1)/2)-8/9].         (4)
```

For completeness, split the real Fourier integral at
`R=pi(N+1)/(2a)`. Cauchy–Schwarz and the exact Fourier transforms of `e_n`
bound the lost low-frequency weight by

```text
(4a/pi^3)(1/x+1/x^2)
 integral_0^R min(a^2*z^2,1) log(R/z) dz = d_N.
```

The prime translations are contractions, giving the sum in (4). For the
smooth convolution `R_s`, integration by parts in its periodic Fourier
coefficients gives

```text
||Q_N R_s||_HS^2 <= (2a B+4a^2 D)/(pi^2 N),
B <= (8/3)a^3 M3^2,  D <= 4a^2 M3^2,
||Q_N R_s|| <= 8a^2 M3/(pi sqrt(3N)).
```

Here `M3` bounds the derivative of the even kernel almost everywhere; its
possible derivative jump at zero does not prevent the integration by parts
for a Lipschitz kernel. The previous section validates `M3<=8`. This proves
(4) on the form core and then on its closure. At `N=48`, outward-rounded
lower endpoints give `gamma>3.38463` for `a=0.25` and `gamma>1.39291` for `a=0.5`.

The interval-input and serialization defects found in the audit have been
repaired. The old six result files are preserved in
`results/archive/interval_inputs_before_2026_09_06/`. Recomputed conservative
shifts and positive-tail cutoff integers are unchanged.

### 4. Bound all remaining coupling rows, not just sampled shells

For positive `n>N`, the even and odd coupling rows have the exact entries

```text
even: (-1)^(n+m)/pi * (2n F_n-2m F_m)/(n^2-m^2), m>0;
      sqrt(2)(-1)^n F_n/(pi*n), m=0;
odd:  (-1)^(n+m)/pi * (2m F_n-2n F_m)/(n^2-m^2), m>0.  (5)
```

The evaluator uses (5), equivalently (1), for every row through `M=1024`.
For all further rows, integration by parts gives

```text
|F_n| <= pi/4 + sum log(p)/sqrt(p^k)
         + a(2K0+8L)/(pi*(M+1)) = F_bound,
K0=2 cosh(1/2)+exp(1/2)/4.
```

To justify `K0`, on `[0,1]` the nonsingular correction
`r1''=exp(t/2)/(2sinh t)-1/(2t)` lies between zero and `exp(1/2)/4`.
The lower inequality follows from convexity of
`log(sinh(t)/t)-t/2`, its value zero at the origin, and its negative value
at one. The derivative bound in the preceding section handles the integral
term after integration by parts. Also `0<Si(2*pi*n)<pi/2` for positive integer
`n`, from its positive Laplace remainder bounded by `1/(2*pi*n)`.

For each column of the frozen matrix `T`, expand

```text
1/(n^2-m^2) = sum_(k=0)^(K-1) m^(2k)/n^(2k+2)
              + m^(2K)/[n^(2K+2)(1-m^2/n^2)], K=3.
```

The leading sums retain their signs. For example, an even column `v` has
moments

```text
s_0=sqrt(2)v_0+2 sum_(m=1)^N (-1)^m v_m,
s_k=2 sum (-1)^m m^(2k) v_m, k>0,
t_k=2 sum (-1)^m m^(2k+1) F_m v_m.
```

Its row is `(-1)^n/pi` times
`sum_k [F_n s_k/n^(2k+1)-t_k/n^(2k+2)]` plus the bounded remainder.
For odd columns, the moment powers are `2k+1` and `2k`, and the row powers
are `2k+2` and `2k+1`. Bound the geometric denominator below by
`1-(N/(M+1))^2`, and bound the remaining unsigned moment sums directly.

Minkowski's inequality and

```text
sum_(n>M) n^(-2p) <= M^(1-2p)/(2p-1), p>=1,
```

then give explicit column tail norms `u_j`. This is an infinite-series
inequality, not an extrapolation from finite shells. For `d` columns,
Cauchy–Schwarz yields the matrix inequality

```text
(B_far T)*(B_far T) <= d diag(u_1^2,...,u_d^2).        (6)
```

The finite rows and (6) together enclose the **entire** coupling Gram matrix.
The same bound with `T=I`, summed by columns, gives a Hilbert–Schmidt bound
on the raw coupling operator `B`.

### 5. Domain and Schur certificate

Finite Fourier polynomials are in the form core. For each fixed column `m`,
(1) and the boundedness of `F_n` show that its exterior form coefficients
are `O(1/|n|)`, hence square summable. On the Fourier form core the functional
`w -> Q(e_m,w)` therefore has an `L2` representative. By form-core density
and the representation theorem, `e_m` belongs to the associated operator
domain. Thus the finite-rank coupling `B` is an `L2` operator, not a merely
formal derivative. The low/tail projections preserve the form domain.

Let `H` be the full low block and `C` the operator associated with the
restricted outer-tail form. Equation (4) gives `C>=gamma I>0`. Its exact
Schur complement satisfies

```text
S=H-B*C^(-1)B >= H-B*B/gamma.                         (7)
```

The floating-point eigensolver proposes a real matrix `T`. Its decimal
entries are frozen as exact rationals. An interval LDL decomposition of
`T*T` verifies invertibility. The checker then computes the finite part of
`(BT)*(BT)`, adds (6), and verifies positive LDL pivots for

```text
T*H T - [(BT)_near*(BT)_near + d diag(u_j^2)]/gamma
       -0.01 I.                                     (8)
```

Positive interval pivots verify (8) despite all coefficient and roundoff
uncertainties. They are not interpreted as eigenvalue bounds. From (7)–(8),

```text
S >= s I,  s=0.01/||T||_F^2.
```

Finally set `t_bound=||B||_HS/gamma`. Completion of the square and the inverse
triangular-map norm bound `<=1+t_bound` give

```text
Q_W^a(v) >= min(s,gamma)/(1+t_bound)^2 ||v||^2.         (9)
```

This applies to every vector in the closed form domain. There is no use of
the next finite Ritz gap as a complement lower bound.

| a | sector | verified full-form lower bound, shortened downward |
|---:|---|---:|
| 0.25 | even | `1.7820442661e-4` |
| 0.25 | odd | `4.9049045986e-4` |
| 0.5 | even | `4.6697631897e-9` |
| 0.5 | odd | `1.0473177665e-6` |

Taking the smaller sector bound proves the stated aperture bounds. The
conservative margin `0.01` is deliberately not optimized.

## Part 2. Prime and smooth complement estimates at half-width one

### 1. The joint prime translation bound

On `I=[-1,1]`, write the positive, symmetric prime translation operator as

```text
(P f)(x) = sum_(n=2,3,4,5,7) b_n [f(x+log n) + f(x-log n)],
b_n=Lambda(n)/sqrt(n),  f=0 outside I.
```

These are all active prime powers: interval logarithms verify
`log 7 < 2 < log 8`. The sign of its contribution to the Weil form is `-P`.
Its previous upper bound was `2 sum b_n`, approximately `5.85247`.

Choose a strictly positive piecewise constant weight `h` on 128 equal bins
in `I`. Every bin value is a saved decimal rational. The checker proves

```text
(P h)(x)/h(x) <= beta,
beta <= 2.0106817243539616694675021287472600200070,
```

for almost every `x` in the whole interval. In particular, this is not a
collocation test at 128 sample points. Partition at **all** source-bin
boundaries, shifted destination-bin boundaries, and support transitions.
The checker certifies the order of these events with interval logarithms.
There are 550 open spatial intervals, each with constant source and
destination bins. One certified interior point determines the exact row
pattern throughout each such interval. Uncertain event ordering or support
membership causes rejection. Event endpoints have measure zero.

The weighted Schur inequality follows directly from

```text
2 |f(x) f(y)| <= |f(x)|^2 h(y)/h(x) + |f(y)|^2 h(x)/h(y).
```

Integrating over the symmetric translation pairs gives
`|<f,Pf>| <= beta ||f||^2`. Since `P` is bounded and selfadjoint,
`||P|| <= beta`. The checker verifies positivity of every weight and every
possible spatial row. Numerical weight iteration only proposes the witness;
the proof uses the saved rationals and outward-rounded arithmetic.

### 2. A double Fourier-tail bound for the smooth kernel

Put `k(t)=r''(t)` for `0<=t<=2`, with

```text
k(t)=-2 cosh(t/2)+exp(t/2)/(2 sinh t)-1/(2t).
```

The value at zero is its removable limit. Use the exact rational Taylor
coefficients and analytic remainder from the
previous certificate, Section 2.
The convergence radius is `pi`, so the same proof applies at length `L=2`.
Degree 320 gives a rigorous error below `2e-63`. Differentiating the same
absolutely convergent coefficient tails gives

```text
K0=sup |k|    < 2.992,
K1=sup |k'|   < 1.357,
K2=sup |k''|  < 1.145,
k'(0+)=-1/48.
```

All suprema are on `[0,2]`. For example, with `q=L/pi` and degree `J`,
the twice-differentiated Bernoulli coefficient remainder is bounded by

```text
(2/pi^3) [J(J+1) q^(J-1)/(1-q)
          +2(J+1) q^J/(1-q)^2 +2 q^(J+1)/(1-q)^3].
```

Add `exp(L/2)(L/2)^(J-1)/(2(J-1)!)` for the cosh remainder. The evaluator
adds the absolute polynomial derivative coefficients as well.

The smooth convolution operator has kernel `-k(|x-y|)`. In its normalized
complex Fourier coefficient, integrate once in each variable. For nonzero
`n,m`, the corner terms are bounded by `4K0`, the four edge integrals by
`8aK1`, and the ordinary mixed derivative integral by `4a^2 K2`.
The even extension has a derivative jump: its second distributional
derivative contains `2 k'(0+) delta`. Its contribution over the square is
bounded by `4a |k'(0+)|`. Thus, at `a=1`,

```text
|(R_s)_nm| <= C/(|n m|),
C=a [4K0+8aK1+4a^2 K2+4a|k'(0+)|]/(2 pi^2).
```

The factor `a/(2 pi^2)` includes both the normalized Fourier modes and the
two frequency denominators. Since
`sum_(|n|>N) 1/n^2 <= 2/N`, the entire double compression obeys

```text
||Q_N R_s Q_N|| <= ||Q_N R_s Q_N||_HS <= 2C/N.
```

At `N=48` this is less than `0.058010`. This bound concerns the double
compression only. It must not replace the separately bounded low/tail
coupling operator.

### 3. Combine with the logarithmic complement inequality

Keep the previously proved logarithmic leakage estimate unchanged:

```text
x=(N+1)/2,
d_N=(4/pi^3)(1/x+1/x^2)
    [pi(N+1)/2 -(2/3)log(pi(N+1)/2)-8/9].
```

Section 3 of the previous certificate derives this from the real Fourier
transform of the periodic modes. Substituting the two sharper bounded
perturbation estimates gives

```text
gamma_N = log((N+1)/4) - d_N - beta - 2C/N,
Q_W^1(w) >= gamma_N ||w||^2,  w in Q_N form-domain.
```

The form-core argument extends to the closed restricted form because the
prime and smooth contributions are bounded. Representative lower bounds,
shortened downwards, are:

| N | gamma_N |
|---:|---:|
| 48 | `0.0357489650` |
| 64 | `0.3324045426` |
| 80 | `0.5608220920` |
| 96 | `0.7465991491` |
| 128 | `1.0385121139` |

The old sufficient bound at `N=48` was approximately `-5.44568`.
The new inequality resolves that complement obstruction at a practical
cutoff. It bounds the prime terms jointly with each other; it does not yet
exploit correlations between the prime and logarithmic operators.

## Part 3. Full-form certificate at half-width one

### 1. Exact form entries and interval evaluation

Use the exact Fourier reduction, domain argument, and smooth Taylor
coefficients from the smaller-aperture certificate.
The aperture-one complement note
extends the analytic bounds to length `L=2`, including all five active prime
powers `2,3,4,5,7`.

The smooth polynomial has degree 320 and its uniform analytic error is
below `2e-63`. Spectral data at indices `0..64` are enclosed at 500 interval
digits. The remaining indices through 4096 are evaluated at 100 interval
digits; their much higher frequencies avoid the severe low-frequency
moment cancellation. All entry intervals retain the analytic remainders
and arithmetic uncertainty. The finite corrected matrix is also evaluated
at 100 interval digits before conversion to a float-center enclosure.

The corrected basis entries are the unchanged 90-digit decimal rationals
from the mode-256 inverse witness. They are not recomputed from an
eigensolver during replay.

### 2. Certified arithmetic for the larger matrix products

The large regular complement blocks and already-cancelled residual rows
use a binary64 center matrix `A0` and an outward interval radius `r_A`,
meaning `|A_ij-(A0)_ij|<=r_A` entrywise. Conversion from each original
interval explicitly includes its distance from the exact binary64 center.
The cancellation between large corrected-basis coefficients is performed
in interval arithmetic **before** this conversion.

Let `u=2^-53`, `gamma_k=k*u/(1-k*u)`, and `eta=2^-1074`. For a product with
inner dimension `k`, its entrywise uncertainty includes

```text
r_A max_j sum_l |(B0)_lj|
+ r_B max_i sum_l |(A0)_il| + k r_A r_B
+ gamma_(2k+2) max_ij sum_l |(A0)_il (B0)_lj|
+ an explicit allowance for gradual underflow.
```

The last absolute product sum is bounded above by the smaller of
`max|A0| * max column-sum|B0|` and
`max|B0| * max row-sum|A0|`. Row and column sums receive their own rounding
allowances. Addition, scalar multiplication, elementwise multiplication,
integer denominators, and the binary64 value of pi are likewise enclosed.
All scalar error calculations use `mpmath.iv`.

This relies on IEEE binary64 round-to-nearest and a standard dot-product
GEMM implementation, including reassociation and fused multiply-add.
The dot-product error bound is conservative for these operations. The
implementation rejects nonfinite data and bounds intermediate magnitudes
to exclude overflow. It also includes absolute allowances for underflow.
These numerical-backend assumptions are part of the certificate's trust
boundary, alongside the interval backend and exact rational arithmetic.

To certify a symmetric matrix `S`, a numerical Cholesky factor only proposes
a square matrix `W`. Its entries are frozen as hexadecimal binary64 values,
which specify exact dyadic rationals. The checker encloses

```text
W* S W - I
```

and proves its maximum absolute row sum is less than one. Since the true
matrix is symmetric, this bounds its spectral norm and proves
`W*S W>0`. This also implies that `W` is nonsingular and hence `S>0`.
The checker performs no numerical Cholesky, matrix inversion, or eigensolve.

### 3. The stronger full-complement denominator

Split `C_64` into the finite modes `65..512` and all modes above 512. The
previous logarithmic leakage, joint prime weight, and double smooth-tail
bound give

```text
C_512 >= gamma_512 I,    gamma_512 > 2.43369794.
```

For `beta=1.8`, let `D` be the coupling across this split and `H_c` the
finite block. The checker encloses the complete Gram matrix by `D*D<=E_c`
and proves

```text
H_c - beta I - E_c/(gamma_512-beta) > 0.              (1)
```

All coupling rows through 4096 are explicit. The infinite remainder uses
three terms of the exact geometric expansion of `1/(n^2-m^2)`, retaining
the signed moment vectors in the Gram bound described below. The remaining
geometric term is bounded by its Hilbert--Schmidt norm.

The ordinary block Schur inequality applied to `C_64-beta I` proves
`C_64>=1.8 I` on its full restricted form domain in each parity. A finite
complement eigenvalue is never used as an infinite-complement lower bound.

### 4. Complete corrected residual

Write the frozen corrected basis as `V=[T;-Z]`, and set

```text
K_T = V* A V,
R_T = Q_64 A V = B T - C_64 Z.
```

The low matrix `T` is verified nonsingular by interval LDL on `T*T`.
Compute `K_T` and every residual row `65..512` directly with interval form
entries. This includes the residual inside the inverse solve range; its
vanishing is never assumed for the rounded rational witness.

For larger row indices use normalized moments with `J=256`. In the even
sector, for a corrected column `v`, define

```text
s_0=sqrt(2)v_0+2 sum_(m=1)^J (-1)^m v_m,
s_k=2 sum (-1)^m (m/J)^(2k) v_m,  k>0,
t_k=2 sum (-1)^m (m/J)^(2k+1) F_m v_m.
```

With `q=J/n`, the exterior row is

```text
(-1)^n/(pi*n) [ F_n sum_k s_k q^(2k)
                         - q sum_k t_k q^(2k) ] + remainder.
```

For odd columns the moment powers are `2k+1` and `2k`, and the two brackets
are `q F_n sum s_k q^(2k)` and `sum t_k q^(2k)`.

The finite expansion through index 63 is evaluated by enclosed Horner
arithmetic for rows `513..4096`. The exact geometric remainder is bounded
using absolute moment sums, `|F_n|<=F_bound`, and
`1-(J/513)^2>0`. The bound is valid for every one of those rows; the
expansion is not a fit or an extrapolation from observed residuals.

For all rows above 4096, use 24 terms and
`sum_(n>M) n^(-2p)<=M^(1-2p)/(2p-1)`. This bounds the `l2` norm of the
scalar sequence multiplying each moment vector. Suppose the resulting
terms are bounded by vectors `v_l` and the last remainder has operator
norm at most `rho`. For any positive weights `c_l,c_r`, weighted
Cauchy--Schwarz gives

```text
R_far* R_far <= (sum_l c_l+c_r)
  [sum_l v_l v_l*/c_l + (rho^2/c_r) I].              (2)
```

The vectors here incorporate their scalar-sequence norm bounds. Weights
are positive dyadic numbers chosen from approximate norms; the inequality
holds for any positive weights, so their numerical optimality is not a
proof assumption. Their positivity and every operation in (2) are checked.
The same construction bounds the raw complement coupling in (1).

Thus every finite and infinite residual row contributes to the matrix
enclosure `R_T*R_T<=E`.

### 5. Full form and explicit coercivity

The exact Schur complement is `S=H-B*C_64^-1 B`. Expansion of the block
identity gives

```text
T* S T = K_T - R_T* C_64^-1 R_T
        >= K_T - E/1.8.
```

In each parity the checker proves

```text
K_T - E/1.8 - 0.01 I > 0.                           (3)
```

This is a full matrix inequality, not a test of one ground vector.
Set `delta=0.01`, `beta=1.8`, and use the complete Gram trace to bound
`||R_T||_HS`. The inverse coordinate map satisfies

```text
L <= max(||T||_F,1)+||Z||_F+||R_T||_HS/beta.
```

Indeed `C_64^-1 B T=Z+C_64^-1 R_T`, so this bounds the map
`(u,z) -> (T u,z-C_64^-1 B T u)`. Completion of the square then gives

```text
Q_W^1(v) >= min(delta,beta)/L^2 ||v||_2^2.            (4)
```

The smaller of the two outward-rounded sector bounds yields the coefficient
at the start of this note. Reflection invariance makes the even and odd
sectors an orthogonal decomposition. The established form-core/domain
argument extends (1)--(4) to the whole closed form domain.

## Part 4. Spectral isolation and trial error

### 1. Shifted Schur lemma

In one parity write the full form in low/high coordinates as

```text
A = [H B*; B C],       C >= beta I,       beta = 1.8.
V = [T; -Z],           K = V* A V,        R = B T - C Z,
R*R <= E.
```

All matrices on the right and their infinite remainders are enclosed by the
base certificate. The finite low matrix `T` is verified nonsingular. For a
real number `0 <= t < beta`, the corrected residual of `A-tI` is

```text
R_t = Q (A-tI) V = R+tZ.
```

For any `epsilon>0`, the vector-valued Young inequality gives

```text
R_t*R_t <= E_t = (1+epsilon)E + (1+1/epsilon)t^2 Z*Z.
```

Complete the square in the full high block `C-tI`. Its Schur complement,
conjugated by `T`, is bounded below by

```text
T* S_t T >= K - t V*V - E_t/(beta-t).                  (1)
```

Thus positive definiteness of the finite right-hand side proves
`A>=tI` on the entire sector form domain. The denominators and the residual
both change with the shift; omitting either change would invalidate (1).
The finite matrix inequality is verified by a frozen dyadic congruence and
an outward bound on its distance from the identity.

The first declared target `t=5.8e-30` did not pass. Numerical congruence
proposals also failed at `5e-30` and `4e-30`; the certificate preserves all
three screening failures. They are not certified negative directions of
the true operator. The next target, `t=3e-30`, passed with
`epsilon=1e-20`. Its congruence distance from the identity is below
`1.303271e-10`. No analytic cutoff, inverse support, or precision was changed
between these shifted targets. Only the even sector
needs the shifted test: the replayed odd-sector lower bound already exceeds
this target. The use of a shift here proves a lower bound for the original
unshifted operator; it does not redefine the object being studied.

### 2. Variational upper bound

Let `v` be the first column of the frozen corrected even basis `V`. It is a
finite trigonometric polynomial in the established form domain. Its energy
is `K_00`, whereas its squared norm is the full sum of squared coefficients
of that column, including the high correction `Z`.

```text
lambda_1(even) <= Q(v)/||v||^2 = K_00/(V*V)_00.         (2)
```

The checker encloses the numerator by its ball center and radius and computes
the denominator directly in interval arithmetic from the exact rational
coefficients. It exports both endpoints with outward decimal rounding.
No claim that this trial vector is an exact eigenfunction enters (2).

### 3. A codimension-one lower bound

The base certificate proves `T* S T >= delta I`, `delta=0.01`, and `C>=beta I`.
Under completion-of-square coordinates, every vector can be written as

```text
x = (T u, z - C^-1 B T u),
Q(x) >= delta ||u||^2 + beta ||z||^2.
```

Restrict to the subspace `u_0=0`. It is a closed codimension-one subspace of
the Hilbert space: its defining functional is the first coordinate of
`T^-1 P_low x`, which is nonzero and bounded. It is not necessary for this
subspace to be the orthogonal complement of the trial vector.

Let `T_-` and `Z_-` be the matrices with column zero removed. From
`C^-1 B T = Z+C^-1 R` the restricted reconstruction map has norm at most

```text
L_- = max(||T_-||_F,1) + ||Z_-||_F + ||R||_HS/beta.
```

The complete residual Hilbert–Schmidt bound remains valid after restriction.
Therefore every vector in this codimension-one form subspace satisfies

```text
Q(x) >= c_2 ||x||^2,   c_2 = min(delta,beta)/L_-^2.    (3)
```

The min-max principle implies `lambda_2(even)>=c_2`. This is the essential
extra step: positivity of a matrix with one column removed alone would not
prove a statement about the second full eigenvalue.

Reflection commutes with the form and yields an orthogonal even/odd
decomposition over the complex Hilbert space. If the upper bound `U` in
(2) lies below both `c_2` and the certified odd floor `c_odd`, then the full
ground state is even and simple. Moreover,

```text
lambda_2(full) >= min(c_2,c_odd),
lambda_2(full)-lambda_1(full) >= min(c_2,c_odd)-U.      (4)
```

Multiplicity is included here: a double ground eigenvalue would violate
the strict separation in (4).

### 4. Certified accuracy of the ground-state trial

There is also a quantitative consequence for the actual function, rather
than just its energy. Normalize the frozen even trial column to `w`, and
choose the phase of the normalized ground eigenfunction `phi` so that
`<w,phi>` is nonnegative. Let `p` be the squared norm of the component of `w`
orthogonal to `phi`. The even-sector spectral decomposition gives

```text
Q(w) >= L(1-p)+B p,
p <= (U-L)/(B-L),
||w-phi||^2 = 2(1-sqrt(1-p)) <= 2p/(2-p),
```

where `L=3e-30`, `U` is the certified Rayleigh upper bound, and `B` is the
second-even-eigenvalue lower bound. With the conservatively shortened values
`U=6.004737e-30` and `B=2.178591e-25`, rational arithmetic gives

```text
p < 0.000014,
||w-phi||_2 < 0.00375.
```

Thus the saved finite trial approximates the unique normalized ground state
within 0.375% in `L^2`, after a phase choice. This is a norm error, not a
pointwise relative error near zeros. The use of the even-sector second
level is justified because both `w` and `phi` are even.
